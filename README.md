<p align="center">
  <img src="https://raw.githubusercontent.com/VincentCATILLON/smart-pellet-hopper/main/docs/smart-pellet-hopper.png" width="100%" alt="An ESP32-C6 measures the pellet level in a hopper and sends it to Home Assistant over Zigbee.">
</p>

<h1 align="center">Smart pellet hopper for Home Assistant</h1>

<p align="center"><em>Turn a distance reading into a fill percentage and liters of pellets remaining.</em></p>

<p align="center">
  <a href="https://github.com/VincentCATILLON/ha-smart-pellet-hopper/releases/latest"><img alt="Home Assistant release" src="https://img.shields.io/github/v/release/VincentCATILLON/ha-smart-pellet-hopper?label=Home%20Assistant&amp;color=0079A8"></a>
  <a href="https://github.com/VincentCATILLON/ha-smart-pellet-hopper/actions/workflows/validate.yml"><img alt="HACS and Hassfest validation" src="https://github.com/VincentCATILLON/ha-smart-pellet-hopper/actions/workflows/validate.yml/badge.svg?branch=main"></a>
</p>

<p align="center">
  <a href="#overview">Overview</a> ·
  <a href="#getting-started">Getting started</a> ·
  <a href="#supported-hopper-shapes">Hopper shapes</a> ·
  <a href="#configure">Configuration</a> ·
  <a href="#development-and-releases">Development</a>
</p>

## Overview

Smart Pellet Hopper uses an existing distance sensor in Home Assistant to estimate how much fuel is left. The helper adds two sensors and leaves the original distance reading available.

| Sensor | Unit | Example |
| --- | --- | --- |
| Fill level | Percent | 65% |
| Remaining volume | Liters | 7.80 L |

The source sensor must report distances in `mm`, `cm`, `m`, `in` or `ft`. If you need a sensor, the [Smart pellet hopper hardware guide](https://github.com/VincentCATILLON/smart-pellet-hopper#hardware) covers the ESP32-C6, enclosure and wiring.

<details>
<summary>How the helper filters small fluctuations</summary>

- **Fill level** in whole percentages. To avoid flicker near a rounding boundary, 42% changes to 43% at 42.7% and back at 42.3%.
- **Remaining volume** in liters, with two decimal places. Changes below 0.4 L (or 1% of capacity for smaller hoppers) accumulate relative to the last published value. Empty and full readings update immediately.

</details>

## Getting started

### Install with HACS

With [HACS](https://www.hacs.xyz/docs/use/) installed, open Smart Pellet Hopper in your Home Assistant instance.

<p align="center">
  <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=VincentCATILLON&amp;repository=ha-smart-pellet-hopper&amp;category=integration"><img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="Open Smart Pellet Hopper in HACS"></a>
</p>

1. Confirm the repository if prompted, then select **Download** in HACS.
2. Restart Home Assistant.
3. Go to **Settings → Devices & services → Helpers → Create helper** and select **Smart Pellet Hopper**.

If the button does not open your instance, add `https://github.com/VincentCATILLON/ha-smart-pellet-hopper` as a custom repository of type **Integration** in HACS.

### Manual installation

1. Extract the [integration ZIP](https://github.com/VincentCATILLON/ha-smart-pellet-hopper/releases/latest) into `/config/` or copy the [`custom_components/pellet_hopper`](custom_components/pellet_hopper) folder to `/config/custom_components/pellet_hopper` on your Home Assistant instance.
2. Restart Home Assistant.
3. Go to **Settings → Devices & services → Helpers → Create helper** and search for **Smart Pellet Hopper**.

## Supported hopper shapes

Home Assistant subtracts the measured gap from the usable height. It then calculates the volume below the pellet surface using the shape you select. A narrow bottom holds fewer pellets per centimeter than a wide top, so a hopper filled halfway up can contain less than half its capacity.

| Shape | Type | Availability |
| :---: | --- | --- |
| <img src="docs/hopper-pointed.svg" width="64" height="64" alt="Square hopper with a pointed bottom"> | Square top, pointed bottom | Available in the setup wizard |

**Missing your hopper shape?** [Open an issue](https://github.com/VincentCATILLON/ha-smart-pellet-hopper/issues/new) with a sketch and the interior dimensions, or [follow the geometry guide](#extend-the-geometry) and submit a pull request to add support.

Existing flat-bottom configurations still work. An uneven pile can affect accuracy because the sensor measures near the center.

## Configure

Select your distance entity and choose **Square top, pointed bottom**. Enter three interior measurements in centimeters.

![Hopper cross section with dimensions A to D](custom_components/pellet_hopper/diagrams/tapered_bottom.svg)

| Setting                 | Where to measure                                |
| ----------------------- | ----------------------------------------------- |
| A · Interior width          | Across one side of the square straight section  |
| B · Straight section height | From the full level to where the slope starts   |
| C · Pointed section height  | From the start of the slope down to the bottom  |
| D · Sensor offset | From the dashed full line up to the sensor (optional) |

Take both height measurements vertically. They add up to the usable height. The model assumes the sensor points down and the square section tapers to a point.

The optional **Sensor offset** defaults to **0 cm**. Enter a positive value if the sensor sits above the full level or a negative value if it sits below. For example, with a 5 cm offset, a 15 cm reading means the pellets are 10 cm below full. The offset leaves the total capacity unchanged.

Choose **Configure** to adjust the sensor offset alone. To change the measurements later, open the integration menu and choose **Reconfigure**.

### Example

With a **30 cm** width, a **10 cm** straight section, and a **10 cm** pointed section, the hopper holds **12 L** when full. At the start of the slope, it holds **3 L**, or **25%** of its capacity.

## Development and releases

Run `python3 -B -m unittest discover -s tests` with Python 3.11 or later.
Update the integration manifest version and [changelog](CHANGELOG.md) together.
Run `python3 tools/release.py package` to test and build the installation ZIP and checksums.
Once main is published and HACS and Hassfest pass, run `python3 tools/release.py release` from a clean checkout with an authenticated GitHub CLI to publish the version tag and assets.

Each release uses a single numeric tag for HACS. For example, `0.3.5` is published as **Smart Pellet Hopper for Home Assistant v0.3.5** with the archive `ha-smart-pellet-hopper-0.3.5.zip`.

### Extend the geometry

The pure functions in [`geometry.py`](custom_components/pellet_hopper/geometry.py) return liters. Use `get_total_capacity` for the full volume, `get_empty_capacity` for the space above the pellets, and `get_computed_capacity` to subtract the empty volume from the total.

When adding a member to `HopperShape`, provide its volume calculation in the `match` in `_volume_below` and update the configuration form. From this directory, run the following command with mypy installed. The `assert_never` branch makes mypy reject any enum member missing from the geometry calculation.

```sh
python -m mypy --strict --follow-imports=skip custom_components/pellet_hopper/geometry.py
```

## License

[MIT License](LICENSE) © 2026 Vincent Catillon.
