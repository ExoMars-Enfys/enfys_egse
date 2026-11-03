# region imports
from __future__ import annotations

import logging
import time
from datetime import datetime
from typing import Any

from scripts_modules import sci_acq
from utility_modules import tc
from utility_modules.background_checks import (
    CommandChecks,
    check_current_profile,
    read_psu_channels as _read_psu_channels,
    report_check as _background_report_check,
    switch_psu,
)
from core_modules import measurement_config as limits
from widget_modules import ui_runtime_controller

event_log = logging.getLogger("event_log")
info_log = logging.getLogger("info_log")

CURRENT_CHECK_SETTLE_S = 1.0


def read_psu_channels(psu_port: Any, psu_lock: Any = None) -> dict[str, tuple[float, float]]:
    """Allow the PSU monitor to publish a post-transition sample before checks."""
    ui_runtime_controller.abortible_sleep(CURRENT_CHECK_SETTLE_S)
    return _read_psu_channels(psu_port, psu_lock)


def report_check(*args: Any, **kwargs: Any) -> None:
    """Use the OB FFT operator decision flow for every grouped check failure."""
    kwargs.setdefault("on_failure", ui_runtime_controller.handle_script_check_failure)
    _background_report_check(*args, **kwargs)


def _run_checked(label: str, check: Any, /, *args: Any, **kwargs: Any) -> Any:
    """Route direct check exceptions through the OB FFT operator decision."""
    try:
        return check(*args, **kwargs)
    except ui_runtime_controller.ScriptAbortRequested:
        raise
    except Exception as exc:
        if ui_runtime_controller.handle_script_check_failure(label, [str(exc)]):
            return None
        raise


class _PromptingCommandChecks:
    """Add the OB FFT Continue/Abort policy to CommandChecks operations."""

    def __init__(self, checks: CommandChecks) -> None:
        self._checks = checks

    def __getattr__(self, name: str) -> Any:
        value = getattr(self._checks, name)
        if not callable(value):
            return value

        def checked(*args: Any, **kwargs: Any) -> Any:
            label = str(kwargs.get("label") or (args[0] if args and isinstance(args[0], str) else name))
            return _run_checked(label, value, *args, **kwargs)

        return checked


def _run_ob_transaction(worker: Any, port_lock: Any, command: Any, port: Any, *args: Any) -> Any:
    if ui_runtime_controller.is_aborted():
        raise ui_runtime_controller.ScriptAbortRequested
    ui_runtime_controller.wait_while_paused()
    if worker is not None:
        return worker.call(command, *args, priority=1)
    if port_lock is not None:
        with port_lock:
            return command(port, *args)
    return command(port, *args)


def _confirm_stage_2_start(psu_port: Any = None, nopsu: bool = False, psu_lock: Any = None) -> bool:
    """Block until the user confirms Stage 2 via a UI dialog. Switches off the PSU on cancellation."""
    confirmed = ui_runtime_controller.request_confirmation(
        "Configure the OB for an ACQ.\n\nConfirm you are ready to proceed.",
        title="Ready to start ACQ?",
        confirm_label="Proceed to ACQ",
        cancel_label="Cancel",
    )
    if not confirmed:
        event_log.info("Stage 2 cancelled by user. Switching off PSU.")
        switch_psu(psu_port, enabled=False, psu_lock=psu_lock)
    return confirmed


# endregion


# PSU channel map for OB mode: CH1 = +12 V rail, CH2 = -12 V rail (heaters), CH3 = +5 V, CH4 = ROV heater.
def run_OB_ACQ(
    port: Any,
    psu_port: Any = None,
    nopsu: bool = False,
    psu_lock: Any = None,
    port_lock: Any = None,
    worker: Any = None,
    sci_bin_chop_targets: dict[str, int] | None = None,
    dark_positions: dict[str, int] | None = None,
) -> None:
    """Run both OB-only FFT stages in the order defined by the test notes."""
    event_log.info(
        "\n- - - - -              OB FFT V1               - - - - -"
        "\n- - - - -          %s         - - - - -"
        "\n- - - - -       Using COM port: %s       - - - - -",
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        getattr(port, "port", port),
    )

    # Stage 2 can be repeated; re-confirm with the user before each run.
    while _confirm_stage_2_start(psu_port=psu_port, nopsu=nopsu, psu_lock=psu_lock):
        fft_stage_2(
            port,
            psu_port=psu_port,
            nopsu=nopsu,
            psu_lock=psu_lock,
            port_lock=port_lock,
            worker=worker,
            sci_bin_chop_targets=sci_bin_chop_targets,
            dark_positions=dark_positions,
        )

    event_log.info("Stage 2 was cancelled. Exiting OB FFT script.")




