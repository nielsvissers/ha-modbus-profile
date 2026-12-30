"""Alarm-/statussensoren (FC02) uit het profiel."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity #type: ignore
from homeassistant.helpers.entity_platform import AddEntitiesCallback #type: ignore
from homeassistant.helpers.update_coordinator import CoordinatorEntity #type: ignore

from .const import DOMAIN
from .coordinator import ModbusProfilesDeviceCoordinator
from .sensor import _device_info


async def async_setup_entry(hass, entry, async_add_entities: AddEntitiesCallback):
    store = hass.data[DOMAIN][entry.entry_id]
    entities = []
    for coordinator in store["coordinators"]:
        for a in coordinator.profile.get("binary_sensors", []):
            entities.append(ProfileBinarySensor(coordinator, a))
    async_add_entities(entities)


class ProfileBinarySensor(CoordinatorEntity, BinarySensorEntity):
    _attr_has_entity_name = True
    _attr_device_class = "problem"

    def __init__(self, coordinator: ModbusProfilesDeviceCoordinator, a: dict):
        super().__init__(coordinator)
        self._key = a["key"]
        self._attr_name = a.get("name", f"Alarm {a['key'].replace('_', ' ')}")
        self._attr_unique_id = f"{coordinator.hub.name}_{coordinator.slave}_{a['key']}_alarm"

    @property
    def device_info(self):
        return _device_info(self.coordinator)

    @property
    def is_on(self):
        return self.coordinator.data.get("alarms", {}).get(self._key)