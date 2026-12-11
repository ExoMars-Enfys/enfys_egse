from queue import Queue
import threading
from types import SimpleNamespace
from unittest.mock import Mock
from concurrent.futures import ThreadPoolExecutor

import pytest

from core_modules import eb_config, egse_config
from scripts_modules import INST_FFT as fft
from widget_modules import ui_runtime_controller as urc


def test_inst_heater_checks_use_eb_config_cutoff(monkeypatch):
    monkeypatch.setattr(fft.eb_config, "HEATER_ENABLE_MAX_TRP_ADU", 100)

    assert fft._mech_heater_allowed({"MECH": 101, "MOTOR": 100, "DET": 101})
    assert not fft._mech_heater_allowed({"MECH": 101, "MOTOR": 101, "DET": 100})
    assert fft._det_heater_allowed({"MECH": 101, "MOTOR": 101, "DET": 100})
    assert not fft._det_heater_allowed({"MECH": 100, "MOTOR": 100, "DET": 101})


def test_read_ob_trps_includes_digital_board_trp(monkeypatch):
    hk = SimpleNamespace(
        OB_HK_ID=1,
        OB_DIGITAL_TRP=1200 << 4,
        OB_MECHANISM_TRP=1300 << 4,
        OB_MOTOR_TRP=1400 << 4,
        OB_DETECTOR_TRP=1500 << 4,
    )
    monkeypatch.setattr(fft.ebpu, "get_hk_sequence", lambda: 5)
    monkeypatch.setattr(fft.ebpu, "wait_for_fresh_hk", lambda **_kwargs: hk)
    monkeypatch.setattr(fft.ebtcs, "hk_request", Mock())

    trps = fft._read_ob_trps(object())

    assert trps == {"DIGITAL": 1200, "MECH": 1300, "MOTOR": 1400, "DET": 1500}


@pytest.mark.parametrize("choice", ["halt", "continue", "late", "missing_hk", "inactive_hk", "command_error"])
def test_fixed_point_halt_choice_occurs_during_acquisition_wait(monkeypatch, choice):
    events = []
    release = threading.Event()
    interface = object()

    class GatedExecutor:
        def __init__(self, *, max_workers):
            assert max_workers == 1

        def __enter__(self):
            self.executor = ThreadPoolExecutor(max_workers=1)
            self.executor.__enter__()
            return self

        def __exit__(self, *args):
            return self.executor.__exit__(*args)

        def submit(self, func):
            future = self.executor.submit(func)

            def result():
                release.set()
                return future.result(timeout=3)

            return SimpleNamespace(result=result)

    def wait_for_acquisition(**kwargs):
        events.append("wait started")
        assert kwargs["acq_mode"] == 2
        assert kwargs["acq_duration_s"] == 120
        assert kwargs["acq_sample_time_ms"] == 250
        assert kwargs["after_hk_sequence"] == 42
        kwargs["started_event"].set()
        while not release.wait(0.01):
            if kwargs["cancel_event"].is_set():
                events.append("wait cancelled")
                raise urc.ScriptAbortRequested
        events.append("wait finished")
        kwargs["finished_event"].set()

    def choose(_message, **kwargs):
        events.append("choice")
        assert events == ["acquisition", "hk request", "wait started", "choice"]
        assert kwargs["require_response"] is True
        assert not kwargs["cancel_event"].is_set()
        if choice == "late":
            release.set()
            assert kwargs["cancel_event"].wait(3)
        return choice != "continue"

    monkeypatch.setattr(fft, "ThreadPoolExecutor", GatedExecutor)
    monkeypatch.setattr(urc, "perform_acq_check_sync", wait_for_acquisition)
    monkeypatch.setattr(urc, "request_confirmation", choose)
    monkeypatch.setattr(urc, "is_aborted", lambda: False)
    monkeypatch.setattr(fft.ebpu, "get_hk_sequence", lambda: 42)
    monkeypatch.setattr(
        fft.ebpu, "wait_for_fresh_hk",
        lambda **_kwargs: None if choice == "missing_hk" else SimpleNamespace(
            CURRENT_OPERATING_STATE=4 if choice == "inactive_hk" else 8
        ),
    )
    monkeypatch.setattr(fft.ebtcs, "acquisition", lambda *_args: events.append("acquisition"))
    monkeypatch.setattr(fft.ebtcs, "hk_request", lambda *_args: events.append("hk request"))

    def halt(*args):
        events.append("halt")
        assert args == (interface, 0x01, 0x0B, *([0x00] * 15))
        return "ERROR" if choice == "command_error" else None

    monkeypatch.setattr(fft.ebtcs, "generic_tc", halt)
    if choice in ("halt", "continue"):
        fft._run_fixed_point_acquisition(interface)
        assert events[-1] == "wait finished"
        assert ("halt" in events) is (choice == "halt")
        if choice == "halt":
            assert events.index("choice") < events.index("halt") < events.index("wait finished")
    else:
        expected = "halt choice" if choice == "late" else (
            "MOTOR_HALT" if choice == "command_error" else "fresh HK"
        )
        with pytest.raises(RuntimeError, match=expected):
            fft._run_fixed_point_acquisition(interface)
        assert ("halt" in events) is (choice == "command_error")


def test_fixed_point_does_not_halt_after_abort(monkeypatch):
    started = threading.Event()
    halt = Mock()
    monkeypatch.setattr(fft.ebpu, "get_hk_sequence", lambda: 1)
    monkeypatch.setattr(fft.ebtcs, "acquisition", Mock())
    monkeypatch.setattr(fft.ebtcs, "hk_request", Mock())
    monkeypatch.setattr(fft.ebtcs, "generic_tc", halt)

    def wait_for_acquisition(**kwargs):
        kwargs["started_event"].set()
        started.set()
        assert kwargs["cancel_event"].wait(3)
        raise urc.ScriptAbortRequested

    monkeypatch.setattr(urc, "perform_acq_check_sync", wait_for_acquisition)
    monkeypatch.setattr(urc, "is_aborted", lambda: started.is_set())

    with pytest.raises(urc.ScriptAbortRequested):
        fft._run_fixed_point_acquisition(object())
    halt.assert_not_called()


