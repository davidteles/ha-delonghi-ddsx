"""Regression tests against a fake unit (see conftest.py).

What a fake can't prove (the real 20-second shutdown, the real HomeKit
session) is on the on-device checklist in CONTRIBUTING.md.
"""
from __future__ import annotations

import pytest

from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import STATE_OFF, STATE_ON, STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError

from custom_components.delonghi_ddsx import map_characteristics
from custom_components.delonghi_ddsx.const import ALARMS, DEHUM_ACTIVE, ECO, PURIFIER_ACTIVE, REAL_FEEL_ON

from .conftest import (
    AID, ALARMS_IID, DEHUM_ACTIVE_IID, IID, LAUNDRY_IID, LAYOUT, MODE_IID, POWER_IID, PRIVATE_UUID,
    PURIFIER_ACTIVE_IID, REAL_FEEL_ON_IID, TARGET_IID, make_connection,
)

MODE = "select.dehumidifier_mode"
TANK = "binary_sensor.dehumidifier_water_tank"
ALARM = "binary_sensor.dehumidifier_alarm"
CURRENT = "sensor.dehumidifier_current_mode"


async def _select(hass: HomeAssistant, option: str) -> None:
    await hass.services.async_call("select", "select_option", {"entity_id": MODE, "option": option}, blocking=True)
    await hass.async_block_till_done()


async def _refresh(hass: HomeAssistant, entry) -> None:
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()


def test_characteristics_are_found_by_uuid_not_position(connection) -> None:
    chars = map_characteristics(connection)
    assert chars[DEHUM_ACTIVE] == (AID, DEHUM_ACTIVE_IID)
    assert chars[PURIFIER_ACTIVE] == (AID, PURIFIER_ACTIVE_IID)
    assert chars[ALARMS] == (AID, ALARMS_IID)
    # Same unit, other iids (as on another firmware): still found.
    shifted = make_connection([(s, c, iid + 500) for s, c, iid in LAYOUT])
    assert map_characteristics(shifted)[ALARMS] == (AID, ALARMS_IID + 500)


async def test_setup_waits_without_the_private_service(hass: HomeAssistant, connection, setup_unit) -> None:
    connection.entity_map.accessories[0].services = [
        s for s in connection.entity_map.accessories[0].services if not s.type.startswith(PRIVATE_UUID[:8])
    ]
    entry = await setup_unit()
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_dehumidify_to_purify_never_switches_the_purifier_off(hass, connection, setup_unit) -> None:
    await setup_unit()
    assert hass.states.get(MODE).state == "dehumidify"
    await _select(hass, "purify")
    # Only "purifier on" is sent; the unit stops dehumidifying by itself.
    assert connection.pairing.writes == [(AID, PURIFIER_ACTIVE_IID, 1)]
    # Shown straight away, not only after the next 30-second poll.
    assert hass.states.get(MODE).state == "purify"


async def test_purify_to_dehumidify_never_switches_the_purifier_off(hass, connection, setup_unit) -> None:
    connection.pairing.values.update({DEHUM_ACTIVE_IID: 0, PURIFIER_ACTIVE_IID: 1})
    entry = await setup_unit()
    assert hass.states.get(MODE).state == "purify"
    await _select(hass, "dehumidify")
    # Writing "purifier off" here would shut the whole unit down ~20 s later.
    assert connection.pairing.writes == [(AID, DEHUM_ACTIVE_IID, 1)]
    assert hass.states.get(MODE).state == "dehumidify"  # straight away
    await _refresh(hass, entry)  # what the unit really reports afterwards
    assert hass.states.get(MODE).state == "dehumidify"
    assert hass.states.get(CURRENT).state == "dehumidify"


async def test_off_switches_both_jobs_off(hass, connection, setup_unit) -> None:
    entry = await setup_unit()
    await _select(hass, "off")
    assert sorted(connection.pairing.writes) == sorted([(AID, DEHUM_ACTIVE_IID, 0), (AID, PURIFIER_ACTIVE_IID, 0)])
    await _refresh(hass, entry)
    assert hass.states.get(MODE).state == "off"


async def test_mode_offers_the_app_modes(hass, connection, setup_unit) -> None:
    await setup_unit()
    assert hass.states.get(MODE).attributes["options"] == ["purify", "laundry", "dehumidify", "real_feel", "off"]


