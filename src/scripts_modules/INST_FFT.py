from __future__ import annotations

import logging
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Callable

from core_modules import eb_config, egse_config, ob_config
from scripts_modules import INST_WARM_UP_TEST as warmup
from utility_modules import eb_interface, ebtcs
from utility_modules import eb_packet_utility as ebpu
from widget_modules import ui_runtime_controller

info_log = logging.getLogger("info_log")

HOMING_TOTAL_TIMEOUT_S = 30 * 60
HOMING_MOTION_TIMEOUT_S = 30.0

# region Helper Functions
def _prompt_check_failure(label: str, message: str) -> None:
    """Ask whether INST FFT execution should continue after a failed check."""
    if ui_runtime_controller.handle_script_check_failure(label, [message]):
        return
    raise AssertionError(message)


def _run_check(label: str, check: Any, *args: Any, **kwargs: Any) -> Any:
    """Route check exceptions through the INST FFT Continue/Abort prompt."""
    try:
        return check(*args, **kwargs)
    except ui_runtime_controller.ScriptAbortRequested:
        raise
    except Exception as exc:
        _prompt_check_failure(label, str(exc))
        return None


def _park_and_verify(interface: Any, label: str) -> None:
    park_hk_sequence = ebpu.get_hk_sequence()
    ebtcs.ob_park(interface, 0x00)
    _run_check(
        f"{label} - park",
        ui_runtime_controller.perform_park_check_sync,
        after_hk_sequence=park_hk_sequence,
    )


def _home_with_motor_warmup(interface: Any) -> None:
    """Wait for homing, allowing motor warm-up before the motion deadline."""
    previous_hk = ebpu.get_latest_hk()
    previous_steps = getattr(previous_hk, "OB_MOTOR_REL_STEPS", None)
    previous_flags = getattr(previous_hk, "INSTR_STATUS_FLAGS", None)
    homing_seen_clear = getattr(previous_flags, "HOMING_COMPLETE", None) == 0
    sequence = ebpu.get_hk_sequence()
    start = time.monotonic()
    warmup._require_command_accepted(ebtcs.ob_homing(interface, 0x02), "OB_HOMING")
    total_deadline = start + HOMING_TOTAL_TIMEOUT_S
    motion_deadline: float | None = None
    progress = ui_runtime_controller.ProgressNotifier("Homing: waiting for motor warm-up")
    try:
        while True:
            if ui_runtime_controller.is_aborted():
                raise ui_runtime_controller.ScriptAbortRequested
            ui_runtime_controller.wait_while_paused()
            now = time.monotonic()
            if now >= total_deadline:
                raise TimeoutError("Homing did not complete within 30 minutes of the command")
            if motion_deadline is not None and now >= motion_deadline:
                raise TimeoutError("Homing did not complete within 30 seconds of motor movement")

            deadline = min(total_deadline, motion_deadline) if motion_deadline is not None else total_deadline
            hk = ebpu.wait_for_fresh_hk(timeout=min(1.0, deadline - now), after_sequence=sequence)
            if hk is None:
                continue
            sequence = ebpu.get_hk_sequence()
            now = time.monotonic()
            if now > total_deadline:
                raise TimeoutError("Homing did not complete within 30 minutes of the command")
            if motion_deadline is not None and now > motion_deadline:
                raise TimeoutError("Homing did not complete within 30 seconds of motor movement")
            if not getattr(hk, "OB_HK_ID", 0):
                continue

            complete = warmup._status_flag(hk, "HOMING_COMPLETE")
            motor_flags = getattr(hk, "MTR_FLAGS", None)
            moving = getattr(motor_flags, "MOVING", None)
            steps = getattr(hk, "OB_MOTOR_REL_STEPS", None)
            if moving not in (0, 1) or not isinstance(steps, int):
                raise RuntimeError("Homing HK is missing valid MOVING or OB_MOTOR_REL_STEPS")
            if motion_deadline is None and moving and isinstance(previous_steps, int) and steps != previous_steps:
                motion_deadline = now + HOMING_MOTION_TIMEOUT_S
                info_log.info("Homing motor movement detected; 30-second completion timer started")
            previous_steps = steps
            if not complete:
                homing_seen_clear = True
            elif homing_seen_clear or motion_deadline is not None:
                if motion_deadline is None and now - start > HOMING_MOTION_TIMEOUT_S:
                    raise RuntimeError("Homing completed without observed motor motion; 30-second limit cannot be verified")
                info_log.info("HOMING_COMPLETE detected in fresh HK")
                return

            if motion_deadline is None:
                progress.update(f"Homing: waiting for motor warm-up ({now - start:.0f}s / 1800s)")
            else:
                progress.update(f"Homing: motor moving ({max(0.0, motion_deadline - now):.0f}s remaining)")
    finally:
        progress.finish()


