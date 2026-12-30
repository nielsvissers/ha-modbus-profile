"""DataUpdateCoordinator per toestel: pollet alle sensoren van één slave."""

from __future__ import annotations

from datetime import timedelta
import logging
import struct

from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed #type: ignore

from .const import ALARM_DEFS, SENSOR_DEFS, STATUS_MEANINGS
from .hub import ModbusProfilesHub

_LOGGER = logging.getLogger(__name__)


def decode(registers, dtype):
    if dtype == "u16":
        return registers[0]
    if dtype == "s16":
        v = registers[0]
        return v - 0x10000 if v >= 0x8000 else v
    if dtype == "u32":
        return (registers[0] << 16) | registers[1]
    if dtype == "s32":
        v = (registers[0] << 16) | registers[1]
        return v - 0x1_0000_0000 if v >= 0x8000_0000 else v
    if dtype == "f32":
        raw = struct.pack(">HH", registers[0], registers[1])
        return struct.unpack(">f", raw)[0]
    return registers[0]


class ModbusProfilesDeviceCoordinator(DataUpdateCoordinator):
    """Pollt de sensors en alarmen van één omvormer."""

    def __init__(self, hass, hub: ModbusProfilesHub, device_config: dict, profile: dict) -> None:
        self.hub = hub
        self.device_config = device_config
        self.profile = profile
        self.slave = device_config["address"]
        self.offset = device_config.get("address_offset", profile.get("address_offset", 0))
        super().__init__(
            hass,
            _LOGGER,
            name=f"{hub.name}-{device_config['name']}",
            update_interval=timedelta(
                seconds=device_config.get("scan_interval", profile.get("poll_interval", 15))),
        )

    def _send_addr(self, table_addr: int) -> int:
        """Tabeladres omzetten naar het te verzenden Modbus-adres."""
        return table_addr + self.offset

    async def _async_update_data(self) -> dict:
        data = {"sensors": {}, "alarms": {}}
        sensors = self.profile.get("sensors", [])
        blocks = self._build_blocks(sensors)
        for fc, start, end in blocks:
            try:
                regs = await self.hub.read_registers(
                    self.slave, self._send_addr(start), end - start, fc)
            except ConnectionError as err:
                raise UpdateFailed(str(err)) from err
            for s in sensors:
                if s.get("function_code", self.profile.get("function_code", 4)) != fc:
                    continue
                if not (start <= s["address"] and s["address"] + s["count"] <= end):
                    continue
                idx = s["address"] - start
                raw = decode(regs[idx: idx + s["count"]], s.get("dtype", "u16"))
                scale = s.get("scale", 1)
                data["sensors"][s["key"]] = round(raw * scale, 2) if scale else raw
        # Alarmen (discrete inputs, FC02) indien het profiel die heeft
        for a in self.profile.get("binary_sensors", []):
            data["alarms"][a["key"]] = await self.hub.read_discrete(
                self.slave, a["address"])
        return data

    @staticmethod
    def _build_blocks(sensors):
        """Groepeer registers in leesblokken (Solis-limiet: max 50 reg, 300ms tussenframes)."""
        by_fc: dict[int, list[tuple[int, int]]] = {}
        for s in sensors:
            fc = s.get("function_code", 4)
            by_fc.setdefault(fc, []).append((s["address"], s["address"] + s["count"]))
        blocks = []
        for fc, ranges in by_fc.items():
            ranges.sort()
            start, end = ranges[0]
            for a, b in ranges[1:]:
                if a - end <= 4 and b - start <= 50:
                    end = b
                else:
                    blocks.append((fc, start, end))
                    start, end = a, b
            blocks.append((fc, start, end))
        return blocks