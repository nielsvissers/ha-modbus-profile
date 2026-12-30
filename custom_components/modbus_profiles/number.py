"""Instelbare waarden (controls type 'number') uit het profiel."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode #type: ignore
from homeassistant.helpers.update_coordinator import CoordinatorEntity #type: ignore
from homeassistant.helpers.entity_platform import AddEntitiesCallback #type: ignore

from .const import DOMAIN
from .coordinator import ModbusProfilesDeviceCoordinator
from .sensor import _device_info


async def async_setup_entry(hass, entry, async_add_entities: AddEntitiesCallback):
    store = hass.data[DOMAIN][entry.entry_id]
    entities = []
    for coordinator in store["coordinators"]:
        for c in coordinator.profile.get("controls", []):
            if c.get("type") == "number":
                entities.append(ProfileNumber(coordinator, c))
    async_add_entities(entities)


class ProfileNumber(CoordinatorEntity, NumberEntity):
    _attr_has_entity_name = True
    _attr_mode = NumberMode.SLIDER

    def __init__(self, coordinator: ModbusProfilesDeviceCoordinator, c: dict):
        super().__init__(coordinator)
        self._ctrl = c
        self._attr_name = c.get("name", c["key"].replace("_", " ").capitalize())
        self._attr_unique_id = f"{coordinator.hub.name}_{coordinator.slave}_{c['key']}"
        self._attr_native_min_value = c.get("min", 0)
        self._attr_native_max_value = c.get("max", 100)
        self._attr_native_step = c.get("step", 1)
        self._attr_native_unit_of_measurement = c.get("unit")

    @property
    def device_info(self):
        return _device_info(self.coordinator)

    @property
    def native_value(self):
        return self.coordinator.data.get("sensors", {}).get(self._ctrl["key"])

    async def async_set_native_value(self, value: float):
        c = self.coordinator
        await c.hub.write_register(
            c.slave, self._ctrl["address"] + c.offset, int(value))
        await c.async_request_refresh()