def test_fixed_point_halts_while_real_acquisition_monitor_is_waiting(monkeypatch):
    events = []
    acquisition_ending = threading.Event()
    active_hk = SimpleNamespace(CURRENT_OPERATING_STATE=8, SCIENCE_PACKETS_SENT=0)
    completed_hk = SimpleNamespace(CURRENT_OPERATING_STATE=4, SCIENCE_PACKETS_SENT=0)
    monkeypatch.setattr(fft.ebpu, "get_hk_sequence", lambda: 5)
    monkeypatch.setattr(fft.ebpu, "get_sci_received_count", lambda: 0)
    monkeypatch.setattr(fft.ebpu, "wait_for_fresh_hk", lambda **_kwargs: active_hk)
    monkeypatch.setattr(urc, "wait_for_fresh_hk", lambda **_kwargs: active_hk)
    monkeypatch.setattr(urc, "get_latest_hk", lambda: completed_hk if acquisition_ending.is_set() else active_hk)
    monkeypatch.setattr(urc, "ProgressNotifier", lambda *_args: SimpleNamespace(update=Mock(), finish=Mock()))
    monkeypatch.setattr(urc, "_warn_if_sci_packets_missing", Mock())
    monkeypatch.setattr(urc, "notify_positive", lambda _message: events.append("complete"))
    monkeypatch.setattr(urc, "is_aborted", lambda: False)
    monkeypatch.setattr(fft.ebtcs, "acquisition", lambda *_args: events.append("acquisition"))
    monkeypatch.setattr(fft.ebtcs, "hk_request", Mock())

    def choose(_message, **kwargs):
        assert not kwargs["cancel_event"].is_set()
        events.append("choice")
        return True

    def halt(*_args):
        assert "complete" not in events
        events.append("halt")
        acquisition_ending.set()

    monkeypatch.setattr(urc, "request_confirmation", choose)
    monkeypatch.setattr(fft.ebtcs, "generic_tc", halt)

    fft._run_fixed_point_acquisition(object())

    assert events == ["acquisition", "choice", "halt", "complete"]


@pytest.fixture
def homing_harness(monkeypatch):
    clock = [0.0]
    samples = []
    progress = Mock()
    initial = SimpleNamespace(
        OB_MOTOR_REL_STEPS=0,
        INSTR_STATUS_FLAGS=SimpleNamespace(HOMING_COMPLETE=0),
    )
    command = Mock()
    monkeypatch.setattr(fft, "time", SimpleNamespace(monotonic=lambda: clock[0]))
    monkeypatch.setattr(fft.ebpu, "get_latest_hk", lambda: initial)
    monkeypatch.setattr(fft.ebpu, "get_hk_sequence", lambda: 10)
    monkeypatch.setattr(fft.ebtcs, "ob_homing", command)
    monkeypatch.setattr(urc, "ProgressNotifier", lambda _label: progress)
    monkeypatch.setattr(urc, "wait_while_paused", Mock())
    monkeypatch.setattr(urc, "is_aborted", lambda: False)

    def fresh_hk(*, timeout, after_sequence):
        assert after_sequence == 10
        if samples and samples[0][0] <= clock[0] + timeout:
            clock[0], hk = samples.pop(0)
            return hk
        clock[0] += timeout
        return None

    monkeypatch.setattr(fft.ebpu, "wait_for_fresh_hk", fresh_hk)

    def packet(complete, moving, steps, ob_hk_id=1):
        return SimpleNamespace(
            OB_HK_ID=ob_hk_id,
            INSTR_STATUS_FLAGS=SimpleNamespace(HOMING_COMPLETE=complete),
            MTR_FLAGS=SimpleNamespace(MOVING=moving),
            OB_MOTOR_REL_STEPS=steps,
        )

    return SimpleNamespace(clock=clock, samples=samples, progress=progress, initial=initial, command=command, hk=packet)


def test_homing_waits_for_actual_motion_and_ignores_stale_complete(homing_harness):
    h = homing_harness
    h.initial.INSTR_STATUS_FLAGS.HOMING_COMPLETE = 1
    h.samples.extend([
        (1, h.hk(1, 0, 0)),
        (50, h.hk(0, 1, 0)),
        (120, h.hk(0, 0, 1)),
        (121, h.hk(0, 1, 2)),
        (149, h.hk(1, 0, 2)),
    ])
    interface = object()

    fft._home_with_motor_warmup(interface)

    h.command.assert_called_once_with(interface, 0x02)
    assert h.clock[0] == 149
    assert h.samples == []
    h.progress.finish.assert_called_once()


@pytest.mark.parametrize(
    ("samples", "message", "elapsed"),
    [
        ([], "30 minutes", 1800),
        ([(2, 0, 1, 1), (32.01, 1, 0, 1)], "30 seconds", 32),
        ([(1790, 0, 1, 1), (1810, 1, 0, 1)], "30 minutes", 1800),
    ],
)
def test_homing_enforces_both_deadlines(homing_harness, samples, message, elapsed):
    h = homing_harness
    h.samples.extend((at, h.hk(complete, moving, steps)) for at, complete, moving, steps in samples)

    with pytest.raises(TimeoutError, match=message):
        fft._home_with_motor_warmup(object())

    assert h.clock[0] == elapsed
    h.progress.finish.assert_called_once()


def test_homing_accepts_fresh_completion_if_motion_was_missed(homing_harness):
    h = homing_harness
    h.samples.append((1, h.hk(1, 0, 0)))

    fft._home_with_motor_warmup(object())

    assert h.clock[0] == 1


def test_homing_accepts_completion_at_motion_deadline(homing_harness):
    h = homing_harness
    h.samples.extend([(2, h.hk(0, 1, 1)), (32, h.hk(1, 0, 1))])

    fft._home_with_motor_warmup(object())

    assert h.clock[0] == 32


def test_homing_accepts_completion_at_overall_deadline(homing_harness):
    h = homing_harness
    h.samples.extend([(1780, h.hk(0, 1, 1)), (1800, h.hk(1, 0, 1))])

    fft._home_with_motor_warmup(object())

    assert h.clock[0] == 1800


def test_homing_overall_deadline_includes_command_send_time(homing_harness):
    h = homing_harness
    h.command.side_effect = lambda *_args: h.clock.__setitem__(0, 1799)

    with pytest.raises(TimeoutError, match="30 minutes"):
        fft._home_with_motor_warmup(object())

    assert h.clock[0] == 1800


def test_homing_rejects_late_completion_if_motion_was_not_observed(homing_harness):
    h = homing_harness
    h.samples.append((31, h.hk(1, 0, 0)))

    with pytest.raises(RuntimeError, match="30-second limit cannot be verified"):
        fft._home_with_motor_warmup(object())


def test_homing_rejects_missing_motor_telemetry(homing_harness):
    h = homing_harness
    h.samples.append((1, h.hk(0, None, None)))

    with pytest.raises(RuntimeError, match="missing valid MOVING"):
        fft._home_with_motor_warmup(object())
    h.progress.finish.assert_called_once()


def test_homing_rejects_failed_command(homing_harness):
    h = homing_harness
    h.command.return_value = "ERROR"

    with pytest.raises(RuntimeError, match="OB_HOMING command was rejected"):
        fft._home_with_motor_warmup(object())
    assert h.clock[0] == 0


