"""Grid ON/OFF per toestel (register 5000, FC05)."""

from __future__ import annotations

from homeassistant.components.switch import SwitchEntity
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, REG_GRID_ONOFF
from .coordinator import ModbusProfilesDeviceCoordinator


async def async_setup_entry(hass, entry, async_add_entities: AddEntitiesCallback):
    data = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([ModbusProfilesGridSwitch(c) for c in data["coordinators"]])


class ModbusProfilesGridSwitch(CoordinatorEntity, SwitchEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator: ModbusProfilesDeviceCoordinator):
        super().__init__(coordinator)
        self._attr_name = "Grid aan/uit"
        self._attr_unique_id = f"{coordinator.hub.name}_{coordinator.slave}_grid"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, f"{coordinator.hub.name}_{coordinator.slave}")},
            "name": coordinator.device_config["name"],
            "via_device": (DOMAIN, coordinator.hub.name),
        }

    @property
    def is_on(self):
        st = self.coordinator.data.get("sensors", {}).get("inverter_status")
        return st is not None and st != "Standby"

    async def async_turn_on(self):
        await self.coordinator.hub.write_register(
            self.coordinator.slave, REG_GRID_ONOFF, 0xFF00)

    async def async_turn_off(self):
        await self.coordinator.hub.write_register(
            self.coordinator.slave, REG_GRID_ONOFF, 0x0000)