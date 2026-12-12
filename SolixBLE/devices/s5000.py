"""Anker SOLIX S5000 power station model (AS510).

.. moduleauthor:: Joshua Ransom <joshua@localhost>

"""

from ..constructs import ParameterDict, Parameters
from ..const import TELEMETRY_PATTERN_A
from ..device import SolixBLEDevice
from ..states import ChargingStatus, PortStatus

import logging

_LOGGER = logging.getLogger(__name__)

# ── Command opcodes (same ZX family as F2600/F3800) ─────────────────────
CMD_AC_OUTPUT = "404a"
CMD_DC_OUTPUT = "404b"
CMD_DISPLAY_ON_OFF = "4052"
CMD_GET_STATUS = "4040"
CMD_RESPONSE_GET_STATUS = "c840"

PARAMETERS_ON = {
    "a1": {"value": "21"},
    "a2": {"type": 1, "value": 1},
}

PARAMETERS_OFF = {
    "a1": {"value": "21"},
    "a2": {"type": 1, "value": 0},
}

PARAMETERS_GET_STATUS = {
    "a1": {"value": "21"},
}


class S5000(SolixBLEDevice):
    """
    Anker SOLIX S5000 Power Station.

    Use this class to connect to and monitor an S5000 power station. This model
    is also known as the AS510 and advertises product type ``b120``.

    The S5000 uses ECDH-encrypted telemetry on command ``4421``, pushing a full
    status block approximately every 3 seconds without requiring a subscribe
    command. Write commands use the same ZX-family opcodes as the F2600/F3800
    series (AC output, DC output, display toggle, status request).
    """

    #: The S5000 pushes telemetry on command 4421 (msgtype 0x421).
    _TELEMETRY_COMMANDS: tuple[str, ...] = ("4421",)

    #: Decrypted telemetry payload length observed on hardware.
    _EXPECTED_TELEMETRY_LENGTH: int = 427

    # ── Identity (a2) ─────────────────────────────────────────────────────

    @property
    def serial_number(self) -> str:
        """Device serial number.

        :returns: Device serial number or default str value.
        """
        return self._parse_string("a2", begin=3, end=20)

    @property
    def part_number(self) -> str:
        """Device part number.

        :returns: Device part number or default str value.
        """
        return self._parse_string("a2", begin=22, end=27)

    # ── Status (a3) ───────────────────────────────────────────────────────

    @property
    def working_status(self) -> ChargingStatus:
        """Overall working status of the unit.

        :returns: ChargingStatus.IDLE, DISCHARGING, or CHARGING.
        """
        return ChargingStatus(self._parse_int("a3", begin=1, end=2))

    @property
    def ac_input_limit_max(self) -> int:
        """Maximum AC input limit in watts.

        :returns: Maximum AC input power or default int value.
        """
        return self._parse_int("a3", begin=5, end=7)

    @property
    def wifi_signal(self) -> int:
        """WiFi signal strength percentage.

        :returns: WiFi signal percentage or default int value.
        """
        return self._parse_int("a3", begin=8, end=9)

    @property
    def mtu_size(self) -> int:
        """Negotiated BLE MTU size.

        :returns: MTU size in bytes or default int value.
        """
        return self._parse_int("a3", begin=9, end=11)

    @property
    def silent_charge_power(self) -> int:
        """Silent charging power limit in watts.

        :returns: Silent charge power or default int value.
        """
        return self._parse_int("a3", begin=11, end=13)

    # ── Settings (a4) ─────────────────────────────────────────────────────

    @property
    def ac_output_timer_seconds(self) -> int:
        """AC output timer duration in seconds.

        :returns: Timer seconds or default int value.
        """
        return self._parse_int("a4", begin=1, end=5)

    @property
    def ac_input_limit(self) -> int:
        """AC input current limit in watts.

        :returns: AC input limit or default int value.
        """
        return self._parse_int("a4", begin=5, end=7, signed=True)

    @property
    def ac_frequency(self) -> int:
        """AC output frequency in Hz.

        :returns: Frequency in Hz or default int value.
        """
        return self._parse_int("a4", begin=7, end=8)

    @property
    def device_timeout_minutes(self) -> int:
        """Auto-off timeout in minutes.

        :returns: Timeout minutes or default int value.
        """
        return self._parse_int("a4", begin=14, end=16)

    @property
    def display_timeout_seconds(self) -> int:
        """Display auto-off timeout in seconds.

        :returns: Display timeout seconds or default int value.
        """
        return self._parse_int("a4", begin=16, end=18)

    @property
    def display_mode(self) -> int:
        """Display brightness mode.

        :returns: Display mode (0=off, 1=low, 2=medium, 3=high) or default int.
        """
        return self._parse_int("a4", begin=18, end=19)

    @property
    def temperature_unit_fahrenheit(self) -> bool:
        """Whether temperature is displayed in Fahrenheit.

        :returns: True if Fahrenheit, False if Celsius.
        """
        return bool(self._parse_int("a4", begin=20, end=21))

    @property
    def ac_fast_charge_switch(self) -> bool:
        """Whether fast AC charging is enabled.

        :returns: True if enabled.
        """
        return bool(self._parse_int("a4", begin=21, end=22))

    @property
    def display_switch(self) -> bool:
        """Whether the display is on.

        :returns: True if display is on.
        """
        return bool(self._parse_int("a4", begin=22, end=23))

    @property
    def port_memory_switch(self) -> bool:
        """Whether port memory (last state) is enabled.

        :returns: True if enabled.
        """
        return bool(self._parse_int("a4", begin=23, end=24))

    @property
    def max_battery_percentage(self) -> int:
        """Maximum charge percentage limit.

        :returns: Battery charge percentage upper limit or default int value.
        """
        return self._parse_int("a4", begin=24, end=25)

    @property
    def min_battery_percentage(self) -> int:
        """Minimum charge percentage limit.

        :returns: Battery charge percentage lower limit or default int value.
        """
        return self._parse_int("a4", begin=25, end=26)

    @property
    def country_code(self) -> str:
        """Device region/country code.

        :returns: ISO country code or default str value.
        """
        return self._parse_string("a4", begin=27, end=29)

    @property
    def ac_output_timeout_minutes(self) -> int:
        """AC output auto-off timeout in minutes.

        :returns: Timeout minutes or default int value.
        """
        return self._parse_int("a4", begin=29, end=31, signed=True)

    @property
    def backup_battery_percentage(self) -> int:
        """Backup battery reserve percentage.

        :returns: Backup SOC percentage or default int value.
        """
        return self._parse_int("a4", begin=31, end=32)

    @property
    def backup_soc_switch(self) -> bool:
        """Whether backup battery reserve is enabled.

        :returns: True if backup SOC is enabled.
        """
        return bool(self._parse_int("a4", begin=32, end=33) & 0x01)

    @property
    def outage_alert(self) -> bool:
        """Whether the outage alert feature is enabled.

        :returns: True if outage alert is on.
        """
        return bool(self._parse_int("a4", begin=32, end=33) & 0x02)

    # ── Battery (a5) ──────────────────────────────────────────────────────

    @property
    def temperature(self) -> int:
        """Temperature of the unit (Celsius).

        :returns: Temperature in degrees C.
        """
        return self._parse_int("a5", begin=1, end=2, signed=True)

    @property
    def battery_status(self) -> ChargingStatus:
        """Battery charging status.

        :returns: ChargingStatus.IDLE, DISCHARGING, or CHARGING.
        """
        return ChargingStatus(self._parse_int("a5", begin=2, end=3))

    @property
    def battery_percentage(self) -> int:
        """Battery charge percentage.

        :returns: Percentage charge of battery or default int value.
        """
        return self._parse_int("a5", begin=3, end=4)

    @property
    def battery_health(self) -> int:
        """Battery state of health percentage.

        :returns: Battery health percentage or default int value.
        """
        return self._parse_int("a5", begin=4, end=5)

    # ── Power (a6) ────────────────────────────────────────────────────────

    @property
    def power_out(self) -> int:
        """Total power output in watts.

        :returns: Total power out or default int value.
        """
        return self._parse_int("a6", begin=1, end=3, signed=True)

    @property
    def ac_power_in(self) -> int:
        """AC input power in watts.

        :returns: Total AC power in or default int value.
        """
        return self._parse_int("a6", begin=3, end=5, signed=True)

    @property
    def dc_power_in(self) -> int:
        """DC input power in watts.

        :returns: Total DC power in or default int value.
        """
        return self._parse_int("a6", begin=5, end=7, signed=True)

    @property
    def remaining_time_hours(self) -> int:
        """Remaining runtime in tenths of hours.

        :returns: Remaining time in 0.1 h units or default int value.
        """
        return self._parse_int("a6", begin=7, end=9)

    @property
    def main_battery_percentage(self) -> int:
        """Main battery charge percentage (duplicate of battery_percentage).

        :returns: Battery charge percentage or default int value.
        """
        return self._parse_int("a6", begin=9, end=10)

    @property
    def ac_input_status(self) -> int:
        """AC input connection status.

        :returns: 0 = unplugged, 1 = plugged (not charging), 2 = charging.
        """
        return self._parse_int("a6", begin=10, end=11)

    # ── AC output / input (a7) ────────────────────────────────────────────

    @property
    def ac_output(self) -> PortStatus:
        """AC output port status.

        PortStatus.NOT_CONNECTED signifies off.
        PortStatus.OUTPUT signifies on.

        :returns: Status of the AC output port.
        """
        return PortStatus(self._parse_int("a7", begin=1, end=2))

    @property
    def ac_power_out(self) -> int:
        """AC output power in watts.

        :returns: AC power out or default int value.
        """
        return self._parse_int("a7", begin=2, end=4, signed=True)

    @property
    def ac_input_plug_status(self) -> PortStatus:
        """AC input plug status.

        PortStatus.NOT_CONNECTED signifies unplugged.
        PortStatus.INPUT signifies plugged in.

        :returns: Status of the AC input plug.
        """
        return PortStatus.from_input_only(
            self._parse_int("a7", begin=4, end=5),
        )

    @property
    def ac_output_timer_remaining(self) -> int:
        """AC output timer remaining in seconds.

        :returns: Remaining seconds or default int value.
        """
        return self._parse_int("a7", begin=8, end=12)

    # ── USB (aa) ──────────────────────────────────────────────────────────

    @property
    def usb_port(self) -> PortStatus:
        """USB port status.

        :returns: Status of the USB port.
        """
        return PortStatus(self._parse_int("aa", begin=1, end=2))

    @property
    def usb_power(self) -> int:
        """USB output power in watts.

        :returns: USB power or default int value.
        """
        return self._parse_int("aa", begin=2, end=4, signed=True)

    # ── Generator SOC (c7) ────────────────────────────────────────────────

    @property
    def generator_start_soc(self) -> int:
        """Generator start battery percentage.

        :returns: Start SOC percentage or default int value.
        """
        return self._parse_int("c7", begin=2, end=3)

    @property
    def generator_stop_soc(self) -> int:
        """Generator stop battery percentage.

        :returns: Stop SOC percentage or default int value.
        """
        return self._parse_int("c7", begin=3, end=4)

    # ── Write commands ─────────────────────────────────────────────────────

    async def turn_ac_on(self) -> None:
        """Turn the AC output on.

        :raises ConnectionError: If not connected to device.
        :raises BleakError: If command transmission fails.
        """
        await self._send_command(cmd=CMD_AC_OUTPUT, parameters=PARAMETERS_ON)

    async def turn_ac_off(self) -> None:
        """Turn the AC output off.

        :raises ConnectionError: If not connected to device.
        :raises BleakError: If command transmission fails.
        """
        await self._send_command(cmd=CMD_AC_OUTPUT, parameters=PARAMETERS_OFF)

    async def turn_dc_on(self) -> None:
        """Turn the DC output on.

        :raises ConnectionError: If not connected to device.
        :raises BleakError: If command transmission fails.
        """
        await self._send_command(cmd=CMD_DC_OUTPUT, parameters=PARAMETERS_ON)

    async def turn_dc_off(self) -> None:
        """Turn the DC output off.

        :raises ConnectionError: If not connected to device.
        :raises BleakError: If command transmission fails.
        """
        await self._send_command(cmd=CMD_DC_OUTPUT, parameters=PARAMETERS_OFF)

    async def turn_display_on(self) -> None:
        """Turn the display on.

        :raises ConnectionError: If not connected to device.
        :raises BleakError: If command transmission fails.
        """
        await self._send_command(cmd=CMD_DISPLAY_ON_OFF, parameters=PARAMETERS_ON)

    async def turn_display_off(self) -> None:
        """Turn the display off.

        :raises ConnectionError: If not connected to device.
        :raises BleakError: If command transmission fails.
        """
        await self._send_command(cmd=CMD_DISPLAY_ON_OFF, parameters=PARAMETERS_OFF)

    async def get_status_update(self) -> ParameterDict:
        """Request and retrieve a status update from the device.

        :raises ConnectionError: If not connected to device.
        :raises TimeoutError: If no response from device.
        :raises BleakError: If command transmission fails.
        :returns: Dictionary containing telemetry parameters.
        """
        await self._send_command(cmd=CMD_GET_STATUS, parameters=PARAMETERS_GET_STATUS)
        payload = await self._listen_for_packet(
            bytes.fromhex(TELEMETRY_PATTERN_A), bytes.fromhex(CMD_RESPONSE_GET_STATUS),
        )
        if not payload:
            raise TimeoutError("Timed out waiting for status response!")

        parameters = Parameters.parse(payload)
        _LOGGER.debug(f"Status response parameters: {parameters}")
        return parameters