def test_homing_abort_cleans_up_progress(monkeypatch, homing_harness):
    h = homing_harness
    monkeypatch.setattr(urc, "is_aborted", lambda: True)

    with pytest.raises(urc.ScriptAbortRequested):
        fft._home_with_motor_warmup(object())
    h.progress.finish.assert_called_once()


@pytest.mark.parametrize("verification", [False, True])
@pytest.mark.parametrize("scenario", ["normal", "cold_then_warm", "timeout", "missing_ob", "missing_flag", "abort"])
def test_fft_waits_for_mechanism_warm_before_power_and_homing(monkeypatch, verification, scenario):
    events = []
    clock = [0.0]
    samples = [0, 1] if scenario == "cold_then_warm" else ([1, 1] if scenario == "missing_ob" else [0, 0])
    progress = Mock()
    interface = object()

    class HomingStarted(Exception):
        pass

    monkeypatch.setattr(egse_config, "INST_FFT_COLD_CASE", scenario != "normal")
    monkeypatch.setattr(egse_config, "MMS_MASK_OB_TRPS", False)
    monkeypatch.setattr(fft.eb_interface, "get_egse_interface", lambda: interface)
    check_ob5v = Mock(return_value=None)
    monkeypatch.setattr(fft, "_ensure_ob_5v_enabled", check_ob5v)
    monkeypatch.setattr(fft, "_read_ob_trps", lambda _interface: {})
    monkeypatch.setattr(fft, "_heater_config_allowed", lambda _trps: True)
    monkeypatch.setattr(fft, "_mech_heater_allowed", lambda _trps: True)
    monkeypatch.setattr(fft, "_det_heater_allowed", lambda _trps: True)
    monkeypatch.setattr(fft, "_run_state_check", lambda label, *_args, **_kwargs: events.append(label))
    monkeypatch.setattr(fft, "_fresh_psu_sample", lambda **_kwargs: {})
    monkeypatch.setattr(fft.ebpu, "get_latest_hk", lambda: SimpleNamespace())
    monkeypatch.setattr(fft.ebpu, "get_hk_sequence", lambda: 10)
    monkeypatch.setattr(fft.ebpu, "get_psu_sequence", lambda: 20)
    monkeypatch.setattr(fft.time, "sleep", lambda _seconds: None)
    monkeypatch.setattr(urc, "request_force_pause", Mock())
    monkeypatch.setattr(urc, "consumption_check", Mock(return_value=0))
    monkeypatch.setattr(urc, "verify_sci_toggle_off", Mock())
    monkeypatch.setattr(urc, "abortible_sleep", Mock())
    monkeypatch.setattr(urc, "ProgressNotifier", lambda _label: progress)
    monkeypatch.setattr(urc, "is_aborted", lambda: scenario == "abort")
    monkeypatch.setattr(urc, "is_paused", lambda: False)
    monkeypatch.setattr(urc, "is_force_paused", lambda: False)
    monkeypatch.setattr(fft.warmup, "MECHANISM_WARM_TIMEOUT_S", 3)
    monkeypatch.setattr(
        fft.warmup, "time",
        SimpleNamespace(monotonic=lambda: clock[0], sleep=lambda seconds: clock.__setitem__(0, clock[0] + seconds)),
    )

    def fresh_hk(**kwargs):
        assert kwargs["after_sequence"] == 10
        assert 0 < kwargs["timeout"] <= 3
        clock[0] += 1
        flag = samples.pop(0)
        events.append(("warm flag", flag))
        flags = SimpleNamespace() if scenario == "missing_flag" else SimpleNamespace(MECHANISM_WARM=flag)
        return SimpleNamespace(OB_HK_ID=0 if scenario == "missing_ob" else 1, INSTR_STATUS_FLAGS=flags)

    monkeypatch.setattr(fft.ebpu, "wait_for_fresh_hk", fresh_hk)
    for name in (
        "ret", "hk_request", "standby", "set_hk_rate", "set_fdir", "set_heater_configs",
        "en_mech_heater", "en_det_heater", "en_mech_board", "set_motor_configs",
    ):
        monkeypatch.setattr(
            fft.ebtcs, name,
            Mock(side_effect=lambda *_args, name=name: events.append(name)),
        )

    def start_homing(*_args):
        events.append("ob_homing")
        if scenario != "normal":
            raise HomingStarted

    monkeypatch.setattr(fft.ebtcs, "ob_homing", start_homing)
    if scenario == "normal":
        def original_homing_check(label, check):
            assert label == "Initial homing"
            assert check is urc.perform_homing_check_sync
            events.append("original homing check")
            raise HomingStarted

        monkeypatch.setattr(fft, "_run_check", original_homing_check)
    expected_error = {
        "normal": HomingStarted,
        "cold_then_warm": HomingStarted,
        "timeout": TimeoutError,
        "missing_ob": TimeoutError,
        "missing_flag": RuntimeError,
        "abort": urc.ScriptAbortRequested,
    }[scenario]
    with pytest.raises(expected_error):
        fft.run_fft(verification=verification)

    assert check_ob5v.call_count == int(scenario != "normal")
    assert egse_config.MMS_MASK_OB_TRPS is False
    assert events.count("en_mech_heater") == 5
    if verification and scenario not in ("normal", "abort"):
        first_flag = 1 if scenario == "missing_ob" else 0
        assert events.index("State 2 - OB heating") < events.index(("warm flag", first_flag))
    if scenario == "normal":
        assert (
            events.index("en_mech_board") < events.index("set_motor_configs") < events.index("ob_homing")
            < events.index("original homing check")
        )
        assert not any(isinstance(event, tuple) and event[0] == "warm flag" for event in events)
    elif scenario == "cold_then_warm":
        assert (
            events.index(("warm flag", 0)) < events.index(("warm flag", 1)) < events.index("en_mech_board")
            < events.index("set_motor_configs") < events.index("ob_homing")
        )
    else:
        assert "en_mech_board" not in events
        assert "set_motor_configs" not in events
        assert "ob_homing" not in events
    if scenario == "normal":
        progress.finish.assert_not_called()
    else:
        progress.finish.assert_called_once()


@pytest.mark.parametrize("cold_case", [False, True])
@pytest.mark.parametrize("previous_mask", [False, True])
@pytest.mark.parametrize("abort", [False, True])
def test_fft_cold_case_mask_is_scoped_and_restores_previous_value(monkeypatch, cold_case, previous_mask, abort):
    observed = []
    monkeypatch.setattr(egse_config, "INST_FFT_COLD_CASE", cold_case)
    monkeypatch.setattr(egse_config, "MMS_MASK_OB_TRPS", previous_mask)

    def run(verification, selected_cold_case):
        observed.append((verification, selected_cold_case, egse_config.MMS_MASK_OB_TRPS))
        if abort:
            raise urc.ScriptAbortRequested

    monkeypatch.setattr(fft, "_run_fft", run)
    if abort:
        with pytest.raises(urc.ScriptAbortRequested):
            fft.run_fft(verification=False)
    else:
        fft.run_fft(verification=False)

    assert observed == [(False, cold_case, cold_case or previous_mask)]
    assert egse_config.MMS_MASK_OB_TRPS is previous_mask


