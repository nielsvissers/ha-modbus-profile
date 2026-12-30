"""De Modbus Profiles integratie."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .const import CONF_ADDRESS, CONF_HUB, CONF_OFFSET, CONF_PROFILE, DOMAIN
from .coordinator import ModbusProfilesDeviceCoordinator
from .hub import ModbusProfilesHub

_LOGGER = logging.getLogger(__name__)
PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.NUMBER, Platform.SWITCH]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    hass.data.setdefault(DOMAIN, {})
    hub_cfg = entry.data[CONF_HUB]
    hub = hass.data[DOMAIN].get(entry.entry_id, {}).get("hub")
    if hub is None:
        hub = ModbusProfilesHub(hass, hub_cfg["name"], hub_cfg)
        if not await hub.async_connect():
            return False
        hass.data[DOMAIN][entry.entry_id] = {"hub": hub}

    hub.coordinators = []
    hub.devices = entry.data.get("devices", [])
    for dev in hub.devices:
        coordinator = ModbusProfilesDeviceCoordinator(hass, hub, dev)
        await coordinator.async_config_entry_first_refresh()
        hub.coordinators.append(coordinator)

    hass.data[DOMAIN][entry.entry_id]["coordinators"] = hub.coordinators
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        data = hass.data[DOMAIN].pop(entry.entry_id)
        await data["hub"].async_close()
    return unload_ok


async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)