# Pitfalls and fixes

Concrete failures seen while cloning SWP Excelsior into Starlight Bunny (`SHIT_SLB`) in SHIT, with the fix for each. Build and launch commands are in [build-and-test.md](build-and-test.md). Request wording for non-technical users is in [one-shot-prompt.md](one-shot-prompt.md).

## Cloning and data model

### A skin is not a new ship

A `.skin` file only overrides a few fields of an existing hull. It keeps the template hull id, so it cannot own its own ship systems, built-in weapons, sounds, hull style, or default variant. A clone must be a separate hull: new `<HULL_ID>.ship`, new `ship_data.csv` row, new `data/variants/<HULL_ID>/<VARIANT_ID>.variant`, own system and hullmod ids, own style keys, own weapon and projectile ids, and own scripts under `src/shit/<short>/`.

### Testing an SWP-dependent clone with SWP disabled

The Starlight Bunny scripts still call SWP helper classes (`SWP_Util`, `SWP_Multi`, `SWP_Trails`, `SWP_AnamorphicFlare`) and keep SWP sound keys in the reactor and hull style. If the temp test enables SHIT without `swp`, those classes and keys are missing at runtime (class load failure or silent loss of sound and effects). `mod_info.json` declares `swp` 1.17.0 as a dependency, and SWP in turn requires LazyLib and GraphicsLib. For any SWP-dependent clone, enable all four mod ids in the temp test: `lw_lazylib`, `SHIT`, `swp`, `shaderLib`.

### Colors live in styles, systems, .proj, .wpn, and Java, not in a .skin

There is no `.skin` for `SHIT_SLB`. Changing colors means editing the right source:

| What turns green or blue | Where it is set |
|---|---|
| Hull explosion, jitter, shield inner, repair colors, vent palette | `data/config/hull_styles.json`, key matching `.ship` `"style"` (`SHIT_SLB`) |
| Engine burn color, contrail, engine glow sprites | `data/config/engine_styles.json`, key matching each engine slot's `"style"` (`SHIT_SLB`) |
| Phase Drive field and engine glow effect | `data/shipsystems/SHIT_SLB_PhaseDrive.system` (`effectColor1`, `effectColor2`, `engineGlowColor`, `engineGlowContrailColor`) |
| Phase Shunt jitter | `data/shipsystems/SHIT_SLB_PhaseShunt.system` (`jitterColor`) |
| Reactor glow, indicator, overload arcs, vent/death key selection | `src/shit/slb/hullmods/SHIT_SLB_Reactor.java` color constants |
| Phase Drive spark and glow colors | `src/shit/slb/shipsystems/SHIT_SLB_PhaseStats.java` |
| Phase Shunt beam and spark colors | `src/shit/slb/shipsystems/SHIT_SLB_PhaseShuntStats.java` |
| Cannon shot arcs, flash, distortion colors | `src/shit/slb/weapons/SHIT_SLB_CannonOnFireEffect.java` |
| Projectile fringe, core, glow colors | `data/weapons/proj/SHIT_SLB_Cannon_shot*.proj` (`fringeColor`, `coreColor`, `glowColor`) |
| Muzzle flash and glow color | `data/weapons/SHIT_SLB_Cannon*.wpn` (`muzzleFlashSpec.particleColor`, `glowColor`) |

If the style key in `.ship` does not match a key in both style JSON files, the colors and engine glow fall back and the look does not apply.

### Hardcoded hull check `baseHullId.startsWith("swp_excelsior")`

SWP's `SWP_ExcelsiorReactor` activates only when `ship.getHullSpec().getBaseHullId().startsWith("swp_excelsior")` (or `swp_boss_excelsior`). Left unchanged in `SHIT_SLB_Reactor`, the reactor logic never runs on the Starlight Bunny. The guard must use the base hull id, because a later skin of the clone should still get the behavior: `startsWith("SHIT_SLB")`. Do not keep the SWP prefixes as an "or" branch unless the class is meant to run on SWP hulls too; a partial replacement lets the cloned reactor also affect the original Excelsior. Rename the internal data keys at the same time.

### Indicator sprite category and name

