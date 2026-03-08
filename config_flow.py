"""Config flow for BlinkStick integration."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
    OptionsFlowWithConfigEntry,
)
from homeassistant.core import callback
from homeassistant.helpers.service_info.usb import UsbServiceInfo

from .const import (
    CONF_BLINK_DELAY,
    CONF_BLINK_REPEAT,
    CONF_MORPH_STEPS,
    CONF_PULSE_DURATION,
    CONF_SERIAL,
    DEFAULT_BLINK_DELAY,
    DEFAULT_BLINK_REPEAT,
    DEFAULT_MORPH_STEPS,
    DEFAULT_PULSE_DURATION,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)


def _find_blinksticks() -> list[dict[str, str]]:
    """Find all connected BlinkStick devices. Runs in executor."""
    from blinkstick.blinkstick import find_all

    devices = []
    for stick in find_all():
        serial = stick.get_serial()
        description = stick.get_description() or f"BlinkStick {serial}"
        devices.append({"serial": serial, "description": description})
    return devices


class BlinkStickConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for BlinkStick."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize."""
        self._discovered_serial: str | None = None
        self._discovered_description: str | None = None

    async def async_step_usb(
        self, discovery_info: UsbServiceInfo
    ) -> ConfigFlowResult:
        """Handle USB discovery."""
        devices = await self.hass.async_add_executor_job(_find_blinksticks)

        if not devices:
            return self.async_abort(reason="no_devices_found")

        for device in devices:
            await self.async_set_unique_id(device["serial"])
            self._abort_if_unique_id_configured()
            self._discovered_serial = device["serial"]
            self._discovered_description = device["description"]
            return await self.async_step_usb_confirm()

        return self.async_abort(reason="already_configured")

    async def async_step_usb_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Confirm USB discovery."""
        if user_input is not None:
            return self.async_create_entry(
                title=self._discovered_description or "BlinkStick",
                data={CONF_SERIAL: self._discovered_serial},
                options={
                    CONF_PULSE_DURATION: DEFAULT_PULSE_DURATION,
                    CONF_BLINK_DELAY: DEFAULT_BLINK_DELAY,
                    CONF_BLINK_REPEAT: DEFAULT_BLINK_REPEAT,
                    CONF_MORPH_STEPS: DEFAULT_MORPH_STEPS,
                },
            )

        self._set_confirm_only()
        return self.async_show_form(
            step_id="usb_confirm",
            description_placeholders={
                "name": self._discovered_description or "BlinkStick",
            },
        )

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle manual setup."""
        errors: dict[str, str] = {}

        if user_input is not None:
            serial = user_input[CONF_SERIAL]
            await self.async_set_unique_id(serial)
            self._abort_if_unique_id_configured()

            return self.async_create_entry(
                title=f"BlinkStick {serial}",
                data={CONF_SERIAL: serial},
                options={
                    CONF_PULSE_DURATION: DEFAULT_PULSE_DURATION,
                    CONF_BLINK_DELAY: DEFAULT_BLINK_DELAY,
                    CONF_BLINK_REPEAT: DEFAULT_BLINK_REPEAT,
                    CONF_MORPH_STEPS: DEFAULT_MORPH_STEPS,
                },
            )

        devices = await self.hass.async_add_executor_job(_find_blinksticks)
        if not devices:
            return self.async_abort(reason="no_devices_found")

        serials = {d["serial"]: f"{d['description']} ({d['serial']})" for d in devices}

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {vol.Required(CONF_SERIAL): vol.In(serials)}
            ),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Return the options flow handler."""
        return BlinkStickOptionsFlow(config_entry)


class BlinkStickOptionsFlow(OptionsFlowWithConfigEntry):
    """Handle options flow for BlinkStick."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage effect options."""
        if user_input is not None:
            return self.async_create_entry(data=user_input)

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_PULSE_DURATION,
                        default=self.options.get(
                            CONF_PULSE_DURATION, DEFAULT_PULSE_DURATION
                        ),
                    ): vol.All(int, vol.Range(min=100, max=5000)),
                    vol.Required(
                        CONF_BLINK_DELAY,
                        default=self.options.get(
                            CONF_BLINK_DELAY, DEFAULT_BLINK_DELAY
                        ),
                    ): vol.All(int, vol.Range(min=100, max=3000)),
                    vol.Required(
                        CONF_BLINK_REPEAT,
                        default=self.options.get(
                            CONF_BLINK_REPEAT, DEFAULT_BLINK_REPEAT
                        ),
                    ): vol.All(int, vol.Range(min=1, max=20)),
                    vol.Required(
                        CONF_MORPH_STEPS,
                        default=self.options.get(
                            CONF_MORPH_STEPS, DEFAULT_MORPH_STEPS
                        ),
                    ): vol.All(int, vol.Range(min=10, max=200)),
                }
            ),
        )
