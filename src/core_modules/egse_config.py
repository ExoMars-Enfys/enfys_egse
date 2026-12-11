import logging
from datetime import datetime
from pathlib import Path
from queue import Queue
from typing import Any

# ----Initialisation--------------------------------------------------------------------------------
DEBUG_LEVEL = logging.INFO
DEFAULT_PREFIX = datetime.now().strftime("%Y%m%dT%H%M%S")
DEFAULT_PATH = Path.cwd() / "logs" / DEFAULT_PREFIX
DEFAULT_EB_PATH = r"C:\wdir\EB_EGSE"
DEFAULT_STARTUP_MODE = "OB"

DEFAULT_OB_COM_PORT = 12
DEFAULT_CMD_SPEED = "Fast"  # "Steady" or "Fast"
EXP_MODEL_ID = 7

# Show the EB-only mask switch and live MMS fault-injection script in the GUI.
SHOW_MMS_TEST_TOOLS = False

# PSU Config
PSU_COM_PORT = 3
PSU_LOGGING_FREQ = 10  # in HZ


SCI_RESP_MARGIN = 0.020  # seconds
LOG_PREFIX = DEFAULT_PREFIX
LOG_PATH = DEFAULT_PATH

# ----Program Variables-----------------------------------------------------------------------------
# Set by EGSE.py do not write here.
ACK_LOG_FH: Any = None
CMD_LOG_FH: Any = None
HK_LOG_FH: Any = None
SCI_LOG_FH: Any = None

# HK queue
hk_queue = Queue(maxsize=100)
# hk_explorer_queue = Queue(maxsize=100)
eb_post_queue = Queue(maxsize=100)
psu_queue = Queue(maxsize=100)
sci_queue = Queue(maxsize=100)

# Enable the -55 C INST FFT sequence and its temporary MMS OB TRP mask.
INST_FFT_COLD_CASE: bool = True





# ----MMS Configuration-----------------------------------------------------------------------------
# Session-only GUI mode for EB-only/no-OB tests. Applies the three no-OB masks
# without disabling MMS or changing the individual script masks below.
MMS_EB_ONLY_TEST_MODE: bool = False

# When True, OB_GENERAL_ERROR in the EB ERROR_FLAGS is excluded from MMS trigger conditions.
# OB_GENERAL_ERROR is a sticky bit that may linger after the OB error has already cleared.
# Set to False to allow OB_GENERAL_ERROR to trigger MMS actions.
MMS_MASK_OB_GENERAL_ERROR: bool = False

# When True, all OB voltage/temperature limit checks (OB FPGA rails and OB thermistors)
# are excluded from MMS trigger conditions. Intended for EB-only runs without an OB
# attached, where every OB channel reads out of limits.
MMS_MASK_OB_LIMIT_CHECKS: bool = False

# Runtime mask managed by the INST FFT cold case. When active, excludes the
# four OB thermistor limits and aggregate OB_FDIR_ALARM flag from MMS.
MMS_MASK_OB_TRPS: bool = False

# When True, OB_UNRESPONSIVE in the EB ERROR_FLAGS is excluded from MMS trigger
# conditions. Intended for EB-only runs where the EB flags the missing OB.
MMS_MASK_OB_UNRESPONSIVE: bool = False

# When True, RS485_RECEIVE_ERROR and RS485_TRANSMIT_ERROR in the EB ERROR_FLAGS
# are excluded from MMS trigger conditions. RS485 is the EB<->OB interface, so
# these bits can assert when running without an OB attached.
MMS_MASK_RS485_ERRORS: bool = False


CMD_SPEED_DICT = {
    "Steady": 0.25,
    "Fast": 0.05,
}

# Model bitmap mapping for the OB/EB instrument. DEM is the BB2 device variant,
# which uses the 3-bit value 010.
MODEL_OPTIONS = [
    "DEV",
    "IFM",
    "DEM",
    "Firmware TB",
    "EM",
    "FM",
    "FS",
    "CMOD EGSE",
]
MODEL_BITMAPS = {
    "DEV": "000",
    "IFM": "001",
    "DEM": "010",
    "BB2": "010",
    "Firmware TB": "011",
    "EM": "100",
    "FM": "101",
    "FS": "110",
    "CMOD EGSE": "111",
}

# Scope Config (Tektronix MSO44B, direct-cabled LAN link — see tek_scope_api)
SCOPE_VISA_RESOURCE = "TCPIP0::169.254.9.67::INSTR"

# EGSE PSU output settings.
CH1_OVP = 12.5
CH1_I = 0.150
CH2_OVP = 12.5
CH2_I = 0.150
CH3_OVP = 5.5
CH3_I = 0.150
ROV_HTR_OVP = 30
ROV_HTR_I = 0.05
EB_OVP = 30
EB_I = 0.5

# ----Bus Voltage Settings-------------------------------------------------------------
# Bus voltage settings for different modes and channels (Min, Nominal, Max)
BUS_VOLTAGES = {
    "OB": {
        "CH1": {"MIN": 11.2, "NOM": 12.0, "MAX": 13.2},
        "CH2": {"MIN": 11.2, "NOM": 12.0, "MAX": 13.2},
        "CH3": {"MIN": 4.8, "NOM": 5.0, "MAX": 5.5},
    },
    "EB": {
        "CH3": {"MIN": 26.0, "NOM": 28.0, "MAX": 29.4},
        "CH4": {"MIN": 26.0, "NOM": 28.0, "MAX": 29.4},
    },
}



def _model_bitmap_value(model: str) -> int:
    value = MODEL_BITMAPS.get(model, model)
    if isinstance(value, str):
        if set(value).issubset({"0", "1"}):
            return int(value, 2)
        try:
            return int(value, 10)
        except ValueError:
            return int(str(value), 10)
    return int(value)


def set_expected_model_id(model: str | None) -> int:
    global EXP_MODEL_ID
    if not model:
        EXP_MODEL_ID = _model_bitmap_value("CMOD EGSE")
        return EXP_MODEL_ID
    EXP_MODEL_ID = _model_bitmap_value(model)
    return EXP_MODEL_ID
