"""Laden van apparaatprofielen: ingebouwd + gebruikersmap."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from homeassistant.core import HomeAssistant #type: ignore

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)
USER_DIR = "modbus_profile_user"  # t.o.v. de HA-configmap


def load_profiles(hass: HomeAssistant) -> dict[str, dict]:
    """Geeft {key: profiel}. Gebruikersprofielen overschrijven ingebouwde."""
    profiles: dict[str, dict] = {}
    builtin = Path(__file__).parent / "profiles"
    for source in (builtin, hass.config.path(USER_DIR)):
        if not Path(source).is_dir():
            continue
        for file in sorted(Path(source).glob("*.json")):
            try:
                data = json.loads(Path(file).read_text(encoding="utf-8"))
                profiles[data["key"]] = data
            except Exception as err:  # noqa: BLE001
                _LOGGER.warning("Ongeldig profiel %s: %s", file, err)
    return profiles


def detect_profile(hass: HomeAssistant, hub, slave: int) -> str | None:
    """Probeer het apparaat op een adres te herkennen (best effort)."""
    profiles = load_profiles(hass)
    # Solis: type-register 35000 lezen (FC04, offset-varianten proberen)
    for offset in (-1, 0):
        try:
            regs = hub.read_registers_sync(slave, 35000 + offset, 1, 4)
            value = regs[0]
            for key, profile in profiles.items():
                eq = (profile.get("detect") or {}).get("equals")
                if eq and value in eq:
                    return key
        except Exception:  # noqa: BLE001
            continue
    return None