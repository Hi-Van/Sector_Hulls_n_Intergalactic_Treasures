# Starlight Bunny change report

Date: 2026-12-24
Mod: Sector Hulls N' Intergalactic Treasures (`SHIT`)
Hull: Starlight Bunny (`SHIT_SLB`)
Status: Implemented and tested in a temporary game copy. The user confirmed the in-game result.

## Summary

Starlight Bunny was added as a separate, Ship/Weapon Pack-dependent clone of the Excelsior (`swp_excelsior`). It is a new hull with its own IDs, data files, systems, styles, sounds, scripts, and default loadout. No Ship and Weapon Pack files or base-game files were edited.

The clone keeps the Excelsior's stats and mechanics. Changes are limited to identity, sprite geometry, green phase and glow visuals, blue engine visuals, unchanged magenta vent colors, new cannon and system sounds using existing audio files, and a Prototype-style loadout with twin `amsrm` launchers.

Source documents:

- [Design spec](../specs/2026-12-24-starlight-bunny-design.md)
- [Implementation plan](../plans/2026-12-24-starlight-bunny.md)
- [Clone workflow](../../agent/workflow.md)
- [Build and test guide](../../agent/build-and-test.md)
- [Pitfalls](../../agent/pitfalls.md)

## How this report was reconstructed

This mod folder is not a git repository, so there is no git diff or commit history to cite. This report is based on the implementation plan, the files currently in the mod folder, file timestamps, the contents of `jars/SHIT.jar`, the saved temporary test log, and the user's confirmation after the in-game test. Files dated 2026-12-24 are treated as new or updated by this work; Starlight Bunny art and glow files dated 2026-12-20 and 2026-12-21 are treated as pre-existing assets.

## Files added

### Hull, fit, and systems

- `data/hulls/SHIT_SLB.ship`
- `data/variants/SHIT_SLB/SHIT_SLB_Prototype.variant`
- `data/shipsystems/SHIT_SLB_PhaseDrive.system`
- `data/shipsystems/SHIT_SLB_PhaseShunt.system`

### Weapons and projectiles

- `data/weapons/SHIT_SLB_Cannon.wpn`
- `data/weapons/SHIT_SLB_Cannon_{0,4,12,24,40,60}.wpn`
- `data/weapons/proj/SHIT_SLB_Cannon_shot.proj`
- `data/weapons/proj/SHIT_SLB_Cannon_shot_{0,4,12,24,40,60}.proj`

The brace lists expand to one file per tier: seven weapon specs and seven projectile specs.

### Java source

- `src/shit/slb/hullmods/SHIT_SLB_Reactor.java`
- `src/shit/slb/hullmods/SHIT_SLB_PhaseDrive.java`
- `src/shit/slb/shipsystems/SHIT_SLB_PhaseStats.java`
- `src/shit/slb/shipsystems/SHIT_SLB_PhaseShuntStats.java`
- `src/shit/slb/shipsystems/ai/SHIT_SLB_PhaseShuntAI.java`
- `src/shit/slb/weapons/SHIT_SLB_CannonOnFireEffect.java`

These are SHIT-owned copies of the Excelsior reactor, phase drive, phase stats, phase shunt stats and AI, and flux shunt cannon on-fire effect. Numeric logic and AI behavior were kept from SWP. Hardcoded hull checks, data keys, indicator sprite keys, projectile and weapon prefixes, and sound keys were renamed for `SHIT_SLB`.

### Graphics

- `graphics/SHIT/fx/SHIT_SLB_engineglow.png`
- `graphics/SHIT/fx/SHIT_SLB_engineflame.png`
- `graphics/SHIT/weapons/SHIT_SLB_Cannon.png`
- `graphics/SHIT/weapons/SHIT_SLB_Cannon_Glow.png`

The engine textures and cannon sprites are copies of existing Ship and Weapon Pack textures placed under SHIT paths. No new art was drawn for this change.

## Existing files updated

