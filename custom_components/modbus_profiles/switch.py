
from __future__ import annotations

from homeassistant.components.switch import SwitchEntity #type: ignore
from homeassistant.helpers.entity_platform import AddEntitiesCallback #type: ignore
from homeassistant.helpers.update_coordinator import CoordinatorEntity #type: ignore
"""Schakelaars (controls type 'switch') uit het profiel, bijv. grid ON/OFF."""

from .const import DOMAIN
from .coordinator import ModbusProfilesDeviceCoordinator
from .sensor import _device_info


async def async_setup_entry(hass, entry, async_add_entities: AddEntitiesCallback):
    store = hass.data[DOMAIN][entry.entry_id]
    entities = []
    for coordinator in store["coordinators"]:
        for c in coordinator.profile.get("controls", []):
            if c.get("type") == "switch":
                entities.append(ProfileSwitch(coordinator, c))
    async_add_entities(entities)


class ProfileSwitch(CoordinatorEntity, SwitchEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator: ModbusProfilesDeviceCoordinator, c: dict):
        super().__init__(coordinator)
        self._ctrl = c
        self._attr_name = c.get("name", c["key"].replace("_", " ").capitalize())
        self._attr_unique_id = f"{coordinator.hub.name}_{coordinator.slave}_{c['key']}"

    @property
    def device_info(self):
        return _device_info(self.coordinator)

    @property
    def is_on(self):
        return self.coordinator.data.get("sensors", {}).get(self._ctrl["key"] + "_state")

    async def async_turn_on(self):
        await self._write(self._ctrl.get("on", 0xFF00))

    async def async_turn_off(self):
        await self._write(self._ctrl.get("off", 0x0000))

    async def _write(self, value: int):
        c = self.coordinator
        await c.hub.write_register(c.slave, self._ctrl["address"] + c.offset, value)
        await c.async_request_refresh()