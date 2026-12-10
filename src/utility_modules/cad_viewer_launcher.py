from __future__ import annotations

import atexit
import json
import logging
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

_HOST = "127.0.0.1"
_BASE_PORT = 8766
_PORT = _BASE_PORT
_SERVICE = "enfys-cad-viewer"
_HEALTH_PAYLOAD = {"service": _SERVICE, "embedded_view": True}
_URL = f"http://{_HOST}:{_PORT}"
_STARTUP_TIMEOUT_S = 10.0
_PORT_SEARCH_LIMIT = 10
_logger = logging.getLogger("info_log")
_process: subprocess.Popen | None = None
_lock = threading.Lock()
_publish_error_logged = False


def _wait_until_ready(process: subprocess.Popen) -> None:
    deadline = time.monotonic() + _STARTUP_TIMEOUT_S
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"CAD preview process exited during startup (code {process.returncode})")
        if _viewer_is_ready():
            return
        time.sleep(0.1)
    raise TimeoutError("Timed out waiting for the CAD preview to start")


def _viewer_is_ready() -> bool:
    return _get_viewer_health(_PORT) == _HEALTH_PAYLOAD


def _get_viewer_health(port: int) -> dict[str, object] | None:
    try:
        health_url = f"http://{_HOST}:{port}/health"
        with urllib.request.urlopen(health_url, timeout=0.3) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (OSError, urllib.error.URLError, json.JSONDecodeError):
        return None
    if not isinstance(payload, dict) or payload.get("service") != _SERVICE:
        raise RuntimeError(f"Port {port} is occupied by a different service")
    return payload


def _set_port(port: int) -> None:
    global _PORT, _URL
    _PORT = port
    _URL = f"http://{_HOST}:{_PORT}"


def start_viewer() -> str:
    global _process
    with _lock:
        if _process is not None and _process.poll() is None:
            process = _process
        else:
            _process = None
            for port in range(_BASE_PORT, _BASE_PORT + _PORT_SEARCH_LIMIT):
                payload = _get_viewer_health(port)
                if payload == _HEALTH_PAYLOAD:
                    _set_port(port)
                    return _URL
                if payload is None:
                    _set_port(port)
                    break
            else:
                raise RuntimeError("No available port found for the isolated CAD viewer")
            viewer_script = Path(__file__).resolve().parents[1] / "cad_viewer_app.py"
            creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            _process = subprocess.Popen(
                [sys.executable, str(viewer_script), "--port", str(_PORT)],
                cwd=str(viewer_script.parent),
                creationflags=creationflags,
            )
            process = _process
        try:
            _wait_until_ready(process)
        except (RuntimeError, TimeoutError):
            _logger.exception("Could not start the isolated CAD preview")
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=2)
            _process = None
            raise
    return _URL


def _publish_payload(snapshot: dict[str, object]) -> None:
    global _publish_error_logged
    if not _lock.acquire(blocking=False):
        return
    try:
        try:
            payload = json.dumps(snapshot, allow_nan=False, separators=(",", ":")).encode("utf-8")
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
                sender.sendto(payload, (_HOST, _PORT))
        except (OSError, TypeError, ValueError):
            if not _publish_error_logged:
                _logger.warning("Could not send telemetry snapshot to the isolated CAD preview", exc_info=True)
                _publish_error_logged = True
        else:
            _publish_error_logged = False
    finally:
        _lock.release()


def publish_snapshot(snapshot: dict[str, object]) -> None:
    _publish_payload(snapshot)


def publish_alert_state(*, alert_until: float | None = None, mms_triggered: bool | None = None) -> None:
    alert_state: dict[str, object] = {}
    if alert_until is not None:
        alert_state["alert_until"] = alert_until
    if mms_triggered is not None:
        alert_state["mms_triggered"] = mms_triggered
    if alert_state:
        _publish_payload(alert_state)


def stop_viewer() -> None:
    global _process
    with _lock:
        process = _process
        _process = None
    if process is None or process.poll() is not None:
        return
    process.terminate()
    try:
        process.wait(timeout=2)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=2)


atexit.register(stop_viewer)
