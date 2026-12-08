"""EB test configuration."""

# EB heater enable cutoff: +40 C represented as a 12-bit TRP ADU.
HEATER_ENABLE_MAX_TRP_ADU = 2160 #2047 for 0oC 2160 for 30oC
# TEC current configuration used by FFT and power-state verification.
# Change these values together when a different TEC clamp is required.
TEC_CURRENT_SETPOINT_ADU = 3550  # Commanded SET_TEC_CURRENT value (0x0E66)
TEC_SETPOINT = 0xC018 #(-350C = 0xC018 - -65oC = 0xEEF7)
TEC_EXPECTED_CURRENT_A = 0.90  # Expected measured EB_TEC_DRIVE_CURRENT, amps
TEC_CURRENT_TOLERANCE_A = 0.05  # Allowed +/- current tolerance, amps

# Expected firmware/table CRCs reported in the EB POST packet. Keep in one
# place so image/table updates only require a change here.
POST_EXPECTED_CRC = {  # CRCs for combined patch v3.2.8 and v3.6.2
    "ASW_IMAGE_1_CRC": 0x06C6,
    "ASW_IMAGE_2_CRC": 0x7686,
    "ASW_IMAGE_3_CRC": 0xA959,
    "ASW_IMAGE_4_CRC": 0x5CEC,
    "ASW_IMAGE_5_CRC": 0x49D9,
    "BSW_IMAGE_CRC": 0xD2D7,
    "MEASUREMENT_TABLE_CRC": 0xF007, # msrmt table from 3.9.2 release
}

# ----Power State Limits based on Model-------------------------------------------------------------
# States whose MODEL_CONSUMPTION values already include heater (OB Heating) power.
# When one of these states is used in consumption_check, heater sub-states (MechHTR/DetHTR)
# must NOT be added again from verify_heater_states — they are already baked in.
# State2 = OB Heating
# State3 = OB Heating + Powered On
# State4 = OB Heating + Powered On + TEC at 0.9A
# State7 = All Active (OB Heating + Powered On + TEC at 0.9A + Moving)
HEATER_INCLUSIVE_STATES: frozenset[str] = frozenset({"State2", "State3", "State4", "State7"})

# Power consumption (mA) per state for each model
# State Map :
# State1 : Safe
# State2 : OB Heating
# State3 : OB Heating + Powered On
# State4 : OB Heating + Powered On + TEC at 0.9A
# State5 : Powered On + TEC at 0.9A
# State6 : ACQ
# State7 : All Active - OB Heating + Powered On + TEC at 0.9A + Moving

MODEL_CONSUMPTION = {
    "IFM": {
            "State1": 87,
            "State2": 160,
            "State3": 179,
            "State4": 327,
            "State5": 266,
            "State6": 207,
            "State7": 380,
            "Standby": 101,
            "Mech": 4,
            "Det": 12,
            "DetHTR": 21,
            "MechHTR": 42,
            "Moving": 53,
            "TEC_0_9A": 130,
            "TEC35": 100,
            "TEC65": 140,
        },
    "DEM": {
        "State1": 87,
        "State2": 160,
        "State3": 179,
        "State4": 327,
        "State5": 266,
        "State6": 207,
        "State7": 380,
        "Standby": 101,
        "Mech": 4,
        "Det": 12,
        "DetHTR": 21,
        "MechHTR": 42,
        "Moving": 53,
        "TEC_0_9A": 130,
        "TEC35": 100,
        "TEC65": 140,
    },
    "EM": {  # Consumption Dictionary for EMC
        "State1": 90,  # 90 - EMC | 84 - FFT |
        "State2": 170,  # 170 - EMC | 163 - FFT |
        "State3": 190,  # 190 - EMC | 180 - FFT |
        "State4": 320,  # 320 - EMC | 310 - FFT |
        "State5": 255,  # 255 - EMC | 240 - FFT |
        "State6": 200,  # pretty much same (200)
        "State7": 370,  # 370 - EMC | 360 - FFT |
        "Standby": 110,  # 110 - EMC | 103 - FFT |
        "Mech": 4,
        "Det": 10,
        "DetHTR": 19,
        "MechHTR": 38,
        "Moving": 50,
        "TEC_0_9A": 130,  # changed to 120 for max, changed to 140 for min
        "TEC35": 100,
        "TEC65": 140,  #! need to probably check and update
    },
    "PFM": {
        "State1": 83,   # 95 - EMC | 84 - FFT
        "Standby": 103, # 117 - EMC | 103 - FFT
        "State2": 165,  # 175 - EMC | 163 - FFT
        "State3": 180,  # 190 - EMC | 180 - FFT
        "State4": 300,  # 325 - EMC | 310 - FFT
        "State5": 245,  # 255 - EMC | 230 - FFT
        "State6": 200,  #Pretty much same
        "State7": 365,  # 380 - EMC | 360 - FFT
        "Mech": 4,
        "Det": 10,
        "DetHTR": 19,
        "MechHTR": 38,
        "Moving": 50,
        "TEC_0_9A": 130,
        "TEC35": 100,
        "TEC65": 140,  #! need to probably check and update
    },
    "FS": {
        "State1": 85,
        "State2": 105,
        "State3": 125,
        "State4": 145,
        "State5": 165,
        "State6": 185,
        "State7": 205,
        "Standby": 95,
    },
}

