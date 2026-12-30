"""Config flow: eerst de hub, daarna toestellen als sub-entries."""

from __future__ import annotations

from typing import Any

import homeassistant.helpers.config_validation as cv
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback

# Load the integration constants through the package, so this also works when
# Home Assistant loads the integration from a directory containing a hyphen.
from importlib import import_module

# Some loaders execute this file with __package__ unset. In that case use the
# actual Home Assistant package name for the hyphenated integration directory.
_package = __package__ or "custom_components.modbus-profiles"
_const = import_module(".const", _package)
CONF_ADDRESS = _const.CONF_ADDRESS
CONF_HUB = _const.CONF_HUB
CONF_OFFSET = _const.CONF_OFFSET
CONF_PROFILE = _const.CONF_PROFILE
DOMAIN = _const.DOMAIN
HUB_TYPE_SERIAL = _const.HUB_TYPE_SERIAL
HUB_TYPE_TCP = _const.HUB_TYPE_TCP
PROFILES = _const.PROFILES

HUB_SCHEMA = vol.Schema({
    vol.Required("name"): str,
    vol.Required("type", default=HUB_TYPE_SERIAL): vol.In(
        {HUB_TYPE_SERIAL: "Serieel (RS485/USB)", HUB_TYPE_TCP: "TCP / gateway"}),
    vol.Optional("port", default="/dev/ttyUSB0"): str,
    vol.Optional("baudrate", default=9600): int,
    vol.Optional("parity", default="N"): vol.In(["N", "E", "O"]),
    vol.Optional("host"): str,
    vol.Optional("tcp_port", default=502): int,
    vol.Optional("timeout", default=3): int,
})

DEVICE_SCHEMA = vol.Schema({
    vol.Required("name"): str,
    vol.Required(CONF_ADDRESS, default=1): vol.All(vol.Coerce(int), vol.Range(1, 99)),
    vol.Required(CONF_PROFILE, default="solis_4g_3p"): vol.In(PROFILES),
    vol.Optional("scan_interval", default=15): vol.All(vol.Coerce(int), vol.Range(5, 600)),
})


class ModbusProfilesConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    def __init__(self) -> None:
        self._hub_data: dict[str, Any] | None = None

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            await self.async_set_unique_id(f"{DOMAIN}_{user_input['name']}")
            self._abort_if_unique_id_configured()
            ok = await self.hub_probe(user_input)
            if ok:
                return self.async_create_entry(
                    title=f"Modbus hub: {user_input['name']}",
                    data={"hub": user_input, "devices": []},
                )
            errors["base"] = "cannot_connect"
        return self.async_show_form(step_id="user", data_schema=HUB_SCHEMA, errors=errors)

    async def hub_probe(self, cfg) -> bool:
        """Testverbinding met de bus (connect-only)."""
        from .hub import ModbusProfilesHub
        hub = ModbusProfilesHub(self.hass, cfg["name"], cfg)
        try:
            return await hub.async_connect()
        finally:
            await hub.async_close()

    @staticmethod
    @callback
    def async_get_options_flow(entry):
        return ModbusProfilesOptionsFlow(entry)


class ModbusProfilesOptionsFlow(config_entries.OptionsFlow):
    """Via 'Instellingen → Opties' voeg je toestellen toe of verwijder je ze."""

    def __init__(self, entry) -> None:
        self.entry = entry

    async def async_step_init(self, user_input=None):
        devices = self.entry.data.get("devices", [])
        device_schema = DEVICE_SCHEMA.extend({
            vol.Optional("remove"): vol.In([d["name"] for d in devices] + ["(niets verwijderen)"]),
        })
        if user_input is not None:
            new_devices = [d for d in devices
                           if d["name"] != user_input.pop("remove", "(niets verwijderen)")]
            new_devices.append({
                "name": user_input["name"],
                CONF_ADDRESS: user_input[CONF_ADDRESS],
                CONF_PROFILE: user_input[CONF_PROFILE],
                CONF_OFFSET: -1 if user_input[CONF_PROFILE] == "solis_4g_3p" else 0,
                "scan_interval": user_input.get("scan_interval", 15),
            })
            return self.async_create_entry(title="", data={})
        return self.async_show_form(step_id="init", data_schema=device_schema)