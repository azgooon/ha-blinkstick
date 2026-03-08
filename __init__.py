"""BlinkStick integration for Home Assistant."""

from __future__ import annotations

import logging

from blinkstick.blinkstick import find_by_serial
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady

from .const import CONF_SERIAL, PLATFORMS

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up BlinkStick from a config entry."""
    serial = entry.data[CONF_SERIAL]

    stick = await hass.async_add_executor_job(find_by_serial, serial)
    if stick is None:
        raise ConfigEntryNotReady(
            f"BlinkStick {serial} not found. Check USB connection."
        )

    entry.runtime_data = stick

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    entry.async_on_unload(entry.add_update_listener(_async_options_updated))

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def _async_options_updated(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Handle options update — reload the entry to pick up changes."""
    await hass.config_entries.async_reload(entry.entry_id)
