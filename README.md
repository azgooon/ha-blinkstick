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

## Weather Forecast Blueprint

Use your BlinkStick as an ambient weather display — LED color shows the current condition, brightness reflects temperature relative to seasonal averages.

### Color Legend

| Color | Conditions |
|:-----:|:-----------|
| 🟢 | Sunny, Clear night |
| 🟡 | Partly cloudy, Cloudy |
| 🟣 | Fog |
| 🔵 | Rain, Heavy rain |
| ⚪ | Snow, Sleet |
| 🔷 | Hail |
| 🔴 | Lightning, Thunderstorm |
| 🟠 | Windy, Gusty |

### Brightness Levels

| Brightness | Condition |
|:----------:|:----------|
| 100% | 5°C+ above seasonal avg |
| 75% | 2–5°C above |
| 50% | Within 2°C |
| 25% | 2–5°C below |
| 10% | 5°C+ below seasonal avg |

Default seasonal averages are for the UK:

| Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 4°  | 5°  | 8°  | 11° | 15° | 18° | 20° | 20° | 17° | 13° | 8°  | 5°  |

### Install the Blueprint

[![Import Blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fazgooon%2Fha-blinkstick%2Fblob%2Fmain%2Fblueprints%2Fblinkstick_weather.yaml)

Or manually: copy [`blueprints/blinkstick_weather.yaml`](blueprints/blinkstick_weather.yaml) to your `config/blueprints/automation/` directory.

### Dashboard Card (optional)

Add this markdown card to show the current BlinkStick state at a glance:

```yaml
type: markdown
content: >
  {% set condition = states("weather.home") %}
  {% set temp = state_attr("weather.home", "temperature") | float(10) %}
  {% set month = now().month %}
  {% set avg = [4,5,8,11,15,18,20,20,17,13,8,5][month - 1] %}
  {% set diff = temp - avg %}
  {% set color_names = {
    "sunny": "Green", "clear-night": "Green",
    "partlycloudy": "Yellow", "cloudy": "Yellow",
    "fog": "Purple",
    "rainy": "Blue", "pouring": "Blue",
    "snowy": "White", "snowy-rainy": "White",
    "hail": "Cyan",
    "lightning": "Red", "lightning-rainy": "Red",
    "windy": "Orange", "windy-variant": "Orange"
  } %}
  {% set color_name = color_names.get(condition, "Grey") %}
  {% set brightness_word = "Very bright" if diff > 5
    else "Bright" if diff > 2
    else "Medium" if diff > -2
    else "Dim" if diff > -5
    else "Very dim" %}
  **BlinkStick** {{ color_name }} · {{ brightness_word }}
  <small>{{ temp }}°C vs {{ avg }}°C seasonal avg</small>
```

## Requirements

- Home Assistant 2024.1+
- BlinkStick connected via USB
- `libusb` (included in HAOS by default)

## License

MIT
