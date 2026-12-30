"""Sensoren voor elk toestel, volledig uit het profiel."""

from __future__ import annotations

from homeassistant.components.sensor import (    SensorDeviceClass, SensorEntity, SensorStateClass,) #type: ignore
from homeassistant.helpers.entity import DeviceInfo #type: ignore
from homeassistant.helpers.entity_platform import AddEntitiesCallback #type: ignore
from homeassistant.helpers.update_coordinator import CoordinatorEntity #type: ignore

from .const import DOMAIN
from .coordinator import ModbusProfilesDeviceCoordinator


async def async_setup_entry(hass, entry, async_add_entities: AddEntitiesCallback):
    store = hass.data[DOMAIN][entry.entry_id]
    entities = []
    for coordinator in store["coordinators"]:
        for s in coordinator.profile.get("sensors", []):
            entities.append(ProfileSensor(coordinator, s))
    async_add_entities(entities)


_STATE_CLASS = {
    "measurement": SensorStateClass.MEASUREMENT,
    "total": SensorStateClass.TOTAL,
    "total_increasing": SensorStateClass.TOTAL_INCREASING,
}

_DC = {
    "power": SensorDeviceClass.POWER, "energy": SensorDeviceClass.ENERGY,
    "voltage": SensorDeviceClass.VOLTAGE, "current": SensorDeviceClass.CURRENT,
    "temperature": SensorDeviceClass.TEMPERATURE, "frequency": SensorDeviceClass.FREQUENCY,
    "reactive_power": SensorDeviceClass.REACTIVE_POWER,
    "apparent_power": SensorDeviceClass.APPARENT_POWER,
    "power_factor": SensorDeviceClass.POWER_FACTOR,
}


class ProfileSensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator: ModbusProfilesDeviceCoordinator, s: dict):
        super().__init__(coordinator)
        self._key = s["key"]
        self._attr_name = s.get("name", s["key"].replace("_", " ").capitalize())
        self._attr_unique_id = f"{coordinator.hub.name}_{coordinator.slave}_{s['key']}"
        self._attr_native_unit_of_measurement = s.get("unit")
        self._attr_device_class = _DC.get(s.get("device_class"))
        self._attr_state_class = _STATE_CLASS.get(s.get("state_class"))

    @property
    def device_info(self) -> DeviceInfo:
        return _device_info(self.coordinator)

    @property
    def native_value(self):
        return self.coordinator.data.get("sensors", {}).get(self._key)


def _device_info(coordinator: ModbusProfilesDeviceCoordinator) -> DeviceInfo:
    p = coordinator.profile
    return DeviceInfo(
        identifiers={(DOMAIN, f"{coordinator.hub.name}_{coordinator.slave}")},
        name=coordinator.device_config["name"],
        manufacturer=p.get("manufacturer"),
        model=p.get("name"),
        via_device=(DOMAIN, coordinator.hub.name),
    )