async def test_dehumidify_to_laundry_only_turns_laundry_on(hass, connection, setup_unit) -> None:
    entry = await setup_unit()
    await _select(hass, "laundry")
    assert connection.pairing.writes == [(AID, LAUNDRY_IID, True)]  # a boolean, like the Laundry switch
    assert hass.states.get(MODE).state == "laundry"
    await _refresh(hass, entry)
    assert hass.states.get(MODE).state == "laundry"
    assert hass.states.get(CURRENT).state == "laundry"


async def test_air_circulation_to_laundry_never_switches_the_purifier_off(hass, connection, setup_unit) -> None:
    connection.pairing.values.update({DEHUM_ACTIVE_IID: 0, PURIFIER_ACTIVE_IID: 1})
    entry = await setup_unit()
    await _select(hass, "laundry")
    # Dehumidifier on first (the unit stops purifying by itself), then laundry.
    assert connection.pairing.writes == [(AID, DEHUM_ACTIVE_IID, 1), (AID, LAUNDRY_IID, True)]
    assert hass.states.get(MODE).state == "laundry"
    await _refresh(hass, entry)
    assert hass.states.get(MODE).state == "laundry"


def _in_laundry(connection) -> None:
    """The unit as seen on 2026-12-16: laundry on, both Active flags read 0."""
    connection.pairing.values.update({LAUNDRY_IID: True, DEHUM_ACTIVE_IID: 0, PURIFIER_ACTIVE_IID: 0, MODE_IID: 2})


async def test_laundry_is_shown_although_both_jobs_read_inactive(hass, connection, setup_unit) -> None:
    entry = await setup_unit()
    await _select(hass, "laundry")
    await _refresh(hass, entry)  # the unit now reports dehumidifier and purifier as inactive
    assert hass.states.get(MODE).state == "laundry"  # not "off" (the bug found on the real unit)
    assert hass.states.get(CURRENT).state == "laundry"


async def test_laundry_to_dehumidify_switches_drying_back_on(hass, connection, setup_unit) -> None:
    _in_laundry(connection)
    entry = await setup_unit()
    assert hass.states.get(MODE).state == "laundry"
    await _select(hass, "dehumidify")
    # Laundry off alone would leave the unit off, so dehumidify is switched on after it.
    assert connection.pairing.writes == [(AID, LAUNDRY_IID, False), (AID, DEHUM_ACTIVE_IID, 1)]
    await _refresh(hass, entry)
    assert hass.states.get(MODE).state == "dehumidify"
    assert connection.pairing.values[POWER_IID] is True


async def test_laundry_to_real_feel(hass, connection, setup_unit) -> None:
    _in_laundry(connection)
    entry = await setup_unit()
    await _select(hass, "real_feel")
    assert connection.pairing.writes == [
        (AID, LAUNDRY_IID, False), (AID, DEHUM_ACTIVE_IID, 1), (AID, REAL_FEEL_ON_IID, 1)]
    await _refresh(hass, entry)
    assert hass.states.get(MODE).state == "real_feel"


async def test_laundry_to_air_circulation(hass, connection, setup_unit) -> None:
    _in_laundry(connection)
    entry = await setup_unit()
    await _select(hass, "purify")
    assert connection.pairing.writes == [(AID, LAUNDRY_IID, False), (AID, PURIFIER_ACTIVE_IID, 1)]
    await _refresh(hass, entry)
    assert hass.states.get(MODE).state == "purify"


async def test_laundry_to_off(hass, connection, setup_unit) -> None:
    _in_laundry(connection)
    entry = await setup_unit()
    await _select(hass, "off")
    assert connection.pairing.writes[0] == (AID, LAUNDRY_IID, False)
    await _refresh(hass, entry)
    assert hass.states.get(MODE).state == "off"
    assert connection.pairing.values[POWER_IID] is False


async def test_laundry_flag_left_on_while_the_unit_is_off_shows_off(hass, connection, setup_unit) -> None:
    _in_laundry(connection)
    connection.pairing.values[POWER_IID] = False
    await setup_unit()
    assert hass.states.get(MODE).state == "off"


def _switched_off(connection) -> None:
    connection.pairing.values.update({DEHUM_ACTIVE_IID: 0, PURIFIER_ACTIVE_IID: 0, POWER_IID: False})


@pytest.mark.parametrize("option", ["laundry", "dehumidify", "real_feel", "purify"])
async def test_from_off_the_chosen_mode_shows_straight_away(hass, connection, setup_unit, option) -> None:
    """The unit's own power flag still reads "off" until the next poll: Laundry showed "Dehumidify" for up to 30 s."""
    _switched_off(connection)
    entry = await setup_unit()
    assert hass.states.get(MODE).state == "off"
    await _select(hass, option)
    assert hass.states.get(MODE).state == option
    await _refresh(hass, entry)
    assert hass.states.get(MODE).state == option


