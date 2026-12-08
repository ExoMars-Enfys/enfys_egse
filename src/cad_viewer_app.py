from __future__ import annotations

import argparse
import json
import logging
import socket
import threading
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from nicegui import app, ui

from core_modules import ob_config
from widget_modules.motor_stage_widget import create_motor_stage_indicator

_RSRC_DIR = Path(__file__).resolve().parents[1] / "rsrc"
_logger = logging.getLogger("cad_viewer")
_snapshot_lock = threading.Lock()
_receiver_stop = threading.Event()
_latest_snapshot: dict[str, Any] | None = None
app.add_static_files("/rsrc", str(_RSRC_DIR))


@app.get("/health")
def health() -> dict[str, str]:
    return {"service": "enfys-cad-viewer"}


def _receive_snapshots(receiver: socket.socket) -> None:
    global _latest_snapshot
    receiver.settimeout(0.5)
    while not _receiver_stop.is_set():
        try:
            data, _address = receiver.recvfrom(8192)
        except socket.timeout:
            continue
        except OSError:
            if not _receiver_stop.is_set():
                _logger.exception("CAD preview telemetry receiver stopped unexpectedly")
            return
        try:
            snapshot = json.loads(data.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            _logger.warning("Discarded malformed telemetry snapshot for CAD preview")
            continue
        if not isinstance(snapshot, dict) or not isinstance(snapshot.get("systems"), dict):
            _logger.warning("Discarded telemetry snapshot with an invalid shape")
            continue
        with _snapshot_lock:
            _latest_snapshot = snapshot


def _start_snapshot_receiver(port: int) -> None:
    receiver = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    receiver.bind(("127.0.0.1", port))
    _receiver_stop.clear()
    threading.Thread(target=_receive_snapshots, args=(receiver,), daemon=True).start()

    def stop_receiver() -> None:
        _receiver_stop.set()
        receiver.close()

    app.on_shutdown(stop_receiver)


def _read_latest_snapshot() -> dict[str, Any] | None:
    with _snapshot_lock:
        return _latest_snapshot


@ui.page("/")
def index() -> None:
    ui.add_head_html('<link rel="stylesheet" href="/rsrc/guimasterconfig.css">', shared=True)
    ui.add_head_html(
        """
        <style>
        .cad-system-node { min-height: 105px; border-radius: 9px; transition: box-shadow .25s ease, border-color .25s ease; }
        .cad-system-node.fdir-normal { border: 2px solid #2b6d34 !important; background: rgba(43,109,52,.20) !important; }
        .cad-system-node.fdir-warning { border: 2px solid #fb8c00 !important; background: rgba(251,140,0,.18) !important; }
        .cad-system-node.fdir-alarm { border: 2px solid #e53935 !important; background: rgba(229,57,53,.20) !important; }
        .cad-system-node.fdir-unknown { border: 2px solid rgba(255,255,255,.25) !important; background: rgba(255,255,255,.04) !important; }
        .cad-system-node.powered { box-shadow: 0 0 18px 3px rgba(46,204,113,.62), inset 0 0 12px rgba(46,204,113,.12) !important; }
        .cad-fov-cone { opacity: .06; transition: opacity .35s ease, filter .35s ease; }
        .cad-fov-cone.lit { opacity: .82; filter: drop-shadow(0 0 12px rgba(46,204,113,.85)); }
        </style>
        """,
        shared=True,
    )
    ui.colors(primary="#2b6d34", secondary="#383f4a", dark="#2b3038")
    ui.run_javascript("document.body.classList.add('theme-dark')")

    start = ob_config.MOTOR_OUTER_POSITION - ob_config.MOTOR_OUTER_OVERFLOW_STEPS
    end = ob_config.MOTOR_BASE_POSITION + ob_config.MOTOR_BASE_OVERFLOW_STEPS
    initial_position = (ob_config.MOTOR_OUTER_POSITION + ob_config.MOTOR_BASE_POSITION) // 2
    page_state: dict[str, Any] = {"snapshot": None, "selected_system": None}
    system_nodes: dict[str, tuple[Any, Any, Any]] = {}

    with ui.column().classes("w-full max-w-5xl mx-auto p-5 gap-4"):
        ui.label("ENFYS MOTOR STAGE — CAD PREVIEW").style(
            "color: var(--heading-color); font-size: 1.1rem; font-weight: 650; letter-spacing: 0.06em;"
        )
        connection_label = ui.label("Waiting for read-only telemetry from EGSE").classes("text-caption text-grey-6")

        with ui.card().classes("w-full p-5 gap-3"):
            with ui.row().classes("w-full items-center justify-between"):
                ui.label("SUBSYSTEM VIEWPORT").classes("text-subtitle2")
                fov_state_label = ui.label("FIELD OF VIEW · STANDBY").classes("text-caption")
            with ui.element("div").style(
                "height: 360px; width: 100%; position: relative; overflow: hidden; "
                "border: 1px dashed rgba(255,255,255,0.28); border-radius: 8px; "
                "background: radial-gradient(ellipse at center, rgba(56,63,74,0.85), rgba(43,48,56,0.95));"
            ) as viewport:
                viewport.style("display: flex; align-items: center; justify-content: center;")
                fov_cone = ui.element("div").classes("cad-fov-cone").style(
                    "position: absolute; z-index: 0; top: 4%; left: 50%; width: 64%; height: 85%; "
                    "transform: translateX(-50%); clip-path: polygon(47% 0, 53% 0, 100% 100%, 0 100%); "
                    "background: linear-gradient(180deg, rgba(46,204,113,.5), rgba(46,204,113,.04)); "
                    "pointer-events: none;"
                )
                with ui.column().classes("w-full items-center gap-3").style("position: relative; z-index: 1;"):
                    ui.label("OPTICAL APERTURE").classes("text-caption text-grey-6")
                    ui.icon("center_focus_strong").style("font-size: 2rem; color: var(--accent-color);")
                    with ui.element("div").style(
                        "display: grid; width: 94%; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px;"
                    ):
                        system_labels = {
                            "digital": "Digital board",
                            "detector": "Detector board",
                            "mechanism": "Mechanism board",
                            "motor": "Motor",
                        }

                        with ui.dialog() as details_dialog:
                            with ui.card().classes("w-80 p-4 gap-2"):
                                details_title = ui.label().classes("text-h6")
                                details_temp = ui.label()
                                details_fdir = ui.label()
                                details_power = ui.label()
                                ui.button("Close", on_click=details_dialog.close).props("flat")

                        def show_system_details(key: str) -> None:
                            page_state["selected_system"] = key
                            update_details()
                            details_dialog.open()

                        for key, label in system_labels.items():
                            with ui.button(
                                on_click=lambda _event=None, item=key: show_system_details(item)
                            ).props("unelevated no-caps").classes("cad-system-node fdir-unknown w-full") as node:
                                ui.label(label).classes("text-subtitle2")
                                temp_label = ui.label("Temp: ---").classes("text-caption")
                                state_label = ui.label("FDIR: no data · Power: —").classes("text-caption")
                            system_nodes[key] = (node, temp_label, state_label)

        with ui.card().classes("w-full p-4 gap-3"):
            indicator = create_motor_stage_indicator()
            indicator.update_from_packet(SimpleNamespace(MTR_ABS_STEPS=initial_position))

            position_mode_label = ui.label("DEMO POSITION · waiting for live HK").classes("text-caption text-grey-6")
            position_slider = ui.slider(min=start, max=end, value=initial_position, step=1)

            def update_simulated_position(event) -> None:
                if page_state["snapshot"] is None:
                    indicator.update_from_packet(SimpleNamespace(MTR_ABS_STEPS=int(event.value)))

            position_slider.on_value_change(update_simulated_position)

    def update_details() -> None:
        key = page_state["selected_system"]
        if key is None:
            return
        snapshot = page_state["snapshot"] or {}
        system = (snapshot.get("systems") or {}).get(key) or {}
        details_title.set_text(system.get("label", key.title()))
        temperature = system.get("temperature_c")
        details_temp.set_text(f"Temperature: {temperature:.1f} °C" if temperature is not None else "Temperature: no data")
        details_fdir.set_text(
            f"FDIR: {system.get('fdir_state', 'unknown').upper()} "
            f"(warning {system.get('warning_limits_c')}, alarm {system.get('alarm_limits_c')} °C)"
        )
        powered = system.get("powered")
        details_power.set_text("Power: ON" if powered is True else "Power: OFF" if powered is False else "Power: unknown")

    def update_live_status() -> None:
        snapshot = _read_latest_snapshot()
        if snapshot is None:
            return
        page_state["snapshot"] = snapshot
        connection_label.set_text(f"Read-only telemetry connected · {snapshot.get('mode', 'unknown')} mode")

        for key, (node, temp_label, state_label) in system_nodes.items():
            system = (snapshot.get("systems") or {}).get(key) or {}
            temperature = system.get("temperature_c")
            temp_label.set_text(f"Temp: {temperature:.1f} °C" if temperature is not None else "Temp: ---")
            fdir_state = system.get("fdir_state", "unknown")
            powered = system.get("powered")
            power_text = "ON" if powered is True else "OFF" if powered is False else "—"
            state_label.set_text(f"FDIR: {fdir_state.upper()} · Power: {power_text}")
            classes = ["fdir-normal", "fdir-warning", "fdir-alarm", "fdir-unknown", "powered"]
            node.classes(
                add=f"fdir-{fdir_state}" + (" powered" if powered is True else ""),
                remove=" ".join(classes),
            )

        acquiring = snapshot.get("acquiring")
        if acquiring is True:
            fov_cone.classes(add="lit")
            fov_state_label.set_text("FIELD OF VIEW · ACQUIRING")
        else:
            fov_cone.classes(remove="lit")
            fov_state_label.set_text(
                "FIELD OF VIEW · STANDBY" if acquiring is False else "FIELD OF VIEW · NO STATE DATA"
            )

        position = snapshot.get("position")
        if position is not None:
            indicator.update_from_packet(SimpleNamespace(MTR_ABS_STEPS=position))
            position_slider.set_value(position)
            position_slider.disable()
            position_mode_label.set_text("LIVE MOTOR POSITION · read-only")
        if page_state["selected_system"] is not None:
            update_details()

    ui.timer(0.5, update_live_status)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the isolated Enfys motor-stage CAD preview.")
    parser.add_argument("--port", type=int, default=8766)
    args = parser.parse_args()
    _start_snapshot_receiver(args.port)
    ui.run(host="127.0.0.1", port=args.port, show=False, reload=False)


if __name__ == "__main__":
    main()