def test_fft_cold_case_masks_only_ob_trp_and_ob_fdir_during_run(monkeypatch):
    hk = SimpleNamespace(
        INSTRUMENT_STATUS_FLAGS=1 << 10,
        CURRENT_OPERATING_STATE=4,
        OB_HK_ID=1,
        ERROR_FLAGS=1,
        ERROR_FLAGS_BITS=SimpleNamespace(OB_FDIR_ALARM=1, EB_FDIR_ALARM=1),
    )
    limits = {"ob_motor_trp": (0.0, 100.0)}
    monkeypatch.setattr(egse_config, "INST_FFT_COLD_CASE", True)
    monkeypatch.setattr(egse_config, "MMS_MASK_OB_TRPS", False)
    monkeypatch.setattr(urc, "decoded", lambda _packet, field: 999.0 if field == "OB_MOTOR_TRP" else None)
    recorded = []
    monkeypatch.setattr(fft, "_run_fft", lambda *_args: recorded.append(urc.mms_reasons(hk, limits)[0]))

    before, _, _ = urc.mms_reasons(hk, limits)
    fft.run_fft()
    after, _, _ = urc.mms_reasons(hk, limits)

    assert any(reason.startswith("OB MOTOR TRP out of limits") for reason in before)
    assert "HK Error Flags asserted: EB_FDIR_ALARM, OB_FDIR_ALARM" in before
    assert recorded == [["HK Error Flags asserted: EB_FDIR_ALARM"]]
    assert after == before


@pytest.mark.parametrize(
    ("hk", "enabled"),
    [
        (SimpleNamespace(INSTR_STATUS_FLAGS=SimpleNamespace(OB_5V_ENABLED=0)), False),
        (SimpleNamespace(INSTR_STATUS_FLAGS=SimpleNamespace(OB_5V_ENABLED=1)), True),
        (SimpleNamespace(INSTRUMENT_STATUS_FLAGS=0), False),
        (SimpleNamespace(INSTRUMENT_STATUS_FLAGS=1 << 10), True),
    ],
)
def test_ob_5v_startup_check_only_commands_when_disabled(monkeypatch, hk, enabled):
    interface = object()
    request = Mock()
    enable = Mock()
    wait = Mock(return_value=hk)
    monkeypatch.setattr(fft.ebpu, "get_hk_sequence", lambda: 10)
    monkeypatch.setattr(fft.ebpu, "get_psu_sequence", lambda: 20)
    monkeypatch.setattr(fft.ebpu, "wait_for_fresh_hk", wait)
    monkeypatch.setattr(fft.ebtcs, "hk_request", request)
    monkeypatch.setattr(fft.ebtcs, "en_ob5v", enable)

    markers = fft._ensure_ob_5v_enabled(interface)

    wait.assert_called_once_with(timeout=5.0, after_sequence=10)
    if enabled:
        enable.assert_not_called()
        request.assert_called_once_with(interface, 0)
        assert markers is None
    else:
        enable.assert_called_once_with(interface, 1)
        assert request.call_count == 2
        assert markers == (10, 20)


@pytest.mark.parametrize(
    "hk",
    [None, SimpleNamespace(), SimpleNamespace(INSTR_STATUS_FLAGS=SimpleNamespace(OB_5V_ENABLED=None))],
)
def test_ob_5v_startup_check_rejects_missing_telemetry(monkeypatch, hk):
    enable = Mock()
    monkeypatch.setattr(fft.ebpu, "get_hk_sequence", lambda: 10)
    monkeypatch.setattr(fft.ebpu, "wait_for_fresh_hk", lambda **_kwargs: hk)
    monkeypatch.setattr(fft.ebtcs, "hk_request", Mock())
    monkeypatch.setattr(fft.ebtcs, "en_ob5v", enable)

    with pytest.raises(RuntimeError, match="OB 5V"):
        fft._ensure_ob_5v_enabled(object())

    enable.assert_not_called()


def test_ob_5v_startup_check_rejects_failed_enable_command(monkeypatch):
    monkeypatch.setattr(fft.ebpu, "get_hk_sequence", lambda: 10)
    monkeypatch.setattr(fft.ebpu, "get_psu_sequence", lambda: 20)
    monkeypatch.setattr(
        fft.ebpu, "wait_for_fresh_hk",
        lambda **_kwargs: SimpleNamespace(INSTR_STATUS_FLAGS=SimpleNamespace(OB_5V_ENABLED=0)),
    )
    monkeypatch.setattr(fft.ebtcs, "hk_request", Mock())
    monkeypatch.setattr(fft.ebtcs, "en_ob5v", Mock(return_value="ERROR"))

    with pytest.raises(RuntimeError, match="OB 5V"):
        fft._ensure_ob_5v_enabled(object())


@pytest.mark.parametrize("verification", [False, True])
@pytest.mark.parametrize("enabled", [False, True])
def test_ob_5v_check_runs_between_fdir_and_standby_check(monkeypatch, verification, enabled):
    events = []
    hk_sequences = iter([10, 11, 12])
    psu_sequences = iter([20, 21])
    monkeypatch.setattr(fft.eb_interface, "get_egse_interface", lambda: object())
    monkeypatch.setattr(fft.time, "sleep", Mock())
    monkeypatch.setattr(fft, "_fdir_tc_args", lambda: ())
    monkeypatch.setattr(fft.ebpu, "get_hk_sequence", lambda: next(hk_sequences))
    monkeypatch.setattr(fft.ebpu, "get_psu_sequence", lambda: next(psu_sequences))
    monkeypatch.setattr(
        fft.ebpu, "wait_for_fresh_hk",
        lambda **_kwargs: SimpleNamespace(INSTR_STATUS_FLAGS=SimpleNamespace(OB_5V_ENABLED=int(enabled))),
    )
    for command in ("ret", "standby", "hk_request", "set_hk_rate"):
        monkeypatch.setattr(fft.ebtcs, command, Mock())
    monkeypatch.setattr(fft.ebtcs, "set_fdir", lambda *_args: events.append("fdir"))
    monkeypatch.setattr(fft.ebtcs, "en_ob5v", lambda *_args: events.append("enable"))

    class EndStartup(Exception):
        pass

    def state_check(label, _check, **kwargs):
        if label == "STANDBY RET":
            events.append(("state check", kwargs))
            raise EndStartup

    def pause(label):
        if label == "Click to continue once ready.":
            events.append("operator pause")
            raise EndStartup

    monkeypatch.setattr(fft, "_run_state_check", state_check)
    monkeypatch.setattr(urc, "request_force_pause", pause)
    with pytest.raises(EndStartup):
        fft.run_fft(verification=verification)

    markers = {"after_hk_sequence": 10 if enabled else 12, "after_psu_sequence": 20 if enabled else 21}
    assert events == (
        ["fdir"] + ([] if enabled else ["enable"])
        + ([("state check", markers)] if verification else ["operator pause"])
    )