async def test_laundry_again_after_the_unit_was_switched_off_with_the_flag_on(hass, connection, setup_unit) -> None:
    """Off is off, even with the Laundry flag left on: it starts like from any other "off", dehumidifier first."""
    _in_laundry(connection)
    connection.pairing.values[POWER_IID] = False
    await setup_unit()
    await _select(hass, "laundry")
    assert connection.pairing.writes == [(AID, DEHUM_ACTIVE_IID, 1), (AID, LAUNDRY_IID, True)]


async def test_a_refused_change_is_reported_and_not_shown_as_done(hass, connection, setup_unit) -> None:
    await setup_unit()
    connection.pairing.refuse = {IID[(PRIVATE_UUID, ECO)]}
    with pytest.raises(HomeAssistantError, match="refused"):
        await hass.services.async_call("switch", "turn_on", {"entity_id": "switch.dehumidifier_eco_mode"}, blocking=True)
    await hass.async_block_till_done()
    assert hass.states.get("switch.dehumidifier_eco_mode").state == STATE_OFF


async def test_a_mode_change_refused_halfway_shows_what_the_unit_does(hass, connection, setup_unit) -> None:
    connection.pairing.values.update({DEHUM_ACTIVE_IID: 0, PURIFIER_ACTIVE_IID: 1})
    await setup_unit()
    connection.pairing.refuse = {LAUNDRY_IID}
    with pytest.raises(HomeAssistantError, match="refused"):
        await _select(hass, "laundry")
    await hass.async_block_till_done()
    assert hass.states.get(MODE).state == "dehumidify"  # the first of the two writes did reach the unit


async def test_the_answer_with_only_successes_is_not_an_error(hass, connection, setup_unit, monkeypatch) -> None:
    await setup_unit()

    async def answer(writes):
        return {(aid, iid): {"status": 0, "description": "This request was successful."} for aid, iid, _ in writes}

    monkeypatch.setattr(connection.pairing, "put_characteristics", answer)
    await hass.services.async_call("switch", "turn_on", {"entity_id": "switch.dehumidifier_eco_mode"}, blocking=True)
    assert hass.states.get("switch.dehumidifier_eco_mode").state == STATE_ON


async def test_a_removed_homekit_entry_says_what_to_do(hass, connection, setup_unit) -> None:
    """After pairing the unit again, the old entry waited forever for a connection that can't come back."""
    entry = hass.config_entries.async_entries("delonghi_ddsx")[0]
    hass.config_entries.async_update_entry(entry, data={"hk_entry_id": "removed-when-it-was-paired-again"})
    await setup_unit()
    assert entry.state is ConfigEntryState.SETUP_ERROR
    assert "add it again" in entry.reason


async def test_real_feel_to_dehumidify_only_turns_real_feel_off(hass, connection, setup_unit) -> None:
    connection.pairing.values[REAL_FEEL_ON_IID] = 1
    entry = await setup_unit()
    assert hass.states.get(MODE).state == "real_feel"
    await _select(hass, "dehumidify")
    assert connection.pairing.writes == [(AID, REAL_FEEL_ON_IID, 0)]  # a 0/1 number, like the Real Feel switch
    await _refresh(hass, entry)
    assert hass.states.get(MODE).state == "dehumidify"


async def test_mode_hides_what_the_unit_does_not_have(hass, connection, setup_unit) -> None:
    for service in connection.entity_map.accessories[0].services:
        service.characteristics = [c for c in service.characteristics if c.iid not in (LAUNDRY_IID, REAL_FEEL_ON_IID)]
    await setup_unit()
    assert hass.states.get(MODE).attributes["options"] == ["purify", "dehumidify", "off"]


TARGET = "number.dehumidifier_target_humidity"


async def _set_target(hass: HomeAssistant, value: float) -> None:
    await hass.services.async_call("number", "set_value", {"entity_id": TARGET, "value": value}, blocking=True)
    await hass.async_block_till_done()


async def test_target_humidity_offers_30_to_70(hass, connection, setup_unit) -> None:
    await setup_unit()
    state = hass.states.get(TARGET)
    assert float(state.state) == 45.0
    assert (state.attributes["min"], state.attributes["max"], state.attributes["step"]) == (30, 70, 1)
    assert state.attributes["unit_of_measurement"] == "%"


