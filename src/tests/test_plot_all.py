from datetime import datetime, timedelta

import pytest

from analysis_modules.plot_all import (
    build_hk_motor_anchors,
    build_sci_temperature_series,
    discover_rs422_logs,
    interpolate_mode0_sci_times,
)


def test_discover_rs422_logs_recursively_expands_folders_and_deduplicates(tmp_path):
    root = tmp_path / "test_logs"
    nested = root / "session_a" / "subfolder"
    nested.mkdir(parents=True)
    first_log = nested / "RS422if_session_a.log"
    first_log.touch()
    second_log = root / "session_b" / "RS422if_session_b.LOG"
    second_log.parent.mkdir()
    second_log.touch()
    ignored_log = nested / "other.log"
    ignored_log.touch()

    result = discover_rs422_logs([root, first_log])

    assert result == [first_log, second_log]


def test_discover_rs422_logs_retains_directly_selected_nonstandard_log(tmp_path):
    selected_log = tmp_path / "custom_name.txt"
    selected_log.touch()

    assert discover_rs422_logs([selected_log]) == [selected_log]


def test_mode0_times_interpolate_from_hk_motor_positions():
    start = datetime(2026, 9, 24, 10, 0, 0)
    hk_packets = [
        type("HK", (), {"TIME": start, "OB_MOTOR_ABS_STEPS": 1000})(),
        type("HK", (), {"TIME": start + timedelta(seconds=10), "OB_MOTOR_ABS_STEPS": 1100})(),
    ]
    anchors = build_hk_motor_anchors(hk_packets, "rs422")

    result = interpolate_mode0_sci_times(
        [start + timedelta(seconds=5)],
        [1050],
        [0x00],
        ["rs422"],
        {"rs422": anchors},
    )

    assert result == [start + timedelta(seconds=5)]


def test_sci_temperatures_are_converted_and_keep_packet_timestamps():
    timestamp = datetime(2026, 9, 24, 10, 0, 0)
    packets = [{"timestamp": timestamp, "raw_fields": {"SWIR_TEMP": 6282}}]

    result = build_sci_temperature_series(packets)

    timestamps, values = result["SCI_SWIR"]
    assert timestamps == [timestamp]
    assert values[0] == pytest.approx(15.08, abs=0.02)
    assert result["SCI_HEATSINK"] == ([], [])


def test_mode0_interpolation_handles_reverse_motor_motion():
    start = datetime(2026, 9, 24, 10, 0, 0)
    anchors = [
        (start, 1100.0),
        (start + timedelta(seconds=10), 1000.0),
    ]

    result = interpolate_mode0_sci_times(
        [start + timedelta(seconds=5)],
        [1050],
        [0x00],
        ["rs422"],
        {"rs422": anchors},
    )

    assert result == [start + timedelta(seconds=5)]


def test_mode1_time_is_not_replaced_by_hk_interpolation():
    start = datetime(2026, 9, 24, 10, 0, 0)
    original = start + timedelta(seconds=2)
    anchors = [
        (start, 1000.0),
        (start + timedelta(seconds=10), 1100.0),
    ]

    result = interpolate_mode0_sci_times([original], [1020], [0x01], ["rs422"], {"rs422": anchors})

    assert result == [original]


def test_mode0_packet_ends_at_its_sat_timestamp():
    start = datetime(2026, 9, 24, 10, 0, 0)
    anchors = [
        (start, 1000.0),
        (start + timedelta(seconds=10), 1100.0),
    ]

    result = interpolate_mode0_sci_times(
        [start, start, start],
        [1000, 1050, 1100],
        [0x00, 0x00, 0x00],
        ["rs422", "rs422", "rs422"],
        {"rs422": anchors},
        [(0, 2, 1, start + timedelta(seconds=10), 0x00, "rs422")],
    )

    assert result == [start, start + timedelta(seconds=5), start + timedelta(seconds=10)]
