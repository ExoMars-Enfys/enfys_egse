from datetime import datetime, timedelta
from io import StringIO
from types import SimpleNamespace

import matplotlib.dates as mdates
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
import pytest

import analysis_modules.plot_all as plot_all
from analysis_modules.plot_all import (
    ClickHandler,
    build_hk_motor_anchors,
    build_sci_temperature_series,
    discover_rs422_logs,
    interpolate_mode0_sci_times,
    _draw_all_axes,
    _format_shared_time_axis,
    _install_plot_only_save,
    _layout_plot_axes,
    _scaled_font_size,
)


def test_scaled_font_size_preserves_relative_plot_sizes(monkeypatch):
    monkeypatch.setattr(plot_all, "PLOT_FONT_SIZE", 14)
    assert _scaled_font_size(9) == pytest.approx(10.5)


def test_plot_layout_adds_font_scaled_spacing_and_height(monkeypatch):
    monkeypatch.setattr(plot_all, "PLOT_FONT_SIZE", 48)
    figure = Figure(figsize=(16, 21), dpi=72)
    FigureCanvasAgg(figure)
    axes = [figure.add_subplot(7, 1, index + 1) for index in range(7)]
    for ax in axes:
        ax.set_title("HK Parameter: OB_THERMAL_STATUS", fontsize=_scaled_font_size(13))
        ax.set_ylabel("Intensity", fontsize=48)
        ax.tick_params(axis="y", labelsize=48)
    _format_shared_time_axis(axes)
    axes[-1].tick_params(axis="x", labelsize=48)

    _layout_plot_axes(figure, axes)
    figure.canvas.draw()

    gap_inches = max(0.5, 48 * 3.5 / 72)
    min_panel_height = max(1.2, 48 * 4 / 72)
    bottom_margin = max(1.8, 48 * 8 / 72)
    required_height = (bottom_margin + 7 * min_panel_height + 6 * gap_inches) / 0.88
    assert figure.get_figheight() >= required_height
    renderer = figure.canvas.get_renderer()
    figure_bbox = figure.bbox
    for upper, lower in zip(axes, axes[1:]):
        gap = (upper.get_position().y0 - lower.get_position().y1) * figure.get_figheight()
        assert gap == pytest.approx(gap_inches)
        assert lower.title.get_window_extent(renderer).y1 <= upper.get_window_extent(renderer).y0
    visible_text = [
        *(ax.yaxis.label for ax in axes),
        *(label for ax in axes for label in ax.get_yticklabels()),
        axes[-1].xaxis.label,
        *axes[-1].get_xticklabels(),
    ]
    for text in visible_text:
        if text.get_visible():
            bbox = text.get_window_extent(renderer)
            assert bbox.x0 >= figure_bbox.x0
            assert bbox.y0 >= figure_bbox.y0
            assert bbox.x1 <= figure_bbox.x1
            assert bbox.y1 <= figure_bbox.y1


def test_shared_time_axis_labels_only_the_bottom_visible_panel():
    figure = Figure()
    FigureCanvasAgg(figure)
    upper_ax, lower_ax = figure.subplots(2, 1, sharex=True)

    _format_shared_time_axis([upper_ax, lower_ax])
    figure.canvas.draw()

    assert not any(label.get_visible() for label in upper_ax.get_xticklabels())
    assert any(label.get_visible() for label in lower_ax.get_xticklabels())
    assert upper_ax.get_xlabel() == ""
    assert lower_ax.get_xlabel() == "Time (HH:MM:SS)"


def test_saving_figure_omits_controls_but_keeps_title_and_restores_them():
    figure = Figure()
    FigureCanvasAgg(figure)
    plot_ax = figure.add_subplot(1, 1, 1)
    plot_ax.plot([0, 1], [1, 2], label="sample data")
    plot_ax.legend()
    figure.suptitle("Log plot title")
    button_ax = figure.add_axes((0.2, 0.92, 0.2, 0.04))
    button_ax.text(0.5, 0.5, "UI BUTTON", ha="center", va="center")
    _install_plot_only_save(figure, [button_ax])

    output = StringIO()
    figure.savefig(output, format="svg")

    assert "Log plot title" in output.getvalue()
    assert "sample data" in output.getvalue()
    assert "UI BUTTON" not in output.getvalue()
    assert button_ax.get_visible()


