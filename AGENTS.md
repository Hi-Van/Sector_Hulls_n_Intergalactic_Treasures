# AGENTS.md

Read-first entry point for AI agents working in Sector Hulls N' Intergalactic Treasures (`SHIT`), a Starsector 0.98 ship and weapon mod. It assumes no built-in skill tool. Every step below can be done with a shell, a text editor, and Python.

## Mod map

| Path | What lives there |
|---|---|
| `mod_info.json` | Mod id `SHIT`, game version `0.98`, `jars/SHIT.jar`, plugin `author.modname.SHITPlugin`, dependency list (currently `swp`). JSON with `#` comments. |
| `data/config/` | `engine_styles.json`, `hull_styles.json`, `settings.json`, `sounds.json`, `modSettings.json`, `version`, `modFiles/`. The `data/config/hull_mods.csv` file is an unused template sample; live hullmod rows are in `data/hullmods/hull_mods.csv`. |
| `data/hulls/` | Hull definitions (`<HULL_ID>.ship`), stats in `ship_data.csv` (54-column header), `wing_data.csv`. |
| `data/variants/` | Default loadouts, one folder per hull (for example `data/variants/SHIT_SLB/SHIT_SLB_Prototype.variant`). |
| `data/hullmods/` | `hull_mods.csv` (20 columns, one script class per row). |
| `data/shipsystems/` | System JSON (`<SYSTEM_ID>.system`), stats and AI rows in `ship_systems.csv` (28 columns), `scripts/` for vanilla data scripts. |
| `data/weapons/` | Weapon specs `<WEAPON_ID>.wpn`, projectile specs in `data/weapons/proj/<PROJ_ID>.proj`, stats in `weapon_data.csv` (41 columns). |
| `data/strings/` | `descriptions.csv` (codex text for ships, weapons, systems), `strings.json`, `tips.json`. |
| `data/lights/` | `SHIT_lights.csv`, `SHIT_textures.csv`, `BACKUP_core_texture_data.csv`. Leave alone unless a clone needs new lights. |
| `data/campaign/`, `data/world/` | Campaign rules and faction/world data. |
| `graphics/` | Sprites under `graphics/SHIT/`: `ships/<ship>/`, `fx/`, `weapons/`, `icons/`, `missiles/`, `shaders/`. |
| `sounds/` | Audio under `sounds/SHIT/fx/SHIT_Systems/` and `sounds/SHIT/fx/SHIT_Weapons/`. |
| `src/` | Java source. `src/author/modname/SHITPlugin.java` is the mod plugin. Starlight Bunny scripts live in `src/shit/slb/` (`hullmods/`, `shipsystems/`, `shipsystems/ai/`, `weapons/`). |
| `jars/SHIT.jar` | Compiled classes the game loads. Must contain `author/modname/SHITPlugin.class` plus every script class named by SHIT data files. |
| `docs/superpowers/` | Design specs, implementation plans, and reports (for example `docs/superpowers/specs/2026-12-24-starlight-bunny-design.md`, `docs/superpowers/plans/2026-12-24-starlight-bunny.md`, and `docs/superpowers/reports/2026-12-24-starlight-bunny-change-report.md`). |
| `docs/agent/` | Agent guides: workflow, build and test, pitfalls, one-shot prompt, and the standalone guides under `skills/`. |
| `.opencode/skills/` | Optional wrappers for agents that discover skills. Canonical guides live in `docs/agent/skills/`; all agents can read them directly. |

Outside this folder: the sibling source mod Ship/Weapon Pack lives at `/Users/van/Downloads/Ship and Weapon Pack/` (`swp`). It is a read-only template source and runtime dependency. Its folder may be moved later.

## Working rules

- There is no git repository. Work in place and do not run git init, branch, commit, or other git steps that fail here.
- Never edit `.idea/` or `out/`. They are IDE and compile scratch space.
- Never edit the template or source mod (SWP) or base game files. Read them only.
- Add docs only where needed. Reuse `docs/superpowers/` for a clone design, plan, or change report and `docs/agent/` for guides. Do not add progress logs, changelogs, or summaries unless the user asks for one.
- Keep `jars/SHIT.jar` containing the existing `author/modname/SHITPlugin.class` and all compiled script classes referenced by data files. Rebuild the jar from the full `src/` tree; never ship a jar without the plugin class.
- Test only in a temporary copy of the mod with its dependency mods and a temporary test mission. Never leave test-only files, test missions, or copied dependency mods inside the real mod folder.
- Report only checks you actually ran, with their output. Do not claim in-game visuals, sounds, or feel unless the game was launched and observed, or the user confirmed them.

