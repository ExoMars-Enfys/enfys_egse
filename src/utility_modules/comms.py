# Std libary
import logging

# Added packages
import serial.rs485

# Local modules
from core_modules import egse_config

info_log = logging.getLogger("info_log")


def initialise_comms(com_port: str) -> serial.rs485.RS485:
    """Initialise an unopened RS485 port with project communication settings."""
    port = serial.rs485.RS485(
        port=None,  # create a blank class ready to open
        baudrate=115200,
        bytesize=serial.EIGHTBITS,
        parity=serial.PARITY_ODD,
        stopbits=serial.STOPBITS_ONE,
        timeout=1.0,
        # Without this, a stalled write (unresponsive OB) blocks forever, holding
        # port_lock indefinitely and freezing HK polling, metrics, and PSU commands.
        write_timeout=2.0,
    )

    port.rs485_mode = serial.rs485.RS485Settings(
        rts_level_for_tx=False,
        rts_level_for_rx=True,
        loopback=False,
        delay_before_tx=egse_config.CMD_SPEED_DICT[egse_config.DEFAULT_CMD_SPEED],
        delay_before_rx=0,
    )

    port.port = com_port  # Assign com_port afterwards to prevent opening immediately
    return port


def open_comms(port: serial.rs485.RS485) -> serial.rs485.RS485:
    """Open an initialised RS485 port and clear stale input/output buffers."""
    try:
        port.open()
    except serial.SerialException as exc:
        info_log.error("Failed to open COM Port %s: %s", port.port, exc)
        raise

    port.reset_output_buffer()  # Clear stale bytes before first transactions
    port.reset_input_buffer()

    return port


def close_comms(port: serial.rs485.RS485) -> None:
    """Clear buffers and close an open RS485 port."""
    port.reset_output_buffer()  # Clear buffers before closing
    port.reset_input_buffer()
    port.close()
    return