| File | Change |
|---|---|
| `mod_info.json` | Added the `swp` dependency object for Ship/Weapon Pack 1.17.0. Existing comments and fields were kept. |
| `data/hulls/ship_data.csv` | Added one `SHIT_SLB` row under the existing 54-column header. |
| `data/strings/descriptions.csv` | Added codex rows for `SHIT_SLB` (ship), `SHIT_SLB_Cannon` (weapon), `SHIT_SLB_PhaseDrive` (ship system), and `SHIT_SLB_PhaseShunt` (ship system). |
| `data/hullmods/hull_mods.csv` | Added rows for `shit_slb_reactor` and `shit_slb_phasedrive`, pointing at the new classes. |
| `data/shipsystems/ship_systems.csv` | Upgraded to the 28-column header with `isPhaseCloak`, preserved existing rows by column name, and added `SHIT_SLB_PhaseDrive` and `SHIT_SLB_PhaseShunt`. |
| `data/weapons/weapon_data.csv` | Added seven rows for `SHIT_SLB_Cannon` and tiers `_0`, `_4`, `_12`, `_24`, `_40`, `_60` under SHIT's 41-column header. |
| `data/config/engine_styles.json` | Added the `SHIT_SLB` style with blue engine colors and the new engine texture paths. |
| `data/config/hull_styles.json` | Added the `SHIT_SLB` style with green explosion, shield, and glow colors; unchanged Excelsior vent colors; and `SHIT_SLB_vent_loop` / `SHIT_SLB_vent_start` sets. |
| `data/config/settings.json` | Added the `shit_indicators` mapping `shit_slb_indicator` to the base-game circle icon. |
| `data/config/sounds.json` | Added the sound keys listed below, mapped only to files already present in SHIT or the base game. |
| `jars/SHIT.jar` | Rebuilt with `author/modname/SHITPlugin.class` and all compiled `shit/slb/**` classes. |

### Sound keys added

- `SHIT_SLB_phase_activate`, `SHIT_SLB_phase_deactivate`, `SHIT_SLB_phase_collision`: base-game phase cloak sounds.
- `SHIT_SLB_vent_loop`, `SHIT_SLB_vent_start`: existing SHIT copies of Excelsior vent sounds.
- `SHIT_SLB_PhaseShunt_activate`: existing `temporal_shift.ogg` in SHIT.
- `SHIT_SLB_PhaseShunt_impact`: existing `excelsior_vent_start.ogg` in SHIT.
- `SHIT_SLB_Cannon_Fire_0`, `_4`, `_12`, `_24`: existing SHIT `chemrail_lv1_fire1.ogg` through `chemrail_lv4_fire1.ogg`.
- `SHIT_SLB_Cannon_Fire_40`: existing SHIT `Quasar_Pulse.ogg`.
- `SHIT_SLB_Cannon_Fire_60`: existing SHIT `Chaselight_Seeker.ogg`.

No audio files were recorded, synthesized, or added. The cloned reactor still calls `swp_excelsior_boom1` through `swp_excelsior_boom4` and `swp_excelsior_vent`, which resolve through the declared SWP dependency.

## Delivered behavior

| Area | Result |
|---|---|
| Identity | Display name `Starlight Bunny`, hull ID `SHIT_SLB`, frigate-sized `Superfrigate`, manufacturer `Domain Culminum`, style `SHIT_SLB`. |
| Acquisition | `rare_bp` tag with `no_autofit`, `req_military`, and `no_dealer`; unique `ship_data.csv` number `506`; codex strings added. |
| Stats and systems | Excelsior hull, flux, OP, speed, turn, Phase Drive, Phase Shunt, reactor, and built-in cannon behavior kept. Systems are `SHIT_SLB_PhaseDrive` and `SHIT_SLB_PhaseShunt`. |
| Built-in hullmods | `shit_slb_reactor` and `shit_slb_phasedrive`, plus the existing `high_maintenance`, `phasefield`, and `delicate` hullmods. |
| Sprite and geometry | Uses existing `graphics/SHIT/ships/starlightbunny/SHIT_SLB.png` with `_glow1` and `_glow2`; hull geometry, slots, bounds, and shield values fitted to that sprite. |
| Green visuals | Phase system colors, phase glow, reactor indicator, shield and explosion colors, cannon sprites, projectile colors, and muzzle colors changed to green. |
| Vent colors | Excelsior magenta vent palette preserved. |
| Engine visuals | Blue engine color, blue contrail, and copied engine glow/flame textures. |
| Loadout | `SHIT_SLB_Prototype`: 10 flux capacitors, 0 vents, `fluxbreakers`, `autorepair`, `hardened_subsystems`, linked `WS0001: SHIT_SLB_Cannon`, and alternating twin `amsrm` launchers in `WS0002` and `WS0003`. |

