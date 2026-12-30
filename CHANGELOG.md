# Home Assistant

## 0.4.0-rc1

- Replace the hopper icon with a pellet stove showing the flame and a graduated pellet reservoir. Both standard and high-resolution icons have transparent backgrounds.


## 0.3.7

### Changes since 0.3.6

- Setup and reconfiguration now group **Hopper type** and **Hopper dimensions** into two collapsible sections, both open by default.
- A cross-section diagram appears below the shape selector. The dashed teal line marks the full level, and the guide explains how to calculate usable height (B + C).
- The English and French forms and the README use the same labels for interior width (A), straight section height (B), pointed section height (C) and sensor offset (D).
- The sensor offset options now show the appropriate diagram for pointed or flat bottoms. Both diagrams are bundled with the integration and work offline.

### Packaging and tests

- The release tool now includes SVG diagrams and marks release candidates as GitHub prereleases.
- New tests check the diagram labels and their placement in both languages.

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