def _run_fixed_point_acquisition(interface: Any) -> None:
    """Monitor acquisition while the operator chooses whether to halt the motor."""
    start_sequence = ebpu.get_hk_sequence()
    warmup._require_command_accepted(ebtcs.acquisition(interface, 0x0), "ACQUISITION")
    warmup._require_command_accepted(ebtcs.hk_request(interface, 0), "HK_REQUEST")
    started = threading.Event()
    finished = threading.Event()
    cancel = threading.Event()

    def wait_for_acquisition() -> None:
        try:
            ui_runtime_controller.perform_acq_check_sync(
                acq_mode=2,
                acq_duration_s=0x0078,
                acq_sample_time_ms=0x00FA,
                check_state6=False,
                started_event=started,
                finished_event=finished,
                cancel_event=cancel,
                after_hk_sequence=start_sequence,
            )
        finally:
            finished.set()

    with ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(wait_for_acquisition)
        try:
            while not started.wait(0.1):
                if ui_runtime_controller.is_aborted():
                    raise ui_runtime_controller.ScriptAbortRequested
                if finished.is_set():
                    future.result()
                    raise RuntimeError("Acquisition finished before it could be observed starting")
            if ui_runtime_controller.is_aborted():
                raise ui_runtime_controller.ScriptAbortRequested
            if finished.is_set():
                future.result()
                raise RuntimeError("Acquisition finished before the halt choice could be made")

            halt_motor = ui_runtime_controller.request_confirmation(
                "Acquisition is running. Halt the motor now, or continue without sending the halt command?",
                title="Fixed-point acquisition",
                confirm_label="Halt motor",
                cancel_label="Continue without halt",
                cancel_event=finished,
                require_response=True,
            )
            if ui_runtime_controller.is_aborted():
                raise ui_runtime_controller.ScriptAbortRequested
            if finished.is_set():
                future.result()
                raise RuntimeError("Acquisition finished before the halt choice could be made")
            with ebtcs.abort_send_when(finished.is_set):
                sequence = ebpu.get_hk_sequence()
                request_result = ebtcs.hk_request(interface, 0)
                if ui_runtime_controller.is_aborted():
                    raise ui_runtime_controller.ScriptAbortRequested
                warmup._require_command_accepted(request_result, "HK_REQUEST")
                hk = ebpu.wait_for_fresh_hk(timeout=5.0, after_sequence=sequence)
                if ui_runtime_controller.is_aborted():
                    raise ui_runtime_controller.ScriptAbortRequested
                if finished.is_set() or hk is None or getattr(hk, "CURRENT_OPERATING_STATE", None) != 0x08:
                    raise RuntimeError("Cannot apply halt choice: fresh HK does not confirm an active acquisition")
                if halt_motor:
                    halt_result = ebtcs.generic_tc(interface, 0x01, 0x0B, *([0x00] * 15))
                    if ui_runtime_controller.is_aborted():
                        raise ui_runtime_controller.ScriptAbortRequested
                    warmup._require_command_accepted(halt_result, "MOTOR_HALT")
            future.result()
        finally:
            cancel.set()


def _run_state_check(
    label: str, check: Callable[..., tuple[str, bool] | None], *args: Any, **kwargs: Any
) -> None:
    """Report state measurements and failures in one Resume/Abort pause."""
    errors: list[str] = []
    measured: dict[str, Any] = {}
    try:
        result = check(*args, readings=measured, errors_out=errors, **kwargs)
        if result is not None:
            message, passed = result
            if not passed and not errors:
                errors.append(message)
    except ui_runtime_controller.ScriptAbortRequested:
        raise
    except Exception as exc:
        if ui_runtime_controller.is_aborted():
            raise
        errors.append(str(exc))
    ui_runtime_controller.request_force_pause(label, errors=errors, readings=measured)


def _pause_current_check(
    label: str, errors: list[str], hk: Any, current_ma: float | None, **readings: Any
) -> None:
    measured = {
        "PSU_EB_I (mA)": current_ma,
        "CURRENT_OPERATING_STATE": getattr(hk, "CURRENT_OPERATING_STATE", None),
        **readings,
    }
    ui_runtime_controller.request_force_pause(label, errors=errors, readings=measured)


def _get_tec_current_config() -> tuple[int, float, float]:
    """Return and validate the configured FFT TEC current settings."""
    setpoint_adu = int(eb_config.TEC_CURRENT_SETPOINT_ADU)
    expected_current_a = float(eb_config.TEC_EXPECTED_CURRENT_A)
    tolerance_a = float(eb_config.TEC_CURRENT_TOLERANCE_A)

    if setpoint_adu < 0:
        raise ValueError(f"TEC_CURRENT_SETPOINT_ADU must be >= 0, got {setpoint_adu}")
    if expected_current_a < 0:
        raise ValueError(f"TEC_EXPECTED_CURRENT_A must be >= 0, got {expected_current_a}")
    if tolerance_a < 0:
        raise ValueError(f"TEC_CURRENT_TOLERANCE_A must be >= 0, got {tolerance_a}")

    return setpoint_adu, expected_current_a, tolerance_a


def _tec_current_in_fft_band(current_a: float, expected_current_a: float, tolerance_a: float) -> bool:
    return abs(float(current_a) - expected_current_a) <= tolerance_a