The reactor registers a custom combat indicator sprite through `getSprite("shit_indicators", "shit_slb_indicator")`. The first argument is a category in `data/config/settings.json` under `graphics`, and the second is a key inside that category. Leaving SWP's `getSprite("swp_indicators", "swp_excelsiorindicator")` either draws SWP's sprite or fails if that category or key is absent in the loaded mods. The clone adds its own block:

```json
"graphics":{
    "shit_indicators":{
        "shit_slb_indicator":"graphics/ui/icons/64x_circle.png"
    }
}
```

The sprite path must exist in SHIT or core game, and the category and key in `settings.json` must match the two strings in the Java call exactly.

### Auxglow weapon id

SWP's Excelsior has a decorative built-in weapon `WS0004` with id `swp_excelsior_auxglow`, and `SWP_ExcelsiorReactor` looks for `weapon.getId().contentEquals("swp_excelsior_auxglow")` to animate and fade that sprite with flux. The Starlight Bunny has only `WS0001`, `WS0002`, and `WS0003`, so there is no auxglow weapon on the clone. Copying the lookup unchanged leaves a stale SWP id in SHIT code, and if any SWP-style decorative weapon exists on the ship it would drive the wrong sprite. The `attachedWeapon`/`weapon.getId()` behavior from the clone's own gun is separate and stays. The fix is to remove `WS0004` from `builtInWeapons` and `weaponSlots` and drop or replace the SWP auxglow block in `SHIT_SLB_Reactor`.

### Projectile guard prefix `swp_excelsiorcannon_shot`

In `SWP_ExcelsiorReactor`, `SWP_PhaseShuntDriveStats`, and `SWP_PhaseShuntDriveAI`, friendly shots from the ship's own flux cannon are recognized by `proj.getProjectileSpecId().startsWith("swp_excelsiorcannon_shot")`. Left as SWP's prefix, every `SHIT_SLB_Cannon_shot*` shot is ignored: the reactor's shot-driven glow and flux logic and the Phase Shunt's projectile handling stop reacting to the clone's own cannon. Replace every guard with `startsWith("SHIT_SLB_Cannon_shot")`. Every clone projectile id, including the tier projectiles `SHIT_SLB_Cannon_shot_0/4/12/24/40/60` and the dummy `SHIT_SLB_Cannon_shot`, must start with that exact prefix.

### Weapon guard prefix `swp_excelsiorcannon`

In `SWP_PhaseShuntDriveAI`, the ship's own cannon is found with `shipWeapon.getId().startsWith("swp_excelsiorcannon")`, and the spawned tier weapon ids use the same prefix. Left unchanged, the AI never recognizes `SHIT_SLB_Cannon` as the clone's main gun and mishandles the Phase Shunt (it treats the built-in gun as a different weapon). Replace the guard with `startsWith("SHIT_SLB_Cannon")`. Keep the base weapon id and all tier ids (`SHIT_SLB_Cannon_0`, `_4`, `_12`, `_24`, `_40`, `_60`) under that prefix so the guard and the spawned shots agree.

### Hardcoded sound keys in OnFireEffect, Reactor, and system scripts

Sound keys are strings in Java and JSON, not data references the game can rewrite for you:

- `SHIT_SLB_CannonOnFireEffect` plays one of six `SHIT_SLB_Cannon_Fire_0/4/12/24/40/60` keys per flux tier. Keeping the SWP fire keys means the new cannon sounds never play.
- `SHIT_SLB_Reactor` plays `swp_excelsior_boom4`, `_boom3`, `_boom2`, `_boom1`, and `swp_excelsior_vent`. These are deliberate SWP-library keys, supplied by SWP's `sounds.json` while SWP is enabled. If you want SHIT-owned death or vent sounds, add SHIT keys and change these calls; otherwise leave them and keep the SWP dependency.
- `SHIT_SLB_PhaseStats`, `SHIT_SLB_PhaseShuntStats`, and the `.system` files name the phase drive and phase shunt sounds (`SHIT_SLB_PhaseShunt_impact` in `SHIT_SLB_PhaseShuntStats`; `useSound`, `deactivateSound`, and `outOfUsesSound` in the system JSON: `SHIT_SLB_phase_activate`, `SHIT_SLB_phase_deactivate`, `SHIT_SLB_phase_collision`, `SHIT_SLB_PhaseShunt_activate`). Hull style also names `fluxLoopSet: SHIT_SLB_vent_loop` and `ventFluxSet: SHIT_SLB_vent_start`.

