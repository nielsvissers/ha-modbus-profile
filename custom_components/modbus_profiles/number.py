"""Vermogenslimiet instelbaar per toestel (register 3051)."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import ModbusProfilesDeviceCoordinator


async def async_setup_entry(hass, entry, async_add_entities: AddEntitiesCallback):
    data = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [ModbusProfilesPowerLimit(c) for c in data["coordinators"]])


class ModbusProfilesPowerLimit(CoordinatorEntity, NumberEntity):
    _attr_has_entity_name = True
    _attr_mode = NumberMode.SLIDER
    _attr_native_min_value = 0
    _attr_native_max_value = 100
    _attr_native_step = 1
    _attr_native_unit_of_measurement = "%"

    def __init__(self, coordinator:ModbusProfilesDeviceCoordinator):
        super().__init__(coordinator)
        self._attr_name = "Vermogenslimiet"
        self._attr_unique_id = f"{coordinator.hub.name}_{coordinator.slave}_power_limit"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, f"{coordinator.hub.name}_{coordinator.slave}")},
            "name": coordinator.device_config["name"],
            "via_device": (DOMAIN, coordinator.hub.name),
        }

    @property
    def native_value(self):
        return self.coordinator.data.get("sensors", {}).get("power_limit_pct")

    async def async_set_native_value(self, value: float):
        c = self.coordinator
        # 4G: tabel 3051 -> verzend 3050 (offset -1); vóór het schrijven
        # moet de power limit switch aan staan (register 3089 = 0xAA).
        await c.hub.write_register(c.slave, 3051 + c.offset, int(value))
        await c.async_request_refresh()