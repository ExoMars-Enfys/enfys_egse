from datetime import datetime, timedelta
from queue import Queue
from types import SimpleNamespace

from utility_modules.eb_packet_utility import RS422ReplayRecord
from widget_modules import ui_runtime_controller as urc


def test_rs422_replay_queues_due_packets_and_restores_live_polling(tmp_path, monkeypatch) -> None:
    start_time = datetime(2026, 10, 20, 15, 51, 43)
    records = [
        RS422ReplayRecord(start_time, "hk", "hk", ("log", 1)),
        RS422ReplayRecord(
            timestamp=start_time + timedelta(seconds=2),
            kind="sci", packet="sci", packet_id=("log", 2)
        ),
    ]
    egse_config = SimpleNamespace(hk_queue=Queue(), eb_post_queue=Queue(), sci_queue=Queue())
    egse_config.hk_queue.put("stale")
    state = {"log_search": {"enabled": True}}
    monkeypatch.setattr(urc.time, "monotonic", lambda: 100.0)

    urc.start_rs422_replay(state, egse_config, records, speed=2.0, source_path=tmp_path / "recording.log")

    assert not state["log_search"]["enabled"]
    urc.advance_rs422_replay(state, egse_config, now=100.0)
    assert egse_config.hk_queue.get_nowait() == "hk"
    assert state["rs422_replay"]["index"] == 1

    urc.advance_rs422_replay(state, egse_config, now=101.0)
    assert egse_config.sci_queue.get_nowait() == "sci"
    assert state["rs422_replay"]["index"] == 2
    urc.advance_rs422_replay(state, egse_config, now=101.0)
    assert state["rs422_replay"]["enabled"] is False
    assert state["rs422_replay"]["status"] == "Complete (2 packets)"
    assert state["log_search"]["enabled"] is True


def test_rs422_replay_pauses_when_a_bounded_queue_is_full(tmp_path, monkeypatch) -> None:
    start_time = datetime(2026, 10, 20, 15, 51, 43)
    records = [
        RS422ReplayRecord(start_time, "hk", "first", ("log", 1)),
        RS422ReplayRecord(start_time, "hk", "second", ("log", 2)),
    ]
    egse_config = SimpleNamespace(
        hk_queue=Queue(maxsize=1),
        eb_post_queue=Queue(maxsize=1),
        sci_queue=Queue(maxsize=1),
    )
    state = {"log_search": {"enabled": True}}
    monkeypatch.setattr(urc.time, "monotonic", lambda: 100.0)
    urc.start_rs422_replay(state, egse_config, records, speed=100.0, source_path=tmp_path / "recording.log")

    urc.advance_rs422_replay(state, egse_config, now=100.0)

    assert egse_config.hk_queue.get_nowait() == "first"
    assert state["rs422_replay"]["index"] == 1
    assert state["rs422_replay"]["enabled"] is True

    urc.advance_rs422_replay(state, egse_config, now=100.0)

    assert egse_config.hk_queue.get_nowait() == "second"
    assert state["rs422_replay"]["index"] == 2
    urc.advance_rs422_replay(state, egse_config, now=100.0)
    assert state["rs422_replay"]["enabled"] is False
    assert state["rs422_replay"]["status"] == "Complete (2 packets)"


def test_stopping_rs422_replay_discards_pending_packets(tmp_path) -> None:
    records = [RS422ReplayRecord(datetime(2026, 10, 20), "hk", "hk", ("log", 1))]
    egse_config = SimpleNamespace(hk_queue=Queue(), eb_post_queue=Queue(), sci_queue=Queue())
    state = {"log_search": {"enabled": True}}
    urc.start_rs422_replay(state, egse_config, records, speed=1.0, source_path=tmp_path / "recording.log")
    egse_config.hk_queue.put("pending")

    urc.stop_rs422_replay(state, egse_config)

    assert not state["rs422_replay"]["enabled"]
    assert state["rs422_replay"]["status"] == "Stopped"
    assert state["log_search"]["enabled"] is True
    assert egse_config.hk_queue.empty()


def test_eb_sci_identity_keeps_packets_with_same_header_from_different_log_positions() -> None:
    first = SimpleNamespace(
        PACKET_NUMBER=7,
        SCI_PACKET_CRITICALITY="Non-Critical",
        SCI_POINT_COUNT=504,
        SCI_POINTS=[SimpleNamespace(ABS_STEPS=10), SimpleNamespace(ABS_STEPS=20)],
        RS422_PACKET_ID=("recording.log", 100),
    )
    second = SimpleNamespace(
        PACKET_NUMBER=7,
        SCI_PACKET_CRITICALITY="Non-Critical",
        SCI_POINT_COUNT=504,
        SCI_POINTS=[SimpleNamespace(ABS_STEPS=10), SimpleNamespace(ABS_STEPS=20)],
        RS422_PACKET_ID=("recording.log", 200),
    )

    assert urc._eb_sci_packet_identity(first) != urc._eb_sci_packet_identity(second)
