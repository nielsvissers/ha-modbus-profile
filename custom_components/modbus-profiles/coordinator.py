"""DataUpdateCoordinator per toestel: pollet alle sensoren van één slave."""

from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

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
    return registers[0]


class ModbusProfilesDeviceCoordinator(DataUpdateCoordinator):
    """Pollt de sensors en alarmen van één omvormer."""

    def __init__(self, hass, hub: ModbusProfilesHub, device_config: dict) -> None:
        self.hub = hub
        self.device_config = device_config
        self.slave = device_config["address"]
        self.offset = device_config.get("address_offset", -1)
        poll = device_config.get("scan_interval", 15)
        super().__init__(
            hass,
            _LOGGER,
            name=f"{hub.name}-{device_config['name']}",
            update_interval=timedelta(seconds=poll),
        )

    def _send_addr(self, table_addr: int) -> int:
        """Tabeladres omzetten naar het te verzenden Modbus-adres."""
        return table_addr + self.offset

    async def _async_update_data(self) -> dict:
        data = {"sensors": {}, "alarms": {}, "status_text": None}
        # 1. Grote blok-lezingen: groepeer sensors in doorlopende blokken
        blocks = self._build_blocks([d for d in SENSOR_DEFS])
        for fc, start, end in blocks:
            try:
                regs = await self.hub.read_registers(
                    self.slave, self._send_addr(start), end - start, fc)
            except ConnectionError as err:
                raise UpdateFailed(str(err)) from err
            for (name, addr, count, rfc, dtype, scale, *_rest) in SENSOR_DEFS:
                if rfc != fc or not (start <= addr and addr + count <= end):
                    continue
                idx = addr - start
                raw = decode(regs[idx: idx + count], dtype)
                data["sensors"][name] = round(raw * scale, 2) if scale else raw
        # 2. Status als tekst
        st = data["sensors"].get("inverter_status")
        if st is not None:
            data["status_text"] = STATUS_MEANINGS.get(int(st), f"Onbekend ({st})")
        # 3. Alarmen via FC02 (discrete inputs) - alleen 4G-profielen
        if self.offset == -1:
            for name, addr in ALARM_DEFS:
                try:
                    async with self.hub._lock:
                        if not self.hub.client.connected:
                            await self.hub.client.connect()
                        res = await self.hub.client.read_discrete_inputs(
                            address=addr, count=1, slave=self.slave)
                    data["alarms"][name] = bool(res.bits[0]) if not res.isError() else None
                except Exception:
                    data["alarms"][name] = None
        return data

    @staticmethod
    def _build_blocks(defs):
        """Groepeer registers in leesblokken (max 50 registers, Solis-limiet)."""
        by_fc = {}
        for (name, addr, count, fc, *_rest) in defs:
            by_fc.setdefault(fc, []).append((addr, addr + count))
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