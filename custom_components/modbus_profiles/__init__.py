"""De Modbus Profiles integratie."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry #type: ignore
from homeassistant.const import Platform #type: ignore
from homeassistant.core import HomeAssistant #type: ignore

from .const import CONF_ADDRESS, CONF_HUB, CONF_OFFSET, CONF_PROFILE, DOMAIN
from .coordinator import ModbusProfilesDeviceCoordinator
from .hub import ModbusProfilesHub
from .profiles import async_load_profiles

_LOGGER = logging.getLogger(__name__)
PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.NUMBER, Platform.SWITCH]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    hass.data.setdefault(DOMAIN, {})
    hub_cfg = entry.data[CONF_HUB]
    store = hass.data[DOMAIN].get(entry.entry_id)
    if store is None:
        hub = ModbusProfilesHub(hass, hub_cfg["name"], hub_cfg)
        if not await hub.async_connect():
            return False
        store = {"hub": hub}
        hass.data[DOMAIN][entry.entry_id] = store

    profiles = await async_load_profiles(hass)
    hub = store["hub"]
    hub.coordinators = []
    for dev in entry.data.get("devices", []):
        profile = profiles.get(dev["profile"])
        if profile is None:
            _LOGGER.warning("Profiel %s niet gevonden, toestel %s overgeslagen",
                            dev["profile"], dev["name"])
            continue
        coordinator = ModbusProfilesDeviceCoordinator(hass, hub, dev, profile)
        await coordinator.async_config_entry_first_refresh()
        hub.coordinators.append(coordinator)

    store["coordinators"] = hub.coordinators
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(lambda h, e: h.config_entries.async_reload(e.entry_id)))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        data = hass.data[DOMAIN].pop(entry.entry_id)
        await data["hub"].async_close()
    return unload_ok


async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)