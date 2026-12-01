from __future__ import annotations

import logging
import time
from collections.abc import Callable
from typing import Any

from core_modules import eb_config, ob_config
from utility_modules import eb_interface, eb_packet_utility as ebpu, ebtcs
from widget_modules import ui_runtime_controller

info_log = logging.getLogger("info_log")

HEATER_CONFIGS = (0x00, 0x079A, 0x0738, 0x079A, 0x0738)
MOTOR_CONFIGS = (0, 0x40, 0x00, 0x08, 0x00, 0x3C, 0x00, 0x00, 0x0000, 0x00)
HOMING_MODE = 0x02
HK_TIMEOUT_S = 5.0
OB_POWER_ON_TIMEOUT_S = 60.0
MECHANISM_WARM_TIMEOUT_S = 30 * 60
HOMING_TIMEOUT_S = 10 * 60
DETECTOR_WARM_TIMEOUT_S = 20 * 60


def _status_flag(hk: Any, flag_name: str) -> bool:
    flags = getattr(hk, "INSTR_STATUS_FLAGS", None)
    if flags is None or not hasattr(flags, flag_name):
        raise RuntimeError(f"HK does not contain INSTR_STATUS_FLAGS.{flag_name}")
    return bool(int(getattr(flags, flag_name)))


def _wait_for_hk(
    interface: Any,
    label: str,
    condition: Callable[[Any], bool],
    timeout_s: float,
    *,
    require_ob: bool = True,
) -> Any:
    deadline = time.monotonic() + timeout_s
    progress = ui_runtime_controller.ProgressNotifier(f"{label}: waiting")
    try:
        while True:
            if ui_runtime_controller.is_aborted():
                raise ui_runtime_controller.ScriptAbortRequested
            if ui_runtime_controller.is_paused() or ui_runtime_controller.is_force_paused():
                ui_runtime_controller.wait_while_paused(1.0)

            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError(f"Timed out after {timeout_s:.0f}s waiting for {label}")

            sequence = ebpu.get_hk_sequence()
            result = ebtcs.hk_request(interface, 0)
            if result == "ERROR":
                raise RuntimeError(f"HK request failed while waiting for {label}")
            hk = ebpu.wait_for_fresh_hk(timeout=min(HK_TIMEOUT_S, remaining), after_sequence=sequence)
            if hk is not None and (not require_ob or getattr(hk, "OB_HK_ID", 0)):
                if condition(hk):
                    return hk

            elapsed = timeout_s - max(0.0, deadline - time.monotonic())
            progress.update(f"{label}: {elapsed:.0f}s / {timeout_s:.0f}s")
            time.sleep(min(1.0, max(0.0, deadline - time.monotonic())))
    finally:
        progress.finish()


def _wait_for_status_flag(
    interface: Any,
    flag_name: str,
    expected: bool,
    timeout_s: float = 10.0,
    *,
    require_ob: bool = True,
) -> Any:
    expected_text = "set" if expected else "clear"
    return _wait_for_hk(
        interface,
        f"{flag_name} {expected_text}",
        lambda hk: _status_flag(hk, flag_name) is expected,
        timeout_s,
        require_ob=require_ob,
    )


def _require_command_accepted(result: Any, command_name: str) -> None:
    if result == "ERROR":
        raise RuntimeError(f"{command_name} command was rejected")


def _homing_is_ongoing(hk: Any) -> bool:
    if _status_flag(hk, "HOMING_COMPLETE"):
        return False
    motor_flags = getattr(hk, "MTR_FLAGS", None)
    if motor_flags is None or not hasattr(motor_flags, "MOVING"):
        raise RuntimeError("HK does not contain MTR_FLAGS.MOVING")
    return bool(int(motor_flags.MOVING))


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


