"""Laden van apparaatprofielen: ingebouwd + gebruikersmap."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from homeassistant.core import HomeAssistant

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)
USER_DIR = Path("modbus_profiles")  # t.o.v. de HA-configmap


def load_profiles(hass: HomeAssistant) -> dict[str, dict]:
    profiles: dict[str, dict] = {}
    builtin = Path(__file__).parent / "profiles"
    for source in (builtin, hass.config.path(USER_DIR)):
        if not source.is_dir():
            continue
        for file in sorted(source.glob("*.json")):
            try:
                data = json.loads(file.read_text(encoding="utf-8"))
                profiles[data["key"]] = data
            except Exception as err:  # noqa: BLE001
                _LOGGER.warning("Ongeldig profiel %s: %s", file, err)
    return profiles