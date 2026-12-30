"""Sensoren voor elk toestel op de hub."""

from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass, SensorEntity, SensorStateClass,
)
from homeassistant.const import UnitOfEnergy, UnitOfPower, UnitOfTemperature
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import SENSOR_DEFS, DOMAIN
from .coordinator import ModbusProfilesDeviceCoordinator


async def async_setup_entry(hass, entry, async_add_entities: AddEntitiesCallback):
    data = hass.data[DOMAIN][entry.entry_id]
    entities = []
    for coordinator in data["coordinators"]:
        for (name, addr, count, fc, dtype, scale, unit, dc, sc) in SENSOR_DEFS:
            entities.append(ModbusProfilesSensor(coordinator, name, addr, unit, dc, sc))
    async_add_entities(entities)


_STATE_CLASS = {
    "measurement": SensorStateClass.MEASUREMENT,
    "total": SensorStateClass.TOTAL,
    "total_increasing": SensorStateClass.TOTAL_INCREASING,
}


class ModbusProfilesSensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator: ModbusProfilesDeviceCoordinator, key, addr, unit, dc, sc):
        super().__init__(coordinator)
        self._key = key
        self._addr = addr
        self._attr_name = key.replace("_", " ").capitalize()
        self._attr_unique_id = f"{coordinator.hub.name}_{coordinator.slave}_{key}"
        self._attr_native_unit_of_measurement = unit
        self._attr_device_class = {
            "power": SensorDeviceClass.POWER,
            "energy": SensorDeviceClass.ENERGY,
            "voltage": SensorDeviceClass.VOLTAGE,
            "current": SensorDeviceClass.CURRENT,
            "temperature": SensorDeviceClass.TEMPERATURE,
            "frequency": SensorDeviceClass.FREQUENCY,
            "reactive_power": SensorDeviceClass.REACTIVE_POWER,
            "apparent_power": SensorDeviceClass.APPARENT_POWER,
        }.get(dc)
        self._attr_state_class = _STATE_CLASS.get(sc)

    @property
    def device_info(self):
        c = self.coordinator
        return {
            "identifiers": {(DOMAIN, f"{c.hub.name}_{c.slave}")},
            "name": c.device_config["name"],
            "manufacturer": "Solis (Ginlong)",
            "model": c.device_config.get("profile", "Solis 4G"),
            "via_device": (DOMAIN, c.hub.name),
        }

    @property
    def native_value(self):
        sensors = self.coordinator.data.get("sensors", {})
        if self._key == "inverter_status":
            return self.coordinator.data.get("status_text")
        return sensors.get(self._key)