## Clone playbook (Starlight Bunny style)

These steps are enough to execute a clone without a skill tool. `docs/agent/workflow.md` has field-by-field detail and the worked `swp_excelsior` to `SHIT_SLB` example.

1. **New hull, not a skin.** A `.skin` keeps the template hull ID and cannot own sounds, systems, style, or variant. Create a separate hull `SHIT_<SHORT>` (for example `SHIT_SLB`) with its own `.ship`, stats row, variant, systems, styles, sounds, and scripts.
2. **Keep template stats and logic unless asked.** Copy numbers, AI, and system behavior from the template unchanged. Change only identity, sprite, geometry needed to fit the new sprite, colors, sounds, and default loadout.
3. **Declare the source mod dependency.** If the clone calls source-mod helper classes or uses source-mod sound or style keys, add the source mod to `mod_info.json`, for example `{"id": "swp", "name": "Ship/Weapon Pack", "version": "1.17.0"}`. SWP itself requires LazyLib and GraphicsLib. Never copy the whole source mod into SHIT.
4. **Clone data files.** Create `<HULL_ID>.ship`, add the stats row to `data/hulls/ship_data.csv`, create the variant in `data/variants/<HULL_ID>/`, clone `.system` JSON files, clone `.wpn` and `.proj` files when an owned weapon is needed, and add rows to `data/hullmods/hull_mods.csv`, `data/shipsystems/ship_systems.csv`, `data/weapons/weapon_data.csv`, and `data/strings/descriptions.csv`.
5. **Clone Java that hardcodes visuals or IDs.** Hullmods, phase stats, phase shunt stats and AI, reactor, and cannon on-fire effect. Rename the package (`shit.<short>.*`) and class, then replace every hardcoded ID: data keys, hull base-id check (`startsWith("SHIT_SLB")`), indicator sprite key (`shit_indicators` / `shit_slb_indicator`), projectile prefix guard (`startsWith("SHIT_SLB_Cannon_shot")`), weapon prefix guard (`startsWith("SHIT_SLB_Cannon")`), colors, and sound IDs. Keep all numeric logic and AI behavior identical. Keep helper calls such as `SWP_Util`, `SWP_Multi`, `SWP_Trails`, `SWP_AnamorphicFlare`, and `SWP_BlockedHullmodDisplayScript` through the SWP dependency.
6. **Own sound keys on existing files.** Add new keys in `data/config/sounds.json` mapped only to files already shipped in SHIT or the base game. Do not synthesize audio. Keep source-mod keys in code only where the dependency supplies them (the SLB reactor keeps `swp_excelsior_boom1..4` and `swp_excelsior_vent`; its hull style keeps `swp_engine_loop` and similar sets). Every file path must exist.
7. **Respect CSV and JSON quirks.** SHIT headers differ from SWP's: `ship_data.csv` has 54 columns, `weapon_data.csv` has 41 columns and no `number` column, `ship_systems.csv` has 28 columns including `isPhaseCloak`, `hull_mods.csv` has 20 columns. Column order also differs. Keep SHIT's header and map values by column name with Python `csv`; never hand-split rows or paste SWP rows wholesale. JSON configs (`sounds.json`, `settings.json`, `mod_info.json`) allow `#` comments and trailing commas; add keys without reformatting existing entries. `.ship`, `.wpn`, `.proj`, `.variant`, and `.system` files are plain JSON.
8. **Compile and rebuild the jar.** Compile all of `src/` against the game API jars plus LazyLib, GraphicsLib, and SWP, then rebuild `jars/SHIT.jar`. Confirm with `unzip -l jars/SHIT.jar` that the plugin class and all new classes are present. Exact classpath and commands are in `docs/agent/build-and-test.md`.
9. **Validate statically.** From the mod root run `python3 scripts/validate_mod.py --ship <HULL_ID>`. It must exit 0 and print `VALIDATION OK`. Report any warnings it prints. If the script is missing or fails, report that instead of claiming the check passed.
10. **Test in a temporary copy.** Copy SHIT and its dependency mods into a temp mods folder, add a temporary test mission, launch the game, check the hull in refit and combat, then clean up. Test-only content never goes into the real mod. See `docs/agent/build-and-test.md`.
11. **Report what happened.** List files created or changed, exact commands run and their results, and what remains unverified (for example in-game look or sound when a launch was not possible).

