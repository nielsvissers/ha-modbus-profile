"""Een Modbus-hub: één fysieke bus (serieel of TCP) met meerdere slaves."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from pymodbus.client import AsyncModbusSerialClient, AsyncModbusTcpClient
from pymodbus.exceptions import ModbusException

from homeassistant.core import HomeAssistant

from .const import HUB_TYPE_SERIAL, HUB_TYPE_TCP

_LOGGER = logging.getLogger(__name__)


class ModbusProfilesHub:
    """Verantwoordelijk voor de fysieke verbinding en mutex op de bus."""

    def __init__(self, hass: HomeAssistant, name: str, config: dict[str, Any]) -> None:
        self.hass = hass
        self.name = name
        self.type = config["type"]
        self._lock = asyncio.Lock()
        if self.type == HUB_TYPE_SERIAL:
            self.client = AsyncModbusSerialClient(
                port=config["port"],
                baudrate=config.get("baudrate", 9600),
                bytesize=8,
                parity=config.get("parity", "N"),
                stopbits=1,
                timeout=config.get("timeout", 3),
            )
        else:
            self.client = AsyncModbusTcpClient(
                host=config["host"],
                port=config.get("tcp_port", 502),
                timeout=config.get("timeout", 3),
            )
        self.devices: list[dict[str, Any]] = []  # gevuld door __init__.py
        self.coordinators: list = []

    async def async_connect(self) -> bool:
        return await self.client.connect()

    async def async_close(self) -> None:
        self.client.close()

    async def read_registers(self, slave: int, start: int, count: int, fc: int = 4):
        """Lees registers met bus-mutex. 'start' is al het te verzenden adres."""
        async with self._lock:
            if not self.client.connected:
                await self.client.connect()
            try:
                # pymodbus 3.x API:
                if fc == 3:
                    result = await self.client.read_holding_registers(
                        address=start, count=count, slave=slave)
                else:
                    result = await self.client.read_input_registers(
                        address=start, count=count, slave=slave)
            except ModbusException as err:
                raise ConnectionError(f"Modbus-fout bij {self.name}: {err}") from err
            if result.isError():
                raise ConnectionError(f"Modbus-foutantwoord bij {self.name}: {result}")
            return result.registers

    async def write_register(self, slave: int, address: int, value: int) -> bool:
        async with self._lock:
            if not self.client.connected:
                await self.client.connect()
            result = await self.client.write_register(
                address=address, value=value, slave=slave)
            return not result.isError()