Before compiling, grep all copied sources and system files for `playSound`, `useSound`, `deactivateSound`, `outOfUsesSound`, and `Sound`. Every key must exist either in SHIT's `data/config/sounds.json` or, by design with the dependency enabled, in SWP's `data/config/sounds.json`.

### SWP sound keys versus SHIT sound file paths

These are two different lookups:

- Calling `playSound("swp_excelsior_vent", ...)` from Java works while SWP is enabled because SWP's own `sounds.json` maps that key to SWP's file. That is why the cloned reactor and hull style can keep `swp_excelsior_boom*`, `swp_excelsior_vent`, and SWP engine sound set keys.
- Writing a key in **SHIT's** `data/config/sounds.json` with a path such as `sounds/swp/...` does not work. Entries in SHIT's `sounds.json` resolve files from the SHIT mod folder and core game data, not from SWP's folder. Point SHIT keys at files that actually exist in SHIT (`sounds/SHIT/fx/SHIT_Systems/...`, `sounds/SHIT/fx/SHIT_Weapons/...`) or core (`sounds/sfx_systems/...`). For example, the phase cloak keys point at core files `sounds/sfx_systems/phase_cloak_activate.ogg`, `phase_cloak_deactivate.ogg`, and `phase_cloak_collision.ogg` under `$GAME_ROOT/sounds/`.
- Vent loop and vent start entries are sound sets with a hull-size map (`FIGHTER`, `FRIGATE`, `DESTROYER`, `CRUISER`, `CAPITAL_SHIP`, plus `SHIT_SLB`). A plain file list without the hull-size map fails the lookup for the ship's hull size.

Verify every file path in SHIT's `sounds.json` exists relative to `$MOD` or `$GAME_ROOT`.

### Core lacks SWP files

Core game data (`/Users/van/Downloads/Starsector.app/Contents/Resources/Java`) has no `graphics/swp/...`, `sounds/swp/...`, or SWP scripts. SWP's sprites, sounds, and data live only in `/Users/van/Downloads/Ship and Weapon Pack` and its jar. Any SWP asset the clone needs under a SHIT id (engine glow/flame copies, cannon turret and glow sprites) must be copied into SHIT under `graphics/SHIT/...` and referenced by that SHIT path. Do not leave `graphics/swp/...` paths in SHIT `.ship`, `.wpn`, style, or `.proj` files.

### SWP.jar contains Java sources

`SWP.jar` holds 130 `.java` entries next to 216 `.class` entries. Putting `SWP.jar` directly on the javac classpath makes javac find and compile SWP's sources, which fail on missing MagicLib, LunaLib, and XStream classes. Fix: extract only `*.class` entries into a temp directory and put that directory on the classpath, never `SWP.jar`. The extraction output is 216 classes for SWP 1.17.0. Do not put extracted SWP classes into `SHIT.jar`.

### JSON with comments and trailing commas, and CSV trailing commas

Several shipped files are not strict JSON and fail `json.load`:

- `mod_info.json` has `#` comments and a trailing comma.
- `data/config/settings.json` has trailing commas after entries.
- `data/config/sounds.json` has `#` comment lines and trailing commas inside arrays and objects.
- `.ship`, `.wpn`, `.proj`, `.system`, and `.variant` files are plain strict JSON.

The game tolerates the comments and trailing commas in the config files. A validator must strip comments and trailing commas before parsing those files, or it will report false syntax errors. When adding keys, insert them next to the existing entries and do not reformat or strip the whole file. For new standalone configs, write strict JSON.

CSV files have fixed column counts with meaningful trailing empty cells. `descriptions.csv` has a 10-column header with trailing blank columns, `ship_data.csv` has 54 columns, `weapon_data.csv` has 41, `hull_mods.csv` has 20, and `ship_systems.csv` has 28. Dropping trailing commas or splitting naively shifts columns and row counts. Parse and write with Python `csv`, and keep each row at the header's column count. The temp mission list also depends on its trailing commas:

```text
mission,
slb_test,
```

### Old SHIT CSV headers

SHIT's files predate some 0.98 columns and do not match SWP's headers or column order:

