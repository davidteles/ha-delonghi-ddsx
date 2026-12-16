"""Mode: the modes of De'Longhi's app (Air circulation, Laundry, Dehumidify,
Real Feel) plus Off. The unit does one job at a time."""
from __future__ import annotations

from typing import Any

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import DDSXConfigEntry
from .const import DEHUM_ACTIVE, LAUNDRY, PURIFIER_ACTIVE, REAL_FEEL_ON
from .entity import DDSXEntity

# "purify" is the app's Air circulation; the key stays so automations keep working.
PURIFY, LAUNDRY_MODE, DEHUMIDIFY, REAL_FEEL_MODE, OFF = "purify", "laundry", "dehumidify", "real_feel", "off"
# The private flag each drying mode turns on, and how it is written (Laundry is a
# boolean, Real Feel a 0/1 number).
DRYING_FLAGS = {LAUNDRY_MODE: (LAUNDRY, True, False), REAL_FEEL_MODE: (REAL_FEEL_ON, 1, 0)}


async def async_setup_entry(hass: HomeAssistant, entry: DDSXConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    c = entry.runtime_data
    if DEHUM_ACTIVE in c.chars and PURIFIER_ACTIVE in c.chars:
        async_add_entities([DDSXMode(c, DEHUM_ACTIVE, "mode")])


class DDSXMode(DDSXEntity, SelectEntity):
    @property
    def options(self) -> list[str]:
        # In the app's order; Laundry and Real Feel only when the unit has them.
        chars = self.coordinator.chars
        return [m for m in (PURIFY, LAUNDRY_MODE, DEHUMIDIFY, REAL_FEEL_MODE, OFF)
                if m not in DRYING_FLAGS or DRYING_FLAGS[m][0] in chars]

    @property
    def current_option(self) -> str | None:
        data = self.coordinator.data or {}
        if data.get(DEHUM_ACTIVE):
            for mode, (key, _, _) in DRYING_FLAGS.items():
                if data.get(key):
                    return mode
            return DEHUMIDIFY
        if data.get(PURIFIER_ACTIVE):
            return PURIFY
        return OFF if DEHUM_ACTIVE in data else None

    async def async_select_option(self, option: str) -> None:
        # Switching the purifier off turns the whole unit off, so to change mode we
        # only ever switch the wanted job on; the unit stops the other one itself.
        # The other job is only *expected* to stop (shown at once, never written),
        # so the selector doesn't show the old mode until the next poll.
        if option == PURIFY:
            await self.coordinator.async_write({PURIFIER_ACTIVE: 1}, expect={DEHUM_ACTIVE: 0})
        elif option == OFF:
            await self.coordinator.async_write({DEHUM_ACTIVE: 0, PURIFIER_ACTIVE: 0})
        else:
            await self.coordinator.async_write(self._drying_writes(option), expect={PURIFIER_ACTIVE: 0})

    def _drying_writes(self, option: str) -> dict[str, Any]:
        """Dehumidify, Laundry or Real Feel: the dehumidifier on (if it isn't), the
        other drying flag off (only if it is on), then the wanted flag on."""
        data = self.coordinator.data or {}
        writes: dict[str, Any] = {}
        if not data.get(DEHUM_ACTIVE):
            writes[DEHUM_ACTIVE] = 1
        for mode, (key, _, off) in DRYING_FLAGS.items():
            if mode != option and data.get(key):
                writes[key] = off
        if option in DRYING_FLAGS:
            key, on, _ = DRYING_FLAGS[option]
            writes[key] = on
        return writes