@pytest.mark.parametrize("failed", [False, True])
def test_state_check_pauses_with_actual_readings_and_errors(monkeypatch, failed):
    pause = Mock()
    monkeypatch.setattr(urc, "request_force_pause", pause)

    def check(*, readings, errors_out):
        readings["PSU_EB_I (mA)"] = 123.0
        if failed:
            errors_out.append("Current out of range")
        return "Check result", not failed

    fft._run_state_check("State 5", check)

    pause.assert_called_once_with(
        "State 5",
        errors=["Current out of range"] if failed else [],
        readings={"PSU_EB_I (mA)": 123.0},
    )


def test_state_check_exception_is_a_failed_pause(monkeypatch):
    pause = Mock()
    monkeypatch.setattr(urc, "request_force_pause", pause)
    monkeypatch.setattr(urc, "is_aborted", lambda: False)

    def check(*, readings, errors_out):
        readings["PSU_EB_I (mA)"] = None
        raise TimeoutError("No fresh PSU data")

    fft._run_state_check("State 4", check)

    pause.assert_called_once_with("State 4", errors=["No fresh PSU data"], readings={"PSU_EB_I (mA)": None})


def test_state_check_abort_does_not_open_another_pause(monkeypatch):
    pause = Mock()
    monkeypatch.setattr(urc, "request_force_pause", pause)
    check = Mock(side_effect=urc.ScriptAbortRequested)

    with pytest.raises(urc.ScriptAbortRequested):
        fft._run_state_check("State 7", check)

    pause.assert_not_called()


def test_failed_result_without_error_output_still_pauses_as_failed(monkeypatch):
    pause = Mock()
    monkeypatch.setattr(urc, "request_force_pause", pause)

    fft._run_state_check("State 5", Mock(return_value=("Verification failed", False)))

    pause.assert_called_once_with("State 5", errors=["Verification failed"], readings={})


def test_sci_toggle_check_rejects_enabled_toggle():
    errors = []
    hk = SimpleNamespace(THRM_STATUS=SimpleNamespace(S=1))

    urc.verify_sci_toggle_off(hk, errors)

    assert errors == ["Sci Toggle is ON (THRM_STATUS.S=1, expected 0)"]


@pytest.mark.parametrize(
    "hk",
    [
        SimpleNamespace(INSTR_STATUS_FLAGS=SimpleNamespace(MECHANISM_PARKED=1)),
        SimpleNamespace(INSTRUMENT_STATUS_FLAGS=1 << 11),
    ],
)
def test_park_check_waits_for_fresh_parked_flag(monkeypatch, hk):
    sequence = 21
    wait_for_hk = Mock(return_value=hk)
    progress = SimpleNamespace(finish=Mock(), update=Mock())
    monkeypatch.setattr(urc, "is_aborted", lambda: False)
    monkeypatch.setattr(urc.eb_packet_utility, "get_hk_sequence", lambda: sequence + 1)
    monkeypatch.setattr(urc, "wait_for_fresh_hk", wait_for_hk)
    monkeypatch.setattr(urc, "ProgressNotifier", lambda _message: progress)

    urc.perform_park_check_sync(after_hk_sequence=sequence)

    wait_for_hk.assert_called_once()
    assert wait_for_hk.call_args.kwargs["after_sequence"] == sequence
    progress.finish.assert_called_once()


@pytest.mark.parametrize("standby", [False, True])
@pytest.mark.parametrize("failed", [False, True])
def test_ret_report_collects_current_and_packet_results(monkeypatch, standby, failed):
    hk = SimpleNamespace(CURRENT_OPERATING_STATE=5)
    packet_result = {"passed": not failed, "details": ["Packet check failed"] if failed else []}
    psu = {"PSU_EB_I": 0.123}
    monkeypatch.setattr(urc, "pull_post_after_ret", lambda **kwargs: object())
    monkeypatch.setattr(urc, "pull_psu_after_ret", lambda **kwargs: psu)
    monkeypatch.setattr(urc, "perform_hk_check", lambda **kwargs: packet_result)
    monkeypatch.setattr(urc, "_wait_for_settled_hk", lambda *args, **kwargs: (hk, packet_result))
    monkeypatch.setattr(urc, "wait_for_fresh_psu", lambda **kwargs: psu)
    monkeypatch.setattr(urc, "get_smoothed_latest_psu", lambda _count: psu)
    monkeypatch.setattr(urc, "consumption_check", Mock(return_value=123.0))
    monkeypatch.setattr(urc, "notify_positive", Mock())
    monkeypatch.setattr(urc, "notify_negative", Mock())
    readings, errors = {}, []
    check = urc.verify_standby_ret if standby else urc.verify_safe_ret

    _, passed = check(readings=readings, errors_out=errors)

    assert passed is not failed
    assert errors == (["Packet check failed"] if failed else [])
    assert readings["PSU_EB_I (mA)"] == 123.0
    assert readings["HK check" if standby else "POST check"] is packet_result


def test_pull_post_after_ret_does_not_consume_ui_packet_queue(monkeypatch):
    post = SimpleNamespace(**{field: 0 for field in urc._POST_REQUIRED_FIELDS})
    post_queue = Queue()
    queued_post = object()
    post_queue.put(queued_post)
    monkeypatch.setattr(urc.egse_config, "eb_post_queue", post_queue)
    monkeypatch.setattr(urc.eb_packet_utility, "get_latest_post", lambda: post)

    assert urc.pull_post_after_ret(timeout_s=0.1) is post
    assert post_queue.get_nowait() is queued_post


def test_pull_post_after_ret_can_require_fresh_packet_without_draining_ui_queue(monkeypatch):
    post = SimpleNamespace(**{field: 0 for field in urc._POST_REQUIRED_FIELDS})
    post_queue = Queue()
    queued_post = object()
    post_queue.put(queued_post)
    wait_for_fresh_post = Mock(return_value=post)
    monkeypatch.setattr(urc.egse_config, "eb_post_queue", post_queue)
    monkeypatch.setattr(urc.eb_packet_utility, "wait_for_fresh_post", wait_for_fresh_post)
    monkeypatch.setattr(urc.eb_packet_utility, "get_post_sequence", lambda: 8)

    assert urc.pull_post_after_ret(timeout_s=0.1, after_sequence=7) is post
    wait_for_fresh_post.assert_called_once()
    assert wait_for_fresh_post.call_args.kwargs["after_sequence"] == 7
    assert 0 < wait_for_fresh_post.call_args.kwargs["timeout"] <= 0.101
    assert post_queue.get_nowait() is queued_post


