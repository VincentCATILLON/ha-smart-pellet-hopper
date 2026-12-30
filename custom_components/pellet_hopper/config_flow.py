"""Configure a pellet hopper from a distance entity."""

from asyncio import Lock
from pathlib import Path
from typing import assert_never

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.components.http import StaticPathConfig
from homeassistant.const import CONF_NAME
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
)

from .const import (
    BOTTOM_DEPTH, BOTTOM_WIDTH, DEPTH, DOMAIN, HEIGHT, OFFSET, SHAPE, SOURCE,
    STRAIGHT_HEIGHT, TAPER_HEIGHT, WIDTH,
)
from .geometry import HopperShape


OFFSET_SELECTOR = NumberSelector(
    NumberSelectorConfig(step="any", mode=NumberSelectorMode.BOX, unit_of_measurement="cm")
)


async def _diagram(hass, shape=HopperShape.TAPERED_BOTTOM):
    """Serve bundled drawings even before the first entry exists."""
    url = f"/{DOMAIN}/diagrams"
    async with hass.data.setdefault(f"{DOMAIN}_diagram_lock", Lock()):
        if url not in hass.data:
            await hass.http.async_register_static_paths([
                StaticPathConfig(url, str(Path(__file__).parent / "diagrams"), False)
            ])
            hass.data[url] = True
    return {"diagram": f"{url}/{shape}.svg"}


def _options(form, existing=None):
    return {**(existing or {}), OFFSET: form.get(OFFSET, 0)}


def _entry_data(form):
    """Translate the measurements into the stored geometry."""
    shape = HopperShape(form[SHAPE])
    match shape:
        case HopperShape.TAPERED_BOTTOM:
            return {
                CONF_NAME: form[CONF_NAME],
                SOURCE: form[SOURCE],
                SHAPE: shape.value,
                WIDTH: form[WIDTH],
                DEPTH: form[WIDTH],
                HEIGHT: form[STRAIGHT_HEIGHT] + form[TAPER_HEIGHT],
                TAPER_HEIGHT: form[TAPER_HEIGHT],
                BOTTOM_WIDTH: 0,
                BOTTOM_DEPTH: 0,
            }
        case _:
            assert_never(shape)


class PelletHopperConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return PelletHopperOptionsFlow()

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(
                title=user_input[CONF_NAME], data=_entry_data(user_input), options=_options(user_input)
            )
        return self.async_show_form(
            step_id="user", data_schema=self._schema(),
            description_placeholders=await _diagram(self.hass),
        )

    async def async_step_reconfigure(self, user_input=None):
        entry = self._get_reconfigure_entry()
        if user_input is not None:
            return self.async_update_reload_and_abort(
                entry,
                title=user_input[CONF_NAME],
                data_updates=_entry_data(user_input),
                options=_options(user_input, entry.options),
            )
        taper_height = entry.data.get(TAPER_HEIGHT, 0)
        suggested = {**entry.data, **entry.options, STRAIGHT_HEIGHT: entry.data[HEIGHT] - taper_height}
        if taper_height == 0:
            suggested.pop(TAPER_HEIGHT, None)
        return self.async_show_form(
            step_id="reconfigure",
            description_placeholders=await _diagram(self.hass, suggested.get(SHAPE, HopperShape.TAPERED_BOTTOM)),
            data_schema=self.add_suggested_values_to_schema(self._schema(), suggested),
        )

    @staticmethod
    def _schema():
        dimension = NumberSelector(
            NumberSelectorConfig(min=0.1, step="any", mode=NumberSelectorMode.BOX,
                                 unit_of_measurement="cm")
        )
        return vol.Schema({
            vol.Required(CONF_NAME): TextSelector(),
            vol.Required(SOURCE): EntitySelector(EntitySelectorConfig(domain="sensor")),
            vol.Required(SHAPE, default=HopperShape.TAPERED_BOTTOM.value): SelectSelector(
                SelectSelectorConfig(
                    options=[shape.value for shape in HopperShape],
                    mode=SelectSelectorMode.DROPDOWN,
                    translation_key=SHAPE,
                )
            ),
            vol.Required(WIDTH): dimension,
            vol.Required(STRAIGHT_HEIGHT): dimension,
            vol.Required(TAPER_HEIGHT): dimension,
            vol.Optional(OFFSET, default=0): OFFSET_SELECTOR,
        })


class PelletHopperOptionsFlow(config_entries.OptionsFlowWithReload):
    """Adjust the sensor without changing the hopper dimensions."""

    async def async_step_init(self, user_input=None):
        entry = self.config_entry
        if user_input is not None:
            return self.async_create_entry(title="", data=_options(user_input, entry.options))

        offset = entry.options.get(OFFSET, entry.data.get(OFFSET, 0))
        return self.async_show_form(
            step_id="init",
            description_placeholders=await _diagram(
                self.hass, entry.data.get(SHAPE, HopperShape.TAPERED_BOTTOM)
                if entry.data.get(TAPER_HEIGHT) else "flat"
            ),
            data_schema=vol.Schema({vol.Optional(OFFSET, default=offset): OFFSET_SELECTOR}),
        )
