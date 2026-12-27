<p align="center"><img src="https://raw.githubusercontent.com/davidteles/ha-delonghi-ddsx/main/docs/images/icon.png" alt="A blue dehumidifier with a water drop" width="160"></p>

# De'Longhi DDSX extras for Home Assistant

Unlock the hidden features of De'Longhi **DDSX** dehumidifiers (Tasciugo AriaDry Multi, e.g. DDSX220WF) in Home Assistant: **eco mode, laundry mode, a Mode control with the app's modes (Air circulation / Laundry / Dehumidify / Real Feel / Off), louver swing and a real water-tank alarm**. Fully local, through the HomeKit pairing you already have.

[![Validate](https://github.com/davidteles/ha-delonghi-ddsx/actions/workflows/validate.yml/badge.svg)](https://github.com/davidteles/ha-delonghi-ddsx/actions/workflows/validate.yml)
![Version](https://img.shields.io/badge/version-0.4.1-blue)
![IoT class](https://img.shields.io/badge/IoT-local%20polling-brightgreen)

| Tested | Model | Firmware | Home Assistant |
|---|---|---|---|
| ✅ On a real unit, in daily use; full [on-device checklist](CONTRIBUTING.md#on-device-checklist) passed 17 Nov 2026 | DDSX220WF | 1.0.8 | 2026.11.2 (checklist); still loads and runs on 2026.12.0 (7 Dec 2026, checklist not repeated) |
| ✅ Automated tests with a fake unit, on every change (setup, mode changes, alarms, connection loss and recovery, unload) | (simulated) | | 2026.10.4 and **2025.1.4** (the oldest supported) |
| ❔ Not yet tested | Other DDSX models or firmware | | Reports welcome: [open an issue](https://github.com/davidteles/ha-delonghi-ddsx/issues) |

> **Before you install:** a HomeKit Wi-Fi accessory pairs with **one** controller only. If the unit is in Apple Home, remove it there first and pair it with Home Assistant's HomeKit Controller. You can share it back to Apple Home afterwards ([how](#apple-home)).

---

## Why this exists

These units speak HomeKit over Wi-Fi. Home Assistant's built-in **HomeKit Controller** integration pairs with them and gives you the basics: on/off, target humidity, current humidity, the purifier fan and temperature.

But the unit also has a **private De'Longhi HomeKit service**, which only De'Longhi's own app uses. Home Assistant ignores it, so you miss:

- eco mode and laundry mode,
- which job the unit is doing (it dehumidifies **or** purifies, never both),
- the dehumidifier's louver swing,
- the **water-tank alarm**. The "water level" some HomeKit apps show never reports anything.

This integration reads and writes that private service **through HomeKit Controller's existing connection**. It never pairs a second time, needs no account, and nothing leaves your network.

## What you get

All entities appear on the dehumidifier's existing device, next to the ones HomeKit Controller already creates.

| Entity | Type | What it does |
|---|---|---|
| **Mode** | select | The modes of De'Longhi's app: `Air circulation` / `Laundry` / `Dehumidify` / `Real Feel`, plus `Off`, changed the safe way (see [How the modes behave](#how-the-modes-behave)). The option values are `purify`, `laundry`, `dehumidify`, `real_feel` and `off` |
| **Target humidity** | number | 30–70 %, the range De'Longhi's app offers. It's the same setting as the target on HomeKit Controller's dehumidifier entity, which allows 0–100 % because that's what the unit advertises over HomeKit. Values set elsewhere are shown as they are |
| **Eco mode** | switch | De'Longhi eco mode |
| **Laundry mode** | switch | Laundry drying mode |
| **Louver swing** | switch | The dehumidifier's swinging louver (the purifier's swing is already on HomeKit Controller's fan entity) |
| **Real Feel** | switch | De'Longhi "Real Feel" comfort mode: the unit picks the target humidity from the room temperature (higher when it's cold) |
| **Water tank** | binary sensor | **On** when the tank is full or not in place, so the unit has stopped drying |
| **Alarm** | binary sensor | On for any alarm the unit reports |
| **Alarm code** | sensor | The raw alarm code, with the bits set and a `water_tank` attribute |
| **Current mode** | sensor (diagnostic) | `dehumidify` / `laundry` / `purify` (air circulation), as reported by the unit |
| **Real Feel color** | sensor | The Real Feel indicator color (0–2) and the raw Real Feel data |
| **Mold prediction** | sensor (diagnostic) | Raw mold-prediction data (hex); its meaning isn't decoded yet |
| **Resources** | sensor (diagnostic) | Raw value reported by the unit |

## Requirements

- Home Assistant **2025.1** or newer. 2025.1 is covered by the automated tests with a simulated unit (including how older versions keep the HomeKit connection); a real unit has only run on 2026.11.
- A De'Longhi **DDSX** dehumidifier with HomeKit (Wi-Fi), **paired with Home Assistant's HomeKit Controller integration**.

> **One controller at a time.** HomeKit Wi-Fi accessories can only be paired with one controller. If your unit is in Apple Home today, you have to remove it there first. You can then share it back to Apple Home through Home Assistant's HomeKit Bridge (see [Apple Home](#apple-home)).

## Installation

> **Not in the Marketplace catalog yet.** This integration isn't in the default catalog, so searching the Marketplace won't find it. You add it **from a link** (a *custom repository*) instead. That installs and updates the same way, but it isn't a catalog listing, and nobody from Home Assistant or HACS has reviewed it.

### Home Assistant 2026.11 or newer (built-in Marketplace)

1. *Settings → Marketplace → Add from link*, enter `davidteles/ha-delonghi-ddsx`, choose **Integration** if asked, then **Add**.
2. Open **De'Longhi DDSX extras** in the list and select **Install**. Restart Home Assistant if a repair asks you to.

### Home Assistant 2025.1 to 2026.10 (HACS)

1. In HACS, add this repository as a **custom repository** (category **Integration**): `https://github.com/davidteles/ha-delonghi-ddsx`
2. Install **De'Longhi DDSX extras**.
3. Restart Home Assistant.

### Manual

Copy `custom_components/delonghi_ddsx` from the [latest release](https://github.com/davidteles/ha-delonghi-ddsx/releases/latest) into your Home Assistant `config/custom_components/` folder and restart. You then update by hand too.

## Setup

1. **Pair the unit with HomeKit Controller** (skip this if it's already paired):
   1. If the unit is in Apple Home, remove it there (*accessory settings → Remove Accessory*).
   2. In Home Assistant, go to *Settings → Devices & services*. The unit shows up under **Discovered** as a HomeKit device. Choose **Configure** and type the 8-digit HomeKit code from the label on the unit.
2. **Add this integration:** *Settings → Devices & services → Add integration → De'Longhi DDSX extras*. It finds the paired unit by itself. With more than one unit, pick which one.

That's it. The new entities appear on the dehumidifier's device page.

### Check that it works

1. *Settings → Devices & services → De'Longhi DDSX extras* shows the entry as loaded.
2. On the dehumidifier's device page, **Mode**, **Eco mode**, **Laundry mode** and **Water tank** have values, not *Unavailable*.
3. Change **Mode** to *Air circulation* and back to *Dehumidify*. The unit follows within a few seconds, and Mode still shows the right job after the next poll (30 s).
4. Optional: slide the tank out. **Water tank** turns on within 30 s, and off again when the tank is back.

## How the modes behave

Learned from a real unit. This is why the **Mode** select is the recommended control.

- The unit does **one job at a time**. Switching the purifier on makes the unit stop dehumidifying by itself.
- **Switching the purifier off turns the whole unit off** (after about 20 seconds), even if you just asked it to dehumidify.
- **Air circulation** is the purifier (De'Longhi's app calls it that). Its fan speed (Low / Mid / High = 33 / 66 / 99 %) and swing are on HomeKit Controller's fan entity.
- **Laundry** is a job of its own. While it runs, the unit reports both the dehumidifier and the purifier as *off* (HomeKit Controller's entities show off), so Mode reads the unit's Laundry flag instead. Switching Laundry off with nothing else running turns the unit off.
- **Real Feel** runs on top of Dehumidify: the unit picks the target humidity from the room temperature (higher when it's cold) instead of yours.
- The **Laundry mode** and **Real Feel** switches still work too, but Mode is the safe way to change between them.
- So **Mode** only ever switches the *wanted* job on and lets the unit stop the other one. `Off` switches both off.
- **After a power cut the unit comes back switched off** (the job it was doing isn't resumed). Mode shows `Off` within 30 s of the unit reconnecting; switch it back on, or use an automation if you want it to resume by itself.
- With the **tank out**, the unit stops and Mode shows `Off` until the tank is back; then it resumes the job by itself.

| You choose | What Home Assistant sends | What the unit does |
|---|---|---|
| **Air circulation** (while drying) | purifier **on** | stops dehumidifying by itself |
| **Dehumidify** (while in Air circulation) | dehumidifier **on** | stops purifying by itself and **keeps running** |
| **Laundry** | dehumidifier **on** (only from Off or Air circulation), Real Feel **off** (if on), then laundry **on** | dries laundry; both jobs read *off* meanwhile |
| **Dehumidify** or **Real Feel** (from Laundry) | laundry **off**, then dehumidifier **on** (and Real Feel on or off) | keeps running; laundry off alone would turn it off |
| **Air circulation** or **Off** (from Laundry) | laundry **off**, then purifier **on** / both **off** | changes job / turns off |
| **Real Feel** ↔ **Dehumidify** | Real Feel **on** / **off** | keeps dehumidifying |
| **Off** | both **off** | turns off |
| *(never sent by Mode)* | purifier **off** while dehumidifying | turns the **whole unit off** about 20 s later |

The new mode shows straight away; the next poll (within 30 s) confirms what the unit really did. If the unit refuses a change, Home Assistant shows an error and what the unit is really doing. These transitions are covered by [automated tests](tests/test_unit.py) against a fake unit; the 20-second shutdown itself can only be seen on a real one (see the [on-device checklist](CONTRIBUTING.md#on-device-checklist)).

## Alarm codes

| Code | Meaning | What the unit does |
|---|---|---|
| `0` | No alarm | |
| `3` | **Water tank full or not in place** | Stops drying; restarts by itself when the emptied tank is back |
| other | Unknown | Please [open an issue](https://github.com/davidteles/ha-delonghi-ddsx/issues) with the code and what the unit's display showed |

## Example automations

**Phone notification when the tank needs emptying.** It waits 2 minutes, so it doesn't fire while you're emptying it, and removes itself when the tank is back:

```yaml
alias: Dehumidifier - empty the tank
triggers:
  - trigger: state
    entity_id: binary_sensor.dehumidifier_water_tank
    to: "on"
    for: "00:02:00"
    id: full
  - trigger: state
    entity_id: binary_sensor.dehumidifier_water_tank
    to: "off"
    id: emptied
actions:
  - choose:
      - conditions: [{ condition: trigger, id: full }]
        sequence:
          - action: notify.mobile_app_your_phone
            data:
              title: "💧 Dehumidifier: empty the tank"
              message: "The water tank is full, so it stopped drying. Empty it and slide it back in."
              data: { tag: dehumidifier-tank }
      - conditions: [{ condition: trigger, id: emptied }]
        sequence:
          - action: notify.mobile_app_your_phone
            data: { message: clear_notification, data: { tag: dehumidifier-tank } }
```

**Eco mode at night:**

```yaml
alias: Dehumidifier - eco at night
triggers:
  - trigger: time
    at: "23:00:00"
    id: night
  - trigger: time
    at: "07:00:00"
    id: day
actions:
  - action: "switch.turn_{{ 'on' if trigger.id == 'night' else 'off' }}"
    target: { entity_id: switch.dehumidifier_eco_mode }
```

Entity IDs depend on your device name. The examples assume a device called *Dehumidifier*.

## Apple Home

After the move to Home Assistant, you can share the unit back to Apple Home with the **HomeKit Bridge** integration. Add only the entities you want, by name, rather than whole domains (that would flood Apple Home with helpers).

| In Apple Home | Native pairing | Through Home Assistant |
|---|---|---|
| Dehumidifier on/off, target humidity, current humidity | ✅ | ✅ |
| Purifier on/off, speed, auto/manual, swing | ✅ | ✅ (shown as a fan) |
| Temperature | ✅ | ✅ |
| Dehumidifier louver swing | ✅ | ❌ (use this integration's switch in Home Assistant) |
| De'Longhi's own app (eco, laundry, history, timers, firmware updates) | ✅ | ❌ |

## Limitations

- **Polling** every 30 seconds. Changes you make in Home Assistant show immediately; changes made on the unit's buttons show within 30 seconds.
- **Not decoded yet:** the humidity history, the timer program and the meaning of the mold-prediction bytes.
- **Timers aren't supported.** If a timer or delayed start is set on the unit (clock or calendar icon on its display), it can stay on but idle. Switching it off and on from Home Assistant doesn't clear that: press the clock button on the unit.
- After switching **Real Feel** off, HomeKit Controller may show the dehumidifier in *auto* mode. Set it back to *normal* on the dehumidifier entity if it doesn't dry.
- **Not available:** firmware updates and the filter reset. Use De'Longhi's app while the unit is paired natively.
- The entities are moved onto HomeKit Controller's device so everything stays together. If you remove HomeKit Controller's entry, remove this one too.
- The integration's icon ships with it (`brand/`), which needs Home Assistant **2026.3** or newer. Older versions show the generic placeholder.

## Troubleshooting

| Problem | Fix |
|---|---|
| "No De'Longhi DDSX found" | Pair the unit with **HomeKit Controller** first. This integration piggybacks on that pairing. |
| Setup keeps retrying | HomeKit Controller hasn't connected to the unit yet. Check the unit is online and the HomeKit Controller entry is loaded. |
| "The unit's HomeKit Controller entry no longer exists" | You paired the unit again, which gives it a new entry. Delete this integration's entry and add it again; with the same device name the entity ids stay the same. |
| "The unit refused the change" | The unit answered, but didn't accept the change. Look at its display and try again. |
| Entities unavailable | The unit is offline, or HomeKit Controller lost it. Reload HomeKit Controller's entry. |
| An alarm code isn't in the table | Open an issue with the code. It helps everyone. |

## How it works (and what it assumes)

- It reuses **HomeKit Controller's** live connection to the unit (its config entry's runtime data) and never pairs a second time. If HomeKit Controller isn't connected, setup waits and retries.
- It finds what it needs **by UUID**, not by position: the private De'Longhi service `9B8AA3E7…` and its characteristics, plus the standard dehumidifier (`…BD`) and purifier (`…BB`) services' *Active* and *Swing*. So a firmware that renumbers characteristics still works; one that **renames** them (new UUIDs) would not, and setup says *private service not found*.
- It polls every **30 s** and writes through the same connection. Eco and Laundry are written as booleans; Real Feel and the louver as 0/1, which is what the unit accepts.
- Meanings of the private values (modes 1/2/3, alarm code 3 = tank) come from one DDSX220WF on firmware 1.0.8. Other values are shown raw until someone reports what they mean.

The long-term plan is to upstream this into HomeKit Controller. That is a separate milestone: fixes here don't wait for it.

## Remove it

1. **Home Assistant 2026.11 or newer:** *Settings → Marketplace →* De'Longhi DDSX extras *→ ⋮ → Uninstall*, and choose **Delete and uninstall** to remove the setup with it. **HACS or manual:** *Settings → Devices & services → De'Longhi DDSX extras → ⋮ → Delete*, then uninstall it in HACS (or delete `custom_components/delonghi_ddsx`).
2. Restart Home Assistant when a repair asks you to. The extra entities (eco, laundry, mode, louver, tank alarm) go away; the dehumidifier keeps working through HomeKit Controller as before. Don't remove HomeKit Controller's entry: that unpairs the unit.

Automations that used the extra entities will show them as unavailable: delete or edit those too.

## Go back to an earlier version

Take a backup before you update. If an update misbehaves, **restore that backup**: the Marketplace documentation advises against using *Install another version* to go back after an update. Without a backup, copy the earlier version from its [release](https://github.com/davidteles/ha-delonghi-ddsx/releases) by hand and restart. The setup and entities stay the same across versions.

## Contributing

Run the tests with Python 3.14: `pip install -r requirements_test.txt && pytest`. They use a fake unit that behaves like the real one, and check exactly what is sent to it. Changes to the mode or alarm code should also go through the [on-device checklist](CONTRIBUTING.md#on-device-checklist).

Tested on a **DDSX220WF** (firmware 1.0.8). Reports from other DDSX models and firmware are very welcome: use the **[Works (or not) on my unit](https://github.com/davidteles/ha-delonghi-ddsx/issues/new?template=device_report.yml)** form, even if everything worked. Pull requests are welcome too.

The long-term goal is to add these features to Home Assistant's own HomeKit Controller integration, as was done for other vendors' HomeKit extras. That would make this integration unnecessary.

## Disclaimer

Not affiliated with or endorsed by De'Longhi. "De'Longhi", "Tasciugo" and "AriaDry" are trademarks of their owners. Use at your own risk.

## License

[MIT](LICENSE)