def test_power_state_can_require_fresh_hk_without_consuming_gui_queue(monkeypatch):
    hk = SimpleNamespace(
        CURRENT_OPERATING_STATE=5,
        INSTR_STATUS_FLAGS=SimpleNamespace(OB_MECHANISM_BOARD_ENABLED=1, OB_DETECTOR_BOARD_ENABLED=1),
    )
    psu = {"PSU_EB_I": 0.123}
    fresh_hk = Mock(return_value=hk)
    monkeypatch.setattr(urc, "wait_for_fresh_hk", fresh_hk)
    monkeypatch.setattr(urc, "wait_for_fresh_psu", lambda **_kwargs: psu)
    monkeypatch.setattr(urc, "get_smoothed_latest_psu", lambda _count: psu)
    monkeypatch.setattr(urc, "consumption_check", lambda *_args: 123.0)
    monkeypatch.setattr(urc, "notify", Mock())
    readings, errors = {}, []

    _, passed = urc.verify_power_state(
        "State3",
        after_hk_sequence=6,
        readings=readings,
        errors_out=errors,
    )

    assert passed
    assert errors == []
    fresh_hk.assert_called_once_with(timeout=5.0, after_sequence=6)
    assert readings["CURRENT_OPERATING_STATE"] == 5


@pytest.mark.parametrize("failed", [False, True])
def test_power_state_report_uses_the_verified_samples(monkeypatch, failed):
    hk = SimpleNamespace(CURRENT_OPERATING_STATE=5, EB_TEC_DRIVE_CURRENT=10000)
    psu = {"PSU_EB_I": 0.123}
    monkeypatch.setattr(urc, "get_latest_hk", lambda: hk)
    monkeypatch.setattr(urc, "wait_for_fresh_psu", lambda **kwargs: psu)
    monkeypatch.setattr(urc, "get_smoothed_latest_psu", lambda _count: psu)
    monkeypatch.setattr(urc, "notify", Mock())

    def consumption(state, sample, errors, latest_hk):
        assert state == "State2"
        assert sample is psu
        assert latest_hk is hk
        if failed:
            errors.append("Current out of range")
        return 123.0

    monkeypatch.setattr(urc, "consumption_check", consumption)
    readings, errors = {}, []

    _, passed = urc.verify_power_state("State2", readings=readings, errors_out=errors)

    assert passed is not failed
    assert errors == (["Current out of range"] if failed else [])
    assert readings["PSU_EB_I (mA)"] == 123.0
    assert readings["CURRENT_OPERATING_STATE"] == 5
    assert readings["TEC current (A)"] == pytest.approx(0.162)


@pytest.mark.parametrize("failed", [False, True])
def test_state7_uses_windowed_psu_check_and_motion_samples(monkeypatch, failed):
    hk = SimpleNamespace(
        CURRENT_OPERATING_STATE=5,
        EB_TEC_DRIVE_CURRENT=round(eb_config.TEC_EXPECTED_CURRENT_A / 0.0000162),
        INSTR_STATUS_FLAGS=SimpleNamespace(
            OB_MECHANISM_BOARD_ENABLED=1,
            OB_DETECTOR_BOARD_ENABLED=1,
        ),
    )
    monkeypatch.setattr(urc, "get_latest_hk", lambda: hk)
    monkeypatch.setattr(urc, "notify", Mock())
    monkeypatch.setattr(
        urc,
        "wait_for_fresh_psu",
        lambda **kwargs: pytest.fail("State7 should use the windowed PSU check"),
    )
    monkeypatch.setattr(
        urc,
        "consumption_check",
        lambda *_args, **_kwargs: pytest.fail("State7 should use the windowed PSU check"),
    )
    windowed_check = Mock(return_value=321.0)
    if failed:
        def fail_window(_state, window_errors, _hk, **_kwargs):
            window_errors.append("Window current out of range")
            return 321.0

        windowed_check.side_effect = fail_window
    monkeypatch.setattr(urc, "windowed_consumption_check", windowed_check)

    readings, errors = {}, []
    _, passed = urc.verify_power_state("State7", readings=readings, errors_out=errors)

    assert passed is not failed
    assert errors == (["Window current out of range"] if failed else [])
    assert readings["PSU_EB_I (mA)"] == 321.0
    windowed_check.assert_called_once_with(
        "State7",
        errors,
        hk,
        check_label="State7",
        require_motor_moving=True,
    )


def test_state7_window_uses_median_of_moving_psu_samples(monkeypatch):
    hk_packets = iter(
        (
            SimpleNamespace(MTR_FLAGS=SimpleNamespace(MOVING=0)),
            SimpleNamespace(MTR_FLAGS=SimpleNamespace(MOVING=1)),
            SimpleNamespace(MTR_FLAGS=SimpleNamespace(MOVING=1)),
        )
    )
    psu_samples = iter(
        (
            {"PSU_EB_I": 0.400},
            {"PSU_EB_I": 0.300},
            {"PSU_EB_I": 0.310},
        )
    )
    timestamps = iter((0.0, 0.1, 0.2, 0.3, 2.0))
    monkeypatch.setattr(urc, "resolve_consumption_bounds", lambda *_args: (["State7"], 300.0, 306.0))
    monkeypatch.setattr(urc, "time", SimpleNamespace(monotonic=lambda: next(timestamps)))
    monkeypatch.setattr(urc, "wait_for_fresh_psu", lambda **_kwargs: object())
    monkeypatch.setattr(urc, "get_smoothed_latest_psu", lambda _count: next(psu_samples))
    monkeypatch.setattr(urc, "get_latest_hk", lambda: next(hk_packets))

    errors = []
    median = urc.windowed_consumption_check(
        "State7",
        errors,
        duration_s=1.0,
        per_sample_timeout_s=0.1,
        min_samples=2,
        require_motor_moving=True,
        check_label="State7",
    )

    assert median == pytest.approx(305.0)
    assert errors == []