# Total PSU EB input-current expectations from the current-consumption analysis
# workbook. FM uses its PFM projection where the workbook does not list a direct
# FM measurement. At 28 V, FM values include the state-specific EMC-over-FFT
# offsets for inrush testing. Values are in mA; the workbook specifies a +/-10 mA tolerance.
PSU_CONSUMPTION_TOLERANCE_MA = 10.0
PSU_CONSUMPTION_VOLTAGE_TOLERANCE_V = 0.5
PSU_MODEL_CONSUMPTION_BY_VOLTAGE_MA = {
    26.0: {
        "EM": {
            "State1": 89.0,
            "State2": 173.0,
            "State3": 191.0,
            "State4": 330.0,
            "State5": 263.0,
            "State6": 216.0,
            "State7": 385.0,
        },
        "FM": {
            "State1": 89.00,
            "Standby": 115,
            "State2": 180,
            "State3": 195,
            "State4": 335,
            "State5": 270,
            "State6": 225,
            "State7": 405,
        },
    },
    28.0: {
        "EM": {
            "State1": 85.0, #EMC
            "Standby": 103.0,
            "State2": 163.22,
            "State3": 180.04,
            "State4": 310.0,
            "State5": 244.76,
            "State6": 203.9,
            "State7": 356.22,
        },
        "FM": {
            "State1": 83,   # 95 - EMC | 84 - FFT
            "Standby": 103, # 117 - EMC | 103 - FFT
            "State2": 165,  # 175 - EMC | 163 - FFT
            "State3": 180,  # 190 - EMC | 180 - FFT
            "State4": 300,  # 325 - EMC | 310 - FFT
            "State5": 245,  # 255 - EMC | 230 - FFT
            "State6": 200,  #Pretty much same
            "State7": 365,  # 380 - EMC | 360 - FFT
            "Mech": 4,
            "Det": 10,
            "DetHTR": 19,
            "MechHTR": 38,
            "Moving": 50,
            "TEC_0_9A": 130,
            "TEC35": 100,
            "TEC65": 140,  #! need to probably check and update
        },
    },
    29.4: {
        "EM": {
            "State1": 83.0,
            "State2": 157.0,
            "State3": 173.0,
            "State4": 296.0,
            "State5": 237.0,
            "State6": 194.0,
            "State7": 344.0,
        },
        "FM": {
            "State1": 83,
            "Standby": 105,
            "State2": 165,
            "State3": 180,
            "State4": 300,
            "State5": 245,
            "State6": 200,
            "State7": 365,
        },
    },
}
# ----Monitoring Limits-----------------------------------------------------------------------------
# Real-space limits (engineering units) from TM reference table
WLIM_EB_12V = (11.0, 13.0)
ALIM_EB_12V = (10.5, 13.5)

WLIM_EB_NEG12V = (-13.0, -11.0)
ALIM_EB_NEG12V = (-13.5, -10.5)