## One-shot requests from non-technical users

A non-technical user should be able to send one plain message. Ask only for these inputs:

| Input | Example |
|---|---|
| Ship name | Starlight Bunny |
| Template ship and its source mod | the Excelsior from Ship/Weapon Pack |
| Sprite or art | path, attachment, or existing art already in the mod |
| Desired colors, sounds, and loadout, or "same as template" | green phase visuals, blue engines, twin AMSRM launchers |

The agent decides the rest itself and does not ask about it: hull ID and short code, variant ID, Java package and class names, file paths and which files to clone, which helper classes stay in the dependency, compile classpath, jar build, validation, and temporary test setup.

Do not ask technical process questions. Ask only for missing art, or when a change would alter the ship itself (stats, mechanics, or loadout) and the request did not settle it. If the request already names the ship, template, art, colors, sounds, and loadout, build and test without stopping.

Example requests:

```text
Add a ship to SHIT called Starlight Bunny. Clone the Excelsior from Ship/Weapon Pack. Use the existing Starlight Bunny art and glow layers in graphics/SHIT/ships/starlightbunny/. Make the phase and glow visuals green and the engine burn blue, keep the Excelsior's vent colors, give the Hypershunt Cannon its own firing sounds from existing SHIT files, and use a Prototype-style loadout with twin AMSRM launchers.
```

```text
Make a new SHIT ship called [name], cloned from the [template ship] in [source mod]. Use the sprite at [path or attachment]. Colors: [values, or same as template]. Sounds: [existing files, or same as template]. Loadout: [weapons, or same as template]. Make it obtainable from a rare blueprint.
```

## Links

| Document | Purpose |
|---|---|
| [docs/agent/skills/pr-description.md](docs/agent/skills/pr-description.md) | Standalone PR description guide (Summary, Changes, Testing). |
| [docs/agent/skills/unslop.md](docs/agent/skills/unslop.md) | Standalone prose cleanup guide for AI writing patterns. |
| [docs/agent/skills/deslop.md](docs/agent/skills/deslop.md) | Standalone code cleanup guide for AI-generated slop. |
| [docs/agent/skills/principle-type-system-discipline.md](docs/agent/skills/principle-type-system-discipline.md) | Standalone type design guide for statically typed languages. |
| [docs/agent/workflow.md](docs/agent/workflow.md) | Field-by-field clone workflow, phases 0 to 5, with the worked `swp_excelsior` to `SHIT_SLB` example. |
| [docs/agent/build-and-test.md](docs/agent/build-and-test.md) | Compile, rebuild `jars/SHIT.jar`, validate, make a temporary copy and test mission, launch, and report. |
| [docs/agent/pitfalls.md](docs/agent/pitfalls.md) | Known failure modes and fixes for this mod. |
| [docs/agent/runbook-nosuchmethod-crash.md](docs/agent/runbook-nosuchmethod-crash.md) | Debug a NoSuchMethodError caused by compiling a jar against a stub dependency class. |
| [docs/agent/one-shot-prompt.md](docs/agent/one-shot-prompt.md) | Copy-paste prompt template for non-technical users. |
| [scripts/validate_mod.py](scripts/validate_mod.py) | Static cross-reference checker, run as `python3 scripts/validate_mod.py --ship <HULL_ID>`. |
| [.opencode/skills/starsector-ship-clone/SKILL.md](.opencode/skills/starsector-ship-clone/SKILL.md) | Skill-tool wrapper of this playbook for agents that have a skill system. |
| [Ship and Weapon Pack AGENTS.md](</Users/van/Downloads/Ship and Weapon Pack/AGENTS.md>) | Entry point for the sibling SWP source mod. The sibling folder may be moved; fix this path if it is missing. |
| [Starlight Bunny design](docs/superpowers/specs/2026-12-24-starlight-bunny-design.md) | Reference clone design and success criteria. |
| [Starlight Bunny plan](docs/superpowers/plans/2026-12-24-starlight-bunny.md) | Reference clone task plan. |
| [Starlight Bunny change report](docs/superpowers/reports/2026-12-24-starlight-bunny-change-report.md) | Files added or updated, delivered behavior, and verification evidence for the completed clone. |