@pytest.mark.parametrize("state,expected", [("State4", 180), ("State5", 174), ("State7", 230)])
@pytest.mark.parametrize("heaters_on", [False, True])
def test_unclamped_state_consumption_keeps_boards_heaters_and_motion(monkeypatch, state, expected, heaters_on):
    monkeypatch.setattr(urc._nicegui_app.state, "current_model", "FM", raising=False)
    trp = (1000 if heaters_on else 3000) << 4
    hk = SimpleNamespace(
        CURRENT_OPERATING_STATE=5,
        EB_TEC_DRIVE_CURRENT=0,
        OB_MECHANISM_TRP=trp,
        OB_MOTOR_TRP=trp,
        OB_DETECTOR_TRP=trp,
        INSTR_STATUS_FLAGS=SimpleNamespace(OB_MECHANISM_BOARD_ENABLED=1, OB_DETECTOR_BOARD_ENABLED=1),
    )
    monkeypatch.setattr(urc, "get_latest_hk", lambda: hk)
    monkeypatch.setattr(urc, "verify_heater_states", lambda *_args: ["MechHTR", "DetHTR"] if heaters_on else [])
    monkeypatch.setattr(urc, "notify", Mock())
    if not heaters_on:
        expected -= 57
    psu = {"PSU_EB_I": expected / 1000, "PSU_EB_V": 28.0}
    monkeypatch.setattr(urc, "wait_for_fresh_psu", lambda **_kwargs: psu)
    monkeypatch.setattr(urc, "get_smoothed_latest_psu", lambda _count: psu)
    window = Mock(side_effect=lambda states, errors, latest_hk, **kwargs: urc.consumption_check(
        states, psu, errors, latest_hk
    ))
    monkeypatch.setattr(urc, "windowed_consumption_check", window)
    errors = []

    _, passed = urc.verify_power_state(state, tec_clamped=False, errors_out=errors)

    assert passed, errors
    if state == "State7":
        assert window.call_args.args[0] == ["State3", "Moving"]
        assert window.call_args.kwargs["require_motor_moving"] is True
    psu["PSU_EB_I"] += 0.03
    errors = []
    _, passed = urc.verify_power_state(state, tec_clamped=False, errors_out=errors)
    assert not passed
    assert errors
    psu["PSU_EB_I"] -= 0.03
    hk.INSTR_STATUS_FLAGS.OB_DETECTOR_BOARD_ENABLED = 0
    errors = []
    _, passed = urc.verify_power_state(state, tec_clamped=False, errors_out=errors)
    assert not passed
    assert any("Det board not enabled" in error for error in errors)


@pytest.mark.parametrize("cold_case", [False, True])
@pytest.mark.parametrize("verification", [False, True])
def test_fft_skips_both_tec_current_ramps_only_in_cold_case(monkeypatch, cold_case, verification):
    hk = SimpleNamespace(EB_TEC_DRIVE_CURRENT=0, TEC_SETPOINT=eb_config.TEC_SETPOINT)
    for name in (
        "ret", "hk_request", "standby", "set_hk_rate", "set_heater_configs",
        "en_mech_heater", "en_det_heater", "en_mech_board", "en_det_board",
        "set_motor_configs", "ob_homing", "set_tec_setpoint", "set_acq_configs",
        "set_fdir", "acquisition", "generic_tc", "safe",
    ):
        monkeypatch.setattr(fft.ebtcs, name, Mock())
    current_commands = []

    def set_current(_interface, _mode, current):
        current_commands.append(current)
        hk.EB_TEC_DRIVE_CURRENT = current

    monkeypatch.setattr(fft.ebtcs, "set_tec_current", set_current)
    monkeypatch.setattr(fft.eb_interface, "get_egse_interface", lambda: object())
    monkeypatch.setattr(fft, "_get_tec_current_config", lambda: (10000, 0.162, 0.01))
    monkeypatch.setattr(fft, "_read_ob_trps", lambda _interface: {
        "DIGITAL": 3000, "MECH": 3000, "MOTOR": 3000, "DET": 3000,
    })
    monkeypatch.setattr(fft, "_ensure_ob_5v_enabled", Mock(return_value=None))
    monkeypatch.setattr(fft, "_home_with_motor_warmup", Mock())
    monkeypatch.setattr(fft.warmup, "_wait_for_status_flag", Mock())
    monkeypatch.setattr(fft, "_run_fixed_point_acquisition", Mock())
    monkeypatch.setattr(fft, "_park_and_verify", Mock())
    monkeypatch.setattr(fft, "_fresh_psu_sample", lambda **_kwargs: {"PSU_EB_I": 0.123})
    monkeypatch.setattr(fft.ebpu, "get_latest_hk", lambda: hk)
    monkeypatch.setattr(fft.ebpu, "get_hk_sequence", lambda: 1)
    monkeypatch.setattr(fft.ebpu, "get_psu_sequence", lambda: 1)
    monkeypatch.setattr(fft.time, "sleep", lambda _seconds: None)
    monkeypatch.setattr(urc, "abortible_sleep", Mock())
    monkeypatch.setattr(urc, "request_force_pause", Mock())
    monkeypatch.setattr(urc, "request_confirmation", lambda *_args, **_kwargs: True)
    monkeypatch.setattr(urc, "request_repeat_acquisition", lambda *_args: False)
    monkeypatch.setattr(urc, "perform_homing_check_sync", Mock())
    monkeypatch.setattr(urc, "notify_script_done", Mock())
    monkeypatch.setattr(urc, "notify", Mock())
    monkeypatch.setattr(urc, "consumption_check", lambda *_args: 123.0)
    monkeypatch.setattr(urc, "verify_sci_toggle_off", Mock())
    checks = Mock()
    monkeypatch.setattr(fft, "_run_state_check", checks)

    fft._run_fft(verification, cold_case)

    assert current_commands == ([] if cold_case else [10000, 0, 10000, 0])
    assert fft.ebtcs.set_tec_setpoint.call_count == 2
    assert all(call.args[1:] == (0, eb_config.TEC_SETPOINT) for call in fft.ebtcs.set_tec_setpoint.call_args_list)
    state_calls = {call.args[2]: call.kwargs for call in checks.call_args_list if len(call.args) > 2}
    if verification:
        assert all(state_calls[state]["tec_clamped"] is not cold_case for state in ("State4", "State5", "State7"))
    else:
        assert state_calls == {}


