# Home Assistant

## 0.3.7-rc2

- Group hopper type and dimensions into two expanded sections during setup and reconfiguration.
- Show the diagram and measurement guide directly below the hopper shape selector.

## 0.3.7-rc1

- Show a dimensioned hopper diagram in setup, reconfiguration and options.
- Match labels A–D to the measurement fields in English and French. The diagrams are bundled for offline use.

## 0.3.6

- Add an optional sensor offset in centimeters to setup, reconfiguration and hopper options. Saving options reloads both sensors.

## 0.3.5

Rename the integration to Smart Pellet Hopper and update the HACS repository and documentation links. Existing configurations keep the same integration domain.

## 0.3.4

Add HACS distribution metadata, local hopper icons and installation instructions.

## 0.3.3

Filter remaining volume changes below 0.4 L or 1% of capacity, whichever is smaller. Empty and full readings update immediately.

## 0.3.2

Update the manifest for the installed whole-percent fill calculation.

## 0.3.1

Round the fill percentage to whole numbers and add hysteresis to suppress flicker.

## 0.3.0

Calculate remaining liters and fill percentage from a distance entity and the dimensions of a square hopper with a pointed bottom.