- `data/hulls/ship_data.csv`: 54-column header. Map values by column name; do not paste a wider modern row.
- `data/weapons/weapon_data.csv`: 41-column header and **no `number` column**. Do not invent a `number` value in the row; the id is the key. Create rows for base and all tier weapon ids by mapping the matching SWP rows through column names, since SWP's column order differs.
- `data/shipsystems/ship_systems.csv`: originally a 24-column header and had to be upgraded to the 28-column 0.98 header so the Phase Drive row could set `isPhaseCloak` to `TRUE`. When changing headers, rewrite existing rows by column name so old values do not shift. Keep rows at 28 fields.
- `data/hullmods/hull_mods.csv`: 20 columns and is the live hullmod file. The similarly named `data/config/hull_mods.csv` is an unused template sample; editing it has no effect.

After any CSV edit, count fields for every row with `csv.reader` and compare against the header length.

### Multiline CSV fields

Hullmod descriptions copied from SWP contain embedded newlines inside quoted cells. `line.split(",")`, counting lines, or editing fields with line-based regex breaks the record and shifts the columns. Use `csv.reader` / `csv.DictReader` to parse and `csv.writer` to append rows; the writer quotes embedded newlines and commas correctly. A full-file line count will be larger than the record count because of these cells, which is expected.

### Tier `.wpn` files are required, not just tier `.proj` files

`SHIT_SLB_CannonOnFireEffect` spawns higher tiers with the weapon id as an argument, for example `engine.spawnProjectile(ship, projectile.getWeapon(), "SHIT_SLB_Cannon_60", ...)` for `_60`, `_40`, `_24`, `_12`, `_4`, and `_0`. The engine resolves both that weapon spec and its projectile spec. If tier projectile files exist but tier `.wpn` files or `weapon_data.csv` rows are missing, the high-flux cannon shots fail or log missing spec errors. Create the base `SHIT_SLB_Cannon.wpn` (which uses the dummy `SHIT_SLB_Cannon_shot.proj` with `onFireEffect: shit.slb.weapons.SHIT_SLB_CannonOnFireEffect`), the matching dummy `.proj`, and for each tier `_0`, `_4`, `_12`, `_24`, `_40`, `_60` a `.wpn`, a `.proj`, and a `weapon_data.csv` row. Tier weapons keep empty sprites and are not shown as normal market weapons; the base weapon row stays in the codex. Keep all tier weapon and projectile ids under the `SHIT_SLB_Cannon` / `SHIT_SLB_Cannon_shot` prefixes so the copied guards match them.

### Script class names and ids must match exactly

Hullmod ids in `hull_mods.csv`, system ids in `ship_systems.csv`, and built-in mod ids in `.ship` must match the ids named in the cloned `.ship`, `.system`, and Java packages. `statsScript` and `aiScript` in `.system` files and the `script` column in `hull_mods.csv` must name the compiled classes exactly (for example `shit.slb.shipsystems.SHIT_SLB_PhaseStats`). A typo causes the game to silently skip the hullmod or ship system with no compile error. Search for the old SWP class and id strings in every data file after cloning.

## Build, jar, and packaging

### `bin/javac` is not executable

Use the bundled Java binary to run the compiler module: `"$JAVA" -m jdk.compiler/com.sun.tools.javac.Main ...`. Calling `Contents/Home/bin/javac` directly fails with a permission error.

### Wildcard classpath did not resolve API jars

In this environment `-cp "$GAME_ROOT/*"` compiled nothing, with hundreds of `package com.fs.starfarer.api does not exist` errors. Listing the API jars explicitly (`starfarer.api.jar`, `starfarer_obf.jar`, `fs.common_obf.jar`, `fs.sound_obf.jar`, `lwjgl.jar`, `lwjgl_util.jar`, `json.jar`, `log4j-1.2.9.jar`, and the remaining jars in the command from [build-and-test.md](build-and-test.md)) compiled with exit 0. Use the explicit list shown there.

### jar must include SHITPlugin

