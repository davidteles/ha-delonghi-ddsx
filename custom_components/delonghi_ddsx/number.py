"""Target humidity, limited to the 30-70 % De'Longhi's app offers.

HomeKit Controller's dehumidifier entity offers 0-100 %, because that is what the
unit advertises over HomeKit. This entity writes the same setting within the
range the unit is made for.
"""
from __future__ import annotations

from homeassistant.components.number import NumberDeviceClass, NumberEntity, NumberMode
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import DDSXConfigEntry
from .const import DEHUM_TARGET, TARGET_MAX, TARGET_MIN
from .entity import DDSXEntity


async def async_setup_entry(hass: HomeAssistant, entry: DDSXConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    c = entry.runtime_data
    if DEHUM_TARGET in c.chars:
        async_add_entities([DDSXTargetHumidity(c, DEHUM_TARGET, "target_humidity")])


class DDSXTargetHumidity(DDSXEntity, NumberEntity):
    _attr_device_class = NumberDeviceClass.HUMIDITY
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_native_min_value = TARGET_MIN
    _attr_native_max_value = TARGET_MAX
    _attr_native_step = 1
    _attr_mode = NumberMode.SLIDER

    @property
    def native_value(self) -> float | None:
        # Shown as the unit reports it, even outside 30-70 % (set elsewhere).
        return None if self.raw is None else float(self.raw)

    async def async_set_native_value(self, value: float) -> None:
        # Home Assistant already refuses values outside 30-70 %; clamp anyway.
        await self.coordinator.async_write({DEHUM_TARGET: float(min(max(round(value), TARGET_MIN), TARGET_MAX))})
