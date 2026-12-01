# ----Module Imports--------------------------------------------------------------------------------
# Std library
import logging

# Additional libraries
from abc import abstractmethod
from datetime import datetime
from types import SimpleNamespace
from typing import Any

import bitstruct
import crc8
import serial.rs485
from bitstruct import unpack_from as upf

# Local modules
# core
from core_modules import cmd_ids as cmd_ids
from core_modules import egse_config
from core_modules import tmstruct as tmstruct

# utilities
from utility_modules import comms as comms
from utility_modules import tc as tc
from utility_modules import tm as tm

info_log = logging.getLogger("info_log")


# ----Class definitions-----------------------------------------------------------------------------
class Response:
    """Class Definition for the raw response received from the serial port."""

    def __init__(self, raw_bytes):
        self.raw_bytes = raw_bytes
        self.get_cmd_mod_id()
        self.verify_cmd_id()
        self.verify_model_id()
        self.verify_crc()

    def get_cmd_mod_id(self):
        """Extract the command and module IDs from the raw bytes."""
        self.mod_id = upf("u3", self.raw_bytes, offset=0)[0]
        self.cmd_id = upf("u4", self.raw_bytes, offset=4)[0]

    def verify_cmd_id(self):
        """Verify that the command ID matches one of the expected values and set the command type accordingly."""
        if self.cmd_id in cmd_ids.cmd_ids:
            self.cmd_type = cmd_ids.cmd_ids.get(self.cmd_id)
        else:
            self.cmd_type = "UNKOWN"
            info_log.error(f"CMD ID Not Found. Got:{self.cmd_id}")

    def verify_model_id(self):
        """Verify that the model ID matches the expected value."""
        if self.mod_id != egse_config.EXP_MODEL_ID:
            info_log.error(f"Model ID not as expected. Expected:{egse_config.EXP_MODEL_ID}, Got: {self.mod_id}")

    def verify_crc(self):
        """Calculate the CRC8 of the raw bytes and compare it to the expected value. The CRC8 should be 0x00 if the data is correct."""
        self.hash = crc8.crc8()
        if self.hash.update(self.raw_bytes).hexdigest() != "00":
            info_log.error(
                f"Incorrect CRC8. Calculated: 0x{self.hash.hexdigest()}. For Packet {bytes.hex(self.raw_bytes, ' ', 2)}"
            )


class TM:
    """Parent Class Definition for all TM responses. Reads the raw bytes from the response and parses them based on the dictionary defined in tmstruct.py"""

    # TODO Be consistent with how the bytes are named when they unpacked to the flags
    def __init__(self, response: Response):
        self.raw_bytes = response.raw_bytes
        self.mod_id = response.mod_id
        self.cmd_id = response.cmd_id
        self.cmd_type = response.cmd_type

    @abstractmethod
    def check_len(self):
        pass

    def decode_bytes(self, pkt_struct):
        """Read the raw bytes and decode them into the appropriate variables using the dictionary defined in tmstruct.py"""
        param = bitstruct.unpack_dict(
            "".join(i[1] for i in pkt_struct),
            [i[0] for i in pkt_struct],
            self.raw_bytes,
        )
        self.params = []
        for k, v in param.items():
            setattr(self, str(k), v)

    def __getattr__(self, name: str) -> Any:
        # Fields are decoded dynamically via decode_bytes/setattr; real lookups never
        # reach here since they're already in __dict__, so this only satisfies the
        # type checker and preserves normal AttributeError for genuinely missing names.
        raise AttributeError(name)

    def decode_error_byte(self) -> None:
        error_param = bitstruct.unpack_dict(
            "".join(fmt for _, fmt in tmstruct.error_struct),
            [name for name, _ in tmstruct.error_struct],
            self.ERROR_BYTE.to_bytes(1, byteorder="big"),
        )

        self.ERRORS = SimpleNamespace(**{str(k): v for k, v in error_param.items()})

    def decode_mtr_error_byte(self) -> None:
        values = bitstruct.unpack_dict(
            "".join(fmt for _, fmt in tmstruct.mtr_error_struct),
            [name for name, _ in tmstruct.mtr_error_struct],
            self.ERROR_MTR.to_bytes(1, byteorder="big"),
        )
        self.MTR_ERRORS = SimpleNamespace(**{str(k): v for k, v in values.items()})

    def decode_thrm_status_byte(self) -> None:
        values = bitstruct.unpack_dict(
            "".join(fmt for _, fmt in tmstruct.thrm_status_struct),
            [name for name, _ in tmstruct.thrm_status_struct],
            self.THRM_STATUS_BYTE.to_bytes(1, byteorder="big"),
        )
        self.THRM_STATUS = SimpleNamespace(**{str(k): v for k, v in values.items()})

    def check_errors(self):
        """Check the error byte and log any errors that are asserted"""
        if self.ERROR_BYTE != 0x00:
            info_log.error(f"HK Error asserted: {self.ERROR_BYTE}")
            if self.ERRORS.IPI:
                info_log.error("OB ERROR IPI - Invalid Parameter Input")
            if self.ERRORS.IOS:
                info_log.error("OB ERROR IOS - Invalid OB State")
            if self.ERRORS.ICR:
                info_log.error("OB ERROR ICR - Invalid CMD CRC")
            if self.ERRORS.UNUSED1:
                info_log.error("OB ERROR UNUSED1 - Should always be 0!!!")
            if self.ERRORS.MOR:
                info_log.error("OB ERROR MOR - Error in Motor Error Byte")
            if self.ERRORS.UNUSED2:
                info_log.error("OB ERROR UNUSED2 - Should always be 0!!!")
            if self.ERRORS.TMO:
                info_log.error("OB ERROR TMO - Time Out")
            if self.ERRORS.IPA:
                info_log.error("OB ERROR IPA - Invalid Parity Error")

    def __repr__(self) -> str:
        fields = {k: v for k, v in vars(self).items() if k != "raw_bytes"}
        return f"{type(self).__name__}({fields})"