def _fresh_psu_sample(timeout: float = 2.0):
    """Get a fresh, smoothed PSU sample without draining the GUI plot queue."""
    fresh = ebpu.wait_for_fresh_psu(timeout=timeout)
    if fresh is None:
        return None
    smoothed = ebpu.get_smoothed_latest_psu(window_samples=5)
    return smoothed if isinstance(smoothed, dict) else fresh


def _ensure_ob_5v_enabled(interface: Any) -> tuple[int, int] | None:
    """Check fresh HK after FDIR and enable OB 5V if it is off."""
    sequence = ebpu.get_hk_sequence()
    if ebtcs.hk_request(interface, 0) == "ERROR":
        raise RuntimeError("OB 5V check: failed to request HK")
    hk = ebpu.wait_for_fresh_hk(timeout=5.0, after_sequence=sequence)
    if hk is None:
        raise RuntimeError("OB 5V check: no fresh HK received")

    flags = getattr(hk, "INSTR_STATUS_FLAGS", None)
    enabled = getattr(flags, "OB_5V_ENABLED", None)
    if enabled is None:
        raw_flags = getattr(hk, "INSTRUMENT_STATUS_FLAGS", None)
        if isinstance(raw_flags, int) and 0 <= raw_flags <= 0xFFFF:
            enabled = (raw_flags >> 10) & 1
    if enabled not in (0, 1):
        raise RuntimeError("OB 5V check: enable flag is missing or invalid")
    if enabled:
        info_log.info("OB 5V is already enabled")
        return None

    markers = (ebpu.get_hk_sequence(), ebpu.get_psu_sequence())
    info_log.info("OB 5V is disabled; sending enable command")
    if ebtcs.en_ob5v(interface, 1) == "ERROR":
        raise RuntimeError("OB 5V check: enable command failed")
    if ebtcs.hk_request(interface, 0) == "ERROR":
        raise RuntimeError("OB 5V check: failed to request HK after enabling")
    return markers


def _tec_ramp_before_acquisition(interface: Any, tec_setpoint_adu: int, label: str) -> None:
    info_log.info("%s: commanding TEC current ramp for 60 s before acquisition", label)
    ui_runtime_controller.notify(f"{label}: TEC ramp-up for 60 s before acquisition", color="primary")
    tec_setpoint_adu = 0xFFF
    ebtcs.set_tec_current(interface, 0x00, tec_setpoint_adu)
    ebtcs.hk_request(interface, 0)
    ui_runtime_controller.abortible_sleep_with_progress(60, f"{label}: TEC ramp-up", update_interval=1.0)
    info_log.info("%s: setting TEC current to 0 before acquisition", label)
    ui_runtime_controller.notify(f"{label}: setting TEC current to 0 before acquisition", color="primary")


def _read_ob_trps(interface: Any) -> dict[str, int] | None:
    """Request fresh HK and return 12-bit OB digital, mechanism, motor, and detector TRP ADUs."""
    sequence = ebpu.get_hk_sequence()
    ebtcs.hk_request(interface, 0)
    hk = ebpu.wait_for_fresh_hk(timeout=5.0, after_sequence=sequence)
    if hk is None or not getattr(hk, "OB_HK_ID", 0):
        return None
    trps = {}
    for name, field in (
        ("DIGITAL", "OB_DIGITAL_TRP"),
        ("MECH", "OB_MECHANISM_TRP"),
        ("MOTOR", "OB_MOTOR_TRP"),
        ("DET", "OB_DETECTOR_TRP"),
    ):
        raw = getattr(hk, field, None)
        if raw is None:
            return None
        trps[name] = int(raw) >> 4
    info_log.info("OB TRPs before heater check: %s", trps)
    return trps


def _mech_heater_allowed(trps: dict[str, int] | None) -> bool:
    return trps is not None and (
        trps["MECH"] <= eb_config.HEATER_ENABLE_MAX_TRP_ADU
        or trps["MOTOR"] <= eb_config.HEATER_ENABLE_MAX_TRP_ADU
    )


def _det_heater_allowed(trps: dict[str, int] | None) -> bool:
    return trps is not None and trps["DET"] <= eb_config.HEATER_ENABLE_MAX_TRP_ADU


def _heater_config_allowed(trps: dict[str, int] | None) -> bool:
    return trps is not None and trps["DIGITAL"] <= eb_config.HEATER_ENABLE_MAX_TRP_ADU


def _skip_heater_check(label: str, trps: dict[str, int] | None) -> None:
    reason = (
        "OB TRPs unavailable"
        if trps is None
        else f"OB exceeds heater cutoff ({eb_config.HEATER_ENABLE_MAX_TRP_ADU} TRP ADU; TRPs {trps})"
    )
    msg = f"Skipping {label}: {reason}"
    info_log.warning(msg)
    ui_runtime_controller.notify(msg, color="warning")


