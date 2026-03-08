# BlinkStick Integration for Home Assistant

A modern Home Assistant custom component for [BlinkStick](https://www.blinkstick.com/) USB LED controllers. Replaces the removed legacy integration with a config-flow-based, auto-discovering component.

## Supported Devices

- BlinkStick Square (8 RGB LEDs)
- BlinkStick Strip / Pro (untested, should work)
- Any device with USB VID `0x20A0` / PID `0x41E5`

## Features

- **RGB color control** — full color picker via HA UI
- **Brightness** — 0–255 scaled
- **Effects** — Pulse, Morph, Blink available in the effects dropdown
- **Multiple devices** — each BlinkStick gets its own light entity (identified by serial number)
- **USB auto-discovery** — HA detects when a BlinkStick is plugged in
- **Configurable effects** — pulse duration, blink delay/repeat, morph steps adjustable via Settings → Integration → Configure

## Installation

### HACS (recommended)

1. Add this repository as a custom repository in HACS
2. Search for "BlinkStick" and install
3. Restart Home Assistant
4. Go to Settings → Devices & Services → Add Integration → BlinkStick

### Manual

1. Copy the `custom_components/blinkstick` folder to your HA `config/custom_components/` directory
2. Restart Home Assistant
3. Go to Settings → Devices & Services → Add Integration → BlinkStick

## Configuration

No YAML configuration needed. Everything is set up via the UI.

### Effect Options

Go to Settings → Devices & Services → BlinkStick → Configure:

| Option | Default | Range | Description |
|--------|---------|-------|-------------|
| Pulse duration | 1000ms | 100–5000 | Duration of one pulse cycle |
| Blink delay | 500ms | 100–3000 | On/off time for blink effect |
| Blink repeat | 3 | 1–20 | Number of blink repetitions |
| Morph steps | 50 | 10–200 | Smoothness of color transition |

## Requirements

- Home Assistant 2024.1+
- BlinkStick connected via USB
- `libusb` (included in HAOS by default)

## License

MIT
