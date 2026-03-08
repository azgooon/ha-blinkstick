"""Constants for the BlinkStick integration."""

from homeassistant.const import Platform

DOMAIN = "blinkstick"
PLATFORMS = [Platform.LIGHT]

USB_VID = "20A0"
USB_PID = "41E5"

CONF_SERIAL = "serial"

# Effect names
EFFECT_PULSE = "Pulse"
EFFECT_MORPH = "Morph"
EFFECT_BLINK = "Blink"
EFFECT_LIST = [EFFECT_PULSE, EFFECT_MORPH, EFFECT_BLINK]

# Options flow defaults
CONF_PULSE_DURATION = "pulse_duration"
CONF_BLINK_DELAY = "blink_delay"
CONF_BLINK_REPEAT = "blink_repeat"
CONF_MORPH_STEPS = "morph_steps"

DEFAULT_PULSE_DURATION = 1000
DEFAULT_BLINK_DELAY = 500
DEFAULT_BLINK_REPEAT = 3
DEFAULT_MORPH_STEPS = 50