# region OB FFT - Stage 2: TEC on, baffle hat off
def fft_stage_2(
    port: Any,
    psu_port: Any = None,
    nopsu: bool = False,
    psu_lock: Any = None,
    port_lock: Any = None,
    worker: Any = None,
    sci_bin_chop_targets: dict[str, int] | None = None,
    dark_positions: dict[str, int] | None = None,
) -> Any:
    """Stage 2 : ROVTherm and TEC Sci ACQ"""
    # region 2nd Boot up
    ui_runtime_controller.request_force_pause("Make sure TEC is on and at Temperature to continue with the SCI ACQ")
    ui_runtime_controller.abortible_sleep(2)
    switch_psu(psu_port, enabled=not nopsu, psu_lock=psu_lock)
    ui_runtime_controller.abortible_sleep(5)
    checks = _PromptingCommandChecks(
        CommandChecks(
            port,
            sleep=ui_runtime_controller.abortible_sleep,
            current_reader=(lambda: _read_psu_channels(psu_port, psu_lock))
            if psu_port is not None and not nopsu
            else None,
            progress_factory=ui_runtime_controller.ProgressNotifier,
            port_lock=port_lock,
            transaction_runner=(lambda func, *args: worker.call(func, *args)) if worker is not None else None,
        )
    )

    response = checks.hk("boot", check_model=True)
    # endregion

    # region Cal and set up for measurement
    ui_runtime_controller.abortible_sleep(5)
    response = checks.power(0x01, label="mechanism board power on")
    errors = []
    ui_runtime_controller.abortible_sleep(5)
    measured = check_current_profile(read_psu_channels(psu_port, psu_lock), response, errors=errors)
    report_check(
        "Mechanism board ON",
        errors,
        measured,
        notify_negative=ui_runtime_controller.notify_negative,
        notify_positive=ui_runtime_controller.notify_positive,
    )
    checks.set_nominal_motor_params()
    ui_runtime_controller.abortible_sleep(5)
    checks.home(calibration=True, outer=True, label="calibration to outer")
    # endregion

    # region SCI ACQ with TEC
    response = checks.power(0x03, label="mechanism and detector boards power on")
    ui_runtime_controller.request_force_pause("Click to continue once ready for the science scan.")
    light_reading = False
    while True:
        swir_offset, mwir_offset = sci_acq.choose_dac_offsets(
            port,
            port_lock=port_lock,
            worker=worker,
            light_reading=light_reading,
            binary_chop_targets=sci_bin_chop_targets,
            on_failure=ui_runtime_controller.handle_script_check_failure,
            notify_negative=ui_runtime_controller.notify_negative,
            notify_positive=ui_runtime_controller.notify_positive,
        )
        sci_acq.verify_sci_readings(
            port,
            port_lock=port_lock,
            worker=worker,
            light_reading=light_reading,
            expected_swir_offset=swir_offset,
            expected_mwir_offset=mwir_offset,
            binary_chop_targets=sci_bin_chop_targets,
            dark_positions=dark_positions,
            on_failure=ui_runtime_controller.handle_script_check_failure,
            notify_negative=ui_runtime_controller.notify_negative,
            notify_positive=ui_runtime_controller.notify_positive,
        )
        capture_id = ui_runtime_controller.begin_ob_sci_capture("OB FFT Stage 2 TEC science scan")
        try:
            sci_acq.measurement_scan(
                port,
                step_spacing=50,
                port_lock=port_lock,
                worker=worker,
                on_failure=ui_runtime_controller.handle_script_check_failure,
            )
        except BaseException:
            ui_runtime_controller.cancel_ob_sci_capture(capture_id)
            raise
        else:
            ui_runtime_controller.end_ob_sci_capture(capture_id)
        if not ui_runtime_controller.request_repeat_acquisition("OB FFT Stage 2 TEC science scan"):
            break
    # endregion

    # region Home, Park, and Automatic Power OFF
    ui_runtime_controller.abortible_sleep(5)
    checks.home(calibration=False, outer=False, label="Stage 2 home to base")
    checks.move_to_absolute_position(
        limits.PARK_POSITION,
        label="Stage 2 PARK position",
    )
    _run_ob_transaction(worker, port_lock, tc.mtr_halt, port)
    response = checks.power(0x00, label="Stage 2 automatic OB boards power off")
    ui_runtime_controller.abortible_sleep(5)
    switch_psu(psu_port, enabled=False, psu_lock=psu_lock)
    # endregion

    return response


# endregion
