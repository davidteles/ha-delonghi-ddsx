# Changelog

All notable changes to this project. Versions follow [semantic versioning](https://semver.org/); each entry links to its full release notes on GitHub, which also say how each change was tested.

## [0.4.1] — 2026-12-27

Refused changes are reported, and Laundry from Off shows straight away ([#26](https://github.com/davidteles/ha-delonghi-ddsx/pull/26)).

- **A change the unit refuses is now an error.** Before, Home Assistant showed it as done until the next poll (up to 30 seconds). Now the action fails with the reason, and the entities show what the unit is really doing.
- **Laundry chosen from Off** showed *Dehumidify* until the next poll.
- **Laundry flag left on while the unit is off:** choosing Laundry again did nothing. It now starts like from any other Off.
- **After pairing the unit again,** the old entry kept retrying forever. It now stops and says what to do.
- **US spelling** in the names and docs (*Real Feel color*, *Mold prediction*). Entity ids don't change.
- The integration now has a category for Home Assistant's Marketplace ([#24](https://github.com/davidteles/ha-delonghi-ddsx/pull/24)).
- **Tests:** 34 with the fake unit (9 new) on Home Assistant 2025.1.4, 2026.10.4 and 2026.12.3. Not yet checked on a real unit: steps 1–3 and 6 of the [on-device checklist](https://github.com/davidteles/ha-delonghi-ddsx/blob/main/CONTRIBUTING.md#on-device-checklist) are still to do.

_Upgrading:_ update, then restart Home Assistant. Nothing else to change.

## [0.4.0] — 2026-12-16

**Mode** now has the modes of De'Longhi's app ([#21](https://github.com/davidteles/ha-delonghi-ddsx/pull/21)).

- **Mode** offers *Air circulation*, *Laundry*, *Dehumidify*, *Real Feel* and *Off*. The purifier is still never switched off to change mode.
- **Laundry is its own job** ([#22](https://github.com/davidteles/ha-delonghi-ddsx/pull/22)): a real unit reports both the dehumidifier and the purifier as off while it does laundry, so Mode reads the Laundry flag (and the unit's own power flag) to show it. Leaving Laundry switches laundry off first and then the wanted job on; laundry off alone turns the unit off.
- **New: Target humidity** (number, 30–70 %, [#23](https://github.com/davidteles/ha-delonghi-ddsx/pull/23)): the range De'Longhi's app offers. HomeKit Controller's dehumidifier entity allows 0–100 % because that's what the unit advertises; this one refuses values outside 30–70 %.
- **Air circulation** is the new name for *Purify only*, as in De'Longhi's app. The option value stays `purify`, so automations keep working. Its fan speed (Low / Mid / High) stays on HomeKit Controller's fan entity.
- **Current mode** shows *Laundry* and *Air circulation* too, instead of *Clothes drying* and *Purify only*.
- Laundry and Real Feel only appear in Mode on units that have them.
- **Tests:** scenario tests with the fake unit for each new transition (asserting the exact writes and their order), for a unit without Laundry/Real Feel, a fake unit that now behaves like the real one in Laundry, and the Target humidity range (writes, refusals, values set elsewhere). Target humidity on the real unit: 46 % then 45 % reached the unit within seconds. On a real unit (DDSX220WF, firmware 1.0.8, Home Assistant 2026.12.2, 16 Dec 2026): the first run found the Laundry bug fixed in #22; with the fix, Off → Laundry, Laundry → Dehumidify, Air circulation → Laundry → Air circulation and Laundry → Off all passed, each held past the next poll (checklist step 6).

_Upgrading:_ nothing to change. Automations that select `dehumidify`, `purify` or `off` still work; `laundry` and `real_feel` are new.

## [0.3.6] — 2026-12-07

Docs and checks for the Home Assistant Marketplace catalog ([#19](https://github.com/davidteles/ha-delonghi-ddsx/pull/19)). Same integration code.

- **Docs:** install from the built-in Marketplace (Home Assistant 2026.11+) with *Add from link*, from HACS (2025.1 to 2026.10) or by hand. The README says plainly that adding it from a link is not a catalog listing.
- **Docs:** how to check that it works, uninstall from the Marketplace, and go back to an earlier version (restore a backup).
- **Docs:** the tested table says the real unit still runs on Home Assistant 2026.12.0; the full on-device checklist stays the 2026.11.2 run.
- **Checks:** the HACS check now runs every check, brands included (the integration ships its own icon). The catalog doesn't accept skipped checks.
- **Tests:** the same automated tests with a fake unit; hassfest, HACS (no checks skipped) and the oldest supported Home Assistant (2025.1) in CI.

_Upgrading:_ nothing changes in Home Assistant. Update, then restart when the repair asks.

## [0.3.5] — 2026-11-29

Docs and tests, same integration code.

- **README:** what happens after a power cut or with the tank out, and the on-device checklist results ([#11](https://github.com/davidteles/ha-delonghi-ddsx/pull/11)); *Remove it*, tested versions and links ([#13](https://github.com/davidteles/ha-delonghi-ddsx/pull/13)).
- **Issue forms** ask for model, firmware and versions, and the README explains how it works ([#12](https://github.com/davidteles/ha-delonghi-ddsx/pull/12)).
- **Tests** also run on the oldest supported Home Assistant, 2025.1 ([#14](https://github.com/davidteles/ha-delonghi-ddsx/pull/14)).
- **New `CHANGELOG.md`** with every release so far ([#15](https://github.com/davidteles/ha-delonghi-ddsx/pull/15)).
- The version in `manifest.json` is now 0.3.5.

## [0.3.4] — 2026-11-17

Mode shows the new mode at once; regression tests.

- **Mode** now shows the mode you picked straight away. Before, it kept showing the old mode until the next poll (up to 30 s), because only the job that was switched on was updated locally.
- **Tested hardware** table at the top of the README, and the one-controller warning before install.
- **Mode table:** what each choice sends and what the unit does.
- **Regression tests** with a fake unit that behaves like a real DDSX, run on every change: mode switches (asserting the writes sent), tank alarm set/clear, connection loss and recovery, characteristics found by UUID.
- **On-device checklist** in CONTRIBUTING.md.

## [0.3.3] — 2026-11-09

Icon in dark mode.

- The icon now also shows in dark mode: Home Assistant asks for `dark_icon.png` and doesn't fall back to `icon.png`, so the integration ships both.

## [0.3.2] — 2026-11-09

The integration's own icon.

- The integration now ships its own icon (`brand/`), so it shows under *Settings → Devices & services* on Home Assistant **2026.3** or newer. Older versions keep the generic placeholder.
- README: icon at the top.

## [0.3.1] — 2026-11-09

First public release.

- **Mode** select: Dehumidify / Purify only / Off, switched the safe way (the unit does one job at a time, and switching the purifier off turns it all off).
- **Eco mode**, **Laundry mode**, **Real Feel** and **Louver swing** switches.
- **Water tank** binary sensor: on when the tank is full or missing (alarm code 3), plus **Alarm** and **Alarm code**.
- **Current mode** (dehumidify, clothes drying or purify), Real Feel colour, mould prediction and resources.
- Entities join the unit's existing device, with ids named after it (`select.dehumidifier_mode`).

[0.4.1]: https://github.com/davidteles/ha-delonghi-ddsx/releases/tag/v0.4.1
[0.4.0]: https://github.com/davidteles/ha-delonghi-ddsx/releases/tag/v0.4.0
[0.3.6]: https://github.com/davidteles/ha-delonghi-ddsx/releases/tag/v0.3.6
[0.3.5]: https://github.com/davidteles/ha-delonghi-ddsx/releases/tag/v0.3.5
[0.3.4]: https://github.com/davidteles/ha-delonghi-ddsx/releases/tag/v0.3.4
[0.3.3]: https://github.com/davidteles/ha-delonghi-ddsx/releases/tag/v0.3.3
[0.3.2]: https://github.com/davidteles/ha-delonghi-ddsx/releases/tag/v0.3.2
[0.3.1]: https://github.com/davidteles/ha-delonghi-ddsx/releases/tag/v0.3.1
