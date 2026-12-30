"""Config flow: eerst de hub, daarna toestellen via de opties-flow."""

from __future__ import annotations

from typing import Any

import homeassistant.helpers.config_validation as cv # type: ignore
import voluptuous as vol # type: ignore
from homeassistant import config_entries # type: ignore
from homeassistant.core import callback # type: ignore

from .const import CONF_ADDRESS, CONF_HUB, CONF_OFFSET, CONF_PROFILE, DOMAIN
from .profiles import async_load_profiles
from .const import HUB_TYPE_SERIAL, HUB_TYPE_TCP


def _device_schema(profiles: dict) -> vol.Schema:
    return vol.Schema({
        vol.Required("name"): str,
        vol.Required(CONF_ADDRESS, default=1): vol.All(vol.Coerce(int), vol.Range(1, 247)),
        vol.Required(CONF_PROFILE): vol.In({k: p["name"] for k, p in profiles.items()}),
        vol.Optional("scan_interval"): vol.All(vol.Coerce(int), vol.Range(5, 600)),
    })


class ModbusProfilesHubConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            await self.async_set_unique_id(f"{DOMAIN}_{user_input['name']}")
            self._abort_if_unique_id_configured()
            ok = await self._hub_probe(user_input)
            if ok:
                return self.async_create_entry(
                    title=f"Modbus Profiles hub: {user_input['name']}",
                    data={"hub": user_input, "devices": []},
                )
            errors["base"] = "cannot_connect"
        return self.async_show_form(step_id="user", data_schema=self._hub_schema(), errors=errors)

    def _hub_schema(self):
        return vol.Schema({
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

    async def _hub_probe(self, cfg) -> bool:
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
    """Voeg toestellen toe of verwijder ze via Opties."""

    def __init__(self, entry) -> None:
        self.entry = entry

    async def async_step_init(self, user_input=None):
        profiles = await async_load_profiles(self.hass)
        devices = self.entry.data.get("devices", [])
        errors = {}
        if user_input is not None:
            if user_input.get("remove"):
                new_devices = [d for d in devices if d["name"] != user_input["remove"]]
                return self.async_create_entry(title="", data={"devices": new_devices})
            name = user_input.get("name")
            if name and any(d["name"] == name for d in devices):
                errors["base"] = "duplicate_device"
            else:
                profile = profiles[user_input[CONF_PROFILE]]
                new_devices = devices + [{
                    "name": name,
                    CONF_ADDRESS: user_input[CONF_ADDRESS],
                    CONF_PROFILE: user_input[CONF_PROFILE],
                    CONF_OFFSET: profile.get("address_offset", 0),
                    "scan_interval": user_input.get("scan_interval", profile.get("poll_interval", 15)),
                }]
                return self.async_create_entry(title="", data={"devices": new_devices})
        schema = _device_schema(profiles).extend({
            vol.Optional("remove"): vol.In(
                [d["name"] for d in devices] + [""] if devices else [""]),
        })
        return self.async_show_form(step_id="init", data_schema=schema, errors=errors)