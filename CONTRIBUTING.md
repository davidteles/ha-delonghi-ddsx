# Contributing and branching

The full rules for every stage, with and without AI, are in [SDLC.md](SDLC.md).

## Branching strategy (GitHub flow)

- **`main` is protected and always releasable.** Nothing is pushed to it directly. Every change arrives as a pull request.
  A ruleset enforces it: no direct pushes, no force-pushes or deletion, and pull requests need the code owner's approval.
- Work happens on short-lived branches, named by type:

  | Prefix | For |
  |---|---|
  | `feat/…` | New features |
  | `fix/…` | Bug fixes |
  | `docs/…` | Documentation only |
  | `chore/…` | Tooling, CI, housekeeping |
  | `release/…` | Release pull requests (version bump + `CHANGELOG.md` entry) |

- **Pull requests:**
  - Must pass the checks.
  - Must be approved by the code owner (`@davidteles`). Only the owner approves and merges.
  - Are **squash-merged**, so `main` gets one clean commit per PR, titled after the PR. The branch is deleted after merging.
- **Releases** (integrations and cards) are tagged `vMAJOR.MINOR.PATCH` (semantic versioning) on `main`, with release notes. The release PR also adds a short entry at the top of `CHANGELOG.md`, so the tag includes it.
  - Patch: fixes.
  - Minor: new features.
  - Major: anything that breaks existing setups.

## Commit messages

Imperative and short ("Add water tank sensor"), with a body explaining *why* when it isn't obvious.

## Privacy

No personal data, keys, tokens, codes or private hostnames, ever. Screenshots are people-free, with maps and balances blurred.

## Tests

`pip install -r requirements_test.txt && pytest` (Python 3.14). The tests in `tests/` run Home Assistant with a fake unit (`tests/conftest.py`) that behaves like a real DDSX: one job at a time, and the purifier switched off turns the whole unit off. They assert which writes are sent, not just the final state. They run on every pull request.

## On-device checklist

A fake unit can't show the real 20-second shutdown or a real HomeKit session. Before releasing a change to the mode, alarm or connection code, check on a real unit and say in the pull request which you did:

1. **Dehumidify → Air circulation:** the unit stops dehumidifying; Mode shows *Air circulation* at once.
2. **Air circulation → Dehumidify:** wait **60 s**; the unit is still **on** and dehumidifying.
3. **Off:** the unit turns off; Mode shows *Off* after the next poll.
4. **Tank out:** *Water tank* turns on within 30 s; **tank back:** it turns off and the unit resumes.
5. **Connection:** unplug the unit for a minute; entities go unavailable, then come back by themselves. The unit restarts **off** after a power cut; that's the unit, not the integration.
6. **Laundry and Real Feel:** Dehumidify → Laundry → Real Feel → Dehumidify, and Air circulation → Laundry. After each, the unit (or De'Longhi's app) shows that mode, and Mode still shows it after the next poll.

Step 6 run: 16 Dec 2026, DDSX220WF firmware 1.0.8, Home Assistant 2026.12.2, integration 0.4.0 (PR #22): Off → Laundry, Laundry → Dehumidify, Air circulation → Laundry → Air circulation and Laundry → Off all passed and held past the next poll. Home Assistant's dehumidifier and purifier entities read *off* while the unit does laundry; that's the unit.

Last full run: 17 Nov 2026, DDSX220WF firmware 1.0.8, Home Assistant 2026.11.2, integration 0.3.4. All five passed: the tank alarm showed within one poll (~30 s) and cleared when the tank went back; the entities went unavailable when unplugged and came back by themselves.

## Working with AI agents

AI coding agents (Claude Code) follow the same rules, plus the agent rules in [SDLC.md](SDLC.md) (section 3) and [CLAUDE.md](CLAUDE.md):

- Only the owner merges, releases, deletes or makes anything public. An agent never approves or merges a pull request.
- Commits an agent wrote end with a `Co-Authored-By: Claude …` line, and its pull request bodies end with the "Generated with Claude Code" line.
- An agent's "tests pass" or "released" is checked (CI, the tag), not taken on its word.