def _fdir_tc_args() -> tuple[int, ...]:
    not_monitored = eb_config.FDIR_NOT_MONITORED_ADU
    # Reverse ADU-sorted pairs where the engineering lower limit has the higher ADU.
    warning_bounds = (
        eb_config.WLIM_EB_12V_ADU,
        (eb_config.WLIM_EB_NEG12V_ADU[1], eb_config.WLIM_EB_NEG12V_ADU[0]),
        eb_config.WLIM_EB_5V_ADU,
        eb_config.WLIM_EB_3V3_ADU,
        eb_config.WLIM_EB_TEC_RAIL_ADU,
        (not_monitored, not_monitored),
        eb_config.WLIM_EB_MCU_INTERNAL_TEMP_ADU,
        (not_monitored, not_monitored),
        (eb_config.WLIM_EB_INTERNAL_TRP_TEMP_ADU[1], eb_config.WLIM_EB_INTERNAL_TRP_TEMP_ADU[0]),
        (eb_config.WLIM_EB_PSU_BOARD_TEMP_ADU[1], eb_config.WLIM_EB_PSU_BOARD_TEMP_ADU[0]),
        (not_monitored, not_monitored),
        ob_config.WLIM_3V3_ADU,
        ob_config.WLIM_1V5_ADU,
        eb_config.WLIM_DIGITAL_BOARD_TPR_ADU,
        eb_config.WLIM_DETECTOR_BOARD_TPR_ADU,
        eb_config.WLIM_MECHANISM_BOARD_TPR_ADU,
        eb_config.WLIM_MOTOR_TPR_ADU,
    )
    alarm_bounds = (
        eb_config.ALIM_EB_12V_ADU,
        (eb_config.ALIM_EB_NEG12V_ADU[1], eb_config.ALIM_EB_NEG12V_ADU[0]),
        eb_config.ALIM_EB_5V_ADU,
        eb_config.ALIM_EB_3V3_ADU,
        eb_config.ALIM_EB_TEC_RAIL_ADU,
        (not_monitored, not_monitored),
        eb_config.ALIM_EB_MCU_INTERNAL_TEMP_ADU,
        (not_monitored, not_monitored),
        (eb_config.ALIM_EB_INTERNAL_TRP_TEMP_ADU[1], eb_config.ALIM_EB_INTERNAL_TRP_TEMP_ADU[0]),
        (eb_config.ALIM_EB_PSU_BOARD_TEMP_ADU[1], eb_config.ALIM_EB_PSU_BOARD_TEMP_ADU[0]),
        (not_monitored, not_monitored),
        ob_config.ALIM_3V3_ADU,
        ob_config.ALIM_1V5_ADU,
        eb_config.ALIM_DIGITAL_BOARD_TPR_ADU,
        eb_config.ALIM_DETECTOR_BOARD_TPR_ADU,
        eb_config.ALIM_MECHANISM_BOARD_TPR_ADU,
        eb_config.ALIM_MOTOR_TPR_ADU,
    )
    # The ICD tables are sent as four 17-value groups: warning lower/upper, then alarm lower/upper.
    words = (
        *(bounds[0] for bounds in warning_bounds),
        *(bounds[1] for bounds in warning_bounds),
        *(bounds[0] for bounds in alarm_bounds),
        *(bounds[1] for bounds in alarm_bounds),
    )
    if len(words) != 68:
        raise RuntimeError(f"SET_FDIR requires 68 threshold words, got {len(words)}")

    args = [0x00]
    for word in words:
        value = int(word)
        if not 0 <= value <= 0xFFFF:
            raise ValueError(f"SET_FDIR threshold must be in [0, 65535], got {value}")
        args.extend((value >> 8, value & 0xFF))
    return tuple(args)

# endregion


def run_fft(verification: bool = True) -> None:
    """Run INST FFT, pausing on each verified state with its errors and readings."""
    cold_case = egse_config.INST_FFT_COLD_CASE
    if not cold_case:
        _run_fft(verification, cold_case)
        return

    previous_mask = egse_config.MMS_MASK_OB_TRPS
    egse_config.MMS_MASK_OB_TRPS = True
    try:
        info_log.warning("INST FFT -55 C cold case enabled: MMS OB TRP and OB_FDIR_ALARM triggers masked")
        _run_fft(verification, cold_case)
    finally:
        egse_config.MMS_MASK_OB_TRPS = previous_mask
        info_log.warning("INST FFT cold case ended: previous MMS OB TRP mask restored")


