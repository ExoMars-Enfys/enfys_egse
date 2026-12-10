import json
import threading
from types import SimpleNamespace

import pytest

from cad_viewer_app import _receive_snapshots
import cad_viewer_app
from utility_modules.cad_viewer_status import build_cad_viewer_snapshot, classify_fdir_temperature


@pytest.mark.parametrize(
    ("temperature_c", "expected_state"),
    [(20.0, "normal"), (49.0, "warning"), (51.0, "alarm"), (None, "unknown")],
)
def test_classifies_temperature_using_configured_ob_fdir_bands(temperature_c, expected_state):
    assert classify_fdir_temperature(temperature_c, "ob_digital_trp") == expected_state


def test_builds_standalone_ob_snapshot_with_temperatures_and_power_bits():
    raw_trp = 2047 << 4
    packet = SimpleNamespace(
        DIGITAL_TRP=raw_trp,
        DETEC_TRP=raw_trp,
        MECH_TRP=raw_trp,
        MOTOR_TRP=raw_trp,
        PWR_STAT=0x03,
        MTR_ABS_STEPS=5320,
    )

    snapshot = build_cad_viewer_snapshot(packet, "OB")

    assert snapshot["position"] == 5320
    assert snapshot["acquiring"] is None
    assert snapshot["systems"]["digital"]["temperature_c"] is not None
    assert snapshot["systems"]["detector"]["powered"] is True
    assert snapshot["systems"]["mechanism"]["powered"] is True
    assert snapshot["systems"]["motor"]["powered"] is True


def test_builds_eb_snapshot_from_embedded_ob_fields_and_acquisition_state():
    raw_trp = 2047 << 4
    packet = SimpleNamespace(
        OB_DIGITAL_TRP=raw_trp,
        OB_DETECTOR_TRP=raw_trp,
        OB_MECHANISM_TRP=raw_trp,
        OB_MOTOR_TRP=raw_trp,
        OB_POWER_STATUS=0x03,
        OB_MOTOR_ABS_STEPS=5320,
        CURRENT_OPERATING_STATE=0x08,
        INSTR_STATUS_FLAGS=SimpleNamespace(
            OB_5V_ENABLED=1,
            OB_MECHANISM_BOARD_ENABLED=1,
            OB_DETECTOR_BOARD_ENABLED=0,
        ),
    )

    snapshot = build_cad_viewer_snapshot(packet, "EB")

    assert snapshot["position"] == 5320
    assert snapshot["acquiring"] is True
    assert snapshot["systems"]["digital"]["powered"] is True
    assert snapshot["systems"]["detector"]["powered"] is False
    assert snapshot["systems"]["mechanism"]["powered"] is True
    assert snapshot["systems"]["motor"]["powered"] is True
    assert snapshot["systems"]["digital"]["temperature_c"] == pytest.approx(
        snapshot["systems"]["detector"]["temperature_c"]
    )


def test_receiver_merges_alert_updates_without_dropping_telemetry(monkeypatch):
    stop_event = threading.Event()
    initial_snapshot = {"mode": "EB", "systems": {"motor": {"powered": True}}}

    class FakeReceiver:
        def settimeout(self, _timeout):
            pass

        def recvfrom(self, _size):
            stop_event.set()
            return json.dumps({"mms_triggered": True}).encode(), ("127.0.0.1", 8766)

    monkeypatch.setattr(cad_viewer_app, "_receiver_stop", stop_event)
    monkeypatch.setattr(cad_viewer_app, "_latest_snapshot", initial_snapshot)

    _receive_snapshots(FakeReceiver())

    assert cad_viewer_app._read_latest_snapshot() == {
        "mode": "EB",
        "systems": {"motor": {"powered": True}},
        "mms_triggered": True,
    }