class HK(TM):
    """HK Class Definition. Reads the HK response and parses it based on the dictionary defined in tmstruct.py"""

    def __init__(self, response: Response):
        super().__init__(response)

        egse_config.HK_LOG_FH.write(datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3])
        egse_config.HK_LOG_FH.write(f" - {bytes.hex(self.raw_bytes, ' ', 2)}\n")
        info_log.debug(f"HK received: {bytes.hex(self.raw_bytes, ' ', 2)}")
        self.TIME = datetime.now()

        # Allocate variables based on tm struct
        self.decode_bytes(tmstruct.hk)
        self.decode_error_byte()
        self.decode_mtr_error_byte()
        self.decode_thrm_status_byte()

        # Motor Flags
        mtr_flags = bitstruct.unpack_dict(
            "".join(fmt for _, fmt in tmstruct.mtr_flag_struct),
            [name for name, _ in tmstruct.mtr_flag_struct],
            self.MTR_FLAGS_BYTE.to_bytes(1, byteorder="big"),
        )
        self.MTR_FLAGS = SimpleNamespace(**{str(k): v for k, v in mtr_flags.items()})

        # Motor ERROR Masks
        mtr_mask = bitstruct.unpack_dict(
            "".join(fmt for _, fmt in tmstruct.mtr_err_msk_struct),
            [name for name, _ in tmstruct.mtr_err_msk_struct],
            self.MTR_ERR_MSK_BYTE.to_bytes(1, byteorder="big"),
        )
        self.MTR_ERR_MSK = SimpleNamespace(**{str(k): v for k, v in mtr_mask.items()})

        info_log.debug(f"CMD Count: {self.CMD_CNT=}")

        self.check_len()
        self.check_errors()
        self.check_unused()

        # Approximate calibrations
        self.approx_cal_3V3 = self.HK_V_3V3 * 4.05 / 4095 * 2
        self.approx_cal_1V5 = self.HK_V_1V5 * 4.05 / 4095
        self.approx_dig_trp = self.DIGITAL_TRP * 4.0 / 4095

        #! TODO Ret of HK
        #! TODO add verify commands

    def check_len(self):
        """Check the length of the HK message"""
        # TODO: May want to adjust to calculate length based on structure like ACK
        if len(self.raw_bytes) != 66:
            info_log.error(f"HK Len not 66 bytes as expected. Got: {len(self.raw_bytes)}")

    def check_unused(self):
        """Check the unused bytes in the HK message. These should always be 0."""
        if self.UNUSED1 != 0x00:
            info_log.warning(f"HK Unused1 is not zero actually: {hex(self.UNUSED1)}")


class ACK(TM):
    """ACK Class Definition."""

    def __init__(self, response: Response):
        super().__init__(response)

        egse_config.ACK_LOG_FH.write(datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3])
        egse_config.ACK_LOG_FH.write(f" - {bytes.hex(self.raw_bytes, ' ', 2)}\n")
        info_log.debug(
            "TM log ACK received: %s",
            bytes.hex(self.raw_bytes, " ", 2),
        )

        # Must happen before bitstruct.unpack_dict.
        self.check_len()

        self.decode_bytes(tmstruct.ack_struct)
        self.decode_error_byte()
        self.check_errors()

    def check_len(self) -> None:
        fmt = "".join(field_format for _, field_format in tmstruct.ack_struct)
        expected_bits = bitstruct.calcsize(fmt)
        expected_bytes = (expected_bits + 7) // 8
        actual_bytes = len(self.raw_bytes)

        if actual_bytes != expected_bytes:
            raise ValueError(
                "Incomplete or invalid ACK packet: "
                f"expected {expected_bytes} bytes "
                f"({expected_bits} bits), got {actual_bytes} bytes "
                f"({actual_bytes * 8} bits): "
                f"{self.raw_bytes.hex(' ')}"
            )


