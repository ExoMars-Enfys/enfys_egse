from utility_modules import cad_viewer_launcher


def test_start_viewer_reuses_an_existing_viewer(monkeypatch) -> None:
    monkeypatch.setattr(cad_viewer_launcher, "_process", None)
    monkeypatch.setattr(cad_viewer_launcher, "_PORT", 8766)
    monkeypatch.setattr(cad_viewer_launcher, "_URL", "http://127.0.0.1:8766")
    monkeypatch.setattr(
        cad_viewer_launcher,
        "_get_viewer_health",
        lambda _port: cad_viewer_launcher._HEALTH_PAYLOAD,
    )

    def unexpected_process_start(*args, **kwargs):
        raise AssertionError("an existing CAD viewer should be reused")

    monkeypatch.setattr(cad_viewer_launcher.subprocess, "Popen", unexpected_process_start)

    assert cad_viewer_launcher.start_viewer() == "http://127.0.0.1:8766"


def test_start_viewer_uses_a_new_port_for_a_legacy_viewer(monkeypatch) -> None:
    monkeypatch.setattr(cad_viewer_launcher, "_process", None)
    monkeypatch.setattr(cad_viewer_launcher, "_BASE_PORT", 8766)
    monkeypatch.setattr(cad_viewer_launcher, "_PORT", 8766)
    monkeypatch.setattr(cad_viewer_launcher, "_URL", "http://127.0.0.1:8766")
    monkeypatch.setattr(cad_viewer_launcher, "_PORT_SEARCH_LIMIT", 2)
    monkeypatch.setattr(
        cad_viewer_launcher,
        "_get_viewer_health",
        lambda port: {"service": "enfys-cad-viewer"} if port == 8766 else None,
    )
    started = {}

    class FakeProcess:
        def poll(self):
            return None

    def fake_process_start(command, **_kwargs):
        started["command"] = command
        return FakeProcess()

    monkeypatch.setattr(cad_viewer_launcher.subprocess, "Popen", fake_process_start)
    monkeypatch.setattr(cad_viewer_launcher, "_wait_until_ready", lambda _process: None)

    assert cad_viewer_launcher.start_viewer() == "http://127.0.0.1:8767"
    assert started["command"][-1] == "8767"


def test_publish_snapshot_sends_when_viewer_process_is_untracked(monkeypatch) -> None:
    sent_packets = []

    class FakeSocket:
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return None

        def sendto(self, payload, address):
            sent_packets.append((payload, address))

    monkeypatch.setattr(cad_viewer_launcher, "_process", None)
    monkeypatch.setattr(cad_viewer_launcher, "_PORT", 8766)
    monkeypatch.setattr(cad_viewer_launcher, "_publish_error_logged", False)
    monkeypatch.setattr(cad_viewer_launcher.socket, "socket", lambda *_args: FakeSocket())

    cad_viewer_launcher.publish_snapshot({"mode": "EB"})

    assert sent_packets == [(b'{"mode":"EB"}', ("127.0.0.1", 8766))]


def test_publish_alert_state_sends_a_partial_alert_update(monkeypatch) -> None:
    sent_packets = []

    class FakeSocket:
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return None

        def sendto(self, payload, address):
            sent_packets.append((payload, address))

    monkeypatch.setattr(cad_viewer_launcher, "_PORT", 8766)
    monkeypatch.setattr(cad_viewer_launcher.socket, "socket", lambda *_args: FakeSocket())

    cad_viewer_launcher.publish_alert_state(alert_until=123.5, mms_triggered=True)

    assert sent_packets == [(b'{"alert_until":123.5,"mms_triggered":true}', ("127.0.0.1", 8766))]