def _run_fft(verification: bool, cold_case: bool) -> None:
    interface = eb_interface.get_egse_interface()
    tec_setpoint_adu, tec_expected_current_a, tec_current_tolerance_a = _get_tec_current_config()
    info_log.info(
        "FFT TEC config: command=%d ADU (0x%04X), expected=%.3f A +/- %.3f A",
        tec_setpoint_adu,
        tec_setpoint_adu,
        tec_expected_current_a,
        tec_current_tolerance_a,
    )
    # FFT.txt sequence

    # region Boot Checks
    # ?RET and first check - State 1
    interface = eb_interface.get_egse_interface()
    # RET command (SAFE mode)
    ebtcs.ret(interface, 0, 0, 0, 0, 0, 0)
    ebtcs.hk_request(interface, 0)
    if verification:
        _run_state_check("State 1 - SAFE RET", ui_runtime_controller.verify_safe_ret)

    time.sleep(2)
    ui_runtime_controller.request_force_pause("Pause for POST packet checks")
    # Transition to Standby and use automatic ASW. Capture telemetry sequence
    # markers before the command so packets/samples arriving during the settling
    # delay still count as fresh for this transition.
    standby_hk_sequence = ebpu.get_hk_sequence()
    standby_psu_sequence = ebpu.get_psu_sequence()
    ebtcs.standby(
        interface, 5, 1
    )  #! Change according to what image you want to start. For EQM at 3.9.2 image 5
    ebtcs.ret(interface, 0, 0, 0, 0, 0, 0)
    ebtcs.hk_request(interface, 0)
    ebtcs.set_hk_rate(interface, 0, 1)
    ebtcs.set_fdir(interface, *_fdir_tc_args())
    if cold_case:
        ob_5v_markers = _ensure_ob_5v_enabled(interface)
        if ob_5v_markers is not None:
            standby_hk_sequence, standby_psu_sequence = ob_5v_markers
    if verification:
        _run_state_check(
            "STANDBY RET",
            ui_runtime_controller.verify_standby_ret,
            after_hk_sequence=standby_hk_sequence,
            after_psu_sequence=standby_psu_sequence,
        )
    else:
        ui_runtime_controller.request_force_pause("Click to continue once ready.")
    # endregion

    # region Heater Checks
    time.sleep(1)
    startup_trps = _read_ob_trps(interface)
    startup_heater_configs_allowed = _heater_config_allowed(startup_trps)
    startup_mech_heater_allowed = _mech_heater_allowed(startup_trps)
    startup_det_heater_allowed = _det_heater_allowed(startup_trps)
    if not startup_heater_configs_allowed:
        _skip_heater_check("heater check configuration", startup_trps)
    else:
        ebtcs.set_heater_configs(interface, 0x00, 0x08A3, 0x0881, 0x08A3, 0x0881)

    # ?Enable Mech Heater - Standby + Mech HTR (only at or below +40 C)
    if not (startup_heater_configs_allowed and startup_mech_heater_allowed):
        _skip_heater_check("mech heater check", startup_trps)
    else:
        ebtcs.en_mech_heater(interface, 0x1)
        ebtcs.hk_request(interface, 0)
        time.sleep(3.5)
        if verification:
            errors = []
            latest_hk = ebpu.get_latest_hk()
            latest_psu = _fresh_psu_sample(timeout=2.0)
            if latest_hk is None:
                errors.append("Missing HK data (mech ON, det OFF)")
            if latest_psu is None:
                errors.append("Missing fresh PSU monitor data (mech ON, det OFF)")
            ch4_current_ma = (
                ui_runtime_controller.consumption_check(["Standby"], latest_psu, errors, latest_hk)
                if latest_psu is not None
                else None
            )
            ui_runtime_controller.verify_sci_toggle_off(latest_hk, errors)
            _pause_current_check("Heater config: mech ON, det OFF", errors, latest_hk, ch4_current_ma)
        ebtcs.en_mech_heater(interface, 0x0)

    # ?Enable Det Heater - Standby + Det HTR (only at or below +40 C)
    if not (startup_heater_configs_allowed and startup_det_heater_allowed):
        _skip_heater_check("det heater check", startup_trps)
    else:
        ebtcs.en_det_heater(interface, 0x1)
        ebtcs.hk_request(interface, 0)
        time.sleep(3.5)
        if verification:
            errors = []
            latest_hk = ebpu.get_latest_hk()
            latest_psu = _fresh_psu_sample(timeout=2.0)
            if latest_hk is None:
                errors.append("Missing HK data (mech OFF, det ON)")
            if latest_psu is None:
                errors.append("Missing fresh PSU monitor data (mech OFF, det ON)")
            ch4_current_ma = (
                ui_runtime_controller.consumption_check(["Standby"], latest_psu, errors, latest_hk)
                if latest_psu is not None
                else None
            )
            ui_runtime_controller.verify_sci_toggle_off(latest_hk, errors)
            _pause_current_check("Heater config: mech OFF, det ON", errors, latest_hk, ch4_current_ma)
        ebtcs.en_det_heater(interface, 0x0)

    # ?Turn on both heaters - State 2 - OB Heating (only if both may be enabled)
    if not (
        startup_heater_configs_allowed
        and startup_mech_heater_allowed
        and startup_det_heater_allowed
    ):
        _skip_heater_check("State2 dual heater check", startup_trps)
    else:
        ebtcs.en_mech_heater(interface, 0x1)
        ebtcs.en_det_heater(interface, 0x1)
        ebtcs.hk_request(interface, 0)
        time.sleep(3.5)
        if verification:
            _run_state_check("State 2 - OB heating", ui_runtime_controller.verify_power_state, "State2")

    # ?Set Heater Configs to flight
    ebtcs.en_mech_heater(interface, 0x0)
    ebtcs.en_det_heater(interface, 0x0)
    ebtcs.set_heater_configs(interface, 0x00, 0x079A, 1799, 0x079A, 1799)
    ebtcs.en_mech_heater(interface, 0x1)
    ebtcs.en_det_heater(interface, 0x1)
    ebtcs.hk_request(interface, 0)
    time.sleep(3.5)
    if verification:
        errors = []
        latest_hk = ebpu.get_latest_hk()
        latest_psu = _fresh_psu_sample(timeout=2.0)
        if latest_hk is None:
            errors.append("Missing HK data (flight HTR configs)")
        if latest_psu is None:
            errors.append("Missing fresh PSU monitor data (flight HTR configs)")
        # Heaters are in automatic mode with flight configs — actual HMS/HDS depends on
        # temperature, so verify_heater_states will add only the physically active ones.
        ch4_current_ma = (
            ui_runtime_controller.consumption_check(["Standby"], latest_psu, errors, latest_hk)
            if latest_psu is not None
            else None
        )
        ui_runtime_controller.verify_sci_toggle_off(latest_hk, errors)
        _pause_current_check("Flight heater configuration", errors, latest_hk, ch4_current_ma)
    else:
        ui_runtime_controller.request_force_pause("Click to continue once ready.")
    # endregion

    # region Mechanism Checks and Homing
    # ?Turn on the mechanism board, set configs and home - State 2 + Mech Board ON + Moving
    if cold_case:
        info_log.info("Waiting for mechanism warm status before enabling the mechanism board")
        warmup._wait_for_status_flag(interface, "MECHANISM_WARM", True, warmup.MECHANISM_WARM_TIMEOUT_S)
    ebtcs.en_mech_board(interface, 0x1)
    ui_runtime_controller.abortible_sleep(5)
    ebtcs.set_motor_configs(interface, 0, 0x40, 0x00, 0x08, 0x00, 0x3C, 0x00, 0x00, 0x0000, 0x00)
    # ebtcs.generic_tc(interface,0x0, 0x2, 0x00, 0x00, 0x00, 0xC8, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00)

    if cold_case:
        _home_with_motor_warmup(interface)
    else:
        ebtcs.ob_homing(interface, 0x02)
        _run_check("Initial homing", ui_runtime_controller.perform_homing_check_sync)
    ui_runtime_controller.request_force_pause("Click to continue once ready.")
    # endregion

    if not cold_case:
        # region TEC tests
        # ?Turn on TEC - State 2 + Mech Board ON + TEC clamped at configured current
        ebtcs.set_tec_current(interface, 0x00, tec_setpoint_adu)

        ebtcs.hk_request(interface, 0)
        # Verification: TEC current must settle at configured expected current +/- tolerance and PSU current must match
        if verification:
            errors = []
            tec_ramped = False
            timeout_count = 0
            latest_hk = None
            latest_psu = None
            while not tec_ramped and timeout_count < 30:
                time.sleep(1)
                timeout_count += 1
                latest_hk = ebpu.get_latest_hk()
                latest_psu = _fresh_psu_sample(timeout=2.0)
                if latest_psu is None:
                    continue
                if latest_hk is None:
                    continue
                tec_current = getattr(latest_hk, "EB_TEC_DRIVE_CURRENT", 0) * 0.0000162
                if not _tec_current_in_fft_band(tec_current, tec_expected_current_a, tec_current_tolerance_a):
                    continue  # Keep waiting for the clamped current band
                tec_ramped = True
            if not tec_ramped:
                errors.append(
                    f"Timeout waiting for TEC current to settle at {tec_expected_current_a:.2f} A "
                    f"+/- {tec_current_tolerance_a:.2f} A"
                )
            ch4_current_ma = (
                ui_runtime_controller.consumption_check(["Standby", "Mech", "TEC_0_9A"], latest_psu, errors, latest_hk)
                if latest_psu is not None
                else None
            )
            tec_raw = getattr(latest_hk, "EB_TEC_DRIVE_CURRENT", None)
            _pause_current_check(
                "TEC ramp-up",
                errors,
                latest_hk,
                ch4_current_ma,
                **{
                    "TEC current (A)": tec_raw * 0.0000162 if tec_raw is not None else None,
                    "TEC target (A)": tec_expected_current_a,
                    "TEC tolerance (A)": tec_current_tolerance_a,
                    "TEC command (ADU)": tec_setpoint_adu,
                },
            )

        # ?Turn off TEC - State 2 + Mech Board
        ebtcs.set_tec_current(interface, 0x00, 0x000)
        # Verification: TEC current = 0 and PSU current as expected
        ebtcs.hk_request(interface, 0)
        time.sleep(3.5)
        if verification:
            errors = []
            tec_off = False
            timeout_count = 0
            latest_hk = None
            latest_psu = None
            while not tec_off and timeout_count < 30:
                time.sleep(1)
                timeout_count += 1
                latest_hk = ebpu.get_latest_hk()
                latest_psu = _fresh_psu_sample(timeout=2.0)
                if latest_psu is None:
                    continue
                if latest_hk is None:
                    continue
                tec_current = getattr(latest_hk, "EB_TEC_DRIVE_CURRENT", 0) * 0.0000162
                if tec_current >= 0.01:
                    continue  # Keep waiting
                tec_off = True
            if not tec_off:
                errors.append("Timeout waiting for TEC current to reach 0 A")
            ch4_current_ma = (
                ui_runtime_controller.consumption_check(["Standby", "Mech"], latest_psu, errors, latest_hk)
                if latest_psu is not None
                else None
            )
            tec_raw = getattr(latest_hk, "EB_TEC_DRIVE_CURRENT", None)
            _pause_current_check(
                "TEC ramp-down",
                errors,
                latest_hk,
                ch4_current_ma,
                **{"TEC current (A)": tec_raw * 0.0000162 if tec_raw is not None else None},
            )
        # endregion

    # region Full Dark SCI Scan @-35oC
    # ?Set TEC setpoint to -35oC, enable detectors, and start acquisition
    ebtcs.set_tec_setpoint(interface, 0x0, eb_config.TEC_SETPOINT)
    ebtcs.en_det_board(interface, 0x1)
    time.sleep(1)
    if verification:
        errors = []
        latest_hk = ebpu.get_latest_hk()
        if latest_hk is not None:
            if (
                hasattr(latest_hk, "TEC_SETPOINT")
                and getattr(latest_hk, "TEC_SETPOINT", None) != eb_config.TEC_SETPOINT
            ):
                errors.append(f"TEC setpoint is not -35C (HK TEC_SETPOINT={getattr(latest_hk, 'TEC_SETPOINT', None)})")
        if errors:
            msg = "\n".join(errors)
            ui_runtime_controller.notify_negative(msg)
            _prompt_check_failure("TEC setpoint -35C", msg)

    # # ?State 6 SCI ACQ
    ebtcs.set_acq_configs(
        interface, 0, 0, 0, 0, 0, 1, 249, 0, 1, 42, 0, 0, 0, 12
    )  #! This is a baseline ACQ that ABU verified with table 12 - This can be changed if needed later on
    ebtcs.set_hk_rate(interface, 0, 1)
    time.sleep(3)
    check_state6 = True
    ui_runtime_controller.request_force_pause(
                "1st Dark Scan. Click to continue once ready."
            )
    if not ui_runtime_controller.request_confirmation(
        "",
        title="Ensure Current Hall Effect Clamp is clamped around the two TEC+ signals. Press continue to Confirm Scope is ready for stability monitoring.",
        confirm_label="Continue",
        cancel_label="Abort",
    ):
        raise ui_runtime_controller.ScriptAbortRequested
    while True:
        ebtcs.acquisition(interface, 0x0)
        time.sleep(3)
        if verification:
            _run_state_check("State 6 acquisition", ui_runtime_controller.perform_acq_check_sync, check_state6=check_state6)
        check_state6 = False
        _park_and_verify(interface, "Full Dark SCI Scan")
        if not ui_runtime_controller.request_repeat_acquisition("Full Dark SCI Scan @-35C"):
            break
    # endregion

    ebtcs.set_hk_rate(interface, 0, 1)
    # endregion

    # region Full Light Scan @-35oC
    # ?State 6 SCI ACQ with heaters OFF and baffle hat off
    ebtcs.en_mech_heater(interface, 0x0)
    ebtcs.en_det_heater(interface, 0x0)
    ebtcs.set_heater_configs(interface, 0x00, 0x079A, 0x0738, 0x079A, 0x0738)
    ebtcs.en_mech_heater(interface, 0x1)
    ebtcs.en_det_heater(interface, 0x1)
    ui_runtime_controller.request_force_pause(
        "Remove Baffle Hat and continue with acquisition. Click to continue once ready."
    )
    while True:
        ebtcs.acquisition(interface, 0x0)
        ebtcs.hk_request(interface, 0)
        time.sleep(3.5)
        if verification:
            _run_state_check(
                "State 6 acquisition without heaters",
                ui_runtime_controller.perform_acq_check_sync,
                check_state6=False,
            )
        _park_and_verify(interface, "Full Light Scan")
        if not ui_runtime_controller.request_repeat_acquisition("Full Light Scan @-35C (hat off)"):
            break
    # endregion

    
    # region Setup for Fixed point Dark SCI Scan
    # ?State3 - OB Heating + Powered On
    ebtcs.set_hk_rate(interface, 0, 1)
    ebtcs.en_mech_heater(interface, 0x0)
    ebtcs.en_det_heater(interface, 0x0)
    if not (
        startup_heater_configs_allowed
        and startup_mech_heater_allowed
        and startup_det_heater_allowed
    ):
        _skip_heater_check("State 3 heater enable", startup_trps)
    else:
        ebtcs.set_heater_configs(interface, 0x00, 0x08D3, 0x08A3, 0x08D3, 0x08A3)
        ebtcs.en_mech_heater(interface, 0x1)
        ebtcs.en_det_heater(interface, 0x1)
    ebtcs.generic_tc(interface, 0x0, 0x6, 0x64, 0xC4, 0x01, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0, 0x0)

    ebtcs.en_mech_board(interface, 0x1)
    ebtcs.en_det_board(interface, 0x1)
    ebtcs.hk_request(interface, 0)
    time.sleep(3.5)
    if verification:
        _run_state_check("State 3 - OB heating and boards on", ui_runtime_controller.verify_power_state, "State3")

    # ? State4 - OB Heating + Powered On + TEC clamped at configured current
    if not cold_case:
        ebtcs.set_tec_current(interface, 0x00, tec_setpoint_adu)
    ebtcs.hk_request(interface, 0)
    time.sleep(3.5)
    if verification:
        _run_state_check(
            "State 4 - OB heating and boards on (no TEC clamp)" if cold_case
            else "State 4 - OB heating, boards on and TEC clamped",
            ui_runtime_controller.verify_power_state, "State4", tec_clamped=not cold_case,
        )

    # ?State 7 - All Active (OB Heating + Powered On + TEC clamped at configured current + Moving)
    ebtcs.set_motor_configs(interface, 0, 0x40, 0x00, 0x08, 0x00, 0x3C, 0x00, 0x00, 0x0000, 0x00)
    # ebtcs.generic_tc(interface,0x0, 0x2, 0x00, 0x00, 0x00, 0xC8, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00)

    ebtcs.ob_homing(interface, 0x02)
    ebtcs.hk_request(interface, 0)
    time.sleep(3.5)
    if verification:
        _run_state_check(
            "State 7 - all active, moving", ui_runtime_controller.verify_power_state,
            "State7", tec_clamped=not cold_case,
        )

    _run_check("State 7 homing", ui_runtime_controller.perform_homing_check_sync)
    ui_runtime_controller.request_force_pause("Click to continue once ready.")

    time.sleep(3.5)
    ebtcs.en_mech_heater(interface, 0x0)
    ebtcs.en_det_heater(interface, 0x0)

    # ?State 5 - Powered On + TEC clamped at configured current (heaters off, mech board on)
    ebtcs.set_heater_configs(interface, 0x00, 0x079A, 0x0738, 0x079A, 0x0738)
    ebtcs.en_mech_heater(interface, 0x1)
    ebtcs.en_det_heater(interface, 0x1)
    ebtcs.hk_request(interface, 0)
    time.sleep(3.5)
    if verification:
        _run_state_check(
            "State 5 - boards on (no TEC clamp)" if cold_case else "State 5 - boards on and TEC clamped",
            ui_runtime_controller.verify_power_state, "State5", tec_clamped=not cold_case,
        )

    if not cold_case:
        ebtcs.set_tec_current(interface, 0x00, 0x000)

    ebtcs.set_tec_setpoint(interface, 0x0, eb_config.TEC_SETPOINT)
    ebtcs.hk_request(interface, 0)
    time.sleep(3.5)
    if verification:
        errors = []
        latest_hk = ebpu.get_latest_hk()
        if latest_hk is not None:
            if (
                hasattr(latest_hk, "TEC_SETPOINT")
                and getattr(latest_hk, "TEC_SETPOINT", None) != eb_config.TEC_SETPOINT
            ):
                errors.append(f"TEC setpoint is not -35C (HK TEC_SETPOINT={getattr(latest_hk, 'TEC_SETPOINT', None)})")
        if errors:
            msg = "\n".join(errors)
            ui_runtime_controller.notify_negative(msg)
            _prompt_check_failure("TEC setpoint -35C", msg)
    # endregion

    # region Fixed point Dark SCI Scan @-35oC with Heaters
    # ?State 6 SCI ACQ with heaters ON
    ebtcs.en_mech_heater(interface, 0x0)
    ebtcs.en_det_heater(interface, 0x0)
    if not (
        startup_heater_configs_allowed
        and startup_mech_heater_allowed
        and startup_det_heater_allowed
    ):
        _skip_heater_check("State 6 acquisition with heaters", startup_trps)
    else:
        ebtcs.set_heater_configs(interface, 0x00, 0x08A3, 0x0881, 0x08A3, 0x0881)
    ebtcs.en_mech_heater(interface, 0x1)
    ebtcs.en_det_heater(interface, 0x1)
    ebtcs.set_acq_configs(
        interface,
        0x01,
        0x00,
        0x0000,
        0x00FA,
        0x0078,
        0x0000,
        0x0,
        0x00,
        0x1,
        0x1,
        0x1,
        0x1,
        0x00,
        0x01,  # MT1 , spacing 250ms, duration 120s, start position 5 ()
    )  #! Todo Check the measurement tables for the correct fixed point measurement
    ebtcs.set_hk_rate(interface, 0, 1)
    ui_runtime_controller.request_force_pause(
                "Fixed Point Dark Scan.Put the Baffle Hat back on and Click to continue once ready."
            )
    while True:
        _run_fixed_point_acquisition(interface)
        _park_and_verify(interface, "Fixed point Dark SCI Scan")
        if not ui_runtime_controller.request_repeat_acquisition("Fixed point Dark SCI Scan @-35C with heaters"):
            break
    # endregion

    # region Power down
    ui_runtime_controller.request_force_pause("Click to continue once ready.")
    ebtcs.safe(interface, 0)
    ebtcs.ret(interface, 0, 0, 0, 0, 0, 0)
    # End of FFT
    ui_runtime_controller.notify_script_done()
    # endregion