The design and implementation details for these values are in the [design spec](../specs/2026-12-24-starlight-bunny-design.md) and [implementation plan](../plans/2026-12-24-starlight-bunny.md).

## Pre-existing files reused, not modified

These Starlight Bunny assets and references already existed before this change and were left in place:

- `graphics/SHIT/ships/starlightbunny/SHIT_SLB.png`, `SHIT_SLB_glow1.png`, `SHIT_SLB_glow2.png`
- `data/weapons/SHIT_SLB_Glow.wpn`
- `graphics/SHIT/weapons/Glows/SHIT_SLB_glow_01.png`, `SHIT_SLB_glow_1.png`
- Existing SHIT audio files under `sounds/SHIT/fx/SHIT_Systems/` and `sounds/SHIT/fx/SHIT_Weapons/`
- `src/author/modname/SHITPlugin.java`

`SHITPlugin.java` was compiled into the rebuilt jar without source changes. The test mission and test dependency copies used during verification were kept outside the real mod folder.

## Verification

| Check | Result |
|---|---|
| Static cross-reference validation at implementation time | The temporary validation script reported `VALIDATION OK` with 451 checks. |
| Shipped validator recheck | `python3 scripts/validate_mod.py --ship SHIT_SLB` prints a pre-existing duplicate-id warning for `SHIT_Empyrean_Glow` (shared by `SHIT_Empyrean_Glow.wpn` and untouched `SHIT_SLB_Glow.wpn`), then `VALIDATION OK (227 checks)` with exit 0. |
| Source compilation | The seven Java files compile with exit 0 using the bundled Starsector JDK and the documented classpath. This was rechecked during the documentation pass after implementation. |
| Jar contents | `jars/SHIT.jar` has 15 entries: `author/modname/SHITPlugin.class` plus 14 classes and inner classes under `shit/slb/`. SHA-256 at the time of this report: `ed2a7916e81cf58a2d3db30ee7761ef72e3e1b6ebdab75b846192589ae35d954`. |
| Temporary game load | The saved game log shows SHIT, SWP, LazyLib, and GraphicsLib discovered; mission `slb_test` loaded from the temporary mod copy; and the `SHIT_SLB` hull, system, weapon, projectile, and variant specs loaded. |
| Log errors | No `SHIT_SLB` or `shit.slb` error or exception lines were found in the saved logs. |
| In-game confirmation | The game was launched from a temporary copy, and the user confirmed after testing: "Everything is as expected." |

### Known test noise and limits

- The saved `starsector.log` contains two unrelated baseline errors: `Ship hull spec [flare] not found in ship_data.csv` and `Ship hull spec [module_hightech_decor] not found in ship_data.csv`.
- The temporary test mission's `stdout.log` contains `RuntimeException: [hammerhead_Standard] is not a valid ship variant id` from the test mission definition. That enemy variant does not exist in the core 0.98 data; the test setup should use `hammerhead_Balanced`. This was test-only and did not affect the real mod files.
- Automated checks confirmed loading and logs, not the subjective in-game look, sound, or handling. Those rest on the user's confirmation from the launched game session.
- Because there is no git history, the added and updated file lists in this report are reconstructed from the implementation record and filesystem timestamps rather than a commit diff.
