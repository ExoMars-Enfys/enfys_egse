import pytest

from core_modules import eb_config
from scripts_modules import INST_WARM_UP_TEST as warmup
from utility_modules import eb_packet_utility as ebpu
from widget_modules import ui_runtime_controller


def _patch_warmup_dependencies(monkeypatch, events, *, confirm=True):
    monkeypatch.setattr(warmup.eb_interface, "get_egse_interface", lambda: object())

    def wait_for_hk(_interface, label, _condition, timeout_s, *, require_ob=True):
        events.append(("wait", label, timeout_s, require_ob))
        return object()

    monkeypatch.setattr(warmup, "_wait_for_hk", wait_for_hk)
    monkeypatch.setattr(warmup, "_wait_for_status_flag", lambda _interface, flag, expected, *args, **kwargs: events.append(("flag", flag, expected)))

    for command_name in (
        "standby",
        "set_hk_rate",
        "set_heater_configs",
        "en_mech_heater",
        "en_det_heater",
        "en_mech_board",
        "set_motor_configs",
        "ob_homing",
        "set_tec_setpoint",
        "en_det_board",
    ):
        monkeypatch.setattr(
            warmup.ebtcs,
            command_name,
            lambda *args, _command_name=command_name, **kwargs: events.append(("command", _command_name)),
        )

    monkeypatch.setattr(
        warmup.ebtcs,
        "set_fdir",
        lambda _interface, *args: events.append(("command", "set_fdir", args)),
    )

    def confirmation(message, **kwargs):
        events.append(("confirmation", message))
        return confirm

    monkeypatch.setattr(ui_runtime_controller, "request_confirmation", confirmation)
    monkeypatch.setattr(ui_runtime_controller, "notify_positive", lambda message: events.append(("positive", message)))
    monkeypatch.setattr(ui_runtime_controller, "notify_script_done", lambda: events.append(("done",)))


def test_preheat_prompt_uses_digital_board_fdir_alarm_lower_limit(monkeypatch):
    target_adu = 1900
    monkeypatch.setattr(eb_config, "ALIM_DIGITAL_BOARD_TPR_ADU", (target_adu, 2229))

    prompt = warmup._digital_board_preheat_prompt()

    assert f"{target_adu} ADU" in prompt
    assert f"{ebpu.adu_to_temp(target_adu):.1f} C" in prompt
    assert "-50 C" not in prompt


def test_fdir_tc_args_encode_configured_limits_as_big_endian_words(monkeypatch):
    monkeypatch.setattr(eb_config, "WLIM_DIGITAL_BOARD_TPR_ADU", (0x1234, 0x2345))
    monkeypatch.setattr(eb_config, "ALIM_MOTOR_TPR_ADU", (0x0719, 0x08AB))

    args = warmup._fdir_tc_args()
    words = tuple((args[index] << 8) | args[index + 1] for index in range(1, len(args), 2))

    assert len(args) == 137
    assert args[0] == 0
    assert words[13] == 0x1234
    assert words[17 + 13] == 0x2345
    assert words[4] == 0
    assert words[-1] == 0x08AB
    command = warmup.ebtcs._build_ebtc_line("SET_FDIR", *args)
    assert command.startswith("ENFYS_SET_FDIR 0 ")
    assert len(command.split()) == 138


def test_warm_up_runs_configure_sequence_only_through_detector_board(monkeypatch):
    events = []
    _patch_warmup_dependencies(monkeypatch, events)

    warmup.run_inst_warm_up_test()

    command_order = [value[1] for value in events if value[0] == "command"]
    assert command_order == [
        "standby",
        "set_fdir",
        "set_hk_rate",
        "set_heater_configs",
        "en_mech_heater",
        "en_det_heater",
        "en_mech_board",
        "set_motor_configs",
        "ob_homing",
        "set_tec_setpoint",
        "en_det_board",
    ]
    assert sum(value[0] == "confirmation" for value in events) == 1
    assert any(value[:2] == ("wait", "OB housekeeping after STANDBY") for value in events)
    assert events.index(next(value for value in events if value[0] == "confirmation")) < events.index(
        ("command", "standby")
    )
    standby_index = events.index(("command", "standby"))
    assert events[standby_index + 1][:2] == ("command", "set_fdir")
    fdir_call = next(value for value in events if value[:2] == ("command", "set_fdir"))
    assert fdir_call[2] == warmup._fdir_tc_args()
    assert events[-1] == ("done",)


def test_aborting_preheat_prompt_does_not_enter_standby(monkeypatch):
    events = []
    _patch_warmup_dependencies(monkeypatch, events, confirm=False)

    with pytest.raises(ui_runtime_controller.ScriptAbortRequested):
        warmup.run_inst_warm_up_test()

    assert ("command", "standby") not in events
