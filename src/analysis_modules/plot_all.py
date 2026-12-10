#!/usr/bin/env python3
"""
Combined analysis: HK temperatures, HK voltages, SWIR, and MWIR
on a single shared datetime x-axis.  Zooming any subplot updates all others.
"""

import argparse
import csv
import ctypes
import os
import re
import sys
import tkinter as tk
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from tkinter import filedialog, messagebox

import bitstruct
import matplotlib as mpl
import numpy as np

try:
    mpl.use("TkAgg")
except Exception:
    # Fall back to default if TkAgg is not available in this environment
    pass
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.widgets import Button

sys.path.insert(0, str(Path(__file__).parent.parent))

from core_modules import tmstruct
from utility_modules import eb_packet_utility, hk_conversions
from utility_modules.eb_packet_utility import adu_to_temp, decode_eb_trps, eb_tec_adu_to_temp, parse_eb_hk
from utility_modules.psu_log_utility import load_psu_channel_samples

# Ensure Unicode characters (e.g. box-drawing) survive PowerShell piping
_reconfigure = getattr(sys.stdout, "reconfigure", None)
if callable(_reconfigure):
    _reconfigure(encoding="utf-8", errors="replace")

DEFAULT_LOG_DIRECTORY = Path.home()
RS422_TIME_OFFSET_HOURS = 1.0
_DATAPOINT_PICK_RADIUS_PX = 10
PLOT_FONT_SIZE = 15.0
PLOT_FIGURE_BASE_WIDTH = 16.0
PLOT_FIGURE_BASE_HEIGHT = 21.0


def _scaled_font_size(points):
    return PLOT_FONT_SIZE * points / 12.0


def _layout_plot_axes(fig, visible_axes):
    if not visible_axes:
        return

    font_size = max(PLOT_FONT_SIZE, 1.0)
    gap_inches = max(0.5, font_size * 3.5 / 72.0)
    min_panel_height = max(1.2, font_size * 4.0 / 72.0)
    bottom_margin_inches = max(1.8, font_size * 8.0 / 72.0)
    required_height = (
        bottom_margin_inches
        + len(visible_axes) * min_panel_height
        + (len(visible_axes) - 1) * gap_inches
    ) / 0.88
    left_margin_inches = max(1.28, font_size * 5.0 / 72.0)
    right_margin_inches = max(0.96, font_size * 2.5 / 72.0)
    min_panel_width = max(8.0, font_size * 18.0 / 72.0)
    figure_width = max(
        PLOT_FIGURE_BASE_WIDTH,
        left_margin_inches + right_margin_inches + min_panel_width,
    )
    figure_height = max(PLOT_FIGURE_BASE_HEIGHT, required_height)
    fig.set_size_inches(figure_width, figure_height, forward=True)

    layout_top = 0.88
    gap = gap_inches / figure_height
    layout_bottom = bottom_margin_inches / figure_height
    panel_height = (layout_top - layout_bottom - gap * (len(visible_axes) - 1)) / len(visible_axes)
    left = left_margin_inches / figure_width
    panel_width = 1.0 - left - right_margin_inches / figure_width
    y = layout_top - panel_height
    for ax in visible_axes:
        ax.set_position((left, y, panel_width, panel_height))
        y -= panel_height + gap


def _format_shared_time_axis(visible_axes):
    if not visible_axes:
        return

    for ax in visible_axes:
        ax.tick_params(axis="x", labelbottom=False)

    bottom_ax = visible_axes[-1]
    bottom_ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M:%S"))
    bottom_ax.xaxis.set_major_locator(mdates.AutoDateLocator())
    bottom_ax.tick_params(axis="x", labelbottom=True, labelrotation=45)
    bottom_ax.set_xlabel("Time (HH:MM:SS)")
    for label in bottom_ax.get_xticklabels():
        label.set_ha("right")


def _install_plot_only_save(fig, control_axes):
    original_savefig = fig.savefig

    def _savefig(*args, **kwargs):
        visibility = [ax.get_visible() for ax in control_axes]
        try:
            for ax in control_axes:
                ax.set_visible(False)
            return original_savefig(*args, **kwargs)
        finally:
            for ax, was_visible in zip(control_axes, visibility):
                ax.set_visible(was_visible)
            fig.canvas.draw_idle()

    fig.savefig = _savefig


def _parse_rs422_timestamp(line, offset):
    match = re.search(r"(\d{4})-(\d{2})-(\d{2})_(\d{2})-(\d{2})-(\d{2})", line)
    if not match:
        return None
    try:
        y, mo, d, h, mi, s = [int(v) for v in match.groups()]
        return datetime(y, mo, d, h, mi, s) + offset
    except Exception:
        return None


_NATIVE_LOG_SUFFIX_RE = re.compile(r"^(?P<prefix>.+)_(?P<kind>HK|SCI|PSU)\.(?:log|txt)$", re.IGNORECASE)
_NATIVE_TIMESTAMP_FORMATS = (
    "%Y-%m-%d %H:%M:%S.%f",
    "%Y-%m-%d %H:%M:%S,%f",
    "%Y-%m-%d %H:%M:%S",
)


def _parse_native_timestamp(text):
    for fmt in _NATIVE_TIMESTAMP_FORMATS:
        try:
            return datetime.strptime(text.strip(), fmt)
        except ValueError:
            continue
    return None


def _native_log_line_bytes(line):
    """Return ``(timestamp, payload_bytes)`` for native OB byte-log lines."""
    parts = line.strip().split(" - ", 1)
    if len(parts) != 2:
        return None, None
    timestamp = _parse_native_timestamp(parts[0])
    if timestamp is None:
        return None, None
    words = re.findall(r"\b(?:[0-9A-Fa-f]{4}|[0-9A-Fa-f]{2})\b", parts[1])
    if not words:
        return timestamp, None
    try:
        return timestamp, bytes.fromhex("".join(words))
    except ValueError:
        return timestamp, None


def _unpack_struct(raw_bytes, struct):
    fmt = "".join(field_fmt for _name, field_fmt in struct)
    names = [name for name, _field_fmt in struct]
    expected_bits = bitstruct.calcsize(fmt)
    expected_bytes = (expected_bits + 7) // 8
    if len(raw_bytes) != expected_bytes:
        return None
    try:
        return bitstruct.unpack_dict(fmt, names, raw_bytes)
    except Exception:
        return None


def _decode_native_flag_byte(value, struct):
    try:
        unpacked = bitstruct.unpack_dict(
            "".join(field_fmt for _name, field_fmt in struct),
            [name for name, _field_fmt in struct],
            bytes([int(value) & 0xFF]),
        )
        return SimpleNamespace(**unpacked)
    except Exception:
        return None


def _native_ob_adc12(raw):
    """Normalise native OB ADC values to a 12-bit ADU value."""
    try:
        value = int(raw)
    except (TypeError, ValueError):
        return None
    if 0 <= value <= 0x0FFF:
        return value
    if 0 <= value <= 0xFFFF:
        return (value >> 4) & 0x0FFF
    return None


def extract_ob_hk_packets(log_path):
    """Read the application's native ``*_HK.LOG`` format."""
    packets = []
    path = Path(log_path)
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except Exception as exc:
        print(f"Error reading OB HK log {path}: {exc}")
        return packets

    for line in lines:
        timestamp, raw_bytes = _native_log_line_bytes(line)
        if timestamp is None or raw_bytes is None:
            continue
        values = _unpack_struct(raw_bytes, tmstruct.hk)
        if values is None:
            continue

        hk = SimpleNamespace(**values)
        hk.TIME = timestamp
        hk.LOG_SOURCE = "OB"

        # Aliases used by the combined EB/OB plotting and error machinery.
        hk.OB_LAST_ERROR = int(getattr(hk, "ERROR_BYTE", 0))
        hk.OB_MOTOR_ERROR = int(getattr(hk, "ERROR_MTR", 0))
        hk.ERRORS = _decode_native_flag_byte(hk.OB_LAST_ERROR, tmstruct.error_struct)
        hk.MTR_ERRORS = _decode_native_flag_byte(hk.OB_MOTOR_ERROR, tmstruct.mtr_error_struct)

        packets.append(hk)

    return packets


def extract_ob_sci_packets(log_path):
    """Read native ``*_SCI.LOG`` packets into plot_all's common SCI representation."""
    packets = []
    path = Path(log_path)
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except Exception as exc:
        print(f"Error reading OB SCI log {path}: {exc}")
        return packets

    for line in lines:
        timestamp, raw_bytes = _native_log_line_bytes(line)
        if timestamp is None or raw_bytes is None:
            continue
        values = _unpack_struct(raw_bytes, tmstruct.sci)
        if values is None:
            continue
        try:
            series = {
                "abs_steps": [int(values["MTR_ABS_STEPS"])],
                "swir_low": [int(values["SWIR_LOW"])],
                "swir_med": [int(values["SWIR_MED"])],
                "swir_high": [int(values["SWIR_HIGH"])],
                "mwir_low": [int(values["MWIR_LOW"])],
                "mwir_med": [int(values["MWIR_MED"])],
                "mwir_high": [int(values["MWIR_HIGH"])],
            }
        except (KeyError, TypeError, ValueError):
            continue
        packets.append(
            {
                "timestamp": timestamp,
                "tm_type_id": None,
                "source_type": "ob",
                "series": series,
                # Keep the complete native SCI packet available for dynamic
                # parameter plotting (MOD_ID, offsets, temperatures, etc.).
                "raw_fields": dict(values),
            }
        )
    return packets


def discover_ob_log_sets(inputs):
    """Discover matching native HK/SCI/PSU files from selected files or folders.

    Selecting any one of ``<prefix>_HK.LOG``, ``<prefix>_SCI.LOG`` or
    ``<prefix>_PSU.log`` discovers the siblings with the same prefix.  Passing a
    directory discovers every session prefix beneath that directory.
    """
    groups = {}

    def add_file(candidate, required_prefix=None):
        candidate = Path(candidate)
        if not candidate.is_file():
            return
        match = _NATIVE_LOG_SUFFIX_RE.match(candidate.name)
        if match is None:
            return
        prefix = match.group("prefix")
        if required_prefix is not None and prefix.lower() != required_prefix.lower():
            return
        key = (candidate.parent.resolve(), prefix.lower())
        group = groups.setdefault(
            key, {"prefix": prefix, "directory": candidate.parent, "hk": None, "sci": None, "psu": None}
        )
        group[match.group("kind").lower()] = candidate

    for selected in inputs or []:
        selected = Path(selected)
        if selected.is_dir():
            for candidate in selected.rglob("*"):
                add_file(candidate)
            continue
        if not selected.exists():
            print(f"Warning: OB log path not found: {selected}")
            continue

        selected_match = _NATIVE_LOG_SUFFIX_RE.match(selected.name)
        if selected_match is None:
            # Allow selecting another file from the session (for example INFO);
            # discover native byte logs beside it rather than rejecting it.
            before = len(groups)
            for candidate in selected.parent.iterdir():
                add_file(candidate)
            if len(groups) == before:
                print(f"Warning: no native OB HK/SCI/PSU logs found beside: {selected}")
            continue
        prefix = selected_match.group("prefix")
        for candidate in selected.parent.iterdir():
            add_file(candidate, required_prefix=prefix)

    # ``main.py`` normally uses the same prefix for all three files, but a
    # custom -prefix can make PSU differ from the byte-log prefix.  If a
    # session directory contains exactly one candidate of a missing kind, use
    # it as a safe fallback.
    groups_by_dir = {}
    for group in groups.values():
        groups_by_dir.setdefault(Path(group["directory"]).resolve(), []).append(group)
    for directory, directory_groups in groups_by_dir.items():
        candidates = {kind: [] for kind in ("hk", "sci", "psu")}
        for candidate in Path(directory).iterdir():
            match = _NATIVE_LOG_SUFFIX_RE.match(candidate.name) if candidate.is_file() else None
            if match is not None:
                candidates[match.group("kind").lower()].append(candidate)
        for group in directory_groups:
            for kind in ("hk", "sci", "psu"):
                if group.get(kind) is None and len(candidates[kind]) == 1:
                    group[kind] = candidates[kind][0]

    # Selecting multiple sibling files can discover the same physical session
    # more than once when custom prefixes are in use.  Keep only unique file
    # combinations.
    unique = []
    seen = set()
    for group in sorted(groups.values(), key=lambda item: (str(item["directory"]), str(item["prefix"]))):
        signature = tuple(str(group.get(kind) or "") for kind in ("hk", "sci", "psu"))
        if signature in seen:
            continue
        seen.add(signature)
        unique.append(group)
    return unique


def discover_rs422_logs(inputs):
    """Expand selected folders into their RS422 logs, retaining directly selected files."""
    logs = []
    seen = set()
    for selected in inputs or []:
        selected = Path(selected)
        if selected.is_dir():
            candidates = [
                path
                for path in sorted(selected.rglob("*"))
                if path.is_file() and path.name.lower().startswith("rs422if_") and path.suffix.lower() == ".log"
            ]
            if not candidates:
                print(f"Warning: no RS422if_*.log files found in folder: {selected}")
        elif selected.is_file():
            candidates = (selected,)
        else:
            print(f"Warning: RS422 path not found: {selected}")
            continue

        for candidate in candidates:
            key = os.path.normcase(str(candidate.resolve()))
            if key not in seen:
                seen.add(key)
                logs.append(candidate)
    return logs


