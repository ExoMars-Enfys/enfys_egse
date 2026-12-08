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
_PORT = 8766
_URL = f"http://{_HOST}:{_PORT}"
_HEALTH_URL = f"{_URL}/health"
_STARTUP_TIMEOUT_S = 10.0
_logger = logging.getLogger("info_log")
_process: subprocess.Popen | None = None
_lock = threading.Lock()
_publish_error_logged = False


def _wait_until_ready(process: subprocess.Popen) -> None:
    deadline = time.monotonic() + _STARTUP_TIMEOUT_S
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"CAD preview process exited during startup (code {process.returncode})")
        try:
            with urllib.request.urlopen(_HEALTH_URL, timeout=0.3) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except (OSError, urllib.error.URLError, json.JSONDecodeError):
            time.sleep(0.1)
            continue
        if payload == {"service": "enfys-cad-viewer"}:
            return
        raise RuntimeError(f"Port {_PORT} is occupied by a different service")
    raise TimeoutError("Timed out waiting for the CAD preview to start")


def start_viewer() -> str:
    global _process
    with _lock:
        if _process is None or _process.poll() is not None:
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


def publish_snapshot(snapshot: dict[str, object]) -> None:
    global _publish_error_logged
    if not _lock.acquire(blocking=False):
        return
    try:
        if _process is None or _process.poll() is not None:
            return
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