@pytest.mark.parametrize("verification", [False, True])
@pytest.mark.parametrize("halt_motor", [False, True])
def test_inst_fft_pauses_for_every_state_check(monkeypatch, verification, halt_motor):
    pauses = []
    park_events = []
    acquisition_events = []
    confirmation_calls = []
    hk = SimpleNamespace(
        CURRENT_OPERATING_STATE=5,
        EB_TEC_DRIVE_CURRENT=0,
        TEC_SETPOINT=0xC018,
    )
    for command in (
        "ret",
        "hk_request",
        "standby",
        "set_hk_rate",
        "set_heater_configs",
        "en_mech_heater",
        "en_det_heater",
        "en_mech_board",
        "en_det_board",
        "set_motor_configs",
        "ob_homing",
        "set_tec_setpoint",
        "set_acq_configs",
        "set_fdir",
        "acquisition",
        "generic_tc",
        "ob_park",
        "safe",
    ):
        monkeypatch.setattr(fft.ebtcs, command, Mock())

    monkeypatch.setattr(fft.ebtcs, "acquisition", lambda *_args: acquisition_events.append("acquisition"))
    monkeypatch.setattr(
        fft.ebtcs,
        "generic_tc",
        Mock(side_effect=lambda *_args: acquisition_events.append("generic_tc")),
    )
    def set_tec_current(_interface, _mode, current):
        hk.EB_TEC_DRIVE_CURRENT = current

    monkeypatch.setattr(fft.ebtcs, "set_tec_current", set_tec_current)
    monkeypatch.setattr(fft.eb_interface, "get_egse_interface", lambda: object())
    startup_trps = {
        "DIGITAL": eb_config.HEATER_ENABLE_MAX_TRP_ADU + 1,
        "MECH": 2000,
        "MOTOR": 2000,
        "DET": 2000,
    }
    read_trps = Mock(return_value=startup_trps)
    monkeypatch.setattr(fft, "_read_ob_trps", read_trps)
    monkeypatch.setattr(fft, "_fresh_psu_sample", lambda **kwargs: {"PSU_EB_I": 0.123})
    monkeypatch.setattr(fft.ebpu, "get_latest_hk", lambda: hk)
    monkeypatch.setattr(fft.ebpu, "get_hk_sequence", lambda: 10)
    monkeypatch.setattr(fft.ebpu, "get_psu_sequence", lambda: 20)
    monkeypatch.setattr(fft, "_ensure_ob_5v_enabled", Mock(return_value=None))
    monkeypatch.setattr(fft.warmup, "_wait_for_status_flag", Mock())
    monkeypatch.setattr(fft, "_home_with_motor_warmup", Mock())
    monkeypatch.setattr(fft.time, "sleep", lambda _seconds: None)
    monkeypatch.setattr(eb_config, "TEC_CURRENT_SETPOINT_ADU", 10000)
    monkeypatch.setattr(eb_config, "TEC_EXPECTED_CURRENT_A", 0.162)
    monkeypatch.setattr(eb_config, "TEC_CURRENT_TOLERANCE_A", 0.01)
    monkeypatch.setattr(urc, "abortible_sleep", Mock())
    monkeypatch.setattr(urc, "perform_homing_check_sync", Mock())
    def record_park(*_args):
        park_events.append("park")
        acquisition_events.append("park")

    monkeypatch.setattr(fft.ebtcs, "ob_park", record_park)
    park_check = Mock(side_effect=lambda **_kwargs: park_events.append("check"))
    monkeypatch.setattr(urc, "perform_park_check_sync", park_check)

    def request_repeat(_label):
        park_events.append("repeat")
        return False

    monkeypatch.setattr(urc, "request_repeat_acquisition", request_repeat)
    monkeypatch.setattr(urc, "notify_script_done", Mock())
    skip_warning = Mock()
    monkeypatch.setattr(urc, "notify", skip_warning)
    monkeypatch.setattr(urc, "consumption_check", lambda *_args: 123.0)
    monkeypatch.setattr(
        urc,
        "handle_script_check_failure",
        Mock(side_effect=AssertionError("State failures must use the structured pause")),
    )

    def record_pause(label="", **kwargs):
        pauses.append((label, kwargs))
        acquisition_events.append(("pause", label))

    monkeypatch.setattr(urc, "request_force_pause", record_pause)

    def request_confirmation(message, **kwargs):
        confirmation_calls.append((message, kwargs))
        if kwargs.get("title") == "Fixed-point acquisition":
            acquisition_events.append("halt choice")
            return halt_motor
        acquisition_events.append("confirmation")
        return True

    monkeypatch.setattr(urc, "request_confirmation", request_confirmation)
    monkeypatch.setattr(urc, "is_aborted", lambda: False)

    def verify(*args, readings, errors_out, **kwargs):
        readings["PSU_EB_I (mA)"] = 123.0
        errors_out.append("Test state failure")
        return "Test state failure", False

    for check in ("verify_safe_ret", "verify_standby_ret", "verify_power_state", "perform_acq_check_sync"):
        monkeypatch.setattr(urc, check, verify)

    fft.run_fft(verification=verification)

    first_acquisition_index = acquisition_events.index("acquisition")
    assert acquisition_events[first_acquisition_index - 1] == "confirmation"
    assert acquisition_events.index(("pause", "1st Dark Scan. Click to continue once ready.")) < first_acquisition_index
    fixed_point_park_index = len(acquisition_events) - 1 - acquisition_events[::-1].index("park")
    if halt_motor:
        assert acquisition_events[fixed_point_park_index - 2:fixed_point_park_index] == ["halt choice", "generic_tc"]
        assert fft.ebtcs.generic_tc.call_args.args[1:] == (0x01, 0x0B, *([0x00] * 15))
    else:
        assert acquisition_events[fixed_point_park_index - 1] == "halt choice"
        assert fft.ebtcs.generic_tc.call_count == 1
    assert len(confirmation_calls) == 2
    _, confirmation_options = confirmation_calls[0]
    assert confirmation_options["confirm_label"] == "Continue"
    assert confirmation_options["cancel_label"] == "Abort"
    _, halt_options = confirmation_calls[1]
    assert halt_options["confirm_label"] == "Halt motor"
    assert halt_options["cancel_label"] == "Continue without halt"
    read_trps.assert_called_once()
    for command in (fft.ebtcs.en_mech_heater, fft.ebtcs.en_det_heater):
        assert sum(call.args[1] == 0x1 for call in command.call_args_list) == 3
    heater_check_config = (0x00, 0x08A3, 0x0881, 0x08A3, 0x0881)
    assert sum(call.args[1:] == heater_check_config for call in fft.ebtcs.set_heater_configs.call_args_list) == 0
    assert fft.ebtcs.set_heater_configs.call_count == 3
    assert sum(call.kwargs.get("color") == "warning" for call in skip_warning.call_args_list) == 6
    assert park_events == ["park", "check", "repeat"] * 3
    assert park_check.call_count == 3
    assert all(call.kwargs["after_hk_sequence"] == 10 for call in park_check.call_args_list)
    reports = {label: report for label, report in pauses if "errors" in report}
    if not verification:
        assert reports == {}
        return
    assert set(reports) == {
        "State 1 - SAFE RET",
        "STANDBY RET",
        "State 3 - OB heating and boards on",
        "State 4 - OB heating, boards on and TEC clamped",
        "State 5 - boards on and TEC clamped",
        "State 7 - all active, moving",
        "State 6 acquisition",
        "State 6 acquisition without heaters",
        "State 6 acquisition with heaters",
        "Flight heater configuration",
        "TEC ramp-up",
        "TEC ramp-down",
    }
    for report in reports.values():
        assert report["readings"]["PSU_EB_I (mA)"] == 123.0
    assert reports["State 5 - boards on and TEC clamped"]["errors"] == ["Test state failure"]
    assert reports["TEC ramp-up"]["readings"]["TEC current (A)"] == pytest.approx(0.162)
    assert reports["TEC ramp-down"]["readings"]["TEC current (A)"] == 0