def _select_multiple_folders(initial_dir, owner_hwnd=0):
    """Open the native Windows folder picker with multi-select enabled."""
    if os.name != "nt":
        raise OSError("Selecting multiple folders requires the Windows folder picker.")

    from uuid import UUID

    class GUID(ctypes.Structure):
        _fields_ = [
            ("Data1", ctypes.c_ulong),
            ("Data2", ctypes.c_ushort),
            ("Data3", ctypes.c_ushort),
            ("Data4", ctypes.c_ubyte * 8),
        ]

        @classmethod
        def from_uuid(cls, value):
            raw = UUID(value).bytes_le
            return cls(
                int.from_bytes(raw[0:4], "little"),
                int.from_bytes(raw[4:6], "little"),
                int.from_bytes(raw[6:8], "little"),
                (ctypes.c_ubyte * 8).from_buffer_copy(raw[8:]),
            )

    def call_method(instance, index, *argtypes):
        vtable = ctypes.cast(instance, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
        function = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, *argtypes)(vtable[index])
        return function

    def check_hresult(result, operation):
        if result < 0:
            raise OSError(f"{operation} failed with HRESULT 0x{result & 0xFFFFFFFF:08X}")

    ole32 = ctypes.OleDLL("ole32")
    shell32 = ctypes.OleDLL("shell32")
    ole32.CoInitialize.argtypes = [ctypes.c_void_p]
    ole32.CoInitialize.restype = ctypes.c_long
    ole32.CoUninitialize.argtypes = []
    ole32.CoUninitialize.restype = None

    clsid_file_open_dialog = GUID.from_uuid("DC1C5A9C-E88A-4DDE-A5A1-60F82A20AEF7")
    iid_file_open_dialog = GUID.from_uuid("D57C7288-D4AD-4768-BE02-9D969532D960")
    iid_shell_item = GUID.from_uuid("43826D1E-E718-42EE-BC55-A1E261C37BFE")

    initialized = ole32.CoInitialize(None)
    changed_mode = ctypes.c_long(0x80010106).value
    if initialized < 0 and initialized != changed_mode:
        check_hresult(initialized, "COM initialization")
    uninitialize = initialized >= 0

    dialog = ctypes.c_void_p()
    initial_item = ctypes.c_void_p()
    results = ctypes.c_void_p()
    shell_items = []
    try:
        ole32.CoCreateInstance.argtypes = [
            ctypes.POINTER(GUID),
            ctypes.c_void_p,
            ctypes.c_ulong,
            ctypes.POINTER(GUID),
            ctypes.POINTER(ctypes.c_void_p),
        ]
        ole32.CoCreateInstance.restype = ctypes.c_long
        check_hresult(
            ole32.CoCreateInstance(
                ctypes.byref(clsid_file_open_dialog),
                None,
                1,
                ctypes.byref(iid_file_open_dialog),
                ctypes.byref(dialog),
            ),
            "Creating the folder picker",
        )

        get_options = call_method(dialog, 10, ctypes.POINTER(ctypes.c_ulong))
        options = ctypes.c_ulong()
        check_hresult(get_options(dialog, ctypes.byref(options)), "Reading folder picker options")
        set_options = call_method(dialog, 9, ctypes.c_ulong)
        flags = options.value | 0x20 | 0x40 | 0x200 | 0x800
        check_hresult(set_options(dialog, flags), "Enabling folder multi-select")

        set_title = call_method(dialog, 17, ctypes.c_wchar_p)
        check_hresult(set_title(dialog, "Select folders containing RS422 logs"), "Setting folder picker title")

        shell32.SHCreateItemFromParsingName.argtypes = [
            ctypes.c_wchar_p,
            ctypes.c_void_p,
            ctypes.POINTER(GUID),
            ctypes.POINTER(ctypes.c_void_p),
        ]
        shell32.SHCreateItemFromParsingName.restype = ctypes.c_long
        initial_path = Path(initial_dir)
        if initial_path.is_dir():
            check_hresult(
                shell32.SHCreateItemFromParsingName(
                    str(initial_path),
                    None,
                    ctypes.byref(iid_shell_item),
                    ctypes.byref(initial_item),
                ),
                "Opening the initial folder",
            )
            set_folder = call_method(dialog, 12, ctypes.c_void_p)
            check_hresult(set_folder(dialog, initial_item), "Setting the initial folder")

        show = call_method(dialog, 3, ctypes.c_void_p)
        result = show(dialog, owner_hwnd)
        if result == ctypes.c_long(0x800704C7).value:
            return []
        check_hresult(result, "Showing the folder picker")

        get_results = call_method(dialog, 27, ctypes.POINTER(ctypes.c_void_p))
        check_hresult(get_results(dialog, ctypes.byref(results)), "Reading selected folders")
        get_count = call_method(results, 7, ctypes.POINTER(ctypes.c_ulong))
        count = ctypes.c_ulong()
        check_hresult(get_count(results, ctypes.byref(count)), "Counting selected folders")

        get_item_at = call_method(results, 8, ctypes.c_ulong, ctypes.POINTER(ctypes.c_void_p))
        get_display_name = None
        folders = []
        for index in range(count.value):
            item = ctypes.c_void_p()
            check_hresult(get_item_at(results, index, ctypes.byref(item)), "Reading a selected folder")
            shell_items.append(item)
            if get_display_name is None:
                get_display_name = call_method(item, 5, ctypes.c_ulong, ctypes.POINTER(ctypes.c_void_p))
            display_name = ctypes.c_void_p()
            check_hresult(get_display_name(item, 0x80058000, ctypes.byref(display_name)), "Reading a folder path")
            try:
                folders.append(Path(ctypes.wstring_at(display_name.value)))
            finally:
                ole32.CoTaskMemFree.argtypes = [ctypes.c_void_p]
                ole32.CoTaskMemFree.restype = None
                ole32.CoTaskMemFree(display_name)
        return folders
    finally:
        release = ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)
        for item in shell_items:
            vtable = ctypes.cast(item, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
            release(vtable[2])(item)
        for instance in (results, initial_item, dialog):
            if instance:
                vtable = ctypes.cast(instance, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
                release(vtable[2])(instance)
        if uninitialize:
            ole32.CoUninitialize()


def merge_psu_arrays(psu_log_paths):
    """Merge one or more PSU logs into one chronologically sorted plot structure."""
    merged = {
        "CH3": {"times": [], "v": [], "i": []},
        "CH4": {"times": [], "v": [], "i": []},
    }
    for path in psu_log_paths:
        one = build_psu_arrays(path)
        for channel in ("CH3", "CH4"):
            merged[channel]["times"].extend(one[channel]["times"])
            merged[channel]["v"].extend(one[channel]["v"])
            merged[channel]["i"].extend(one[channel]["i"])

    for channel in ("CH3", "CH4"):
        rows = sorted(
            zip(merged[channel]["times"], merged[channel]["v"], merged[channel]["i"]),
            key=lambda row: row[0],
        )
        if rows:
            times, volts, currents = zip(*rows)
            merged[channel]["times"] = list(times)
            merged[channel]["v"] = list(volts)
            merged[channel]["i"] = list(currents)
    return merged


def build_psu_arrays(psu_log_path):
    """Load PSU CH3/CH4 voltage and current samples for plotting."""
    samples = load_psu_channel_samples(psu_log_path)
    data = {
        "CH3": {"times": [], "v": [], "i": []},
        "CH4": {"times": [], "v": [], "i": []},
    }
    for sample in samples:
        ts = sample.get("TIME")
        channels = sample.get("CHANNELS", {})
        if ts is None:
            continue
        for ch in ("CH3", "CH4"):
            vals = channels.get(ch, {})
            v = vals.get("V")
            i = vals.get("I")
            # Keep per-channel timing independent; skip rows where neither exists.
            if v is None and i is None:
                continue
            data[ch]["times"].append(ts)
            data[ch]["v"].append(float(v) if v is not None else np.nan)
            data[ch]["i"].append(float(i) if i is not None else np.nan)
    return data


# ── HK extraction ─────────────────────────────────────────────────────────────


def extract_hk_packets(log_path, rs422_offset=timedelta(hours=RS422_TIME_OFFSET_HOURS)):
    hk_packets = []
    try:
        with open(log_path, "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f]
    except Exception as e:
        print(f"Error reading log file: {e}")
        return hk_packets

    tm_indices = [i for i, line in enumerate(lines) if "Telemetry Data:" in line]
    if not tm_indices:
        print("No telemetry data found in log file")
        return hk_packets

    last_timestamp = None
    for tm_index in tm_indices:
        if tm_index + 1 >= len(lines):
            continue
        byte_string = lines[tm_index + 1]
        if not byte_string:
            continue
        try:
            byte_array = bytes(int(x, 16) for x in byte_string.split())
            tm_type_id = (byte_array[5] >> 2) & 0x3F
            if tm_type_id not in (0x1, 0x2):
                continue

            packet_timestamp = None
            for search_offset in range(max(0, tm_index - 5), tm_index):
                packet_timestamp = _parse_rs422_timestamp(lines[search_offset], rs422_offset)
                if packet_timestamp is not None:
                    last_timestamp = packet_timestamp
                    break

            if packet_timestamp is None and last_timestamp is not None:
                packet_timestamp = last_timestamp + timedelta(seconds=0.1)
                last_timestamp = packet_timestamp
            elif packet_timestamp is None:
                continue

            hk = parse_eb_hk(byte_array)
            hk.TIME = packet_timestamp
            hk_packets.append(hk)
        except Exception:
            continue

    return hk_packets


def _extract_temperatures(hk):
    temps = {}

    # OB thermistors can arrive either inside EB HK or in the native OB HK log.
    ob_fields = {
        "OB_DIGITAL": ("OB_DIGITAL_TRP", "DIGITAL_TRP"),
        "OB_DETECTOR": ("OB_DETECTOR_TRP", "DETEC_TRP"),
        "OB_MECHANISM": ("OB_MECHANISM_TRP", "MECH_TRP"),
        "OB_MOTOR": ("OB_MOTOR_TRP", "MOTOR_TRP"),
    }
    for output_name, (eb_field, native_field) in ob_fields.items():
        raw = getattr(hk, eb_field, None)
        if raw is None:
            raw = getattr(hk, native_field, None)
        if raw is None:
            continue
        # Both the EB-relayed and native OB TRP fields pack the 12-bit ADC
        # value into the upper bits of a 16-bit field.
        raw = _native_ob_adc12(raw)
        if raw is None:
            continue
        try:
            temps[output_name] = adu_to_temp(int(raw))
        except Exception:
            pass

    scalar_conversions = (
        ("EB_MCU", "EB_MCU_INTERNAL_TEMP", lambda raw: raw * 0.01637198 - 273.0),
        ("EB_PSU_BOARD", "EB_PSU_BOARD_TEMP", decode_eb_trps),
        ("EB_INTERNAL_TRP", "EB_INTERNAL_TRP_TEMP", decode_eb_trps),
        ("EB_PELTIER", "EB_PELTIER_TEMP", eb_tec_adu_to_temp),
    )
    for output_name, field_name, convert in scalar_conversions:
        raw = getattr(hk, field_name, None)
        if raw is None:
            continue
        try:
            temps[output_name] = float(convert(raw))
        except Exception:
            pass
    return temps


def _extract_voltages(hk):
    volts = {}
    eb_conversions = (
        ("EB_12V", "EB_MEAS_MAIN_12V", lambda raw: raw * 0.000400543),
        ("EB_NEG12V", "EB_MEAS_MAIN_NEG12V", lambda raw: abs(raw * -0.00038147)),
        ("EB_5V", "EB_MEAS_5V", lambda raw: raw * 0.000152829),
        ("EB_3V3", "EB_MEAS_3V3", lambda raw: raw * 0.0000763),
        ("EB_TEC_RAIL", "EB_MEAS_TEC_RAIL", lambda raw: raw * 0.0000763),
        # EB-relayed OB rail voltages pack the 12-bit ADU into the upper bits
        # of the 16-bit field, same as the native standalone OB HK log.
        ("OB_3V3", "OB_3V3_VOLTAGE", lambda raw: ((raw >> 4) * 2) / 1000.0),
        ("OB_1V5", "OB_1V5_VOLTAGE", lambda raw: (raw >> 4) / 1000.0),
    )
    for output_name, field_name, convert in eb_conversions:
        raw = getattr(hk, field_name, None)
        if raw is None:
            continue
        try:
            volts[output_name] = float(convert(raw))
        except Exception:
            pass

    # Native OB HK stores the two rail measurements as 12-bit ADC values.
    native_3v3 = _native_ob_adc12(getattr(hk, "HK_V_3V3", None))
    if native_3v3 is not None:
        volts["OB_3V3"] = native_3v3 * 4.05 / 4095.0 * 2.0
    native_1v5 = _native_ob_adc12(getattr(hk, "HK_V_1V5", None))
    if native_1v5 is not None:
        volts["OB_1V5"] = native_1v5 * 4.05 / 4095.0
    return volts


def build_hk_arrays(hk_packets):
    temp_keys = [
        "OB_DIGITAL",
        "OB_DETECTOR",
        "OB_MECHANISM",
        "OB_MOTOR",
        "EB_MCU",
        "EB_PSU_BOARD",
        "EB_INTERNAL_TRP",
        "EB_PELTIER",
    ]
    volt_keys = ["EB_12V", "EB_NEG12V", "EB_5V", "EB_3V3", "EB_TEC_RAIL", "OB_3V3", "OB_1V5"]
    temp_data = {k: [] for k in temp_keys}
    volt_data = {k: [] for k in volt_keys}
    timestamps = [hk.TIME for hk in hk_packets]
    TEMP_MIN = -65.0  # values below this are treated as invalid
    for hk in hk_packets:
        temps = _extract_temperatures(hk)
        volts = _extract_voltages(hk)
        for k in temp_keys:
            v = temps.get(k, np.nan)
            if not np.isnan(v) and v < TEMP_MIN:
                v = np.nan
            temp_data[k].append(v)
        for k in volt_keys:
            volt_data[k].append(volts.get(k, np.nan))
    return timestamps, temp_data, volt_data


SCI_TEMP_PLOT_SPECS = (
    ("SCI_SWIR", "SWIR_TEMP", "SCI SWIR", "o"),
    ("SCI_HEATSINK", "HT_SINK_TEMP", "SCI Heatsink", "s"),
    ("SCI_HEATSINK_START", "HEATSINK_START_TEMP", "SCI Heatsink Start", "^"),
    ("SCI_HEATSINK_END", "HEATSINK_END_TEMP", "SCI Heatsink End", "v"),
    ("SCI_SWIR_START", "SWIR_START_TEMP", "SCI SWIR Start", "D"),
    ("SCI_SWIR_END", "SWIR_END_TEMP", "SCI SWIR End", "P"),
    ("SCI_MWIR_START", "MWIR_START_TEMP", "SCI MWIR Start", "x"),
    ("SCI_MWIR_END", "MWIR_END_TEMP", "SCI MWIR End", "*"),
)


def build_sci_temperature_series(sci_packets):
    """Convert available SCI header temperatures into timestamped plot series."""
    result = {key: ([], []) for key, _field, _label, _marker in SCI_TEMP_PLOT_SPECS}
    for packet in sci_packets:
        timestamp = packet.get("timestamp")
        raw_fields = packet.get("raw_fields", {})
        if timestamp is None or not isinstance(raw_fields, dict):
            continue
        for key, field, _label, _marker in SCI_TEMP_PLOT_SPECS:
            raw = raw_fields.get(field)
            if raw is None:
                continue
            try:
                temperature = hk_conversions.sci_temperature_to_c(field, raw)
            except (TypeError, ValueError, ZeroDivisionError):
                continue
            if np.isfinite(temperature):
                result[key][0].append(timestamp)
                result[key][1].append(float(temperature))
    return result


def build_hk_motor_anchors(hk_packets, source_type):
    """Return time-ordered motor positions for one SCI source."""
    anchors = []
    for hk in hk_packets:
        is_native_ob = getattr(hk, "LOG_SOURCE", None) == "OB"
        if (source_type == "ob") != is_native_ob:
            continue
        timestamp = getattr(hk, "TIME", None)
        step_field = "MTR_ABS_STEPS" if source_type == "ob" else "OB_MOTOR_ABS_STEPS"
        steps = getattr(hk, step_field, None)
        if not isinstance(timestamp, datetime) or steps is None:
            continue
        try:
            anchors.append((timestamp, float(steps)))
        except (TypeError, ValueError):
            continue
    anchors.sort(key=lambda item: item[0])
    return anchors


def interpolate_mode0_sci_times(
    sci_datetimes,
    sci_abs_steps,
    sci_sample_modes,
    sci_sources,
    hk_anchors_by_source,
    packet_boundaries=None,
):
    """Assign Mode 0 sample times by walking backward from each packet timestamp."""
    if (
        len(sci_datetimes) != len(sci_abs_steps)
        or len(sci_datetimes) != len(sci_sample_modes)
        or len(sci_datetimes) != len(sci_sources)
    ):
        return list(sci_datetimes)
    result = list(sci_datetimes)
    boundaries = packet_boundaries or []
    for boundary in boundaries:
        start, end, _packet_num, packet_timestamp, packet_mode, source_type = boundary[:6]
        if packet_mode != 0x00 or not isinstance(packet_timestamp, datetime):
            continue
        if len(boundary) >= 8 and boundary[6] is not None and boundary[7] is not None:
            continue
        hk_motor_anchors = hk_anchors_by_source.get(source_type, [])
        if len(hk_motor_anchors) < 2:
            continue

        cursor_time = packet_timestamp
        result[end] = packet_timestamp
        for index in range(end - 1, start - 1, -1):
            sample_steps = float(sci_abs_steps[index])
            candidates = []
            for left, right in zip(hk_motor_anchors, hk_motor_anchors[1:]):
                left_time, left_steps = left
                right_time, right_steps = right
                if right_time > cursor_time or left_steps == right_steps:
                    continue
                low_steps = min(left_steps, right_steps)
                high_steps = max(left_steps, right_steps)
                if not low_steps <= sample_steps <= high_steps:
                    continue
                fraction = (sample_steps - left_steps) / (right_steps - left_steps)
                candidate_time = left_time + (right_time - left_time) * fraction
                if candidate_time <= cursor_time:
                    candidates.append(candidate_time)

            if candidates:
                cursor_time = max(candidates)
                result[index] = cursor_time

    return result


def list_numeric_hk_fields(hk_packets):
    """Return sorted HK field names that contain at least one numeric value."""
    names = set()
    for hk in hk_packets:
        for key, value in vars(hk).items():
            if isinstance(value, bool):
                continue
            if isinstance(value, (int, float, np.number)):
                names.add(key)
    return sorted(names)


def build_hk_field_series(hk_packets, field_name):
    """Build timestamp/value arrays for one HK field, coercing missing/non-numeric to NaN."""
    ts = []
    vals = []
    for hk in hk_packets:
        ts.append(hk.TIME)
        value = getattr(hk, field_name, np.nan)
        if isinstance(value, bool):
            vals.append(np.nan)
            continue
        try:
            vals.append(float(value))
        except Exception:
            vals.append(np.nan)
    return ts, vals


_SCI_SAMPLE_FIELDS = {
    "MTR_ABS_STEPS": "abs_steps",
    "SWIR_LOW": "swir_low",
    "SWIR_MED": "swir_med",
    "SWIR_HIGH": "swir_high",
    "MWIR_LOW": "mwir_low",
    "MWIR_MED": "mwir_med",
    "MWIR_HIGH": "mwir_high",
}


def list_numeric_sci_fields(sci_packets):
    """Return numeric SCI parameters available for dynamic plotting.

    The standard detector/motor sample fields are available for both RS422 and
    native OB science.  Native OB logs additionally expose every numeric field
    decoded from ``tmstruct.sci`` (offsets, status, temperatures, CRC, etc.).
    """
    names = set(_SCI_SAMPLE_FIELDS)
    have_science = False
    for packet in sci_packets:
        if not isinstance(packet, dict):
            continue
        series = packet.get("series")
        if isinstance(series, dict) and series:
            have_science = True
        raw_fields = packet.get("raw_fields")
        if not isinstance(raw_fields, dict):
            continue
        for key, value in raw_fields.items():
            if isinstance(value, bool):
                continue
            if isinstance(value, (int, float, np.number)):
                names.add(str(key))
    return sorted(names) if have_science else []


def build_sci_field_series(sci_packets, field_name, sci_datetimes=None):
    """Build timestamp/value arrays for one SCI parameter.

    Sample-level detector channels and motor steps are flattened across packets
    and use the same reconstructed sample timestamps as the main SCI plots.
    Other native OB SCI fields are packet-level values plotted at packet receive
    timestamps.
    """
    sample_key = _SCI_SAMPLE_FIELDS.get(field_name)
    if sample_key is not None:
        values = []
        for packet in sci_packets:
            series = packet.get("series") if isinstance(packet, dict) else None
            if not isinstance(series, dict):
                continue
            packet_values = series.get(sample_key, [])
            for value in packet_values:
                try:
                    values.append(float(value))
                except Exception:
                    values.append(np.nan)
        times = list(sci_datetimes or [])
        count = min(len(times), len(values))
        return times[:count], values[:count]

    times = []
    values = []
    for packet in sci_packets:
        if not isinstance(packet, dict):
            continue
        raw_fields = packet.get("raw_fields")
        if not isinstance(raw_fields, dict) or field_name not in raw_fields:
            continue
        timestamp = packet.get("timestamp")
        if not isinstance(timestamp, datetime):
            continue
        value = raw_fields.get(field_name)
        if isinstance(value, bool):
            continue
        try:
            numeric = float(value)
        except Exception:
            continue
        times.append(timestamp)
        values.append(numeric)
    return times, values


def _custom_field_key(source, field_name):
    return f"{str(source).upper()}::{field_name}"


def _split_custom_field_key(field_key):
    """Return (source, field) while keeping legacy unprefixed HK keys valid."""
    if field_key in ("__REPLAY_STATE__", "__REPLAY_MOVING__"):
        return "REPLAY", field_key
    text = str(field_key)
    if "::" in text:
        source, field_name = text.split("::", 1)
        if source.upper() in ("HK", "SCI"):
            return source.upper(), field_name
    return "HK", text


def _custom_field_label(field_key):
    source, field_name = _split_custom_field_key(field_key)
    if source == "REPLAY":
        return field_name
    return f"{source}: {field_name}"


# ── Acquisition window extraction ───────────────────────────────────────────

_ACQ_STATE = 0x08  # CURRENT_OPERATING_STATE value for Acquisition


def extract_acq_windows(hk_packets, gap_tolerance_s=30.0):
    """Return list of (start_dt, end_dt) covering periods where CURRENT_OPERATING_STATE == 0x08.

    Consecutive ACQUISITION HK packets separated by <= gap_tolerance_s are merged
    into a single window (accounts for the 10-s HK rate used during acquisition).
    """
    windows = []
    win_start = win_end = None
    for hk in hk_packets:
        is_acq = getattr(hk, "CURRENT_OPERATING_STATE", None) == _ACQ_STATE
        t = hk.TIME
        if is_acq:
            if win_start is None:
                win_start = win_end = t
            elif (t - win_end).total_seconds() <= gap_tolerance_s:
                win_end = t
            else:
                windows.append((win_start, win_end))
                win_start = win_end = t
        else:
            if win_start is not None:
                windows.append((win_start, win_end))
                win_start = win_end = None
    if win_start is not None:
        windows.append((win_start, win_end))
    return windows


def filter_sci_to_acq_windows(
    sci_datetimes, swir_low, swir_med, swir_high, mwir_low, mwir_med, mwir_high, acq_windows, margin_s=20.0
):
    """NaN-mask sci channel arrays for points that fall outside acquisition windows.

    A margin_s buffer is added around each window to account for HK reporting
    latency and the sci packet arriving slightly after acquisition ends.
    Returns masked copies of all six channel lists.
    """
    if not acq_windows or not sci_datetimes:
        return swir_low, swir_med, swir_high, mwir_low, mwir_med, mwir_high

    margin = timedelta(seconds=margin_s)
    channels = [list(swir_low), list(swir_med), list(swir_high), list(mwir_low), list(mwir_med), list(mwir_high)]
    for i, dt in enumerate(sci_datetimes):
        in_window = any((s - margin) <= dt <= (e + margin) for s, e in acq_windows)
        if not in_window:
            for ch in channels:
                ch[i] = np.nan
    return tuple(channels)


# ── set_acq_configs TC parsing ───────────────────────────────────────────────

# TC identification: SET_ACQ_CONFIGS has payload-length field == 0x16 (22 bytes).
# Byte layout (0-indexed, big-endian u16s):
#   [8]       = 0x16 (payload length)
#   [9]       = Mode     (u8)  0=spectrum, 1=fixed-point
#   [13-14]   = SampleTime (u16 BE)  unit = 1 ms  (0x00FA = 250 = 250 ms)
#   [15-16]   = Duration   (u16 BE)
_SET_ACQ_PAYLOAD_LEN = 0x16
_SAMPLE_TIME_UNIT_MS = 1  # 1 unit = 1 ms


def extract_acq_configs_tcs(log_path, rs422_offset=timedelta(hours=RS422_TIME_OFFSET_HOURS)):
    """Parse all set_acq_configs TCs from the RS422 log.

    Returns a list of dicts (sorted by timestamp):
        {"timestamp": datetime, "mode": int, "sample_time_raw": int,
         "duration_raw": int, "spacing_ms": float}
    """
    result = []
    with open(log_path, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f]

    last_timestamp = None
    for i, line in enumerate(lines):
        maybe_ts = _parse_rs422_timestamp(line, rs422_offset)
        if maybe_ts is not None:
            last_timestamp = maybe_ts

        if line != "Telecommand:" or i + 1 >= len(lines):
            continue

        byte_string = lines[i + 1]
        try:
            ba = bytes(int(x, 16) for x in byte_string.split())
        except ValueError:
            continue

        if len(ba) < 17 or ba[8] != _SET_ACQ_PAYLOAD_LEN:
            continue

        mode = ba[9]
        if mode not in (0x00, 0x01):
            continue

        sample_time_raw = (ba[13] << 8) | ba[14]  # u16 BE
        duration_raw = (ba[15] << 8) | ba[16]  # u16 BE

        # Timestamp: may appear right after the byte line
        ts = last_timestamp
        if i + 2 < len(lines):
            maybe_ts2 = _parse_rs422_timestamp(lines[i + 2], rs422_offset)
            if maybe_ts2 is not None:
                ts = maybe_ts2
                last_timestamp = ts

        if ts is None:
            continue

        spacing_ms = sample_time_raw * _SAMPLE_TIME_UNIT_MS if sample_time_raw > 0 else 0.0
        result.append(
            {
                "timestamp": ts,
                "mode": mode,
                "sample_time_raw": sample_time_raw,
                "duration_raw": duration_raw,
                "spacing_ms": spacing_ms,
            }
        )

    return result


def _find_preceding_acq_config(sci_timestamp, acq_configs_list):
    """Return the most recent set_acq_configs TC that precedes *sci_timestamp*, or None."""
    best = None
    for cfg in acq_configs_list:
        if cfg["timestamp"] <= sci_timestamp:
            if best is None or cfg["timestamp"] > best["timestamp"]:
                best = cfg
    return best


# ── Science extraction ────────────────────────────────────────────────────────


def _decode_sci_packet(byte_array, tm_type_id):
    try:
        if tm_type_id == 0x4:
            sci_pkt = eb_packet_utility.decode_dump_data(byte_array)
        elif tm_type_id == 0x5:
            sci_pkt = eb_packet_utility.decode_cscience_data(byte_array)
        elif tm_type_id == 0x6:
            sci_pkt = eb_packet_utility.decode_ncscience_data(byte_array)
        else:
            return None
        return eb_packet_utility.merge_sci_data_packet(sci_pkt)
    except Exception:
        return None


def _extract_sci_series(sci_data):
    sci_points = getattr(sci_data, "SCI_POINTS", None)
    if sci_points:
        abs_steps, swir_low, swir_med, swir_high = [], [], [], []
        mwir_low, mwir_med, mwir_high = [], [], []
        for pt in sci_points:
            abs_steps.append(int(pt.ABS_STEPS))
            swir_high.append(int(pt.SWIR_HIGH))
            swir_med.append(int(pt.SWIR_MED))
            swir_low.append(int(pt.SWIR_LOW))
            mwir_high.append(int(pt.MWIR_HIGH))
            mwir_med.append(int(pt.MWIR_MED))
            mwir_low.append(int(pt.MWIR_LOW))
        return {
            "abs_steps": abs_steps,
            "swir_low": swir_low,
            "swir_med": swir_med,
            "swir_high": swir_high,
            "mwir_low": mwir_low,
            "mwir_med": mwir_med,
            "mwir_high": mwir_high,
        }
    if not hasattr(sci_data, "ABS_STEPS"):
        return None
    return {
        "abs_steps": [int(sci_data.ABS_STEPS)],
        "swir_low": [int(sci_data.SWIR_LOW)],
        "swir_med": [int(sci_data.SWIR_MED)],
        "swir_high": [int(sci_data.SWIR_HIGH)],
        "mwir_low": [int(sci_data.MWIR_LOW)],
        "mwir_med": [int(sci_data.MWIR_MED)],
        "mwir_high": [int(sci_data.MWIR_HIGH)],
    }


def extract_sci_packets(log_path, rs422_offset=timedelta(hours=RS422_TIME_OFFSET_HOURS)):
    with open(log_path, "r", encoding="utf-8") as f:
        all_lines = [line.strip() for line in f]

    sci_packets = []
    last_timestamp = None
    for i, line in enumerate(all_lines):
        maybe_ts = _parse_rs422_timestamp(line, rs422_offset)
        if maybe_ts is not None:
            last_timestamp = maybe_ts
        if line.startswith("Telemetry Data:") and i + 1 < len(all_lines):
            byte_string = all_lines[i + 1]
            if not byte_string:
                continue
            try:
                byte_array = bytes(int(x, 16) for x in byte_string.split())
            except ValueError:
                continue
            if len(byte_array) < 6:
                continue
            tm_type_id = (byte_array[5] >> 2) & 0x3F
            if tm_type_id not in (0x4, 0x5, 0x6):
                continue
            sci_data = _decode_sci_packet(byte_array, tm_type_id)
            if sci_data is None:
                continue
            series = _extract_sci_series(sci_data)
            if series is None:
                continue
            sci_packets.append(
                {
                    "timestamp": last_timestamp,
                    "tm_type_id": tm_type_id,
                    "source_type": "rs422",
                    "series": series,
                    "start_elapsed_s": (
                        float(getattr(sci_data, "START_TIME_S")) + float(getattr(sci_data, "START_TIME_MS", 0)) / 1000.0
                        if hasattr(sci_data, "START_TIME_S")
                        else None
                    ),
                    "end_elapsed_s": (
                        float(getattr(sci_data, "END_TIME_S")) + float(getattr(sci_data, "END_TIME_MS", 0)) / 1000.0
                        if hasattr(sci_data, "END_TIME_S")
                        else None
                    ),
                    "header_mode": getattr(sci_data, "ACQUISITION_MODE", None),
                    "raw_fields": {
                        field: getattr(sci_data, field)
                        for field in hk_conversions.SCI_TEMPERATURE_FIELDS
                        if hasattr(sci_data, field)
                    },
                }
            )

    return sci_packets


def build_sci_arrays(sci_packets, acq_configs_list=None):
    """Build combined sci arrays using real datetime objects for the x-axis.

    If *acq_configs_list* is provided, the sample spacing for each packet is
    derived from the most recent preceding set_acq_configs TC:
      - Mode 1 (fixed-point): spacing = sample_time_raw * 10 ms
      - Mode 0 (spectrum) or no TC found: derive from adjacent packet timestamps
        or fall back to 260 ms.
    """
    sci_datetimes = []
    sci_abs_steps = []
    swir_low, swir_med, swir_high = [], [], []
    mwir_low, mwir_med, mwir_high = [], [], []
    packet_boundaries = []
    packet_modes = []
    sci_sample_modes = []
    sci_sample_sources = []
    if acq_configs_list is None:
        acq_configs_list = []

    for packet_idx, packet in enumerate(sci_packets):
        packet_num = packet_idx + 1
        packet_timestamp = packet["timestamp"]
        series = packet["series"]
        num_points = len(series["abs_steps"])
        if packet.get("source_type") == "ob":
            packet_type = "OB SCI"
        else:
            packet_type = ["dump", "critical", "noncritical"][[0x4, 0x5, 0x6].index(packet["tm_type_id"])]

        # Determine spacing from set_acq_configs if available
        spacing_source = "estimated"
        cfg = (
            _find_preceding_acq_config(packet_timestamp, acq_configs_list)
            if acq_configs_list and packet.get("source_type") != "ob" and packet_timestamp is not None
            else None
        )

        # Native OB SCI logs do not include the RS422 set_acq_configs TC. Each
        # packet still carries its motor position, so treat them as spectrum
        # samples for the axis decision unless an explicit config exists.
        packet_mode = cfg["mode"] if cfg is not None else (0x00 if packet.get("source_type") == "ob" else None)
        if packet.get("header_mode") in (0x00, 0x01):
            packet_mode = packet["header_mode"]
        packet_modes.append(packet_mode)

        start_elapsed_s = packet.get("start_elapsed_s")
        end_elapsed_s = packet.get("end_elapsed_s")
        has_elapsed_bounds = (
            packet_timestamp is not None
            and isinstance(start_elapsed_s, (int, float))
            and isinstance(end_elapsed_s, (int, float))
            and end_elapsed_s >= start_elapsed_s
        )
        if has_elapsed_bounds:
            spacing_ms = ((end_elapsed_s - start_elapsed_s) * 1000.0) / (num_points - 1) if num_points > 1 else 0.0
            spacing_source = "SCI packet START_TIME/END_TIME"
        elif cfg is not None and cfg["mode"] == 0x01 and cfg["spacing_ms"] > 0:
            spacing_ms = cfg["spacing_ms"]
            spacing_source = f"Mode=1 set_acq_configs (sample_time={cfg['sample_time_raw']} × {_SAMPLE_TIME_UNIT_MS}ms)"
        elif cfg is not None and cfg["mode"] == 0x00:
            # Spectrum scan: derive from timestamps (motor-position-based spacing)
            if packet_idx > 0:
                prev_ts = sci_packets[packet_idx - 1]["timestamp"]
                time_diff = (packet_timestamp - prev_ts).total_seconds()
                spacing_ms = (time_diff * 1000) / (num_points - 1) if num_points > 1 else 260
            else:
                spacing_ms = 260
            spacing_source = "Mode=0 spectrum (estimated from timestamps)"
        elif packet_idx > 0:
            prev_ts = sci_packets[packet_idx - 1]["timestamp"]
            time_diff = (packet_timestamp - prev_ts).total_seconds()
            spacing_ms = (time_diff * 1000) / (num_points - 1) if num_points > 1 else 260
        else:
            spacing_ms = 260

        mode_label = f"Mode={cfg['mode']}" if cfg is not None else "Mode=?"
        print(
            f"  Packet {packet_num}/{len(sci_packets)}: {num_points} points, "
            f"timestamp: {packet_timestamp}, type: {packet_type}, {mode_label}, "
            f"spacing: {spacing_ms:.1f}ms ({spacing_source})"
        )

        start_idx = len(sci_datetimes)
        swir_low.extend(series["swir_low"])
        swir_med.extend(series["swir_med"])
        swir_high.extend(series["swir_high"])
        mwir_low.extend(series["mwir_low"])
        mwir_med.extend(series["mwir_med"])
        mwir_high.extend(series["mwir_high"])
        sci_abs_steps.extend(series["abs_steps"])
        sci_sample_modes.extend([packet_mode] * num_points)
        sci_sample_sources.extend([packet.get("source_type", "rs422")] * num_points)

        for i in range(num_points):
            if has_elapsed_bounds:
                elapsed_s = start_elapsed_s + (end_elapsed_s - start_elapsed_s) * i / max(num_points - 1, 1)
                sci_datetimes.append(packet_timestamp - timedelta(seconds=end_elapsed_s - elapsed_s))
            else:
                offset_ms = (num_points - 1 - i) * spacing_ms
                sci_datetimes.append(packet_timestamp - timedelta(milliseconds=offset_ms))

        end_idx = len(sci_datetimes) - 1
        packet_boundaries.append(
            (
                start_idx,
                end_idx,
                packet_num,
                packet_timestamp,
                packet_mode,
                packet.get("source_type", "rs422"),
                start_elapsed_s,
                end_elapsed_s,
            )
        )

    unique_modes = {mode for mode in packet_modes if mode in (0x00, 0x01)}
    sci_axis_mode = "abs_steps" if unique_modes == {0x00} else "time"
    if unique_modes == {0x00, 0x01}:
        print("Mixed SCI acquisition modes detected; using time baseline for combined SWIR/MWIR plots.")

    return (
        sci_datetimes,
        sci_abs_steps,
        sci_sample_modes,
        sci_sample_sources,
        sci_axis_mode,
        swir_low,
        swir_med,
        swir_high,
        mwir_low,
        mwir_med,
        mwir_high,
        packet_boundaries,
    )


# ── Click handler ─────────────────────────────────────────────────────────────


class ClickHandler:
    def __init__(
        self,
        sci_datetimes,
        sci_plot_x,
        sci_axis_mode,
        sci_abs_steps,
        swir_low,
        swir_med,
        swir_high,
        mwir_low,
        mwir_med,
        mwir_high,
        packet_boundaries,
        ax_swir,
        ax_mwir,
        error_events,
        click_axes,
    ):
        self.sci_datetimes = list(sci_datetimes)
        self.sci_axis_mode = sci_axis_mode
        self.sci_abs_steps = np.array(sci_abs_steps, dtype=float)
        if sci_axis_mode == "abs_steps":
            self.sci_x = np.array(sci_plot_x, dtype=float)
        else:
            self.sci_x = mdates.date2num(sci_plot_x)
        self.swir_low = np.array(swir_low)
        self.swir_med = np.array(swir_med)
        self.swir_high = np.array(swir_high)
        self.mwir_low = np.array(mwir_low)
        self.mwir_med = np.array(mwir_med)
        self.mwir_high = np.array(mwir_high)
        self.packet_boundaries = packet_boundaries
        self.ax_swir = ax_swir
        self.ax_mwir = ax_mwir
        self.error_events = list(error_events or [])
        self.click_axes = tuple(click_axes or ())
        self.point_annotation = None
        self._last_mouse_event = None

    @staticmethod
    def _format_x_value(ax, raw_x, numeric_x):
        """Return an exact, readable x value for numeric and datetime axes."""
        if isinstance(raw_x, datetime):
            return raw_x.strftime("%Y-%m-%d %H:%M:%S.%f")
        if isinstance(raw_x, np.datetime64):
            return np.datetime_as_string(raw_x, unit="us").replace("T", " ")

        formatter = ax.xaxis.get_major_formatter()
        date_formatters = tuple(
            cls
            for cls in (
                getattr(mdates, "DateFormatter", None),
                getattr(mdates, "AutoDateFormatter", None),
                getattr(mdates, "ConciseDateFormatter", None),
            )
            if cls is not None
        )
        if date_formatters and isinstance(formatter, date_formatters):
            dt = mdates.num2date(float(numeric_x))
            return dt.strftime("%Y-%m-%d %H:%M:%S.%f")
        return f"{float(numeric_x):.12g}"

    def _show_nearest_datapoint(self, event):
        """Annotate the nearest actual plotted sample in the clicked axes."""
        ax = event.inaxes
        if ax not in self.click_axes or event.x is None or event.y is None:
            return False

        best = None

        # Regular Line2D traces (temperature, voltage, errors, PSU and custom HK).
        for line in ax.lines:
            label = line.get_label()
            if not line.get_visible() or not label or label.startswith("_") or label == "Error":
                continue
            raw_x = np.atleast_1d(np.asarray(line.get_xdata(orig=True)))
            numeric_x = np.atleast_1d(np.asarray(line.get_xdata(orig=False), dtype=float))
            try:
                numeric_y = np.atleast_1d(np.asarray(line.get_ydata(orig=False), dtype=float))
            except (TypeError, ValueError):
                continue
            if numeric_x.ndim == 0:
                numeric_x = numeric_x.reshape(1)
            if numeric_y.ndim == 0:
                numeric_y = numeric_y.reshape(1)
            count = min(len(numeric_x), len(numeric_y))
            if count == 0:
                continue
            points = np.column_stack((numeric_x[:count], numeric_y[:count]))
            finite = np.isfinite(points).all(axis=1)
            if not np.any(finite):
                continue
            indices = np.flatnonzero(finite)
            display = ax.transData.transform(points[finite])
            distances = np.hypot(display[:, 0] - event.x, display[:, 1] - event.y)
            local = int(np.argmin(distances))
            idx = int(indices[local])
            candidate = (float(distances[local]), label, raw_x[idx], points[idx, 0], points[idx, 1])
            if best is None or candidate[0] < best[0]:
                best = candidate

        # Scatter traces (notably SWIR/MWIR).
        for collection in ax.collections:
            label = collection.get_label()
            if not collection.get_visible() or not label or label.startswith("_"):
                continue
            offsets = np.asarray(collection.get_offsets(), dtype=float)
            if offsets.ndim != 2 or offsets.shape[0] == 0 or offsets.shape[1] < 2:
                continue
            points = offsets[:, :2]
            finite = np.isfinite(points).all(axis=1)
            if not np.any(finite):
                continue
            indices = np.flatnonzero(finite)
            display = ax.transData.transform(points[finite])
            distances = np.hypot(display[:, 0] - event.x, display[:, 1] - event.y)
            local = int(np.argmin(distances))
            idx = int(indices[local])
            candidate = (float(distances[local]), label, points[idx, 0], points[idx, 0], points[idx, 1])
            if best is None or candidate[0] < best[0]:
                best = candidate

        if best is None:
            return False

        distance, label, raw_x, numeric_x, numeric_y = best
        if distance > _DATAPOINT_PICK_RADIUS_PX:
            return False

        if self.point_annotation is not None:
            try:
                self.point_annotation.remove()
            except Exception:
                pass

        x_text = self._format_x_value(ax, raw_x, numeric_x)
        y_text = f"{float(numeric_y):.12g}"
        self.point_annotation = ax.annotate(
            f"{label}\nX: {x_text}\nY: {y_text}",
            xy=(numeric_x, numeric_y),
            xytext=(14, 14),
            textcoords="offset points",
            fontsize=_scaled_font_size(9),
            bbox={"boxstyle": "round,pad=0.35", "facecolor": "white", "edgecolor": "#333333", "alpha": 0.95},
            arrowprops={"arrowstyle": "->", "color": "#333333"},
            zorder=20,
        )
        ax.figure.canvas.draw_idle()
        print(f"{label}: X={x_text}, Y={y_text}")
        return True

    def _show_error_popup(self, ts, eb, ob, mtr):
        title = f"Error details @ {ts.strftime('%Y-%m-%d %H:%M:%S')}"
        lines = [
            f"Timestamp: {ts.strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "EB Error Flags:",
            "  " + (", ".join(eb) if eb else "none"),
            "",
            "OB Errors:",
            "  " + (", ".join(ob) if ob else "none"),
            "",
            "Motor Errors:",
            "  " + (", ".join(mtr) if mtr else "none"),
        ]
        message = "\n".join(lines)
        try:
            messagebox.showinfo(title, message)
        except Exception:
            # Fallback if GUI popup is unavailable.
            print(f"\n[{title}]\n{message}")

    def _try_error_popup(self, event):
        if event.inaxes not in self.click_axes or event.xdata is None or not self.error_events:
            return False

        error_times_num = np.array([mdates.date2num(ts) for ts, _eb, _ob, _mtr in self.error_events], dtype=float)
        idx = int(np.argmin(np.abs(error_times_num - event.xdata)))
        xlim = event.inaxes.get_xlim()
        span_days = max(abs(xlim[1] - xlim[0]), 1e-12)
        tolerance_days = max(0.3 / 86400.0, span_days * 0.005)
        if abs(error_times_num[idx] - event.xdata) > tolerance_days:
            return False

        ts, eb, ob, mtr = self.error_events[idx]
        self._show_error_popup(ts, eb, ob, mtr)
        return True

    def _handle_datapoint_click(self, event):
        # A pick_event and button_press_event from one physical click share the
        # same MouseEvent.  Handle it only once so the dialog is not duplicated.
        if event is self._last_mouse_event:
            return
        self._last_mouse_event = event

        if self._show_nearest_datapoint(event):
            return

        if self._try_error_popup(event):
            return

        if event.inaxes not in (self.ax_swir, self.ax_mwir) or event.xdata is None:
            return
        if len(self.sci_x) == 0:
            return

        idx = int(np.argmin(np.abs(self.sci_x - event.xdata)))
        click_y = event.ydata

        # Which packet?
        packet_info = "Unknown packet"
        for boundary in self.packet_boundaries:
            start_idx, end_idx, packet_num, ts, _packet_mode = boundary[:5]
            if start_idx <= idx <= end_idx:
                packet_info = f"Packet {packet_num} (received {ts})"
                break

        # Which channel?
        if event.inaxes is self.ax_swir:
            dists = [
                abs(self.swir_low[idx] - click_y),
                abs(self.swir_med[idx] - click_y),
                abs(self.swir_high[idx] - click_y),
            ]
            names = ["SWIR_LOW", "SWIR_MED", "SWIR_HIGH"]
            vals = [self.swir_low[idx], self.swir_med[idx], self.swir_high[idx]]
        else:
            dists = [
                abs(self.mwir_low[idx] - click_y),
                abs(self.mwir_med[idx] - click_y),
                abs(self.mwir_high[idx] - click_y),
            ]
            names = ["MWIR_LOW", "MWIR_MED", "MWIR_HIGH"]
            vals = [self.mwir_low[idx], self.mwir_med[idx], self.mwir_high[idx]]

        best = int(np.argmin(dists))
        ts_str = self.sci_datetimes[idx].strftime("%H:%M:%S.%f")[:-3]
        axis_str = (
            f"ABS_STEPS: {int(self.sci_abs_steps[idx])}"
            if self.sci_axis_mode == "abs_steps"
            else f"Time:      {ts_str}"
        )

        print(f"\n{'=' * 60}")
        print(f"  {packet_info}")
        if self.sci_axis_mode == "abs_steps":
            print(f"  Time:      {ts_str}")
            print(f"  {axis_str}")
        else:
            print(f"  {axis_str}")
        print(f"  Channel:   {names[best]}")
        print(f"  Intensity: {int(vals[best])}")
        print(f"{'=' * 60}")

    def on_click(self, event):
        if getattr(event, "button", None) == 1:
            self._handle_datapoint_click(event)

    def on_pick(self, event):
        mouse_event = getattr(event, "mouseevent", None)
        if mouse_event is not None and getattr(mouse_event, "button", None) == 1:
            self._handle_datapoint_click(mouse_event)


# ── HK anomaly detection ─────────────────────────────────────────────────────

# Channels whose large swings are driven by intentional TEC on/off transitions
# and should not be flagged as temperature anomalies.
_TEMP_JUMP_EXCLUDE = {"EB_PELTIER"}

# Fields to skip when reporting error states (padding/unused bits)
_ERROR_FLAGS_SKIP = {"RESERVED"}
_OB_ERROR_SKIP = {"UNUSED1", "UNUSED2"}
_MTR_ERROR_SKIP = {"UNUSED"}


def detect_error_states(hk_packets):
    """Detect transitions in EB error flags, OB errors, and motor errors.

    Returns a list of (timestamp, eb_flags, ob_errors, mtr_errors) tuples,
    one entry per state change.  Each *_flags/*_errors is a sorted list of
    flag names whose value is 1.  An entry with all-empty lists means all
    errors cleared.
    """
    events = []
    prev_eb = frozenset()
    prev_ob = frozenset()
    prev_mtr = frozenset()

    for hk in hk_packets:
        eb_ns = getattr(hk, "ERROR_FLAGS_BITS", None)
        ob_ns = getattr(hk, "ERRORS", None)
        mtr_ns = getattr(hk, "MTR_ERRORS", None)

        eb = (
            frozenset(k for k, v in vars(eb_ns).items() if v == 1 and k not in _ERROR_FLAGS_SKIP)
            if eb_ns is not None
            else frozenset()
        )

        ob = (
            frozenset(k for k, v in vars(ob_ns).items() if v == 1 and k not in _OB_ERROR_SKIP)
            if ob_ns is not None
            else frozenset()
        )

        mtr = (
            frozenset(k for k, v in vars(mtr_ns).items() if v == 1 and k not in _MTR_ERROR_SKIP)
            if mtr_ns is not None
            else frozenset()
        )

        if eb != prev_eb or ob != prev_ob or mtr != prev_mtr:
            events.append((hk.TIME, sorted(eb), sorted(ob), sorted(mtr)))
            prev_eb, prev_ob, prev_mtr = eb, ob, mtr

    return events


def _print_error_states_section(events):
    any_set = [e for e in events if e[1] or e[2] or e[3]]
    if not any_set:
        print("  (none)")
        return
    for ts, eb, ob, mtr in events:
        parts = []
        if eb:
            parts.append(f"ERROR_FLAGS: {', '.join(eb)}")
        if ob:
            parts.append(f"OB_ERRORS: {', '.join(ob)}")
        if mtr:
            parts.append(f"MTR_ERRORS: {', '.join(mtr)}")
        if parts:
            print(f"  {ts.strftime('%H:%M:%S')}  {' | '.join(parts)}")
        else:
            print(f"  {ts.strftime('%H:%M:%S')}  → all errors cleared")


# Threshold levels to check, ordered most-strict → least-strict.
# Plot colours: 0.05 → red, 0.025 → orange.
_JUMP_FRACS = (0.05, 0.025)
_JUMP_COLOURS = {0.05: ("red", 60), 0.025: ("darkorange", 35)}


def detect_hk_anomalies(
    hk_timestamps,
    temp_data,
    volt_data,
    gap_threshold=2.0,
    jump_fracs=_JUMP_FRACS,
    exclude_temp_channels=_TEMP_JUMP_EXCLUDE,
):
    """Detect gaps > gap_threshold s and per-channel value jumps at each threshold.

    Returns:
        gaps             – list of (t_start, t_end, dt_seconds)
        temp_jumps       – {frac: {channel: [(timestamp, value, delta), ...]}}
        volt_jumps       – {frac: {channel: [(timestamp, value, delta), ...]}}
    """
    gaps = []
    for i in range(1, len(hk_timestamps)):
        dt = (hk_timestamps[i] - hk_timestamps[i - 1]).total_seconds()
        if dt > gap_threshold:
            gaps.append((hk_timestamps[i - 1], hk_timestamps[i], dt))

    def find_jumps(data_dict, timestamps, frac, exclude=()):
        result = {}
        for key, values in data_dict.items():
            if key in exclude:
                continue
            arr = np.array(values, dtype=float)
            mean_abs = np.nanmean(np.abs(arr))
            if mean_abs == 0:
                continue
            threshold = frac * mean_abs
            entries = []
            for i in range(1, len(arr)):
                if not np.isnan(arr[i]) and not np.isnan(arr[i - 1]):
                    delta = abs(arr[i] - arr[i - 1])
                    if delta > threshold:
                        entries.append((timestamps[i], arr[i], delta))
            if entries:
                result[key] = entries
        return result

    temp_jumps = {
        frac: find_jumps(temp_data, hk_timestamps, frac, exclude=exclude_temp_channels) for frac in jump_fracs
    }
    volt_jumps = {frac: find_jumps(volt_data, hk_timestamps, frac) for frac in jump_fracs}
    return gaps, temp_jumps, volt_jumps


def _fmt_pct(frac):
    return f"{frac * 100:g}%"


def _print_jump_section(label, jumps_by_frac, unit, val_fmt):
    # Collect all events, annotating which threshold(s) they breach
    # Key: (channel, timestamp) → (value, delta, set_of_fracs)
    seen: dict = {}
    for frac, ch_dict in jumps_by_frac.items():
        for ch, entries in ch_dict.items():
            for ts, val, delta in entries:
                k = (ch, ts)
                if k not in seen:
                    seen[k] = (val, delta, set())
                seen[k][2].add(frac)
    if not seen:
        print("  (none)")
        return
    for (ch, ts), (val, delta, hit_fracs) in sorted(seen.items(), key=lambda x: x[0][1]):
        tags = ", ".join(f">{_fmt_pct(f)}" for f in sorted(hit_fracs, reverse=True))
        print(f"  {ts.strftime('%H:%M:%S')}  {ch}: {val_fmt(val)}{unit}  (Δ{val_fmt(delta)}{unit})  [{tags}]")


def print_anomaly_summary(gaps, temp_jumps, volt_jumps, error_events=None):
    excl = ", ".join(sorted(_TEMP_JUMP_EXCLUDE))
    print(f"\n{'─' * 60}")
    print(f"HK ANOMALY SUMMARY  (temp excludes: {excl})")
    print(f"{'─' * 60}")
    if gaps:
        print(f"\nPacket gaps > 2s ({len(gaps)}):")
        for t_start, t_end, dt in gaps:
            print(f"  {t_start.strftime('%H:%M:%S')} → {t_end.strftime('%H:%M:%S')}  ({dt:.1f}s)")
    else:
        print("\nNo packet gaps > 2s")
    print(f"\nTemperature jumps  [thresholds: {', '.join(f'>{_fmt_pct(f)}' for f in sorted(temp_jumps))}]:")
    _print_jump_section("Temperature", temp_jumps, "°C", lambda v: f"{v:.2f}")
    print(f"\nVoltage jumps  [thresholds: {', '.join(f'>{_fmt_pct(f)}' for f in sorted(volt_jumps))}]:")
    _print_jump_section("Voltage", volt_jumps, "V", lambda v: f"{v:.3f}")
    print("\nError flag transitions (EB error flags / OB errors / MTR errors):")
    _print_error_states_section(error_events or [])
    print(f"{'─' * 60}\n")


def build_error_byte_arrays(hk_packets):
    """Build raw error/warning byte/flag arrays from HK packets."""
    ts = [hk.TIME for hk in hk_packets]

    def _get_num(hk, field):
        val = getattr(hk, field, 0)
        try:
            return float(val)
        except Exception:
            return np.nan

    data = {
        "EB_ERROR_FLAGS": [_get_num(hk, "ERROR_FLAGS") for hk in hk_packets],
        "EB_WARNING_FLAGS": [_get_num(hk, "WARNING_FLAGS") for hk in hk_packets],
        "FDIR_ALARM_FLAGS": [_get_num(hk, "FDIR_ALARM_FLAGS") for hk in hk_packets],
        "FDIR_WARNING_FLAGS": [_get_num(hk, "FDIR_WARNING_FLAGS") for hk in hk_packets],
        "OB_LAST_ERROR": [_get_num(hk, "OB_LAST_ERROR") for hk in hk_packets],
        "OB_MOTOR_ERROR": [_get_num(hk, "OB_MOTOR_ERROR") for hk in hk_packets],
    }
    return ts, data


PANEL_ORDER = ["temp", "volt", "err", "psu_ch3", "psu_ch4", "swir", "mwir"]
PANEL_LABELS = {
    "temp": "Temperatures",
    "volt": "Voltages",
    "err": "Error / Warning Bytes",
    "psu_ch3": "PSU Current CH3",
    "psu_ch4": "PSU Current CH4",
    "swir": "SWIR",
    "mwir": "MWIR",
}

TEMP_PLOT_SPECS = [
    ("OB_DIGITAL", "OB Digital", "o-", 3),
    ("OB_DETECTOR", "OB Detector", "s-", 3),
    ("OB_MECHANISM", "OB Mechanism", "^-", 3),
    ("OB_MOTOR", "OB Motor", "v-", 3),
    ("EB_MCU", "EB MCU", "D-", 3),
    ("EB_PSU_BOARD", "EB PSU Board", "p-", 3),
    ("EB_INTERNAL_TRP", "EB Int. TRP", "H-", 3),
    ("EB_PELTIER", "EB Peltier", "*-", 6),
] + [(key, label, marker, 5) for key, _field, label, marker in SCI_TEMP_PLOT_SPECS]

VOLT_PLOT_SPECS = [
    ("EB_12V", "EB +12V", "o-", 3),
    ("EB_NEG12V", "EB -12V", "s-", 3),
    ("EB_5V", "EB 5V", "^-", 3),
    ("EB_3V3", "EB 3.3V", "v-", 3),
    ("EB_TEC_RAIL", "EB TEC Rail", "D-", 3),
    ("OB_3V3", "OB 3.3V", "p-", 3),
    ("OB_1V5", "OB 1.5V", "H-", 3),
]

ERR_PLOT_SPECS = [
    ("EB_ERROR_FLAGS", "EB ERROR_FLAGS"),
    ("EB_WARNING_FLAGS", "EB WARNING_FLAGS"),
    ("FDIR_ALARM_FLAGS", "FDIR ALARM_FLAGS"),
    ("FDIR_WARNING_FLAGS", "FDIR WARNING_FLAGS"),
    ("OB_LAST_ERROR", "OB LAST_ERROR"),
    ("OB_MOTOR_ERROR", "OB MOTOR_ERROR"),
]

SCI_PLOT_SPECS = {
    "swir": [
        ("SWIR_LOW", "SWIR_LOW"),
        ("SWIR_MED", "SWIR_MED"),
        ("SWIR_HIGH", "SWIR_HIGH"),
    ],
    "mwir": [
        ("MWIR_LOW", "MWIR_LOW"),
        ("MWIR_MED", "MWIR_MED"),
        ("MWIR_HIGH", "MWIR_HIGH"),
    ],
}

PARAM_OPTIONS = {
    "temp": [k for k, _lbl, _style, _ms in TEMP_PLOT_SPECS],
    "volt": [k for k, _lbl in [(s[0], s[1]) for s in VOLT_PLOT_SPECS]],
    "err": [k for k, _lbl in ERR_PLOT_SPECS],
    "psu_ch3": ["CH3_I"],
    "psu_ch4": ["CH4_I"],
    "swir": [k for k, _lbl in SCI_PLOT_SPECS["swir"]],
    "mwir": [k for k, _lbl in SCI_PLOT_SPECS["mwir"]],
}


# ── Drawing helper ───────────────────────────────────────────────────────────


def _draw_all_axes(
    ax_temp,
    ax_volt,
    ax_err,
    ax_psu_ch3,
    ax_psu_ch4,
    ax_swir,
    ax_mwir,
    fig,
    hk_timestamps,
    temp_data,
    sci_temp_data,
    volt_data,
    gaps,
    temp_jumps,
    volt_jumps,
    sci_datetimes,
    sci_abs_steps,
    sci_sample_modes,
    swir_low,
    swir_med,
    swir_high,
    mwir_low,
    mwir_med,
    mwir_high,
    packet_boundaries,
    psu_data=None,
    error_events=None,
    err_ts=None,
    err_data=None,
    panel_visibility=None,
    selected_params=None,
    custom_axes=None,
    custom_series=None,
    replay_overlay=None,
):
    """Clear and redraw all subplots in-place."""
    panel_visibility = panel_visibility or {k: True for k in PANEL_ORDER}
    selected_params = selected_params or {k: set(v) for k, v in PARAM_OPTIONS.items()}

    custom_axes = custom_axes or []
    custom_series = custom_series or {}
    replay_overlay = replay_overlay or {}

    axes = [
        ax_temp,
        ax_volt,
        ax_err,
        ax_psu_ch3,
        ax_psu_ch4,
        ax_swir,
        ax_mwir,
    ] + [ax for _field, ax in custom_axes]
    for ax in axes:
        ax.cla()
        ax.set_visible(True)

    panel_axes = {
        "temp": ax_temp,
        "volt": ax_volt,
        "err": ax_err,
        "psu_ch3": ax_psu_ch3,
        "psu_ch4": ax_psu_ch4,
        "swir": ax_swir,
        "mwir": ax_mwir,
    }

    for panel, ax in panel_axes.items():
        if ax is not None and not panel_visibility.get(panel, True):
            ax.set_visible(False)

    active_error_times = [ts for ts, eb, ob, mtr in (error_events or []) if eb or ob or mtr]

    def _selected(group):
        vals = selected_params.get(group, PARAM_OPTIONS[group])
        return set(vals)

    def _has_param(group, name):
        return name in _selected(group)

    def _show_no_params(ax, title):
        ax.set_title(title)
        ax.text(
            0.5,
            0.5,
            "No parameters selected",
            transform=ax.transAxes,
            ha="center",
            va="center",
            fontsize=_scaled_font_size(9),
            color="gray",
        )
        ax.grid(True, alpha=0.3)

    # Temperatures
    if ax_temp.get_visible():
        plotted_temp = 0
        for key, label, style, ms in TEMP_PLOT_SPECS:
            if not _has_param("temp", key):
                continue
            if key in temp_data:
                values = temp_data[key]
                if key == "EB_PELTIER" and not any(not np.isnan(v) for v in values):
                    continue
                ax_temp.plot(hk_timestamps, values, style, label=label, markersize=ms)
            elif key in sci_temp_data:
                timestamps, values = sci_temp_data[key]
                if not timestamps:
                    continue
                ax_temp.plot(timestamps, values, linestyle="None", marker=style, label=label, markersize=ms)
            else:
                continue
            plotted_temp += 1
        if plotted_temp == 0:
            _show_no_params(ax_temp, "Temperatures")
        else:
            ax_temp.set_ylabel("Temperature (°C)")
            ax_temp.set_title("Temperatures")
            ax_temp.grid(True, alpha=0.3)
            for frac in sorted(temp_jumps.keys()):
                colour, sz = _JUMP_COLOURS[frac]
                for ch, entries in temp_jumps[frac].items():
                    if not _has_param("temp", ch):
                        continue
                    ax_temp.scatter(
                        [e[0] for e in entries],
                        [e[1] for e in entries],
                        marker="x",
                        color=colour,
                        s=sz,
                        linewidths=1.5,
                        zorder=5,
                    )
            for i, ts in enumerate(active_error_times):
                ax_temp.axvline(
                    ts,
                    color="crimson",
                    linestyle="--",
                    linewidth=1.0,
                    alpha=0.75,
                    label="Error" if i == 0 else None,
                )
            handles, labels = ax_temp.get_legend_handles_labels()
            if handles:
                ax_temp.legend(loc="best", fontsize=_scaled_font_size(7))

    # Voltages
    if ax_volt.get_visible():
        plotted_volt = 0
        for key, label, style, ms in VOLT_PLOT_SPECS:
            if not _has_param("volt", key):
                continue
            if key not in volt_data:
                continue
            if key == "EB_TEC_RAIL" and not any(not np.isnan(v) for v in volt_data[key]):
                continue
            ax_volt.plot(hk_timestamps, volt_data[key], style, label=label, markersize=ms)
            plotted_volt += 1
        if plotted_volt == 0:
            _show_no_params(ax_volt, "Voltages")
        else:
            ax_volt.set_ylabel("Voltage (V)")
            ax_volt.set_title("Voltages")
            ax_volt.grid(True, alpha=0.3)
            for frac in sorted(volt_jumps.keys()):
                colour, sz = _JUMP_COLOURS[frac]
                for ch, entries in volt_jumps[frac].items():
                    if not _has_param("volt", ch):
                        continue
                    ax_volt.scatter(
                        [e[0] for e in entries],
                        [e[1] for e in entries],
                        marker="x",
                        color=colour,
                        s=sz,
                        linewidths=1.5,
                        zorder=5,
                    )
            for ts in active_error_times:
                ax_volt.axvline(ts, color="crimson", linestyle="--", linewidth=1.0, alpha=0.55)
            handles, labels = ax_volt.get_legend_handles_labels()
            if handles:
                ax_volt.legend(loc="best", fontsize=_scaled_font_size(7))

    # Error/warning bytes
    if ax_err.get_visible():
        plotted_err = 0
        if err_ts and err_data:
            for key, label in ERR_PLOT_SPECS:
                if not _has_param("err", key):
                    continue
                ax_err.plot(err_ts, err_data[key], linewidth=1.0, label=label)
                plotted_err += 1
        if plotted_err == 0:
            _show_no_params(ax_err, "Error / Warning Bytes")
        else:
            for ts in active_error_times:
                ax_err.axvline(ts, color="crimson", linestyle="--", linewidth=1.0, alpha=0.7)
            ax_err.set_ylabel("Error Bytes")
            ax_err.set_title("Error / Warning Bytes")
            ax_err.grid(True, alpha=0.3)
            handles, labels = ax_err.get_legend_handles_labels()
            if handles:
                ax_err.legend(loc="best", fontsize=_scaled_font_size(7))

    def _plot_psu_axis(ax_psu, panel_key, channel, title):
        if ax_psu is None or not ax_psu.get_visible():
            return

        param_name = f"{channel}_I"
        if not _has_param(panel_key, param_name):
            _show_no_params(ax_psu, title)
            return

        if psu_data is None:
            ax_psu.text(
                0.5,
                0.5,
                f"No PSU {channel} current data",
                transform=ax_psu.transAxes,
                ha="center",
                va="center",
                fontsize=_scaled_font_size(9),
                color="gray",
            )
            ax_psu.set_ylabel("PSU I (A)")
            ax_psu.set_title(title)
            ax_psu.grid(True, alpha=0.3)
            return

        times = psu_data[channel]["times"]
        currents = psu_data[channel]["i"]
        finite = [(t, i) for t, i in zip(times, currents) if np.isfinite(i)]
        if hk_timestamps:
            hk_start = hk_timestamps[0]
            hk_end = hk_timestamps[-1]
            finite = [(t, i) for t, i in finite if hk_start <= t <= hk_end]

        show_raw = True
        show_ma = False
        replay_ma_series = None
        if channel == "CH4" and isinstance(replay_overlay, dict):
            show_raw = bool(replay_overlay.get("show_psu_raw", True))
            show_ma = bool(replay_overlay.get("show_psu_ma", False))
            replay_ma_series = replay_overlay.get("psu_ma_series")

        if finite and show_raw:
            psu_t, psu_i = zip(*finite)
            ax_psu.plot(psu_t, [i * 1000 for i in psu_i], "o-", markersize=2, label=f"{channel} I")
        elif not finite and not (channel == "CH4" and show_ma and replay_ma_series):
            ax_psu.text(
                0.5,
                0.5,
                f"No overlapping PSU {channel} current samples",
                transform=ax_psu.transAxes,
                ha="center",
                va="center",
                fontsize=_scaled_font_size(9),
                color="gray",
            )

        if channel == "CH4" and show_ma and isinstance(replay_ma_series, tuple):
            ma_times, ma_vals = replay_ma_series
            finite_ma = [(t, i) for t, i in zip(ma_times, ma_vals) if np.isfinite(i)]
            if hk_timestamps:
                hk_start = hk_timestamps[0]
                hk_end = hk_timestamps[-1]
                finite_ma = [(t, i) for t, i in finite_ma if hk_start <= t <= hk_end]
            if finite_ma:
                ma_t, ma_i = zip(*finite_ma)
                ax_psu.plot(ma_t, ma_i, "-", linewidth=1.8, color="#0b6e4f", label="CH4 MA(5)")

        handles, labels = ax_psu.get_legend_handles_labels()
        if handles:
            ax_psu.legend(loc="best", fontsize=_scaled_font_size(7))

        ax_psu.set_ylabel("PSU I (mA)")
        ax_psu.set_title(title)
        ax_psu.grid(True, alpha=0.3)
        for ts in active_error_times:
            ax_psu.axvline(ts, color="crimson", linestyle="--", linewidth=1.0, alpha=0.45)

        if channel == "CH4":
            replay_events = replay_overlay.get("events") if isinstance(replay_overlay, dict) else None
            if isinstance(replay_events, list):
                for event in replay_events:
                    if not isinstance(event, dict):
                        continue
                    check_start = event.get("check_start")
                    check_end = event.get("check_end")
                    acq_time = event.get("acq_time")
                    expected_min = event.get("expected_min")
                    expected_max = event.get("expected_max")
                    median_ma = event.get("median_ma")
                    result = event.get("result")
                    if isinstance(check_start, datetime) and isinstance(check_end, datetime):
                        ax_psu.axvspan(
                            check_start,
                            check_end,
                            color=("#2e7d32" if result == "PASS" else "#c62828"),
                            alpha=0.10,
                        )
                        ax_psu.axvline(check_start, color="#1565c0", linestyle="--", linewidth=1.0, alpha=0.8)
                    if isinstance(acq_time, datetime):
                        ax_psu.axvline(acq_time, color="#ff8f00", linestyle=":", linewidth=1.0, alpha=0.8)
                    if isinstance(expected_min, (int, float)) and isinstance(expected_max, (int, float)):
                        ax_psu.axhspan(expected_min, expected_max, color="#1565c0", alpha=0.06)
                    if (
                        isinstance(check_start, datetime)
                        and isinstance(check_end, datetime)
                        and isinstance(median_ma, (int, float))
                    ):
                        mid = check_start + (check_end - check_start) / 2
                        ax_psu.scatter(
                            [mid],
                            [median_ma],
                            color=("#2e7d32" if result == "PASS" else "#c62828"),
                            marker="D",
                            s=36,
                            zorder=6,
                        )

    _plot_psu_axis(ax_psu_ch3, "psu_ch3", "CH3", "PSU Current (CH3)")
    _plot_psu_axis(ax_psu_ch4, "psu_ch4", "CH4", "PSU Current (CH4)")

    def _plot_sci_panel(ax, group, title, channel_map):
        if not ax.get_visible():
            return
        all_x_values = np.asarray(sci_datetimes, dtype=object)
        plotted = 0
        segments = []
        for boundary in packet_boundaries:
            start, end, _packet_num, _packet_timestamp, packet_mode = boundary[:5]
            packet_indices = np.arange(start, end + 1, dtype=int)
            if packet_mode == 0x00 and len(packet_indices) > 1:
                packet_steps = np.asarray(sci_abs_steps, dtype=float)[packet_indices]
                split_points = np.flatnonzero(np.abs(np.diff(packet_steps)) > 200.0) + 1
                segments.extend(np.split(packet_indices, split_points))
            else:
                segments.append(packet_indices)

        for key, label in SCI_PLOT_SPECS[group]:
            if not _has_param(group, key):
                continue
            values = np.asarray(channel_map[key], dtype=float)
            color = None
            for segment_indices in segments:
                x_values = all_x_values[segment_indices]
                segment_values = values[segment_indices]
                if len(x_values) == 0:
                    continue
                scatter = ax.scatter(
                    x_values,
                    segment_values,
                    s=2,
                    color=color,
                    label=label if color is None else None,
                    alpha=0.6,
                )
                if color is None:
                    color = scatter.get_facecolor()[0]
                ax.plot(x_values, segment_values, color=color, linewidth=0.3, alpha=0.4)
            if segments:
                plotted += 1
        if plotted == 0:
            _show_no_params(ax, title)
            return
        ax.set_ylabel("Intensity")
        ax.set_title(title)
        ax.grid(True, alpha=0.3)
        for boundary in packet_boundaries:
            _start, _end, packet_num, packet_rx_ts, _packet_mode = boundary[:5]
            source_type = boundary[5] if len(boundary) > 5 else "rs422"
            if source_type == "ob":
                continue
            ax.axvline(x=packet_rx_ts, color="red", linestyle="--", linewidth=1, alpha=0.5)
            ax.text(
                packet_rx_ts,
                0.95,
                f"{packet_num}",
                transform=ax.get_xaxis_transform(),
                rotation=90,
                va="top",
                ha="left",
                fontsize=_scaled_font_size(8),
                color="red",
                alpha=0.7,
            )
        for ts in active_error_times:
            ax.axvline(ts, color="crimson", linestyle="--", linewidth=1.0, alpha=0.35)
        handles, labels = ax.get_legend_handles_labels()
        if handles:
            ax.legend(loc="upper right", fontsize=_scaled_font_size(7))

    _plot_sci_panel(
        ax_swir,
        "swir",
        "SWIR",
        {"SWIR_LOW": swir_low, "SWIR_MED": swir_med, "SWIR_HIGH": swir_high},
    )
    _plot_sci_panel(
        ax_mwir,
        "mwir",
        "MWIR",
        {"MWIR_LOW": mwir_low, "MWIR_MED": mwir_med, "MWIR_HIGH": mwir_high},
    )

    # Custom parameter subplots (same figure)
    for field_name, ax_custom in custom_axes:
        ts_vals = custom_series.get(field_name)
        source_name, parameter_name = _split_custom_field_key(field_name)
        display_name = _custom_field_label(field_name)
        ax_custom.cla()
        if not ts_vals:
            ax_custom.text(
                0.5,
                0.5,
                "No data",
                transform=ax_custom.transAxes,
                ha="center",
                va="center",
                fontsize=_scaled_font_size(9),
                color="gray",
            )
            ax_custom.set_title(
                display_name if source_name == "REPLAY" else f"{source_name} Parameter: {parameter_name}"
            )
            ax_custom.grid(True, alpha=0.3)
            continue

        ts, vals = ts_vals
        style = "o-"
        title = f"{source_name} Parameter: {parameter_name}"
        ylabel = "Value"
        if field_name == "__REPLAY_STATE__":
            style = ".-"
            title = "Replay: CURRENT_OPERATING_STATE"
            ylabel = "State"
        elif field_name == "__REPLAY_MOVING__":
            style = ".-"
            title = "Replay: Motor MOVING / HOMING_COMPLETE"
            ylabel = "Flag"
        if source_name == "SCI" and parameter_name in _SCI_SAMPLE_FIELDS:
            time_values = np.asarray(ts, dtype=object)
            numeric_values = np.asarray(vals, dtype=float)
            split_points = []
            if len(numeric_values) > 1:
                value_jumps = (
                    np.abs(np.diff(numeric_values)) > 200.0
                    if parameter_name == "MTR_ABS_STEPS"
                    else np.zeros(len(numeric_values) - 1, dtype=bool)
                )
                time_jumps = np.array(
                    [
                        (right - left).total_seconds() > 30.0 or (right - left).total_seconds() < 0.0
                        for left, right in zip(time_values, time_values[1:])
                    ],
                    dtype=bool,
                )
                split_points = (np.flatnonzero(value_jumps | time_jumps) + 1).tolist()
            for segment_number, segment in enumerate(np.split(np.arange(len(numeric_values)), split_points)):
                if len(segment):
                    ax_custom.plot(
                        time_values[segment],
                        numeric_values[segment],
                        style,
                        markersize=2,
                        linewidth=0.8,
                        label=display_name if segment_number == 0 else None,
                    )
        else:
            ax_custom.plot(ts, vals, style, markersize=2, linewidth=0.8, label=display_name)
        ax_custom.set_title(title)
        ax_custom.set_ylabel(ylabel)
        ax_custom.grid(True, alpha=0.3)
        handles, _labels = ax_custom.get_legend_handles_labels()
        if handles:
            ax_custom.legend(loc="best", fontsize=_scaled_font_size(8))
        for ts_err in active_error_times:
            ax_custom.axvline(ts_err, color="crimson", linestyle="--", linewidth=1.0, alpha=0.35)

    visible_axes = [ax for ax in axes if ax is not None and ax.get_visible()]
    _format_shared_time_axis(visible_axes)

    # Keep one shared time label below the final visible panel and reserve
    # enough physical space between panels for the selected font size.
    _layout_plot_axes(fig, visible_axes)


# ── Main ──────────────────────────────────────────────────────────────────────


def main():
    global PLOT_FONT_SIZE
    parser = argparse.ArgumentParser(description="Combined HK/SCI/PSU plot for RS422 and native OB logs")
    parser.add_argument("--rs422-log", type=Path, nargs="+", default=None)
    parser.add_argument(
        "--font-size",
        type=float,
        default=PLOT_FONT_SIZE,
        help="Base Matplotlib font size in points (default: 12)",
    )
    parser.add_argument(
        "--ob-log",
        type=Path,
        nargs="+",
        default=None,
        help="Native OB log file(s) or session folder(s); matching *_HK.LOG, *_SCI.LOG and *_PSU.log are auto-discovered",
    )
    parser.add_argument(
        "--psu-log", type=Path, default=None, help="Optional PSU override; otherwise native OB PSU logs are auto-loaded"
    )
    parser.add_argument("--rs422-offset-hours", type=float, default=RS422_TIME_OFFSET_HOURS)
    args = parser.parse_args()
    if args.font_size <= 0:
        parser.error("--font-size must be greater than zero")
    PLOT_FONT_SIZE = args.font_size
    mpl.rcParams.update(
        {
            "font.size": PLOT_FONT_SIZE,
            "axes.labelsize": PLOT_FONT_SIZE,
            "axes.titlesize": _scaled_font_size(13),
            "xtick.labelsize": PLOT_FONT_SIZE,
            "ytick.labelsize": PLOT_FONT_SIZE,
            "legend.fontsize": PLOT_FONT_SIZE,
        }
    )
    if args.rs422_log is None and not args.ob_log:
        args.rs422_log = []
    elif args.rs422_log is None:
        args.rs422_log = []

    rs422_offset = timedelta(hours=args.rs422_offset_hours)

    def _title_for_logs(paths):
        names = [p.name for p in paths]
        if not names:
            return "Analysis"
        if len(names) == 1:
            return f"Log Analysis — {names[0]}"
        return f"Combined Analysis — {names[0]} + {len(names) - 1} more"

    def _analyze(log_paths, psu_log, ob_inputs=None):
        valid_logs = []
        all_hk = []
        all_acq = []
        all_sci = []
        auto_psu_logs = []

        log_paths = discover_rs422_logs(log_paths)
        for lp in log_paths:
            if not lp.exists():
                print(f"Warning: RS422 log not found: {lp}")
                continue
            valid_logs.append(lp)
            print(f"Reading: {lp}")
            hk = extract_hk_packets(lp, rs422_offset=rs422_offset)
            acq = extract_acq_configs_tcs(lp, rs422_offset=rs422_offset)
            sci = extract_sci_packets(lp, rs422_offset=rs422_offset)
            print(f"  HK: {len(hk)}  set_acq_configs: {len(acq)}  SCI: {len(sci)}")
            all_hk.extend(hk)
            all_acq.extend(acq)
            all_sci.extend(sci)

        ob_sets = discover_ob_log_sets(ob_inputs or [])
        for ob_set in ob_sets:
            print(f"Reading OB session: {ob_set['directory']} / {ob_set['prefix']}")
            hk_path = ob_set.get("hk")
            sci_path = ob_set.get("sci")
            psu_path = ob_set.get("psu")
            if isinstance(hk_path, Path):
                valid_logs.append(hk_path)
                hk = extract_ob_hk_packets(hk_path)
                all_hk.extend(hk)
                print(f"  OB HK: {len(hk)}")
            else:
                print("  OB HK: missing")
            if isinstance(sci_path, Path):
                valid_logs.append(sci_path)
                sci = extract_ob_sci_packets(sci_path)
                all_sci.extend(sci)
                print(f"  OB SCI: {len(sci)}")
            else:
                print("  OB SCI: missing")
            if isinstance(psu_path, Path):
                auto_psu_logs.append(psu_path)
                print(f"  OB PSU: {psu_path.name}")
            else:
                print("  OB PSU: missing")

        all_hk.sort(key=lambda hk: hk.TIME)
        all_acq.sort(key=lambda cfg: cfg["timestamp"])
        all_sci.sort(key=lambda pkt: (pkt["timestamp"] is None, pkt["timestamp"]))

        hk_timestamps, temp_data, volt_data = build_hk_arrays(all_hk)
        sci_temp_data = build_sci_temperature_series(all_sci)
        err_ts, err_data = build_error_byte_arrays(all_hk)
        if all_hk:
            gaps, temp_jumps, volt_jumps = detect_hk_anomalies(hk_timestamps, temp_data, volt_data)
            error_events = detect_error_states(all_hk)
            print_anomaly_summary(gaps, temp_jumps, volt_jumps, error_events)
        else:
            gaps = []
            temp_jumps = {frac: {} for frac in _JUMP_FRACS}
            volt_jumps = {frac: {} for frac in _JUMP_FRACS}
            error_events = []
            print("No HK packets found; HK panels will be empty.")

        print(f"set_acq_configs TCs (combined): {len(all_acq)}")
        print(f"Science packets (combined): {len(all_sci)}")
        sci = build_sci_arrays(all_sci, all_acq)
        (
            sci_datetimes,
            sci_abs_steps,
            sci_sample_modes,
            sci_sample_sources,
            sci_axis_mode,
            swir_low,
            swir_med,
            swir_high,
            mwir_low,
            mwir_med,
            mwir_high,
            packet_boundaries,
        ) = sci

        hk_motor_anchors = {source_type: build_hk_motor_anchors(all_hk, source_type) for source_type in ("rs422", "ob")}
        sci_datetimes = interpolate_mode0_sci_times(
            sci_datetimes,
            sci_abs_steps,
            sci_sample_modes,
            sci_sample_sources,
            hk_motor_anchors,
            packet_boundaries,
        )

        acq_windows = extract_acq_windows(all_hk)
        if acq_windows:
            print(f"Acquisition windows ({len(acq_windows)}):")
            for ws, we in acq_windows:
                print(f"  {ws.strftime('%H:%M:%S')} → {we.strftime('%H:%M:%S')}")
        else:
            print("No acquisition windows found in HK — showing all science data")

        swir_low, swir_med, swir_high, mwir_low, mwir_med, mwir_high = filter_sci_to_acq_windows(
            sci_datetimes, swir_low, swir_med, swir_high, mwir_low, mwir_med, mwir_high, acq_windows
        )

        psu_data = None
        psu_paths = []
        if psu_log is not None:
            psu_paths = [Path(psu_log)]
        else:
            psu_paths = list(dict.fromkeys(auto_psu_logs))

        existing_psu_paths = []
        for selected_psu in psu_paths:
            if selected_psu.exists():
                existing_psu_paths.append(selected_psu)
                if selected_psu not in valid_logs:
                    valid_logs.append(selected_psu)
            else:
                print(f"Warning: PSU log not found: {selected_psu}")

        if existing_psu_paths:
            psu_data = merge_psu_arrays(existing_psu_paths)
            print("Loaded PSU samples from:")
            for selected_psu in existing_psu_paths:
                print(f"  - {selected_psu}")

            ch4_times = psu_data["CH4"]["times"]
            ch4_curr = psu_data["CH4"]["i"]
            finite_ch4 = [(t, i) for t, i in zip(ch4_times, ch4_curr) if np.isfinite(i)]
            if finite_ch4:
                psu_start = finite_ch4[0][0]
                psu_end = finite_ch4[-1][0]
                if hk_timestamps:
                    hk_start = hk_timestamps[0]
                    hk_end = hk_timestamps[-1]
                    overlap_n = sum(1 for t, _i in finite_ch4 if hk_start <= t <= hk_end)
                    overlap_text = f", overlap with HK range: {overlap_n}"
                else:
                    overlap_text = ""
                print(
                    f"PSU CH4 current samples: {len(finite_ch4)} "
                    f"({psu_start.strftime('%H:%M:%S')} → {psu_end.strftime('%H:%M:%S')})"
                    f"{overlap_text}"
                )
            else:
                print("PSU CH4 current samples: 0 finite values in selected PSU log(s)")

        if not all_hk and not all_sci and psu_data is None:
            print("Error: no HK, SCI, or PSU data found in the selected logs")
            return None

        hk_field_options = list_numeric_hk_fields(all_hk)
        sci_field_options = list_numeric_sci_fields(all_sci)

        return {
            "valid_logs": valid_logs,
            "hk_packets": all_hk,
            "hk_field_options": hk_field_options,
            "sci_packets": all_sci,
            "sci_field_options": sci_field_options,
            "hk_timestamps": hk_timestamps,
            "temp_data": temp_data,
            "sci_temp_data": sci_temp_data,
            "volt_data": volt_data,
            "gaps": gaps,
            "temp_jumps": temp_jumps,
            "volt_jumps": volt_jumps,
            "error_events": error_events,
            "err_ts": err_ts,
            "err_data": err_data,
            "sci_datetimes": sci_datetimes,
            "sci_abs_steps": sci_abs_steps,
            "sci_sample_modes": sci_sample_modes,
            "sci_sample_sources": sci_sample_sources,
            "hk_motor_anchors": hk_motor_anchors,
            "sci_axis_mode": sci_axis_mode,
            "swir_low": swir_low,
            "swir_med": swir_med,
            "swir_high": swir_high,
            "mwir_low": mwir_low,
            "mwir_med": mwir_med,
            "mwir_high": mwir_high,
            "packet_boundaries": packet_boundaries,
            "psu_data": psu_data,
        }

    def _pick_rs422_files(current):
        root = getattr(tk, "_default_root", None)
        owns_root = root is None
        if owns_root:
            root = tk.Tk()
            root.withdraw()
        first_path = Path(current[0]) if current else DEFAULT_LOG_DIRECTORY
        initial_dir = first_path if first_path.is_dir() else first_path.parent
        try:
            folders = _select_multiple_folders(initial_dir, root.winfo_id())
            return folders or None
        except (OSError, ValueError, ctypes.ArgumentError, tk.TclError) as exc:
            messagebox.showerror("Open RS422 folders", str(exc), parent=root)
            return None
        finally:
            if owns_root:
                root.destroy()

    def _pick_ob_files(current):
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        start_dir = str(current[0].parent if current else DEFAULT_LOG_DIRECTORY)
        try:
            chosen = filedialog.askopenfilenames(
                title="Select OB HK, SCI, or PSU log (siblings load automatically)",
                initialdir=start_dir,
                filetypes=[
                    ("OB logs", "*_HK.LOG *_SCI.LOG *_PSU.log *_PSU.LOG"),
                    ("Log files", "*.log *.LOG *.txt"),
                    ("All files", "*.*"),
                ],
            )
        finally:
            root.destroy()
        return [Path(p) for p in chosen] if chosen else None

    def _pick_psu_file(current):
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        start_dir = str(current.parent if current is not None else DEFAULT_LOG_DIRECTORY)
        try:
            chosen = filedialog.askopenfilename(
                title="Select PSU log",
                initialdir=start_dir,
                filetypes=[("Log files", "*.log *.LOG *.txt"), ("All files", "*.*")],
            )
        finally:
            root.destroy()
        return Path(chosen) if chosen else None

    def _show_errors_popup(_event=None):
        events_obj = state.get("error_events")
        events = events_obj if isinstance(events_obj, list) else []
        active_events = [evt for evt in events if evt[1] or evt[2] or evt[3]]

        def _save_error_events():
            if not active_events:
                messagebox.showinfo("Save error transitions", "No active error transitions to save.")
                return

            save_path = filedialog.asksaveasfilename(
                title="Save error transitions",
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("Text files", "*.txt"), ("All files", "*.*")],
            )
            if not save_path:
                return

            try:
                if str(save_path).lower().endswith(".txt"):
                    with open(save_path, "w", encoding="utf-8") as f:
                        f.write(f"Detected active error transitions: {len(active_events)}\n\n")
                        for idx, (ts, eb, ob, mtr) in enumerate(active_events, start=1):
                            f.write(f"{idx}. Timestamp: {ts.strftime('%Y-%m-%d %H:%M:%S')}\n")
                            f.write(f"   EB Error Flags : {', '.join(eb) if eb else 'none'}\n")
                            f.write(f"   OB Errors      : {', '.join(ob) if ob else 'none'}\n")
                            f.write(f"   Motor Errors   : {', '.join(mtr) if mtr else 'none'}\n\n")
                else:
                    with open(save_path, "w", encoding="utf-8", newline="") as f:
                        writer = csv.writer(f)
                        writer.writerow(["index", "timestamp", "eb_error_flags", "ob_errors", "motor_errors"])
                        for idx, (ts, eb, ob, mtr) in enumerate(active_events, start=1):
                            writer.writerow(
                                [
                                    idx,
                                    ts.strftime("%Y-%m-%d %H:%M:%S"),
                                    "; ".join(eb),
                                    "; ".join(ob),
                                    "; ".join(mtr),
                                ]
                            )
                messagebox.showinfo("Save error transitions", f"Saved: {save_path}")
            except Exception as ex:
                messagebox.showerror("Save error transitions", f"Failed to save file:\n{ex}")

        root = getattr(tk, "_default_root", None)
        owns_root = False
        if root is None:
            root = tk.Tk()
            root.withdraw()
            owns_root = True

        win = tk.Toplevel(root)
        win.title("Detected Error Transitions")
        win.geometry("920x560")

        frame = tk.Frame(win)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        text = tk.Text(frame, wrap="none", font=("Consolas", 10))
        y_scroll = tk.Scrollbar(frame, orient="vertical", command=text.yview)
        x_scroll = tk.Scrollbar(frame, orient="horizontal", command=text.xview)
        text.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        text.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        if not active_events:
            text.insert("end", "No active error transitions detected in the current selection.\n")
        else:
            text.insert("end", f"Detected active error transitions: {len(active_events)}\n\n")
            for idx, (ts, eb, ob, mtr) in enumerate(active_events, start=1):
                text.insert("end", f"{idx}. Timestamp: {ts.strftime('%Y-%m-%d %H:%M:%S')}\n")
                text.insert("end", f"   EB Error Flags : {', '.join(eb) if eb else 'none'}\n")
                text.insert("end", f"   OB Errors      : {', '.join(ob) if ob else 'none'}\n")
                text.insert("end", f"   Motor Errors   : {', '.join(mtr) if mtr else 'none'}\n\n")

        text.configure(state="disabled")
        button_row = tk.Frame(win)
        button_row.pack(pady=(0, 10))
        tk.Button(button_row, text="Save", command=_save_error_events).pack(side="left", padx=(0, 8))
        tk.Button(button_row, text="Close", command=win.destroy).pack(side="left")

        win.lift()
        win.attributes("-topmost", True)
        win.after(250, lambda: win.attributes("-topmost", False))

        if owns_root:

            def _close_and_cleanup():
                win.destroy()
                root.destroy()

            win.protocol("WM_DELETE_WINDOW", _close_and_cleanup)
            win.mainloop()

    def _show_plot_selector(_event=None):
        root = getattr(tk, "_default_root", None)
        owns_root = False
        if root is None:
            root = tk.Tk()
            root.withdraw()
            owns_root = True

        win = tk.Toplevel(root)
        win.title("Select Visible Plots")
        win.geometry("420x460")

        frame = tk.Frame(win)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        current = state.get("panel_visibility")
        if not isinstance(current, dict):
            current = {k: True for k in PANEL_ORDER}

        vars_map = {}
        for panel in PANEL_ORDER:
            var = tk.BooleanVar(value=bool(current.get(panel, True)))
            vars_map[panel] = var
            tk.Checkbutton(frame, text=PANEL_LABELS[panel], variable=var).pack(anchor="w", pady=2)

        custom_fields = state.get("custom_fields")
        if not isinstance(custom_fields, list):
            custom_fields = []
        custom_vars = {}
        if custom_fields:
            custom_group = tk.LabelFrame(frame, text="Single-parameter plots (uncheck to remove)")
            custom_group.pack(fill="x", pady=(10, 2))
            for field_name in custom_fields:
                var = tk.BooleanVar(value=True)
                custom_vars[field_name] = var
                tk.Checkbutton(custom_group, text=_custom_field_label(field_name), variable=var).pack(
                    anchor="w", padx=6, pady=1
                )

        def _apply():
            new_vis = {k: bool(v.get()) for k, v in vars_map.items()}
            kept_custom_fields = [field_name for field_name in custom_fields if bool(custom_vars[field_name].get())]
            if not any(new_vis.values()) and not kept_custom_fields:
                messagebox.showwarning("Select Visible Plots", "At least one plot must remain visible.")
                return
            state["panel_visibility"] = new_vis
            state["custom_fields"] = kept_custom_fields
            _apply_all_analyses()
            win.destroy()

        btn_row = tk.Frame(win)
        btn_row.pack(pady=(0, 10))
        tk.Button(btn_row, text="Apply", command=_apply).pack(side="left", padx=(0, 8))
        tk.Button(btn_row, text="Close", command=win.destroy).pack(side="left")

        win.lift()
        win.attributes("-topmost", True)
        win.after(250, lambda: win.attributes("-topmost", False))

        if owns_root:

            def _close_and_cleanup():
                win.destroy()
                root.destroy()

            win.protocol("WM_DELETE_WINDOW", _close_and_cleanup)
            win.mainloop()

    def _show_parameter_selector(_event=None):
        root = getattr(tk, "_default_root", None)
        owns_root = False
        if root is None:
            root = tk.Tk()
            root.withdraw()
            owns_root = True

        win = tk.Toplevel(root)
        win.title("Select Parameters To Plot")
        win.geometry("560x620")

        outer = tk.Frame(win)
        outer.pack(fill="both", expand=True, padx=10, pady=10)

        canvas = tk.Canvas(outer, borderwidth=0)
        y_scroll = tk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        body = tk.Frame(canvas)
        body.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=body, anchor="nw")
        canvas.configure(yscrollcommand=y_scroll.set)
        canvas.pack(side="left", fill="both", expand=True)
        y_scroll.pack(side="right", fill="y")

        current_params = state.get("selected_params")
        if not isinstance(current_params, dict):
            current_params = {k: set(v) for k, v in PARAM_OPTIONS.items()}

        vars_map = {}
        for panel in PANEL_ORDER:
            group = tk.LabelFrame(body, text=PANEL_LABELS[panel])
            group.pack(fill="x", padx=4, pady=4)
            vars_map[panel] = {}
            selected = current_params.get(panel, set(PARAM_OPTIONS[panel]))
            for param in PARAM_OPTIONS[panel]:
                var = tk.BooleanVar(value=param in selected)
                vars_map[panel][param] = var
                tk.Checkbutton(group, text=param, variable=var).pack(anchor="w", padx=6, pady=1)

        def _apply():
            new_selected = {}
            for panel in PANEL_ORDER:
                chosen = {p for p, var in vars_map[panel].items() if bool(var.get())}
                if not chosen:
                    messagebox.showwarning(
                        "Select Parameters To Plot",
                        f"At least one parameter is required for {PANEL_LABELS[panel]}.",
                    )
                    return
                new_selected[panel] = chosen
            state["selected_params"] = new_selected
            _apply_all_analyses()
            win.destroy()

        btn_row = tk.Frame(win)
        btn_row.pack(pady=(6, 10))
        tk.Button(btn_row, text="Apply", command=_apply).pack(side="left", padx=(0, 8))
        tk.Button(btn_row, text="New Graph", command=_open_custom_parameter_plot).pack(side="left", padx=(0, 8))
        tk.Button(btn_row, text="Close", command=win.destroy).pack(side="left")

        win.lift()
        win.attributes("-topmost", True)
        win.after(250, lambda: win.attributes("-topmost", False))

        if owns_root:

            def _close_and_cleanup():
                win.destroy()
                root.destroy()

            win.protocol("WM_DELETE_WINDOW", _close_and_cleanup)
            win.mainloop()

    def _open_custom_parameter_plot(_event=None):
        last_result = state.get("last_result")
        if not isinstance(last_result, dict):
            messagebox.showinfo("Add Parameter", "Load data first before adding a parameter plot.")
            return

        results = state.get("results")
        if not isinstance(results, list) or not results:
            results = [last_result]
        hk_field_options = sorted(
            {name for result in results for name in result.get("hk_field_options", [])}
        )
        sci_field_options = sorted(
            {name for result in results for name in result.get("sci_field_options", [])}
        )
        if not hk_field_options and not sci_field_options:
            messagebox.showinfo("Add Parameter", "No numeric HK or SCI parameters found in the current data.")
            return

        field_options = [
            *[("HK", name) for name in hk_field_options],
            *[("SCI", name) for name in sci_field_options],
        ]

        root = getattr(tk, "_default_root", None)
        owns_root = False
        if root is None:
            root = tk.Tk()
            root.withdraw()
            owns_root = True

        win = tk.Toplevel(root)
        win.title("Add HK / SCI Parameter Plot")
        win.geometry("470x560")

        tk.Label(win, text="Select an HK or SCI parameter to plot in a new graph:").pack(
            anchor="w", padx=10, pady=(10, 4)
        )

        search_var = tk.StringVar()
        entry = tk.Entry(win, textvariable=search_var)
        entry.pack(fill="x", padx=10, pady=(0, 8))

        list_frame = tk.Frame(win)
        list_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        listbox = tk.Listbox(list_frame, exportselection=False)
        y_scroll = tk.Scrollbar(list_frame, orient="vertical", command=listbox.yview)
        listbox.configure(yscrollcommand=y_scroll.set)
        listbox.pack(side="left", fill="both", expand=True)
        y_scroll.pack(side="right", fill="y")

        visible_options = []

        def _refresh_list(*_args):
            q = search_var.get().strip().lower()
            listbox.delete(0, "end")
            visible_options.clear()
            for source, name in field_options:
                label = f"{source}: {name}"
                if q and q not in label.lower():
                    continue
                visible_options.append((source, name))
                listbox.insert("end", label)
            if visible_options:
                listbox.selection_set(0)

        search_var.trace_add("write", _refresh_list)
        _refresh_list()

        def _plot_selected():
            sel = listbox.curselection()
            if not sel:
                messagebox.showwarning("Add Parameter", "Select a parameter first.")
                return
            idx = int(sel[0])
            if idx >= len(visible_options):
                return
            source, field_name = visible_options[idx]

            has_values = False
            for result in results:
                if source == "HK":
                    packets = result.get("hk_packets")
                    _times, vals = build_hk_field_series(packets if isinstance(packets, list) else [], field_name)
                else:
                    packets = result.get("sci_packets")
                    _times, vals = build_sci_field_series(
                        packets if isinstance(packets, list) else [],
                        field_name,
                        result.get("sci_datetimes"),
                    )
                if vals and np.any(np.isfinite(np.asarray(vals, dtype=float))):
                    has_values = True
                    break

            if not has_values:
                messagebox.showwarning("Add Parameter", f"{source} parameter {field_name} has no numeric samples.")
                return

            field_key = _custom_field_key(source, field_name)
            custom_fields = state.get("custom_fields")
            if not isinstance(custom_fields, list):
                custom_fields = []
                state["custom_fields"] = custom_fields
            if field_key not in custom_fields:
                custom_fields.append(field_key)

            _apply_all_analyses()
            win.destroy()

        btn_row = tk.Frame(win)
        btn_row.pack(pady=(0, 10))
        tk.Button(btn_row, text="Plot", command=_plot_selected).pack(side="left", padx=(0, 8))
        tk.Button(btn_row, text="Close", command=win.destroy).pack(side="left")

        win.lift()
        win.attributes("-topmost", True)
        win.after(250, lambda: win.attributes("-topmost", False))

        if owns_root:

            def _close_and_cleanup():
                win.destroy()
                root.destroy()

            win.protocol("WM_DELETE_WINDOW", _close_and_cleanup)
            win.mainloop()

    # Fixed layout: always include dedicated CH3 and CH4 PSU subplots.
    (
        fig,
        (
            ax_temp,
            ax_volt,
            ax_err,
            ax_psu_ch3,
            ax_psu_ch4,
            ax_swir,
            ax_mwir,
        ),
    ) = plt.subplots(7, 1, figsize=(16, 21), sharex=True)
    fig.subplots_adjust(top=0.90, hspace=0.35)
    primary_view = {
        "fig": fig,
        "axes": {
            "temp": ax_temp,
            "volt": ax_volt,
            "err": ax_err,
            "psu_ch3": ax_psu_ch3,
            "psu_ch4": ax_psu_ch4,
            "swir": ax_swir,
            "mwir": ax_mwir,
        },
        "custom_axes": [],
        "cid": None,
        "pick_cid": None,
        "click_handler": None,
        "error_events": [],
    }

    # Keep controls on a dedicated row below the title to avoid overlap.
    # Use darker borders and explicit text color so the buttons remain legible on
    # a light figure background and across Windows theme changes.
    def _make_legend_button(ax, label, *, face, hover, text_color="#111827"):
        button = Button(ax, label, color=face, hovercolor=hover)
        ax.patch.set_facecolor(face)
        ax.patch.set_edgecolor("#3b4a5a")
        ax.patch.set_linewidth(1.0)
        button.label.set_color(text_color)
        button.label.set_fontsize(_scaled_font_size(9))
        return button

    button_x = [0.055, 0.152, 0.249, 0.346, 0.443, 0.540, 0.637, 0.734, 0.831]
    button_w = 0.087
    ax_btn_plots = fig.add_axes((button_x[0], 0.92, button_w, 0.024))
    btn_plots = _make_legend_button(ax_btn_plots, "Plots", face="#dfe7ff", hover="#bfd1ff")
    ax_btn_params = fig.add_axes((button_x[1], 0.92, button_w, 0.024))
    btn_params = _make_legend_button(ax_btn_params, "Params", face="#dff7e6", hover="#b8ecc5")
    ax_btn_replay = fig.add_axes((button_x[2], 0.92, button_w, 0.024))
    btn_replay = _make_legend_button(ax_btn_replay, "Replay", face="#dfeeff", hover="#bddcff")
    ax_btn_axis = fig.add_axes((button_x[3], 0.92, button_w, 0.024))
    btn_axis = _make_legend_button(ax_btn_axis, "SCI: Combined", face="#dff7e6", hover="#b8ecc5")
    ax_btn_errors = fig.add_axes((button_x[4], 0.92, button_w, 0.024))
    btn_errors = _make_legend_button(ax_btn_errors, "Errors", face="#ffe6e6", hover="#ffc5c5")
    ax_btn_rs422 = fig.add_axes((button_x[5], 0.92, button_w, 0.024))
    btn_rs422 = _make_legend_button(ax_btn_rs422, "Open RS422", face="#e7e7e7", hover="#d0d0d0")
    ax_btn_ob = fig.add_axes((button_x[6], 0.92, button_w, 0.024))
    btn_ob = _make_legend_button(ax_btn_ob, "Open OB", face="#e7e7e7", hover="#d0d0d0")
    ax_btn_psu = fig.add_axes((button_x[7], 0.92, button_w, 0.024))
    btn_psu = _make_legend_button(ax_btn_psu, "Open PSU", face="#e7e7e7", hover="#d0d0d0")
    ax_btn_reload = fig.add_axes((button_x[8], 0.92, button_w, 0.024))
    btn_reload = _make_legend_button(ax_btn_reload, "\u27f3 Reload", face="#dfeafc", hover="#bad3ff")
    _install_plot_only_save(
        fig,
        (
            ax_btn_plots,
            ax_btn_params,
            ax_btn_replay,
            ax_btn_axis,
            ax_btn_errors,
            ax_btn_rs422,
            ax_btn_ob,
            ax_btn_psu,
            ax_btn_reload,
        ),
    )

    state: dict[str, object] = {
        "cid": None,
        "pick_cid": None,
        "click_handler": None,
        "rs422_logs": list(args.rs422_log or []),
        "ob_logs": list(args.ob_log or []),
        "psu_log": args.psu_log,
        "error_events": [],
        "panel_visibility": {k: True for k in PANEL_ORDER},
        "selected_params": {k: set(v) for k, v in PARAM_OPTIONS.items()},
        "last_result": None,
        "results": [],
        "views": [primary_view],
        "custom_fields": [],
        "custom_axes": [],
        "replay_output_dir": Path("reports") / "acq_visual_replay",
        "replay_overlay": None,
        "replay_extra_fields": [],
        "replay_cursor_time": None,
        "replay_cursor_bounds": None,
        "replay_cursor_artists": [],
        "replay_timer": None,
        "sci_axis_display_mode": None,
    }

    def _update_sci_axis_button_label():
        btn_axis.label.set_text("SCI: Combined")

    def _toggle_sci_axis_mode(_event=None):
        return None

    _update_sci_axis_button_label()

    def _stop_replay_timer():
        timer = state.get("replay_timer")
        stop_timer = getattr(timer, "stop", None)
        if callable(stop_timer):
            try:
                stop_timer()
            except Exception:
                pass
        state["replay_timer"] = None

    def _clear_replay_cursor_artists():
        artists = state.get("replay_cursor_artists")
        if isinstance(artists, list):
            for artist in artists:
                try:
                    artist.remove()
                except Exception:
                    pass
        state["replay_cursor_artists"] = []

    def _install_replay_cursor(play: bool = False):
        _stop_replay_timer()
        _clear_replay_cursor_artists()
        bounds = state.get("replay_cursor_bounds")
        cursor_time = state.get("replay_cursor_time")
        if not (isinstance(bounds, tuple) and len(bounds) == 2 and isinstance(cursor_time, datetime)):
            return

        start_time, end_time = bounds
        if cursor_time < start_time:
            cursor_time = start_time
        if cursor_time > end_time:
            cursor_time = start_time
        state["replay_cursor_time"] = cursor_time

        custom_axes = state.get("custom_axes")
        if not isinstance(custom_axes, list):
            custom_axes = []
        panel_visibility = state.get("panel_visibility")
        if not isinstance(panel_visibility, dict):
            panel_visibility = {k: True for k in PANEL_ORDER}
        visible_axes = []
        for ax, panel in (
            (ax_temp, "temp"),
            (ax_volt, "volt"),
            (ax_err, "err"),
            (ax_psu_ch3, "psu_ch3"),
            (ax_psu_ch4, "psu_ch4"),
            (ax_swir, "swir"),
            (ax_mwir, "mwir"),
        ):
            if ax is not None and panel_visibility.get(panel, True):
                visible_axes.append(ax)
        visible_axes.extend([ax for _field, ax in custom_axes if ax is not None and ax.get_visible()])

        artists = []
        for ax in visible_axes:
            artists.append(ax.axvline(cursor_time, color="#6a1b9a", linewidth=1.6, alpha=0.85))
        state["replay_cursor_artists"] = artists
        fig.canvas.draw_idle()

        if not play:
            return

        timer = fig.canvas.new_timer(interval=150)

        def _tick():
            current = state.get("replay_cursor_time")
            bounds_now = state.get("replay_cursor_bounds")
            if not (isinstance(current, datetime) and isinstance(bounds_now, tuple) and len(bounds_now) == 2):
                _stop_replay_timer()
                return
            start_now, end_now = bounds_now
            next_time = current + timedelta(seconds=2)
            if next_time > end_now:
                next_time = start_now
            state["replay_cursor_time"] = next_time
            artists_now = state.get("replay_cursor_artists")
            if isinstance(artists_now, list):
                for artist in artists_now:
                    try:
                        artist.set_xdata([next_time, next_time])
                    except Exception:
                        pass
            fig.canvas.draw_idle()

        timer.add_callback(_tick)
        timer.start()
        state["replay_timer"] = timer

    def _build_inline_replay_overlay(logs_root: Path, run_filter: str = ""):
        if acq_visual_replay is None:
            raise RuntimeError("acq_visual_replay module is not available")
        try:
            events, hk_points = acq_visual_replay._collect_events_for_root(
                logs_root,
                cmd_offset_hours=1.0,
                trigger_s=150.0,
                duration_s=3.0,
            )
        except Exception as exc:
            raise RuntimeError(f"failed to collect replay events: {exc}") from exc

        if not events:
            return None

        current_psu = state.get("psu_log")
        current_psu_name = current_psu.name if isinstance(current_psu, Path) else ""
        selected = []
        for event in events:
            if (
                run_filter
                and run_filter.lower() not in event.run.lower()
                and run_filter.lower() not in event.cmd_file.lower()
            ):
                continue
            if current_psu_name and Path(event.psu_log).name != current_psu_name:
                continue
            selected.append(event)
        if not selected:
            for event in events:
                if (
                    run_filter
                    and run_filter.lower() not in event.run.lower()
                    and run_filter.lower() not in event.cmd_file.lower()
                ):
                    continue
                selected.append(event)
        if not selected:
            return None

        selected.sort(key=lambda e: e.acq_cmd_time)
        run_start = min(e.acq_cmd_time for e in selected) - timedelta(seconds=20)
        run_end = max(e.check_end for e in selected) + timedelta(seconds=20)
        hk_run = [p for p in hk_points if run_start <= p.time <= run_end]
        state_series = ([p.time for p in hk_run], [p.state if p.state is not None else -1 for p in hk_run])
        moving_series = ([p.time for p in hk_run], [p.moving + 0.1 * p.homing_complete for p in hk_run])

        return {
            "events": [
                {
                    "acq_index": e.acq_index,
                    "acq_time": e.acq_cmd_time + timedelta(hours=1),
                    "check_start": e.check_start,
                    "check_end": e.check_end,
                    "median_ma": e.median_ma,
                    "expected_min": e.expected_min_ma,
                    "expected_max": e.expected_max_ma,
                    "resolved_states": e.resolved_states,
                    "result": e.result,
                }
                for e in selected
            ],
            "state_series": state_series,
            "moving_series": moving_series,
            "psu_ma_series": acq_visual_replay._build_psu_series(current_psu)[0::2]
            if isinstance(current_psu, Path)
            else None,
            "cursor_start": run_start,
            "cursor_end": run_end,
        }

    def _guess_replay_root() -> Path | None:
        logs = state.get("rs422_logs")
        psu_log = state.get("psu_log")
        paths: list[Path] = []
        if isinstance(logs, list):
            paths.extend([p for p in logs if isinstance(p, Path)])
        if isinstance(psu_log, Path):
            paths.append(psu_log)
        if not paths:
            return None
        try:
            common = os.path.commonpath([str((p.parent if p.is_file() else p)) for p in paths])
            return Path(common)
        except Exception:
            return paths[0].parent

    def _show_replay_suite_selector(_event=None):
        replay_root = _guess_replay_root()
        if replay_root is None or not replay_root.exists():
            messagebox.showinfo("Replay Suite", "Load data first so a replay root can be inferred.")
            return

        root = getattr(tk, "_default_root", None)
        owns_root = False
        if root is None:
            root = tk.Tk()
            root.withdraw()
            owns_root = True

        win = tk.Toplevel(root)
        win.title("Replay Suite")
        win.geometry("560x420")

        frame = tk.Frame(win)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        tk.Label(frame, text="Replay root folder:").grid(row=0, column=0, sticky="w")
        root_var = tk.StringVar(value=str(replay_root))
        tk.Entry(frame, textvariable=root_var).grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 8))

        tk.Label(frame, text="Run filter (optional):").grid(row=2, column=0, sticky="w")
        run_filter_var = tk.StringVar(value="")
        tk.Entry(frame, textvariable=run_filter_var).grid(row=3, column=0, columnspan=2, sticky="ew", pady=(0, 8))

        tk.Label(frame, text="Animation step (s, 0 disables):").grid(row=4, column=0, sticky="w")
        animation_var = tk.StringVar(value="2")
        tk.Entry(frame, textvariable=animation_var).grid(row=5, column=0, sticky="w", pady=(0, 12))

        checks_box = tk.LabelFrame(frame, text="Replayable Checks")
        checks_box.grid(row=6, column=0, sticky="nsew", padx=(0, 8), pady=(0, 8))
        include_acq_var = tk.BooleanVar(value=True)
        include_homing_var = tk.BooleanVar(value=False)
        tk.Checkbutton(checks_box, text="SCI ACQ current check", variable=include_acq_var).pack(
            anchor="w", padx=6, pady=4
        )
        tk.Checkbutton(checks_box, text="Homing complete check", variable=include_homing_var).pack(
            anchor="w", padx=6, pady=4
        )

        layers_box = tk.LabelFrame(frame, text="Replay Layers")
        layers_box.grid(row=6, column=1, sticky="nsew", pady=(0, 8))
        show_state_var = tk.BooleanVar(value=True)
        show_motor_var = tk.BooleanVar(value=True)
        show_raw_var = tk.BooleanVar(value=True)
        show_ma_var = tk.BooleanVar(value=True)
        tk.Checkbutton(layers_box, text="State changes", variable=show_state_var).pack(anchor="w", padx=6, pady=4)
        tk.Checkbutton(layers_box, text="Motor movement", variable=show_motor_var).pack(anchor="w", padx=6, pady=4)
        tk.Checkbutton(layers_box, text="PSU raw trace", variable=show_raw_var).pack(anchor="w", padx=6, pady=4)
        tk.Checkbutton(layers_box, text="PSU MA(5) trace", variable=show_ma_var).pack(anchor="w", padx=6, pady=4)
        inline_only = tk.Label(frame, text="Apply to the current matplotlib plotter, not external HTML.")
        inline_only.grid(row=7, column=0, columnspan=2, sticky="w", pady=(0, 6))

        frame.grid_columnconfigure(0, weight=1)
        frame.grid_columnconfigure(1, weight=1)

        def _browse_root():
            chosen = filedialog.askdirectory(initialdir=root_var.get() or str(replay_root), title="Select Replay Root")
            if chosen:
                root_var.set(chosen)

        def _apply_inline_replay(play: bool):
            logs_root = Path(root_var.get().strip())
            if not logs_root.exists():
                messagebox.showwarning("Replay Suite", f"Replay root does not exist:\n{logs_root}")
                return

            try:
                animation_step = float(animation_var.get().strip() or "0")
            except ValueError:
                messagebox.showwarning("Replay Suite", "Animation step must be numeric.")
                return

            try:
                overlay = _build_inline_replay_overlay(logs_root, run_filter_var.get().strip())
            except Exception as exc:
                messagebox.showerror("Replay Suite", f"Failed to build replay:\n{exc}")
                return

            if not overlay:
                messagebox.showinfo("Replay Suite", "No replay data matched the current selection.")
                return

            extra_fields = []
            if bool(show_state_var.get()):
                extra_fields.append("__REPLAY_STATE__")
            if bool(show_motor_var.get()):
                extra_fields.append("__REPLAY_MOVING__")
            state["replay_extra_fields"] = extra_fields
            state["replay_overlay"] = {
                "events": overlay["events"] if bool(include_acq_var.get()) else [],
                "state_series": overlay["state_series"],
                "moving_series": overlay["moving_series"],
                "show_psu_raw": bool(show_raw_var.get()),
                "show_psu_ma": bool(show_ma_var.get()),
                "show_state": bool(show_state_var.get()),
                "show_motor": bool(show_motor_var.get()),
                "show_homing": bool(include_homing_var.get()),
            }
            state["replay_cursor_time"] = overlay["cursor_start"]
            state["replay_cursor_bounds"] = (overlay["cursor_start"], overlay["cursor_end"])

            last_result = state.get("last_result")
            if isinstance(last_result, dict):
                _apply_all_analyses()
                _install_replay_cursor(play=play and animation_step > 0)
            win.destroy()

        def _clear_inline_replay():
            state["replay_overlay"] = None
            state["replay_extra_fields"] = []
            state["replay_cursor_time"] = None
            state["replay_cursor_bounds"] = None
            _stop_replay_timer()
            _clear_replay_cursor_artists()
            last_result = state.get("last_result")
            if isinstance(last_result, dict):
                _apply_all_analyses()

        btn_row = tk.Frame(frame)
        btn_row.grid(row=8, column=0, columnspan=2, pady=(6, 0), sticky="w")
        tk.Button(btn_row, text="Browse Root", command=_browse_root).pack(side="left", padx=(0, 8))
        tk.Button(btn_row, text="Apply", command=lambda: _apply_inline_replay(False)).pack(side="left", padx=(0, 8))
        tk.Button(btn_row, text="Apply + Play", command=lambda: _apply_inline_replay(True)).pack(
            side="left", padx=(0, 8)
        )
        tk.Button(btn_row, text="Clear Replay", command=_clear_inline_replay).pack(side="left", padx=(0, 8))
        tk.Button(btn_row, text="Close", command=win.destroy).pack(side="left")

        win.lift()
        win.attributes("-topmost", True)
        win.after(250, lambda: win.attributes("-topmost", False))

        if owns_root:

            def _close_and_cleanup():
                win.destroy()
                root.destroy()

            win.protocol("WM_DELETE_WINDOW", _close_and_cleanup)
            win.mainloop()

    def _sync_custom_axes(view=None):
        if view is None:
            view = primary_view
        custom_fields = state.get("custom_fields")
        if not isinstance(custom_fields, list):
            custom_fields = []
            state["custom_fields"] = custom_fields
        replay_extra_fields = state.get("replay_extra_fields")
        if not isinstance(replay_extra_fields, list):
            replay_extra_fields = []
            state["replay_extra_fields"] = replay_extra_fields
        combined_fields = [*replay_extra_fields, *custom_fields]

        existing = view.get("custom_axes")
        if isinstance(existing, list):
            for _field, ax in existing:
                try:
                    ax.remove()
                except Exception:
                    pass

        n = len(combined_fields)
        if n == 0:
            view["custom_axes"] = []
            if view is primary_view:
                state["custom_axes"] = []
            return

        fig = view["fig"]
        ax_mwir = view["axes"]["mwir"]
        panel_h = 0.085
        gap = 0.012
        bottom_start = 0.045
        custom_axes = []
        for i, field in enumerate(combined_fields):
            y = bottom_start + (n - 1 - i) * (panel_h + gap)
            ax = fig.add_axes((0.08, y, 0.86, panel_h), sharex=ax_mwir)
            custom_axes.append((field, ax))
        view["custom_axes"] = custom_axes
        if view is primary_view:
            state["custom_axes"] = custom_axes

    def _apply_analysis(result, view=None):
        if view is None:
            view = primary_view
        fig = view["fig"]
        axes = view["axes"]
        ax_temp = axes["temp"]
        ax_volt = axes["volt"]
        ax_err = axes["err"]
        ax_psu_ch3 = axes["psu_ch3"]
        ax_psu_ch4 = axes["psu_ch4"]
        ax_swir = axes["swir"]
        ax_mwir = axes["mwir"]
        if view is primary_view:
            state["last_result"] = result
        panel_visibility = state.get("panel_visibility")
        if not isinstance(panel_visibility, dict):
            panel_visibility = {k: True for k in PANEL_ORDER}
            state["panel_visibility"] = panel_visibility
        selected_params = state.get("selected_params")
        if not isinstance(selected_params, dict):
            selected_params = {k: set(v) for k, v in PARAM_OPTIONS.items()}
            state["selected_params"] = selected_params

        display_sci_axis_mode = state.get("sci_axis_display_mode")
        if display_sci_axis_mode not in ("abs_steps", "time"):
            display_sci_axis_mode = result["sci_axis_mode"]
            state["sci_axis_display_mode"] = display_sci_axis_mode
        _update_sci_axis_button_label()

        _sync_custom_axes(view)
        custom_axes = view.get("custom_axes")
        if not isinstance(custom_axes, list):
            custom_axes = []

        custom_series = {}
        hk_packets = result.get("hk_packets")
        if isinstance(hk_packets, list):
            for field_name, _ax in custom_axes:
                if field_name == "__REPLAY_STATE__":
                    replay_overlay = state.get("replay_overlay")
                    if isinstance(replay_overlay, dict):
                        custom_series[field_name] = replay_overlay.get("state_series")
                elif field_name == "__REPLAY_MOVING__":
                    replay_overlay = state.get("replay_overlay")
                    if isinstance(replay_overlay, dict):
                        custom_series[field_name] = replay_overlay.get("moving_series")
                else:
                    source_name, parameter_name = _split_custom_field_key(field_name)
                    if source_name == "SCI":
                        sci_packets = result.get("sci_packets")
                        custom_series[field_name] = build_sci_field_series(
                            sci_packets if isinstance(sci_packets, list) else [],
                            parameter_name,
                            result.get("sci_datetimes"),
                        )
                    else:
                        custom_series[field_name] = build_hk_field_series(hk_packets, parameter_name)

        _draw_all_axes(
            ax_temp,
            ax_volt,
            ax_err,
            ax_psu_ch3,
            ax_psu_ch4,
            ax_swir,
            ax_mwir,
            fig,
            result["hk_timestamps"],
            result["temp_data"],
            result["sci_temp_data"],
            result["volt_data"],
            result["gaps"],
            result["temp_jumps"],
            result["volt_jumps"],
            result["sci_datetimes"],
            result["sci_abs_steps"],
            result["sci_sample_modes"],
            result["swir_low"],
            result["swir_med"],
            result["swir_high"],
            result["mwir_low"],
            result["mwir_med"],
            result["mwir_high"],
            result["packet_boundaries"],
            result["psu_data"],
            result["error_events"],
            result["err_ts"],
            result["err_data"],
            panel_visibility,
            selected_params,
            custom_axes,
            custom_series,
            state.get("replay_overlay"),
        )

        cid = view.get("cid")
        if isinstance(cid, int):
            fig.canvas.mpl_disconnect(cid)
            view["cid"] = None
        pick_cid = view.get("pick_cid")
        if isinstance(pick_cid, int):
            fig.canvas.mpl_disconnect(pick_cid)
            view["pick_cid"] = None
        view["click_handler"] = None

        popup_events = [evt for evt in result["error_events"] if evt[1] or evt[2] or evt[3]]
        view["error_events"] = result["error_events"]
        if view is primary_view:
            state["error_events"] = result["error_events"]

        click_axes = []
        if panel_visibility.get("temp", True):
            click_axes.append(ax_temp)
        if panel_visibility.get("volt", True):
            click_axes.append(ax_volt)
        if panel_visibility.get("err", True):
            click_axes.append(ax_err)
        if panel_visibility.get("psu_ch3", True):
            click_axes.append(ax_psu_ch3)
        if panel_visibility.get("psu_ch4", True):
            click_axes.append(ax_psu_ch4)
        if panel_visibility.get("swir", True):
            click_axes.append(ax_swir)
        if panel_visibility.get("mwir", True):
            click_axes.append(ax_mwir)
        for _field, ax_custom in custom_axes:
            click_axes.append(ax_custom)

        # Enable Matplotlib's native picking as a second, independent route to
        # the value handler.  The normal axes click remains available too.
        for click_ax in click_axes:
            for line in click_ax.lines:
                label = line.get_label()
                if label and not label.startswith("_") and label != "Error":
                    line.set_picker(8)
            for collection in click_ax.collections:
                label = collection.get_label()
                if label and not label.startswith("_"):
                    collection.set_picker(True)

        hdlr = ClickHandler(
            result["sci_datetimes"],
            result["sci_abs_steps"],
            "abs_steps",
            result["sci_abs_steps"],
            result["swir_low"],
            result["swir_med"],
            result["swir_high"],
            result["mwir_low"],
            result["mwir_med"],
            result["mwir_high"],
            result["packet_boundaries"],
            ax_swir,
            ax_mwir,
            popup_events,
            tuple(click_axes),
        )
        # Matplotlib stores a weak reference to bound callback methods.  Keep
        # the handler itself alive for as long as this connection is active.
        view["click_handler"] = hdlr
        view["cid"] = fig.canvas.mpl_connect("button_press_event", hdlr.on_click)
        view["pick_cid"] = fig.canvas.mpl_connect("pick_event", hdlr.on_pick)
        if view is primary_view:
            state["click_handler"] = hdlr
            state["cid"] = view["cid"]
            state["pick_cid"] = view["pick_cid"]
        if popup_events:
            print(
                "\nClick near red error lines for popup details, use the Errors button for full list,"
                " or click near any plotted data point to show its exact X/Y values."
            )
        elif result["sci_datetimes"]:
            print("\nUse the Errors button for full list, or click near any plotted data point for exact X/Y values.")
        else:
            print(
                "\nUse the Errors button for error transitions, or click near any plotted data point for exact X/Y values."
            )

        fig.suptitle(
            _title_for_logs(result["valid_logs"]),
            fontsize=_scaled_font_size(13),
            fontweight="bold",
            y=0.985,
        )
        fig.canvas.draw_idle()
        if view is primary_view:
            _install_replay_cursor(play=False)

    def _create_plot_view():
        view_fig, view_axes = plt.subplots(7, 1, figsize=(16, 21), sharex=True)
        view_fig.subplots_adjust(top=0.90, hspace=0.35)
        view = {
            "fig": view_fig,
            "axes": dict(
                zip(
                    ("temp", "volt", "err", "psu_ch3", "psu_ch4", "swir", "mwir"),
                    view_axes,
                )
            ),
            "custom_axes": [],
            "cid": None,
            "pick_cid": None,
            "click_handler": None,
            "error_events": [],
        }
        view_buttons = []
        control_axes = []
        for x, label, callback, face, hover in (
            (0.32, "Plots", _show_plot_selector, "#dfe7ff", "#bfd1ff"),
            (0.44, "Params", _show_parameter_selector, "#dff7e6", "#b8ecc5"),
        ):
            button_ax = view_fig.add_axes((x, 0.92, 0.11, 0.024))
            button = _make_legend_button(button_ax, label, face=face, hover=hover)
            button.on_clicked(callback)
            view_buttons.append(button)
            control_axes.append(button_ax)
        _install_plot_only_save(view_fig, control_axes)
        view["buttons"] = view_buttons
        view_fig.show()
        return view

    def _apply_all_analyses():
        results = state.get("results")
        views = state.get("views")
        if not isinstance(results, list) or not isinstance(views, list):
            return
        for result, view in zip(results, views):
            _apply_analysis(result, view)

    def _set_analysis_results(results):
        results = [result for result in results if isinstance(result, dict)]
        if not results:
            return

        views = state["views"]
        while len(views) > len(results):
            view = views.pop()
            if view is not primary_view:
                plt.close(view["fig"])
        while len(views) < len(results):
            views.append(_create_plot_view())

        state["results"] = results
        state["last_result"] = results[0]
        _apply_all_analyses()

    def _reload(_event=None):
        print("\n--- Reload ---")
        logs = state.get("rs422_logs")
        if not isinstance(logs, list):
            logs = []
            state["rs422_logs"] = logs
        ob_logs = state.get("ob_logs")
        if not isinstance(ob_logs, list):
            ob_logs = []
            state["ob_logs"] = ob_logs
        psu_log = state.get("psu_log")
        if psu_log is not None and not isinstance(psu_log, Path):
            psu_log = None
            state["psu_log"] = None

        rs422_logs = discover_rs422_logs(logs)
        results = []
        if rs422_logs:
            for log_path in rs422_logs:
                result = _analyze([log_path], psu_log)
                if result is not None:
                    results.append(result)
            if ob_logs:
                ob_result = _analyze([], psu_log, ob_logs)
                if ob_result is not None:
                    results.append(ob_result)
        else:
            result = _analyze([], psu_log, ob_logs)
            if result is not None:
                results.append(result)
        if not results:
            return
        _set_analysis_results(results)

    def _open_rs422(_event=None):
        logs = state.get("rs422_logs")
        if not isinstance(logs, list):
            logs = []
        chosen = _pick_rs422_files(logs)
        if not chosen:
            return
        state["rs422_logs"] = chosen
        print("Selected RS422 logs:")
        for p in chosen:
            print(f"  - {p}")
        _reload()

    def _open_ob(_event=None):
        current = state.get("ob_logs")
        if not isinstance(current, list):
            current = []
        chosen = _pick_ob_files(current)
        if not chosen:
            return
        state["ob_logs"] = chosen
        # Native OB selection should use its matching PSU log automatically;
        # the user can still override it afterwards with Open PSU.
        state["psu_log"] = None
        print("Selected OB log input(s); matching HK/SCI/PSU siblings will be auto-discovered:")
        for p in chosen:
            print(f"  - {p}")
        _reload()

    def _open_psu(_event=None):
        current = state.get("psu_log")
        if current is not None and not isinstance(current, Path):
            current = None
        chosen = _pick_psu_file(current)
        if chosen is None:
            return
        state["psu_log"] = chosen
        print(f"Selected PSU log: {chosen}")
        _reload()

    btn_plots.on_clicked(_show_plot_selector)
    btn_params.on_clicked(_show_parameter_selector)
    btn_replay.on_clicked(_show_replay_suite_selector)
    btn_axis.on_clicked(_toggle_sci_axis_mode)
    btn_errors.on_clicked(_show_errors_popup)
    btn_rs422.on_clicked(_open_rs422)
    btn_ob.on_clicked(_open_ob)
    btn_psu.on_clicked(_open_psu)
    btn_reload.on_clicked(_reload)

    # Initial load
    _reload()

    try:
        plt.show(block=True)
    except TypeError:
        plt.show()


if __name__ == "__main__":
    main()