`mod_info.json` names `"modPlugin": "author.modname.SHITPlugin"`. A jar built only from the new `shit/slb/**` classes drops `author/modname/SHITPlugin.class` and breaks SHIT loading. Always compile the whole `src/` tree including `src/author/modname/SHITPlugin.java` and package every `.class` in the fresh output directory. Confirm with `unzip -l jars/SHIT.jar` that `author/modname/SHITPlugin.class` is present. Do not package GraphicsLib stubs or extracted SWP classes into the jar; they belong on the compile classpath only.

### Old SHIP_Plugin references

The repo started from a template where an old plugin name `SHIP_Plugin` / `SHIPPlugin` appears in stale notes and IDE artifacts. The live plugin is `author.modname.SHITPlugin` in `src/author/modname/SHITPlugin.java`, and `mod_info.json` points at it. Do not recreate, rename to, or reference the old plugin name in configs, jars, or launch notes.

## Runtime test

### Stripped-down direct java launch fails

Launching the game with a hand-built `java` command failed with `ClassFormatError: Illegal method name "do.new"` and missing `--add-opens` errors. Copy `/Users/van/Downloads/Starsector.app/Contents/MacOS/starsector_mac.sh` and keep all of its flags (`-noverify`, the `--add-opens` and `--add-exports` list, classpath, and main class), changing only `DIR` and the four `paths.*` temp directories as shown in [build-and-test.md](build-and-test.md).

### Test GraphicsLib version and shader options

SWP 1.17.0 requires GraphicsLib version `1.12.4` under mod id `shaderLib`. The source archive's `mod_info.json` reports an older version, and without a bump the launcher treats SWP's dependency as unmet and disables mods. The temp GraphicsLib mod needs `"version": "1.12.4"` in `mod_info.json`, a `jars/Graphics.jar` listed in `"jars"`, and `GRAPHICS_OPTIONS.ini` at its root; a missing options file produced a shader settings error. The prepared copy under `$OPENCODE_TMP/slb_game_test/mods/GraphicsLib` already has these fixes.

### Invalid enemy variant in the test mission

The supplied test mission template called `api.addToFleet(FleetSide.ENEMY, "hammerhead_Standard", FleetMemberType.SHIP, false)`. Core 0.98 has no `hammerhead_Standard.variant`; it has `hammerhead_Balanced.variant`, `hammerhead_Elite.variant`, `hammerhead_Support.variant`, and others. In the completed Starlight Bunny test, `stdout.log` recorded `java.lang.RuntimeException: [hammerhead_Standard] is not a valid ship variant id` from `data.missions.slb_test.MissionDefinition.defineMission` (three times). `lasher_Standard` is a valid variant. Change the hammerhead line to `hammerhead_Balanced` before compiling the mission.

### Mission script exceptions may only show in stdout.log

The mission `RuntimeException` above appeared in `$T/stdout.log` and did not appear as an `ERROR` line in `$T/logs/starsector.log`. Checking only `starsector.log` misses mission script failures. Grep both files for `Exception`, `ERROR`, and the hull id. The two `ShipHullSpreadsheetLoader` errors about `flare` and `module_hightech_decor` not found in `ship_data.csv` appeared in the successful run and are baseline noise, but still list them when reporting.

### Temp mission pollution

Test-only files (`data/missions/slb_test/`, `data/missions/mission_list.csv`, and the appended `MissionDefinition.class` in the jar) must never be written into the real mod. If they leak, every player sees the test mission and the real jar no longer matches the source tree. Always copy SHIT to `$T/mods` after rebuilding the real jar, append the mission class only to the temp jar, and check before finishing:

```bash
unzip -l "$MOD/jars/SHIT.jar" | grep -i MissionDefinition || echo "real jar clean"
find "$MOD" -path '*missions*' | head
```

The real mod has no `data/missions` folder.

### No false verification claims

Passing `javac`, listing `SHITPlugin.class` in the jar, or printing `VALIDATION OK` does not mean the game ran. Logs showing `Found mod: SHIT` and `Loading mission [slb_test]` prove mod discovery and mission registration, not that the sprite lines up, the phase colors look right, the engine burn is blue, or the cannon sounds play. Only report visual, audio, and feel behavior after observing it in a real run or when the user confirms it. If the game cannot launch or dependencies cannot be assembled, say the in-game test was not completed and list what was verified instead. Check both `$T/logs/starsector.log` and `$T/stdout.log`, and stop the game only when the user is done or asks you to.
