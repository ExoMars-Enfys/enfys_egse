import asyncio

import pytest
from nicegui import ui

from core_modules import ob_config
from widget_modules import parent_window_widget
from widget_modules.motor_stage_widget import motor_stage_fraction, motor_track_fraction


@pytest.mark.parametrize(
    ("absolute_steps", "expected_fraction"),
    [
        (ob_config.MOTOR_OUTER_POSITION, 0.0),
        ((ob_config.MOTOR_OUTER_POSITION + ob_config.MOTOR_BASE_POSITION) // 2, 0.5),
        (ob_config.MOTOR_BASE_POSITION, 1.0),
        (ob_config.MOTOR_OUTER_POSITION - 100, 0.0),
        (ob_config.MOTOR_BASE_POSITION + 100, 1.0),
    ],
)
def test_motor_stage_fraction_maps_and_clamps_position(absolute_steps, expected_fraction):
    assert motor_stage_fraction(absolute_steps) == pytest.approx(expected_fraction)


def test_motor_track_fraction_reserves_buffers_beyond_both_stops():
    overflow_start = ob_config.MOTOR_OUTER_POSITION - ob_config.MOTOR_OUTER_OVERFLOW_STEPS
    overflow_end = ob_config.MOTOR_BASE_POSITION + ob_config.MOTOR_BASE_OVERFLOW_STEPS
    track_length = overflow_end - overflow_start

    assert motor_track_fraction(overflow_start) == pytest.approx(0.0)
    assert motor_track_fraction(ob_config.MOTOR_OUTER_POSITION) == pytest.approx(
        ob_config.MOTOR_OUTER_OVERFLOW_STEPS
        / track_length
    )
    assert motor_track_fraction(ob_config.MOTOR_BASE_POSITION) == pytest.approx(
        (ob_config.MOTOR_BASE_POSITION - overflow_start) / track_length
    )
    assert motor_track_fraction(overflow_end) == pytest.approx(1.0)


def test_cad_viewer_loads_on_open_and_retries_after_failure(monkeypatch):
    callbacks = []
    original_button = ui.button

    def button(*args, **kwargs):
        element = original_button(*args, **kwargs)
        monkeypatch.setattr(element, "on_click", callbacks.append)
        return element

    attempts = []

    async def start_viewer(_func):
        attempts.append(True)
        if len(attempts) == 1:
            raise RuntimeError("startup failed")
        return "http://127.0.0.1:8766"

    monkeypatch.setattr(ui, "button", button)
    monkeypatch.setattr(parent_window_widget.run, "io_bound", start_viewer)
    with ui.column() as parent:
        indicator = parent_window_widget.create_motor_stage_with_cad_viewer()

    toggle = next(child for child in indicator.header.default_slot.children if child.tag == "q-btn")
    container = parent.default_slot.children[1]
    frame = container.default_slot.children[0].default_slot.children[0]
    error = container.default_slot.children[1]
    click = callbacks[0]

    assert not container.visible
    assert not attempts
    assert "src" not in frame._props

    asyncio.run(click())
    assert container.visible
    assert error.text == "CAD viewer unavailable"
    assert toggle._props["aria-expanded"] == "true"

    asyncio.run(click())
    assert not container.visible
    asyncio.run(click())
    assert frame._props["src"] == "http://127.0.0.1:8766/embedded"
    assert error.text == ""
    asyncio.run(click())
    asyncio.run(click())
    assert container.visible
    assert len(attempts) == 2


def test_cad_viewer_does_not_start_twice_while_loading(monkeypatch):
    callbacks = []
    original_button = ui.button

    def button(*args, **kwargs):
        element = original_button(*args, **kwargs)
        monkeypatch.setattr(element, "on_click", callbacks.append)
        return element

    attempts = []
    monkeypatch.setattr(ui, "button", button)
    with ui.column() as parent:
        parent_window_widget.create_motor_stage_with_cad_viewer()

    async def exercise():
        started = asyncio.Event()
        finish = asyncio.Event()

        async def start_viewer(_func):
            attempts.append(True)
            started.set()
            await finish.wait()
            return "http://127.0.0.1:8766"

        monkeypatch.setattr(parent_window_widget.run, "io_bound", start_viewer)
        click = callbacks[0]
        first_click = asyncio.create_task(click())
        await started.wait()
        await click()
        await click()
        finish.set()
        await first_click
        assert parent.default_slot.children[1].visible
        assert len(attempts) == 1

    asyncio.run(exercise())
