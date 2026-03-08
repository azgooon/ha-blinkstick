"""Light platform for BlinkStick integration."""

from __future__ import annotations

import logging
import threading
from typing import Any

from blinkstick.blinkstick import BlinkStick

from homeassistant.components.light import (
    ATTR_BRIGHTNESS,
    ATTR_EFFECT,
    ATTR_RGB_COLOR,
    ColorMode,
    LightEntity,
    LightEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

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
    EFFECT_BLINK,
    EFFECT_LIST,
    EFFECT_MORPH,
    EFFECT_PULSE,
)

_LOGGER = logging.getLogger(__name__)

LED_COUNT = 8


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up BlinkStick light from config entry."""
    stick: BlinkStick = entry.runtime_data
    serial = entry.data[CONF_SERIAL]
    async_add_entities([BlinkStickLight(stick, serial, entry)])


class BlinkStickLight(LightEntity):
    """Representation of a BlinkStick device as a light."""

    _attr_has_entity_name = True
    _attr_name = None
    _attr_color_mode = ColorMode.RGB
    _attr_supported_color_modes = {ColorMode.RGB}
    _attr_supported_features = LightEntityFeature.EFFECT
    _attr_effect_list = EFFECT_LIST

    def __init__(
        self, stick: BlinkStick, serial: str, entry: ConfigEntry
    ) -> None:
        """Initialize the BlinkStick light."""
        self._stick = stick
        self._serial = serial
        self._entry = entry

        self._attr_unique_id = serial
        self._attr_device_info = {
            "identifiers": {(DOMAIN, serial)},
            "name": f"BlinkStick {serial}",
            "manufacturer": "Agile Innovative",
            "model": stick.get_variant_string(),
            "sw_version": stick.get_description(),
        }

        self._attr_is_on = False
        self._attr_brightness = 255
        self._attr_rgb_color = (255, 255, 255)
        self._attr_effect = None

        self._effect_thread: threading.Thread | None = None
        self._effect_stop = threading.Event()

    @property
    def available(self) -> bool:
        """Return True if device is available."""
        try:
            self._stick.get_serial()
            return True
        except Exception:
            return False

    def turn_on(self, **kwargs: Any) -> None:
        """Turn on the light."""
        self._stop_effect()

        if ATTR_RGB_COLOR in kwargs:
            self._attr_rgb_color = kwargs[ATTR_RGB_COLOR]

        if ATTR_BRIGHTNESS in kwargs:
            self._attr_brightness = kwargs[ATTR_BRIGHTNESS]

        if ATTR_EFFECT in kwargs:
            self._attr_effect = kwargs[ATTR_EFFECT]
            self._attr_is_on = True
            self._start_effect()
            return

        self._attr_effect = None
        self._attr_is_on = True
        self._apply_color()

    def turn_off(self, **kwargs: Any) -> None:
        """Turn off the light."""
        self._stop_effect()
        self._attr_is_on = False
        self._attr_effect = None
        try:
            self._stick.turn_off()
        except Exception as err:
            _LOGGER.warning("Failed to turn off BlinkStick: %s", err)

    def _apply_color(self) -> None:
        """Apply current color and brightness to all LEDs."""
        r, g, b = self._attr_rgb_color or (255, 255, 255)
        brightness = (self._attr_brightness or 255) / 255.0
        r = int(r * brightness)
        g = int(g * brightness)
        b = int(b * brightness)

        try:
            for i in range(LED_COUNT):
                self._stick.set_color(channel=0, index=i, red=r, green=g, blue=b)
        except Exception as err:
            _LOGGER.warning("Failed to set BlinkStick color: %s", err)

    def _stop_effect(self) -> None:
        """Stop any running effect."""
        if self._effect_thread and self._effect_thread.is_alive():
            self._effect_stop.set()
            self._effect_thread.join(timeout=5)
            self._effect_stop.clear()

    def _start_effect(self) -> None:
        """Start the selected effect in a background thread."""
        effect = self._attr_effect
        if not effect:
            return

        self._effect_thread = threading.Thread(
            target=self._run_effect,
            args=(effect,),
            daemon=True,
        )
        self._effect_thread.start()

    def _run_effect(self, effect: str) -> None:
        """Run an effect (blocking, runs in thread)."""
        r, g, b = self._attr_rgb_color or (255, 255, 255)
        options = self._entry.options

        try:
            while not self._effect_stop.is_set():
                if effect == EFFECT_PULSE:
                    duration = options.get(
                        CONF_PULSE_DURATION, DEFAULT_PULSE_DURATION
                    )
                    self._stick.pulse(
                        channel=0,
                        red=r,
                        green=g,
                        blue=b,
                        duration=duration,
                        steps=50,
                    )
                elif effect == EFFECT_BLINK:
                    delay = options.get(CONF_BLINK_DELAY, DEFAULT_BLINK_DELAY)
                    repeats = options.get(CONF_BLINK_REPEAT, DEFAULT_BLINK_REPEAT)
                    self._stick.blink(
                        channel=0,
                        red=r,
                        green=g,
                        blue=b,
                        delay=delay,
                        repeats=repeats,
                    )
                    if not self._effect_stop.is_set():
                        self._effect_stop.wait(0.5)
                elif effect == EFFECT_MORPH:
                    steps = options.get(CONF_MORPH_STEPS, DEFAULT_MORPH_STEPS)
                    self._stick.morph(
                        channel=0,
                        red=r,
                        green=g,
                        blue=b,
                        steps=steps,
                    )
                    if not self._effect_stop.is_set():
                        self._effect_stop.wait(0.5)
                else:
                    break
        except Exception as err:
            _LOGGER.warning("BlinkStick effect error: %s", err)
