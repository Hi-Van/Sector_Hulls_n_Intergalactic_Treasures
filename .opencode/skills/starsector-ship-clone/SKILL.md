---
name: starsector-ship-clone
description: Use when someone asks to clone, reskin, or turn an existing Starsector ship into a separate new ship in the SHIT mod, including custom art, phase or engine colors, weapon or ship-system sounds, built-in weapons, and a default loadout.
---

# Starsector ship clone

## Overview

A clone is a new hull in SHIT with its own ID, stats row, variant, styles, sounds, and scripts. It is not a `.skin` for the template hull. Keep the template's mechanics unless the user asks for balance changes, and put every visual, sound, and identity change under the new ship's own IDs.

An agent without a skill tool can use this file directly: read the linked files under `references/` as normal files, and run the validator from the mod root.

## Inputs and defaults

Ask only for details that change the deliverable. Settle paths, build steps, package names, and test setup yourself.

| Item | Default or rule |
|---|---|
| Ship name and art | Required. If the user names a ship but gives no sprite, look for existing art in the mod first, then ask for it. |
| Template ship and source mod | Use the ship and source the user names. Keep the clone dependent on that source mod instead of copying the whole mod into SHIT. |
| Hull ID and package | Derive `SHIT_<SHORT>` for the hull and `shit.<short>` for scripts. Use the existing skin prefix when one is present. |
| Mechanics | Keep the template's stats and logic identical. Ask for specific numbers only when the user asks for different handling. |
| Colors | Use the user's values. When they name only a field, keep every other palette value from the template. |
| Sounds | Use existing files already in SHIT or the base game. Do not synthesize audio. Ask for files only when the user wants new recordings. |
| Loadout | If the user names weapons, use those exact IDs. Otherwise copy the template's base variant. |
| Acquisition | Default to a rare blueprint with `rare_bp`. |

When the request already names the ship, template, art, colors, sounds, and loadout, do not stop to ask process questions. Build and test it.

## Core rules

1. Work only in the SHIT mod. Do not edit files in the template's mod or the base game.
2. Make a new hull. A skin shares the template's hull ID and cannot own its own systems, weapons, sounds, or variant.
3. Keep numbers and logic from the template. Visual and sound changes usually require SHIT-owned copies of the template scripts because those scripts hardcode colors, hull checks, sound keys, and projectile or weapon prefixes.
4. Give every copied config, script, sound key, style key, and data key a SHIT-owned name. Add the source mod as a `mod_info.json` dependency when the clone still calls its helper classes or sound keys.
5. Change every hardcoded ID in copied scripts. A stale prefix in one guard makes the cannon feed its own shots into the ship's flux logic.
6. Build the classes into `jars/SHIT.jar` together with the existing plugin class. Replacing the jar without `SHITPlugin` breaks mod load.
7. Test in a temporary copy with a temporary mission. Never leave test missions or test dependencies in the real mod folder.
8. Report a check as passed only after running it. In-game visual or sound claims need a real game run or the user's confirmation.

## Workflow

1. Read the template, its mod, and the SHIT file layout. Find every file the template touches and every ID its scripts hardcode. See `references/workflow.md`.
2. Confirm the design and boundaries. For a multi-file clone, write a short design and plan under `docs/superpowers/`. In a git repo, branch first; otherwise work in place as this mod does.
3. Clone the hull data: `.ship`, `ship_data.csv`, variant, strings, and `mod_info.json` dependency. Fit sprite geometry, slots, engines, and bounds to the new art.
4. Clone the visual configuration and assets: hull and engine styles, indicator mapping, copied effect sprites, sound keys, and descriptions.
5. Clone the Java classes that hardcode visuals or IDs: hullmods, ship systems, reactor logic, and firing effects. Keep mechanics identical and change only names, colors, sounds, and matching guards.
6. Clone built-in weapons and projectiles when their look or sound changes. Add `weapon_data.csv` rows and use existing SHIT sound files for the new firing keys.
7. Compile and package `jars/SHIT.jar`. Run `python3 scripts/validate_mod.py --ship <HULL_ID>` from the mod folder.
8. Build a temporary test copy and a temporary mission. Launch the game with the dependency mods enabled, confirm the ship in refit and combat, then report exactly what was verified. See `references/build-and-test.md`.

## File map

| Path | Purpose |
|---|---|
| `data/hulls/<HULL_ID>.ship` | New hull, geometry, built-in mods and weapons, slots, engines, bounds |
| `data/hulls/ship_data.csv` | One row for the new hull using SHIT's existing header |
| `data/variants/<HULL_ID>/<VARIANT_ID>.variant` | Default loadout |
| `data/hullmods/hull_mods.csv` | Own hullmod rows and script class names |
| `data/shipsystems/<NAME>.system` and `data/shipsystems/ship_systems.csv` | Own systems and system rows |
| `data/weapons/` and `data/weapons/proj/` | Own weapon and projectile specs |
| `data/weapons/weapon_data.csv` | Weapon stats rows in SHIT's existing header |
| `data/config/hull_styles.json`, `engine_styles.json` | New style keys only |
| `data/config/settings.json` | Indicator sprites and other named sprites |
| `data/config/sounds.json` | New sound keys mapped to existing files |
| `data/strings/descriptions.csv` | Ship, weapon, and ship-system text |
| `src/shit/<short>/` | Owned Java scripts |
| `jars/SHIT.jar` | Built classes plus existing `SHITPlugin.class` |
| `scripts/validate_mod.py` | Static cross-reference check run from the mod root |

## Verification

Run these checks before saying the clone is complete:

```bash
python3 scripts/validate_mod.py --ship <HULL_ID>
```

The script must print `VALIDATION OK` with exit code 0. Warnings about pre-existing, unrelated mod issues may print before it; report them, do not suppress them. Then compile the sources, rebuild the jar, and test in the temporary game copy as described in `references/build-and-test.md`.

## Common mistakes

| Mistake | Correction |
|---|---|
| Making a `.skin` for the template hull | Make a new `.ship`, stats row, variant, styles, and scripts under the new hull ID. |
| Testing with the source mod disabled | Enable the dependency. A dependent clone needs its source mod loaded. |
| Copying SWP scripts into SHIT wholesale | Keep the dependency and copy only the classes whose colors, sounds, or IDs must change. |
| Changing color literals in `.skin` | Colors live in style JSON, system JSON, and Java constants. |
| Forgetting a hardcoded hull check or weapon prefix | Search every copied class for old IDs and guards before compiling. |
| Using a SWP file path in SHIT `sounds.json` | Reference a SWP sound key from code, or map a SHIT key to a file that exists in SHIT or the base game. |
| Adding columns to SHIT's old CSV headers | Keep the existing header and map values by column name. |
| Leaving the test mission in the real mod | Put it in the temporary mod copy only. |

## References

- Full field-by-field cloning steps: [`references/workflow.md`](references/workflow.md)
- Build, jar, launch, and temporary test mission: [`references/build-and-test.md`](references/build-and-test.md)
- Failure modes seen in this mod: [`references/pitfalls.md`](references/pitfalls.md)
- Static cross-reference check: run `python3 scripts/validate_mod.py --ship <HULL_ID>` from the mod root (script: [`scripts/validate_mod.py`](../../../scripts/validate_mod.py))
- Worked example: [`2026-12-24-starlight-bunny-design.md`](../../../docs/superpowers/specs/2026-12-24-starlight-bunny-design.md) and [`2026-12-24-starlight-bunny.md`](../../../docs/superpowers/plans/2026-12-24-starlight-bunny.md)
