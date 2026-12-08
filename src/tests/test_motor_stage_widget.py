import pytest

from core_modules import ob_config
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
