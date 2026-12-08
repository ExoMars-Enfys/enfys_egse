from __future__ import annotations

import math
from typing import Any

from utility_modules import hk_conversions
from utility_modules.eb_packet_utility import adu_to_temp
from widget_modules import monitoring_limits

_SYSTEMS = (
    ("digital", "Digital board", "DIGITAL_TRP", "OB_DIGITAL_TRP", "ob_digital_trp"),
    ("detector", "Detector board", "DETEC_TRP", "OB_DETECTOR_TRP", "ob_detector_trp"),
    ("mechanism", "Mechanism board", "MECH_TRP", "OB_MECHANISM_TRP", "ob_mechanism_trp"),
    ("motor", "Motor", "MOTOR_TRP", "OB_MOTOR_TRP", "ob_motor_trp"),
)
_POWER_FLAGS = {
    "digital": "OB_5V_ENABLED",
    "detector": "OB_DETECTOR_BOARD_ENABLED",
    "mechanism": "OB_MECHANISM_BOARD_ENABLED",
    "motor": "OB_MECHANISM_BOARD_ENABLED",
}
_POWER_MASKS = {"detector": 0x02, "mechanism": 0x01, "motor": 0x01}


def _value(packet: Any, name: str) -> Any:
    if isinstance(packet, dict):
        return packet.get(name)
    return getattr(packet, name, None)


def _ob_temperature(packet: Any, mode: str, native_field: str, embedded_field: str) -> float | None:
    if mode == "EB":
        value = hk_conversions.decode_field(packet, embedded_field)
    else:
        raw = _value(packet, native_field)
        if raw is None:
            return None
        try:
            value = adu_to_temp(int(raw) >> 4)
        except (TypeError, ValueError, OverflowError):
            return None
    if value is None or not math.isfinite(float(value)):
        return None
    return float(value)


def classify_fdir_temperature(temperature_c: float | None, limit_key: str) -> str:
    """Classify a temperature against the same warning/alarm bands used by FDIR."""
    if temperature_c is None or not math.isfinite(float(temperature_c)):
        return "unknown"
    limit = monitoring_limits.get_limit(limit_key)
    warning = limit.warning_real
    alarm = limit.alarm_real
    if warning is not None and warning[0] <= temperature_c <= warning[1]:
        return "normal"
    if alarm is not None and alarm[0] <= temperature_c <= alarm[1]:
        return "warning"
    return "alarm"


def _powered(packet: Any, mode: str, key: str) -> bool | None:
    if mode == "EB":
        instrument_flags = _value(packet, "INSTR_STATUS_FLAGS")
        flag_name = _POWER_FLAGS[key]
        flag_value = _value(instrument_flags, flag_name) if instrument_flags is not None else None
        if flag_value is not None:
            return bool(flag_value)

    power_status = _value(packet, "PWR_STAT")
    if power_status is None:
        power_status = _value(packet, "OB_POWER_STATUS")
    if power_status is None:
        if key == "digital" and _value(packet, "DIGITAL_TRP") is not None:
            return True
        return None

    mask = _POWER_MASKS.get(key)
    if mask is None:
        return None
    try:
        return bool(int(power_status) & mask)
    except (TypeError, ValueError, OverflowError):
        return None


def build_cad_viewer_snapshot(packet: Any, mode: str) -> dict[str, Any]:
    """Create a JSON-ready, read-only snapshot for the isolated CAD viewer."""
    normalized_mode = str(mode).upper()
    systems: dict[str, dict[str, Any]] = {}
    for key, label, native_field, embedded_field, limit_key in _SYSTEMS:
        temperature = _ob_temperature(packet, normalized_mode, native_field, embedded_field)
        limits = monitoring_limits.get_limit(limit_key)
        systems[key] = {
            "label": label,
            "temperature_c": temperature,
            "fdir_state": classify_fdir_temperature(temperature, limit_key),
            "powered": _powered(packet, normalized_mode, key),
            "warning_limits_c": limits.warning_real,
            "alarm_limits_c": limits.alarm_real,
        }

    raw_position = _value(packet, "MTR_ABS_STEPS")
    if raw_position is None:
        raw_position = _value(packet, "OB_MOTOR_ABS_STEPS")
    try:
        position = int(raw_position) if raw_position is not None and not isinstance(raw_position, bool) else None
    except (TypeError, ValueError, OverflowError):
        position = None

    operating_state = _value(packet, "CURRENT_OPERATING_STATE")
    acquiring = int(operating_state) == 0x08 if operating_state is not None else None
    return {
        "mode": normalized_mode,
        "position": position,
        "acquiring": acquiring,
        "systems": systems,
    }