WLIM_EB_5V = (4.5, 5.5)
ALIM_EB_5V = (4.0, 6.0)

WLIM_EB_3V3 = (3.0, 3.45)
ALIM_EB_3V3 = (3.0, 3.6)

# EB TEC rail is upper-bound monitored only per table (low side not monitored)
WLIM_EB_TEC_RAIL = (None, 3.25)
ALIM_EB_TEC_RAIL = (None, 3.5)
WLIM_EB_TEC_RAIL_ADU = (0, 42598)
ALIM_EB_TEC_RAIL_ADU = (0, 45875)

# SET_FDIR uses zero for table entries marked "Not Monitored".
FDIR_NOT_MONITORED_ADU = 0

WLIM_EB_MCU_INTERNAL_TEMP = (-45, 125)
ALIM_EB_MCU_INTERNAL_TEMP = (-50, 135)

WLIM_EB_INTERNAL_TRP_TEMP = (-42, 70)
ALIM_EB_INTERNAL_TRP_TEMP = (-45, 90)

WLIM_EB_PSU_BOARD_TEMP = (-45, 110)
ALIM_EB_PSU_BOARD_TEMP = (-50, 120)

# ADU-space limits derived from conversion formulas in utility_modules/hk_conversions.py
# and utility_modules/eb_packet_utility.py
WLIM_EB_12V_ADU = (27463, 32456)
ALIM_EB_12V_ADU = (26214, 33704)

WLIM_EB_NEG12V_ADU = (28836, 34079)
ALIM_EB_NEG12V_ADU = (27525, 35389)

WLIM_EB_5V_ADU = (29445, 35988)
ALIM_EB_5V_ADU = (26173, 39260)

WLIM_EB_3V3_ADU = (39318, 45216)
ALIM_EB_3V3_ADU = (39318, 47182)

WLIM_EB_MCU_INTERNAL_TEMP_ADU = (13926, 24310)
ALIM_EB_MCU_INTERNAL_TEMP_ADU = (13621, 24921)

# EB thermistor ADU limits (decode_eb_trps conversion; temperature decreases with ADU)
WLIM_EB_INTERNAL_TRP_TEMP_ADU = (30992, 65238)
ALIM_EB_INTERNAL_TRP_TEMP_ADU = (21269, 65297)

WLIM_EB_PSU_BOARD_TEMP_ADU = (14121, 65297)
ALIM_EB_PSU_BOARD_TEMP_ADU = (11469, 65373)

# OB FDIR thermistor limits. The EB monitors these relayed OB values.
WLIM_DIGITAL_BOARD_TPR = (-45, 45)
ALIM_DIGITAL_BOARD_TPR = (-50, 50)
WLIM_DIGITAL_BOARD_TPR_ADU = (1849, 2212)
ALIM_DIGITAL_BOARD_TPR_ADU = (1825, 2229)

WLIM_DETECTOR_BOARD_TPR = (-45, 45)
ALIM_DETECTOR_BOARD_TPR = (-50, 50)
WLIM_DETECTOR_BOARD_TPR_ADU = (1849, 2212)
ALIM_DETECTOR_BOARD_TPR_ADU = (1825, 2229)

WLIM_MECHANISM_BOARD_TPR = (-45, 45)
ALIM_MECHANISM_BOARD_TPR = (-50, 50)
WLIM_MECHANISM_BOARD_TPR_ADU = (1849, 2212)
ALIM_MECHANISM_BOARD_TPR_ADU = (1825, 2229)

WLIM_MOTOR_TPR = (-45, 45)
ALIM_MOTOR_TPR = (-50, 58)
WLIM_MOTOR_TPR_ADU = (1849, 2212)
ALIM_MOTOR_TPR_ADU = (1825, 2255)

# Qualification-time OB TRP bounds used by background checks.
LIM_DIGITAL_BOARD_TPR_ADU = (1823, 2229)
LIM_DETECTOR_BOARD_TPR_ADU = (1823, 2229)
LIM_MECHANISM_BOARD_TPR_ADU = (1823, 2229)
LIM_MOTOR_TPR_ADU = (1823, 2255)

