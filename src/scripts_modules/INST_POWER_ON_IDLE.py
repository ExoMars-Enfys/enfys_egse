from __future__ import annotations

import logging
import time
from typing import Any, Callable

from core_modules import eb_config
from utility_modules import eb_interface, ebtcs
from utility_modules import eb_packet_utility as ebpu
from widget_modules import ui_runtime_controller

info_log = logging.getLogger("info_log")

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


def _verify_board_power_on(
    label: str,
    field: str,
    states: list[str],
    *,
    after_hk_sequence: int,
    after_psu_sequence: int,
    readings: dict[str, Any] | None = None,
    errors_out: list[str] | None = None,
) -> tuple[str, bool]:
    """Verify a single board-enable transition using fresh HK and PSU data."""
    hk = ebpu.wait_for_fresh_hk(timeout=5.0, after_sequence=after_hk_sequence)
    fresh_psu = ebpu.wait_for_fresh_psu(timeout=3.0, after_sequence=after_psu_sequence)
    psu = ebpu.get_smoothed_latest_psu(window_samples=5) if fresh_psu is not None else None

    errors: list[str] = []
    measured: dict[str, Any] = {}
    current_ma = None

    if hk is None:
        errors.append(f"No fresh HK packet after {label}")
    if psu is None:
        errors.append(f"No fresh PSU sample after {label}")
    else:
        current_ma = ui_runtime_controller.consumption_check(states, psu, errors, hk)
        measured["PSU_EB_I (mA)"] = current_ma

    if hk is not None:
        ui_runtime_controller.verify_sci_toggle_off(hk, errors)
        instr = getattr(hk, "INSTR_STATUS_FLAGS", None)
        enabled = bool(getattr(instr, field, 0)) if instr is not None else False
        measured[field] = enabled
        measured["CURRENT_OPERATING_STATE"] = getattr(hk, "CURRENT_OPERATING_STATE", None)
        if not enabled:
            errors.append(f"{field} is not set in fresh HK")

    if readings is not None:
        readings.update(measured)
    if errors_out is not None:
        errors_out.extend(errors)
    return f"{label}: {measured}", not errors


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
    """Request fresh HK and return the 12-bit OB mechanism/motor/detector TRP ADUs."""
    sequence = ebpu.get_hk_sequence()
    ebtcs.hk_request(interface, 0)
    hk = ebpu.wait_for_fresh_hk(timeout=5.0, after_sequence=sequence)
    if hk is None or not getattr(hk, "OB_HK_ID", 0):
        return None
    trps = {}
    for name, field in (("MECH", "OB_MECHANISM_TRP"), ("MOTOR", "OB_MOTOR_TRP"), ("DET", "OB_DETECTOR_TRP")):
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


def _skip_heater_check(label: str, trps: dict[str, int] | None) -> None:
    reason = (
        "OB TRPs unavailable"
        if trps is None
        else f"OB exceeds heater cutoff ({eb_config.HEATER_ENABLE_MAX_TRP_ADU} TRP ADU; TRPs {trps})"
    )
    msg = f"Skipping {label}: {reason}"
    info_log.warning(msg)
    ui_runtime_controller.notify(msg, color="warning")


# endregion


def run_inst_power_on_idle(verification: bool = True) -> None:
    """Run INST FFT, pausing on each verified state with its errors and readings."""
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
    )  #! Change according to what image you want to start. For EQM at 3.6.2 image 5 (25.09.26)
    ebtcs.ret(interface, 0, 0, 0, 0, 0, 0)
    ebtcs.hk_request(interface, 0)
    ebtcs.set_hk_rate(interface, 0, 1)
    time.sleep(5)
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

    # ?Set Heater Configs to flight
    ebtcs.en_mech_heater(interface, 0x0)
    ebtcs.en_det_heater(interface, 0x0)
    ebtcs.set_heater_configs(interface, 0x00, 0x079A, 0x0738, 0x079A, 0x0738)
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
    # ?Turn on the mechanism board - State 2 + Mech Board ON
    mech_hk_sequence = ebpu.get_hk_sequence()
    mech_psu_sequence = ebpu.get_psu_sequence()
    ebtcs.en_mech_board(interface, 0x1)
    ebtcs.hk_request(interface, 0)
    ui_runtime_controller.abortible_sleep(5)
    if verification:
        _run_state_check(
            "Mechanism board ON",
            _verify_board_power_on,
            "Mechanism board ON",
            "OB_MECHANISM_BOARD_ENABLED",
            ["Standby", "Mech"],
            after_hk_sequence=mech_hk_sequence,
            after_psu_sequence=mech_psu_sequence,
        )
    else:
        ui_runtime_controller.request_force_pause("Click to continue once ready.")

    det_hk_sequence = ebpu.get_hk_sequence()
    det_psu_sequence = ebpu.get_psu_sequence()
    ebtcs.en_det_board(interface, 0x1)
    ebtcs.hk_request(interface, 0)
    ui_runtime_controller.abortible_sleep(5)
    if verification:
        _run_state_check(
            "Detector board ON",
            _verify_board_power_on,
            "Detector board ON",
            "OB_DETECTOR_BOARD_ENABLED",
            ["Standby", "Mech", "Det"],
            after_hk_sequence=det_hk_sequence,
            after_psu_sequence=det_psu_sequence,
        )
    else:
        ui_runtime_controller.request_force_pause("Click to continue once ready.")
    # End of power-on idle
    ui_runtime_controller.notify_script_done()  
    # endregion
