from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from nicegui import ui

from core_modules import ob_config


def motor_stage_fraction(absolute_steps: int) -> float:
    """Return the clamped Outer-to-Base progress for an absolute motor position."""
    outer = ob_config.MOTOR_OUTER_POSITION
    base = ob_config.MOTOR_BASE_POSITION
    if base == outer:
        return 0.0
    return min(1.0, max(0.0, (absolute_steps - outer) / (base - outer)))


def motor_track_fraction(absolute_steps: int) -> float:
    """Return position on the full track, including buffers beyond both stops."""
    track_start = ob_config.MOTOR_OUTER_POSITION - ob_config.MOTOR_OUTER_OVERFLOW_STEPS
    track_end = ob_config.MOTOR_BASE_POSITION + ob_config.MOTOR_BASE_OVERFLOW_STEPS
    if track_end == track_start:
        return 0.0
    return min(1.0, max(0.0, (absolute_steps - track_start) / (track_end - track_start)))


@dataclass
class MotorStageIndicator:
    card: Any
    fill: Any
    marker: Any
    position_label: Any
    progress_label: Any
    header: Any

    def set_no_data(self) -> None:
        self.fill.style("width: 0%;")
        self.marker.classes(add="hidden")
        self.position_label.set_text("Waiting for motor telemetry")
        self.progress_label.set_text("")

    def update_from_packet(self, packet: Any) -> None:
        raw_position = next(
            (
                getattr(packet, field)
                for field in ("MTR_ABS_STEPS", "OB_MOTOR_ABS_STEPS")
                if getattr(packet, field, None) is not None
            ),
            None,
        )
        if raw_position is None or isinstance(raw_position, bool):
            self.set_no_data()
            return

        try:
            absolute_steps = int(raw_position)
        except (TypeError, ValueError, OverflowError):
            self.set_no_data()
            return

        outer = ob_config.MOTOR_OUTER_POSITION
        stage_fraction = motor_stage_fraction(absolute_steps)
        track_fraction = motor_track_fraction(absolute_steps)
        outer_fraction = motor_track_fraction(outer)
        fill_width = max(0.0, track_fraction - outer_fraction) * 100.0
        self.fill.style(f"width: {fill_width:.2f}%;")
        self.marker.style(f"left: {track_fraction * 100.0:.2f}%;")
        self.marker.classes(remove="hidden")
        self.position_label.set_text(f"{absolute_steps:,} steps")
        if absolute_steps < outer:
            progress = "Outer overflow"
        elif absolute_steps > ob_config.MOTOR_BASE_POSITION:
            progress = "Base overflow"
        else:
            progress = f"{stage_fraction * 100.0:.1f}% from Outer"
        self.progress_label.set_text(progress)


def create_motor_stage_indicator() -> MotorStageIndicator:
    """Build an animated absolute-position indicator for the OB motor stage."""
    with ui.card().classes("w-full gap-3 p-4").style(
        "border: 1px solid rgba(255, 255, 255, 0.12); border-radius: 8px;"
    ) as card:
        with ui.row().classes("w-full items-center justify-between no-wrap") as header:
            ui.label("MOTOR POSITION").style(
                "color: var(--heading-color); font-size: 0.95rem; font-weight: 650; letter-spacing: 0.08em;"
            )
            position_label = ui.label("Waiting for motor telemetry").style(
                "color: var(--text-color); font-size: 1rem; font-weight: 600;"
            )
        with ui.row().classes("w-full justify-between no-wrap").style(
            "color: rgba(255, 255, 255, 0.68); font-size: 0.8rem; letter-spacing: 0.04em;"
        ):
            ui.label(f"OUTER STOP  ~{ob_config.MOTOR_OUTER_POSITION:,}")
            ui.label(f"BASE  ~{ob_config.MOTOR_BASE_POSITION:,}")
        with ui.element("div").style("height: 22px; width: 100%; position: relative; margin: 0 9px;"):
            ui.element("div").style(
                "position: absolute; left: 0; right: 0; top: 50%; height: 10px; "
                "transform: translateY(-50%); border-radius: 9999px; background: rgba(255, 255, 255, 0.16);"
            )
            ui.element("div").style(
                f"position: absolute; left: 0; top: 50%; height: 10px; "
                f"width: {motor_track_fraction(ob_config.MOTOR_OUTER_POSITION) * 100.0:.2f}%; "
                "transform: translateY(-50%); border-radius: 9999px 0 0 9999px; background: var(--plot-color-2);"
            )
            base_buffer_fraction = (
                ob_config.MOTOR_BASE_OVERFLOW_STEPS
                / (
                    ob_config.MOTOR_BASE_POSITION
                    + ob_config.MOTOR_BASE_OVERFLOW_STEPS
                    - ob_config.MOTOR_OUTER_POSITION
                    + ob_config.MOTOR_OUTER_OVERFLOW_STEPS
                )
            )
            ui.element("div").style(
                f"position: absolute; right: 0; top: 50%; height: 10px; "
                f"width: {base_buffer_fraction * 100.0:.2f}%; "
                "transform: translateY(-50%); border-radius: 0 9999px 9999px 0; background: var(--plot-color-2);"
            )
            ui.element("div").style(
                f"position: absolute; top: 50%; left: {motor_track_fraction(ob_config.MOTOR_OUTER_POSITION) * 100.0:.2f}%; "
                "height: 18px; width: 2px; transform: translate(-50%, -50%); background: var(--heading-color);"
            )
            fill = ui.element("div").style(
                f"position: absolute; left: {motor_track_fraction(ob_config.MOTOR_OUTER_POSITION) * 100.0:.2f}%; "
                "top: 50%; height: 10px; width: 0%; transform: translateY(-50%); "
                "border-radius: 0 9999px 9999px 0; background: var(--accent-color); "
                "transition: width 450ms ease;"
            )
            marker = ui.element("div").classes("hidden").style(
                "position: absolute; top: 50%; left: 0%; width: 20px; height: 20px; "
                "transform: translate(-50%, -50%); border: 3px solid var(--primary-bg); border-radius: 50%; "
                "background: var(--accent-color); box-shadow: 0 0 0 2px rgba(46, 204, 113, 0.35); "
                "transition: left 450ms ease;"
            )
        progress_label = ui.label("").style(
            "color: rgba(255, 255, 255, 0.72); font-size: 0.85rem; text-align: right;"
        )

    return MotorStageIndicator(card, fill, marker, position_label, progress_label, header)