def _digital_board_preheat_prompt() -> str:
    target_adu = int(eb_config.ALIM_DIGITAL_BOARD_TPR_ADU[0])
    if not 0 <= target_adu < 4095:
        raise ValueError(f"Digital-board FDIR lower alarm ADU must be in [0, 4094], got {target_adu}")
    target_temp_c = ebpu.adu_to_temp(target_adu)
    return (
        "Starting at -80 C, switch on the digital-board ROV heater. "
        f"Click Continue when the digital-board TRP reaches its configured FDIR lower alarm limit: "
        f"{target_adu} ADU ({target_temp_c:.1f} C). The EB will then enter STANDBY to power the OB."
    )


def run_inst_warm_up_test(verification: bool = True) -> None:
    """Warm the OB and run the ENFYS_Configure sequence through section 6.3."""
    if not verification:
        info_log.warning("Warm-up status gates remain mandatory even when verification=False")
    interface = eb_interface.get_egse_interface()

    if not ui_runtime_controller.request_confirmation(
        _digital_board_preheat_prompt(),
        title="Digital-board preheat",
        confirm_label="Continue",
        cancel_label="Abort",
    ):
        raise ui_runtime_controller.ScriptAbortRequested

    _require_command_accepted(ebtcs.standby(interface, 5, 1), "STANDBY")
    _require_command_accepted(ebtcs.set_fdir(interface, *_fdir_tc_args()), "SET_FDIR")
    _require_command_accepted(ebtcs.set_hk_rate(interface, 0, 1), "SET_HK_RATE")
    _wait_for_hk(
        interface,
        "STANDBY state",
        lambda hk: getattr(hk, "CURRENT_OPERATING_STATE", None) == 0x04,
        HK_TIMEOUT_S,
        require_ob=False,
    )
    _wait_for_hk(
        interface,
        "OB housekeeping after STANDBY",
        lambda hk: bool(getattr(hk, "OB_HK_ID", 0)),
        OB_POWER_ON_TIMEOUT_S,
        require_ob=False,
    )

    _require_command_accepted(ebtcs.set_heater_configs(interface, *HEATER_CONFIGS), "SET_HEATER_CONFIGS")
    _wait_for_status_flag(interface, "HEATER_CONFIGS_SET", True)

    _require_command_accepted(ebtcs.en_mech_heater(interface, 0x1), "EN_MECH_HEATER")
    _wait_for_status_flag(interface, "OB_MECHANISM_HEATER_ENABLED", True)
    _require_command_accepted(ebtcs.en_det_heater(interface, 0x1), "EN_DET_HEATER")
    _wait_for_status_flag(interface, "OB_DETECTOR_HEATER_ENABLED", True)

    info_log.info("Waiting for mechanism warm status")
    _wait_for_status_flag(interface, "MECHANISM_WARM", True, MECHANISM_WARM_TIMEOUT_S)

    _require_command_accepted(ebtcs.en_mech_board(interface, 0x1), "EN_MECH_BOARD")
    _wait_for_status_flag(interface, "OB_MECHANISM_BOARD_ENABLED", True)

    _require_command_accepted(ebtcs.set_motor_configs(interface, *MOTOR_CONFIGS), "SET_MOTOR_CONFIGS")
    _wait_for_status_flag(interface, "MOTOR_CONFIGS_SET", True)

    _require_command_accepted(ebtcs.ob_homing(interface, HOMING_MODE), "OB_HOMING")
    _wait_for_hk(
        interface,
        "homing ongoing",
        _homing_is_ongoing,
        30.0,
    )
    _wait_for_status_flag(interface, "HOMING_COMPLETE", True, HOMING_TIMEOUT_S)

    _require_command_accepted(ebtcs.set_tec_setpoint(interface, 0x00, eb_config.TEC_SETPOINT), "SET_TEC_SETPOINT")
    _wait_for_hk(
        interface,
        "detector warm status",
        lambda packet: _status_flag(packet, "DETECTOR_WARM"),
        DETECTOR_WARM_TIMEOUT_S,
    )

    _require_command_accepted(ebtcs.en_det_board(interface, 0x1), "EN_DET_BOARD")
    _wait_for_status_flag(interface, "OB_DETECTOR_BOARD_ENABLED", True)

    ui_runtime_controller.notify_positive("Warm-up and ENFYS_Configure sequence completed through section 6.3.")
    ui_runtime_controller.notify_script_done()