class SCI(TM):
    """SCI Class Definition. Reads the SCI response and parses it based on the dictionary defined in tmstruct.py"""

    def __init__(self, response: Response):
        super().__init__(response)

        egse_config.SCI_LOG_FH.write(datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3])
        egse_config.SCI_LOG_FH.write(f" - {bytes.hex(self.raw_bytes, ' ', 2)}\n")
        info_log.debug(f"SCI received: {bytes.hex(self.raw_bytes, ' ', 2)}")
        self.TIME = datetime.now()

        # Allocate variables based on tm struct
        self.decode_bytes(tmstruct.sci)
        self.decode_error_byte()

        self.check_len()
        self.check_errors()

    def check_len(self):
        """Check the length of the SCI message"""
        if len(self.raw_bytes) != 29:
            info_log.error(f"SCI Len not 29 bytes as expected. Got: {len(self.raw_bytes)}")


class NACK(TM):
    """NACK Class Definition. Reads the NACK response and parses it based on the dictionary defined in tmstruct.py"""

    def __init__(self, response: Response):
        super().__init__(response)

        if egse_config.ACK_LOG_FH is not None:
            egse_config.ACK_LOG_FH.write(datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3])
            egse_config.ACK_LOG_FH.write(f" - {bytes.hex(self.raw_bytes, ' ', 2)}\n")
        info_log.error(f"NACK recieved: {bytes.hex(self.raw_bytes, ' ', 2)}")

        self.decode_bytes(tmstruct.nack)
        self.decode_error_byte()
        self.check_len()
        self.check_errors()

    def check_len(self):
        """Check the length of the NACK message"""
        # TODO: May want to adjust to calculate length based on structure like ACK
        if len(self.raw_bytes) != 9:
            info_log.error(f"NACK Len not 9 bytes as expected. Got: {len(self.raw_bytes)}")


def get_response(port: serial.rs485.RS485, no_of_bytes: int = 1000) -> bytes:
    """Read the raw bytes from the serial port and return them"""
    raw_bytes = port.read(no_of_bytes)
    info_log.debug(f"Response: {bytes.hex(raw_bytes, ' ', 2)}")
    return raw_bytes


def parse_tm(response) -> Any:
    """Parse the raw bytes from the TM response and return the appropriate object based on the CMD ID"""
    info_log.debug(f"Response type: {response.cmd_type}")

    if response.cmd_type == "HK_Request":
        ack = HK(response)
        if egse_config.hk_queue is not None:
            egse_config.hk_queue.put(ack)
        hk_explorer_queue = getattr(egse_config, "hk_explorer_queue", None)
        if hk_explorer_queue is not None:
            hk_explorer_queue.put(ack)
        try:
            from utility_modules import eb_packet_utility

            eb_packet_utility.set_latest_hk(ack)
        except Exception:
            pass

    elif response.cmd_type == "SCI_Request":
        ack = SCI(response)
        if egse_config.sci_queue is not None:
            egse_config.sci_queue.put(ack)
        #info_log.warning(
        #    f"SCI Received: SWIR_HIGH:{ack.SWIR_HIGH >> 4}, SWIR_MED:{ack.SWIR_MED >> 4}, SWIR_LOW:{ack.SWIR_LOW >> 4}, MWIR_HIGH:{ack.MWIR_HIGH >> 4}, MWIR_MED:{ack.MWIR_MED >> 4}, MWIR_LOW:{ack.MWIR_LOW >> 4}, HT_SINK_TEMP:{ack.HT_SINK_TEMP >> 4}, SWIR_TEMP:{ack.SWIR_TEMP >> 4}"
        #)
    elif response.cmd_type == "NACK":
        ack = NACK(response)
    else:
        match response.cmd_type:
            case "Clear_Errors":
                ack = ACK(response)
            case "Set_Errors":
                ack = ACK(response)
            case "Power_Control":
                ack = ACK(response)
            case "Heater_Control":
                ack = ACK(response)
            case "Set_Mech_SP":
                ack = ACK(response)
            case "Set_Detec_SP":
                ack = ACK(response)
            case "Set_MTR_Param":
                ack = ACK(response)
            case "MTR_Mov_Pos":
                ack = ACK(response)
            case "MTR_Mov_Neg":
                ack = ACK(response)
            case "MTR_Halt":
                ack = ACK(response)
            case "MTR_Homing":
                ack = ACK(response)
            case "Set_HK_Samples":
                ack = ACK(response)
            case "SCI_Offset":
                ack = ACK(response)
            case _:
                info_log.warning(f"Response type not defined in parse_tm: {response.cmd_type}")
                ack = "EMPTY"
    return ack
