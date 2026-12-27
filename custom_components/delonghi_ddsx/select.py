"""Mode: the modes of De'Longhi's app (Air circulation, Laundry, Dehumidify,
Real Feel) plus Off. The unit does one job at a time."""
from __future__ import annotations

from typing import Any

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import DDSXConfigEntry
from .const import DEHUM_ACTIVE, LAUNDRY, POWER, PURIFIER_ACTIVE, REAL_FEEL_ON
from .entity import DDSXEntity

# "purify" is the app's Air circulation; the key stays so automations keep working.
PURIFY, LAUNDRY_MODE, DEHUMIDIFY, REAL_FEEL_MODE, OFF = "purify", "laundry", "dehumidify", "real_feel", "off"
# The private flag behind each of these modes (Laundry is written as a boolean,
# Real Feel as a 0/1 number); they are offered only when the unit has them.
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
        # Laundry is a job of its own: while it runs, the unit reports both the
        # dehumidifier and the purifier as inactive, so it is checked first.
        if data.get(LAUNDRY) and data.get(POWER, True):
            return LAUNDRY_MODE
        if data.get(DEHUM_ACTIVE):
            return REAL_FEEL_MODE if data.get(REAL_FEEL_ON) else DEHUMIDIFY
        if data.get(PURIFIER_ACTIVE):
            return PURIFY
        return OFF if DEHUM_ACTIVE in data else None

    async def async_select_option(self, option: str) -> None:
        # Switching the purifier off turns the whole unit off, so to change mode we
        # only ever switch the wanted job on; the unit stops the other one itself.
        # What the unit changes by itself is only *expected* (shown at once, never
        # written), so the selector doesn't show the old mode until the next poll.
        # Its power flag too: it still reads "off" when a mode is chosen from Off.
        data = self.coordinator.data or {}
        in_laundry = bool(data.get(LAUNDRY) and data.get(POWER, True))  # the flag can stay on while the unit is off
        running = {POWER: True}
        writes: dict[str, Any] = {}
        if data.get(LAUNDRY) and option != LAUNDRY_MODE:
            writes[LAUNDRY] = False  # leave laundry first, then start the wanted job
        if option == PURIFY:
            writes[PURIFIER_ACTIVE] = 1
            await self.coordinator.async_write(writes, expect={**running, DEHUM_ACTIVE: 0})
        elif option == OFF:
            writes.update({DEHUM_ACTIVE: 0, PURIFIER_ACTIVE: 0})
            await self.coordinator.async_write(writes, expect={POWER: False})
        elif option == LAUNDRY_MODE:
            if not in_laundry and not data.get(DEHUM_ACTIVE):
                writes[DEHUM_ACTIVE] = 1  # from Off or Air circulation (tested on a real unit)
            if data.get(REAL_FEEL_ON):
                writes[REAL_FEEL_ON] = 0
            writes[LAUNDRY] = True
            await self.coordinator.async_write(writes, expect={**running, DEHUM_ACTIVE: 0, PURIFIER_ACTIVE: 0})
        else:  # Dehumidify or Real Feel
            if in_laundry or not data.get(DEHUM_ACTIVE):
                writes[DEHUM_ACTIVE] = 1
            want_real_feel = 1 if option == REAL_FEEL_MODE else 0
            if bool(data.get(REAL_FEEL_ON)) != bool(want_real_feel):
                writes[REAL_FEEL_ON] = want_real_feel
            await self.coordinator.async_write(writes, expect={**running, PURIFIER_ACTIVE: 0})