async def test_target_humidity_writes_the_threshold(hass, connection, setup_unit) -> None:
    entry = await setup_unit()
    await _set_target(hass, 55)
    assert connection.pairing.writes == [(AID, TARGET_IID, 55.0)]  # a float, as the unit advertises
    await _refresh(hass, entry)
    assert float(hass.states.get(TARGET).state) == 55.0


async def test_target_humidity_refuses_values_outside_30_to_70(hass, connection, setup_unit) -> None:
    await setup_unit()
    for value in (20, 80):
        with pytest.raises(ServiceValidationError):
            await _set_target(hass, value)
    assert connection.pairing.writes == []


async def test_target_set_elsewhere_outside_the_range_is_still_shown(hass, connection, setup_unit) -> None:
    connection.pairing.values[TARGET_IID] = 80.0  # e.g. from HomeKit Controller's 0-100 % slider
    await setup_unit()
    assert float(hass.states.get(TARGET).state) == 80.0


async def test_tank_alarm_sets_and_clears(hass, connection, setup_unit) -> None:
    entry = await setup_unit()
    assert hass.states.get(TANK).state == STATE_OFF
    assert hass.states.get(ALARM).state == STATE_OFF

    connection.pairing.values[ALARMS_IID] = 3  # tank full or missing
    await _refresh(hass, entry)
    assert hass.states.get(TANK).state == STATE_ON
    assert hass.states.get(ALARM).state == STATE_ON

    connection.pairing.values[ALARMS_IID] = 0  # emptied and back in place
    await _refresh(hass, entry)
    assert hass.states.get(TANK).state == STATE_OFF
    assert hass.states.get(ALARM).state == STATE_OFF


async def test_other_alarms_are_not_the_tank(hass, connection, setup_unit) -> None:
    connection.pairing.values[ALARMS_IID] = 5
    await setup_unit()
    assert hass.states.get(TANK).state == STATE_OFF
    assert hass.states.get(ALARM).state == STATE_ON


async def test_connection_loss_and_recovery(hass, connection, setup_unit) -> None:
    entry = await setup_unit()
    connection.pairing.connected = False
    await _refresh(hass, entry)
    assert hass.states.get(MODE).state == STATE_UNAVAILABLE
    assert hass.states.get(TANK).state == STATE_UNAVAILABLE

    connection.pairing.connected = True
    connection.pairing.values[ALARMS_IID] = 3
    await _refresh(hass, entry)
    assert hass.states.get(MODE).state == "dehumidify"
    assert hass.states.get(TANK).state == STATE_ON


async def test_switches_write_the_type_the_unit_expects(hass, connection, setup_unit) -> None:
    await setup_unit()
    for entity_id in ("switch.dehumidifier_eco_mode", "switch.dehumidifier_real_feel"):
        await hass.services.async_call("switch", "turn_on", {"entity_id": entity_id}, blocking=True)
    await hass.async_block_till_done()
    # Eco is a boolean characteristic, Real Feel a 0/1 number.
    assert (AID, IID[(PRIVATE_UUID, ECO)], True) in connection.pairing.writes
    assert (AID, IID[(PRIVATE_UUID, REAL_FEEL_ON)], 1) in connection.pairing.writes
    assert hass.states.get("switch.dehumidifier_eco_mode").state == STATE_ON


async def test_older_home_assistant_without_runtime_data_is_found_too(hass, connection) -> None:
    """Before HomeKit Controller used entry.runtime_data (e.g. 2025.1), its connections lived in
    hass.data["homekit_controller-devices"]. The fallback lookup must find the unit there."""
    from homeassistant.helpers import device_registry as dr
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    from custom_components.delonghi_ddsx.const import CONF_HK_ENTRY, DOMAIN

    hass.config.components.add("homekit_controller")
    hk_entry = MockConfigEntry(domain="homekit_controller", title="Dehumidifier")
    hk_entry.add_to_hass(hass)
    connection.config_entry = hk_entry          # how the old KNOWN_DEVICES entries point back to their entry
    hass.data["homekit_controller-devices"] = {"00:00:00:00:00:00": connection}
    dr.async_get(hass).async_get_or_create(
        config_entry_id=hk_entry.entry_id,
        identifiers={("homekit_controller", "00:00:00:00:00:00:aid:1")},
        manufacturer="DeLonghi", model="DDSX 1.2.1", name="Dehumidifier",
    )
    entry = MockConfigEntry(domain=DOMAIN, data={CONF_HK_ENTRY: hk_entry.entry_id}, unique_id=hk_entry.entry_id)
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED
    assert hass.states.get(MODE).state == "dehumidify"
    assert await hass.config_entries.async_unload(entry.entry_id)