def test_sci_legends_include_each_selected_channel():
    timestamp = datetime(2026, 9, 24, 10, 0, 0)
    figure = Figure()
    FigureCanvasAgg(figure)
    axes = figure.subplots(7, 1)

    _draw_all_axes(
        *axes,
        fig=figure,
        hk_timestamps=[],
        temp_data={},
        sci_temp_data={},
        volt_data={},
        gaps=[],
        temp_jumps={},
        volt_jumps={},
        sci_datetimes=[timestamp, timestamp + timedelta(seconds=1)],
        sci_abs_steps=[100, 101],
        sci_sample_modes=[1, 1],
        swir_low=[10, 11],
        swir_med=[20, 21],
        swir_high=[30, 31],
        mwir_low=[40, 41],
        mwir_med=[50, 51],
        mwir_high=[60, 61],
        packet_boundaries=[
            (0, 0, 1, timestamp, 1),
            (1, 1, 2, timestamp + timedelta(seconds=1), 1),
        ],
    )

    for ax, labels in (
        (axes[5], ["SWIR_LOW", "SWIR_MED", "SWIR_HIGH"]),
        (axes[6], ["MWIR_LOW", "MWIR_MED", "MWIR_HIGH"]),
    ):
        assert [text.get_text() for text in ax.get_legend().get_texts()] == labels
        collections_by_channel = [ax.collections[index:index + 2] for index in range(0, 6, 2)]
        colors_by_channel = [
            [tuple(collection.get_facecolor()[0]) for collection in collections]
            for collections in collections_by_channel
        ]
        assert all(colors[0] == colors[1] for colors in colors_by_channel)
        assert len({colors[0] for colors in colors_by_channel}) == 3

        line_colors = [tuple(line.get_color()) for line in ax.lines]
        assert line_colors[0] == line_colors[1]
        assert line_colors[2] == line_colors[3]
        assert line_colors[4] == line_colors[5]


def test_psu_plots_include_samples_outside_housekeeping_range():
    start = datetime(2026, 9, 24, 10, 0, 0)
    times = [start + timedelta(seconds=offset) for offset in (-10, 0, 10, 20)]
    figure = Figure()
    FigureCanvasAgg(figure)
    axes = figure.subplots(7, 1, sharex=True)

    _draw_all_axes(
        *axes,
        fig=figure,
        hk_timestamps=times[1:3],
        temp_data={"OB_DIGITAL": [1, 2]},
        sci_temp_data={},
        volt_data={},
        gaps=[],
        temp_jumps={},
        volt_jumps={},
        sci_datetimes=[],
        sci_abs_steps=[],
        sci_sample_modes=[],
        swir_low=[],
        swir_med=[],
        swir_high=[],
        mwir_low=[],
        mwir_med=[],
        mwir_high=[],
        packet_boundaries=[],
        psu_data={
            "CH3": {"times": times, "i": [0.01, 0.02, 0.03, 0.04]},
            "CH4": {"times": times, "i": [0.05, 0.06, 0.07, 0.08]},
        },
        replay_overlay={
            "show_psu_ma": True,
            "psu_ma_series": (times, [90, 60, 70, 100]),
        },
    )
    figure.canvas.draw()

    for ax, expected_values in (
        (axes[3], [[10, 20, 30, 40]]),
        (axes[4], [[50, 60, 70, 80], [90, 60, 70, 100]]),
    ):
        for line, values in zip(ax.lines, expected_values, strict=True):
            assert list(line.get_xdata()) == times
            assert list(line.get_ydata()) == pytest.approx(values)
        x_min, x_max = ax.get_xlim()
        y_min, y_max = ax.get_ylim()
        assert x_min <= mdates.date2num(times[0])
        assert x_max >= mdates.date2num(times[-1])
        assert y_min <= min(map(min, expected_values))
        assert y_max >= max(map(max, expected_values))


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


def test_clicking_a_data_point_does_not_open_overlapping_error_popup():
    timestamp = datetime(2026, 9, 24, 10, 0, 0)
    x_value = mdates.date2num(timestamp)
    figure = Figure()
    FigureCanvasAgg(figure)
    ax = figure.subplots()
    ax.scatter([x_value], [42], label="SWIR_LOW")
    figure.canvas.draw()
    click_x, click_y = ax.transData.transform((x_value, 42))
    popup_calls = []
    handler = ClickHandler(
        [timestamp],
        [timestamp],
        "time",
        [1000],
        [42],
        [43],
        [44],
        [45],
        [46],
        [47],
        [(0, 0, 1, timestamp, 0x00)],
        ax,
        None,
        [(timestamp, ["test error"], [], [])],
        (ax,),
    )
    handler._show_error_popup = lambda *args: popup_calls.append(args)
    event = SimpleNamespace(
        button=1,
        inaxes=ax,
        x=click_x,
        y=click_y,
        xdata=x_value,
        ydata=42,
    )

    handler.on_click(event)

    assert handler.point_annotation is not None
    assert popup_calls == []


def test_clicking_away_from_data_point_still_opens_error_popup():
    timestamp = datetime(2026, 9, 24, 10, 0, 0)
    x_value = mdates.date2num(timestamp)
    figure = Figure()
    FigureCanvasAgg(figure)
    ax = figure.subplots()
    ax.scatter([x_value], [42], label="SWIR_LOW")
    figure.canvas.draw()
    click_x, _ = ax.transData.transform((x_value, 42))
    click_y = ax.bbox.y0 + ax.bbox.height * 0.9
    popup_calls = []
    handler = ClickHandler(
        [timestamp],
        [timestamp],
        "time",
        [1000],
        [42],
        [43],
        [44],
        [45],
        [46],
        [47],
        [(0, 0, 1, timestamp, 0x00)],
        ax,
        None,
        [(timestamp, ["test error"], [], [])],
        (ax,),
    )
    handler._show_error_popup = lambda *args: popup_calls.append(args)
    event = SimpleNamespace(
        button=1,
        inaxes=ax,
        x=click_x,
        y=click_y,
        xdata=x_value,
        ydata=43,
    )

    handler.on_click(event)

    assert popup_calls == [(timestamp, ["test error"], [], [])]
