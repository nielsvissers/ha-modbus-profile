"""Alarmsensoren (FC02) per toestel."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import ALARM_DEFS, DOMAIN
from .coordinator import ModbusProfilesDeviceCoordinator


async def async_setup_entry(hass, entry, async_add_entities: AddEntitiesCallback):
    data = hass.data[DOMAIN][entry.entry_id]
    entities = []
    for coordinator in data["coordinators"]:
        for key, addr in ALARM_DEFS:
            entities.append(ModbusProfilesAlarm(coordinator, key, addr))
    async_add_entities(entities)


class ModbusProfilesAlarm(CoordinatorEntity, BinarySensorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator: ModbusProfilesDeviceCoordinator, key, addr):
        super().__init__(coordinator)
        self._key = key
        self._attr_name = f"Alarm {key.replace('_', ' ')}"
        self._attr_unique_id = f"{coordinator.hub.name}_{coordinator.slave}_{key}_alarm"
        self._attr_device_class = "problem"

    @property
    def device_info(self):
        c = self.coordinator
        return {"identifiers": {(DOMAIN, f"{c.hub.name}_{c.slave}")},
                "name": c.device_config["name"],
                "via_device": (DOMAIN, c.hub.name)}

    @property
    def is_on(self):
        return self.coordinator.data.get("alarms", {}).get(self._key)