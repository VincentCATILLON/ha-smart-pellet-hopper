# Smart Pellet Hopper for Home Assistant

Smart Pellet Hopper uses an existing distance sensor to estimate how much fuel is left in a hopper. It creates two Home Assistant sensors.

- **Fill level** in whole percentages. To avoid flicker near a rounding boundary, 42% changes to 43% at 42.7% and back at 42.3%.
- **Remaining volume** in liters, with two decimal places. Changes below 0.4 L (or 1% of capacity for smaller hoppers) accumulate relative to the last published value. Empty and full readings update immediately.

The original distance remains available on the source entity. Supported units are `mm`, `cm`, `m`, `in`, and `ft`.

For the ESP32-C6 sensor, enclosure and Zigbee2MQTT converter, see [Smart Pellet Hopper](https://github.com/VincentCATILLON/smart-pellet-hopper).

## Install with HACS

With [HACS](https://www.hacs.xyz/docs/use/) installed, open Smart Pellet Hopper in your Home Assistant instance.

[![Open Smart Pellet Hopper in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=VincentCATILLON&repository=ha-smart-pellet-hopper&category=integration)

1. Confirm the repository if prompted, then select **Download** in HACS.
2. Restart Home Assistant.
3. Go to **Settings → Devices & services → Helpers → Create helper** and select **Smart Pellet Hopper**.

If the button does not open your instance, add `https://github.com/VincentCATILLON/ha-smart-pellet-hopper` as a custom repository of type **Integration** in HACS.

## Manual installation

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

| Setting                 | Where to measure                                |
| ----------------------- | ----------------------------------------------- |
| Interior width          | Across one side of the square straight section  |
| Straight section height | From the full level to where the slope starts   |
| Pointed section height  | From the start of the slope down to the bottom  |

Take both height measurements vertically. They add up to the usable height. The model assumes the sensor points down from the full level and both sides of the square taper to a point.

To change the measurements later, open the integration menu and choose **Reconfigure**.

## Example

With a **30 cm** width, a **10 cm** straight section, and a **10 cm** pointed section, the hopper holds **12 L** when full. At the start of the slope, it holds **3 L**, or **25%** of its capacity.

## Extend the geometry

The pure functions in [`geometry.py`](custom_components/pellet_hopper/geometry.py) return liters. Use `get_total_capacity` for the full volume, `get_empty_capacity` for the space above the pellets, and `get_computed_capacity` to subtract the empty volume from the total.

When adding a member to `HopperShape`, provide its volume calculation in the `match` in `_volume_below` and update the configuration form. From this directory, run the following command with mypy installed. The `assert_never` branch makes mypy reject any enum member missing from the geometry calculation.

```sh
python -m mypy --strict --follow-imports=skip custom_components/pellet_hopper/geometry.py
```

## Development and releases

Run `python3 -B -m unittest discover -s tests` with Python 3.11 or later.
Update the integration manifest version and [changelog](CHANGELOG.md) together.
Run `python3 tools/release.py package` to test and build the installation ZIP and checksums.
Once main is published and HACS and Hassfest pass, run `python3 tools/release.py release` from a clean checkout with an authenticated GitHub CLI to publish the version tag and assets.

HACS uses the numeric release tag (e.g. `0.3.5`). The corresponding named tag (`ha-smart-pellet-hopper@0.3.5`) points to the same commit.
