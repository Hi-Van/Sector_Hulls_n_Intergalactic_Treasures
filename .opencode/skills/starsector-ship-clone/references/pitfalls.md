# Pitfalls

Concrete failures and traps seen in the Starlight Bunny job. Each entry says what goes wrong and what to do instead.

## Clone structure

- **Making only a `.skin` file.** A skin keeps the template hull ID. It cannot own a new variant, systems, weapons, sounds, or stats row, and it is not a separate ship. Create a new `.ship`, new hull ID, new `ship_data.csv` row, variant, styles, and scripts.
- **Editing the template mod.** Do not edit SWP files, core game files, or `Starsector.app`. Copy only the needed data and scripts into SHIT under SHIT-owned IDs, and keep SWP as a dependency.
- **Copying all of SWP into SHIT.** Keep helper classes (`SWP_Util`, `SWP_Multi`, `SWP_AnamorphicFlare`, `SWP_BlockedHullmodDisplayScript`, `SWP_Trails`) and SWP sound keys as dependency calls. Copy only classes whose colors, IDs, guards, or sound keys change.
- **Forgetting the dependency declaration.** If the clone uses SWP helpers or SWP sound keys, `mod_info.json` must declare `swp`. SWP's own dependencies (`lw_lazylib`, `shaderLib`) must be in the test game. Core has no SWP files.
- **Testing with SWP disabled.** An SWP-dependent clone fails or loses helpers and sounds with SWP off. The test `enabled_mods.json` must contain `lw_lazylib`, `SHIT`, `swp`, `shaderLib`.

## Colors and visuals

- **Changing colors in `.skin` or only in JSON.** Visual colors live in `data/config/hull_styles.json`, `data/config/engine_styles.json`, the `.system` files (`effectColor1`, `effectColor2`, `engineGlowColor`, `jitterColor`), and Java color constants (`new Color(...)` in Reactor, PhaseStats, PhaseShuntStats, OnFireEffect). Change every place that controls the effect; changing one file leaves the rest at template colors.
- **Leaving stale sprite paths.** New hull sprite, `_glow1.png`, `_glow2.png`, weapon sprites, engine glow and flame must exist under `graphics/SHIT/...` or core. Do not leave `swp_*` paths for new visuals unless you intend to rely on SWP files and SWP is declared.
- **Wrong phase glow suffixes.** The `.system` file uses `phaseHighlight: "_glow1"` and `phaseDiffuse: "_glow2"`. The hull sprite base needs matching `_glow1.png` and `_glow2.png` files next to it.

## Hardcoded IDs in copied Java

- **Stale hull base-ID guard.** The Reactor clone checked `ship.getHullSpec().getBaseHullId().startsWith("swp_excelsior")`. It must check the new hull prefix (`SHIT_SLB`), or the logic never runs on the clone. Removing the check entirely is also wrong because the hullmod should not affect unrelated hulls.
- **Indicator sprite key.** `Global.getSettings().getSprite("shit_indicators", "shit_slb_indicator")` must match the category and key in `data/config/settings.json`, and that path must resolve to a real image in SHIT or core. A mismatch leaves the indicator blank or errors.
- **Auxglow weapon ID.** The template Reactor looks for `weapon.getId().contentEquals("swp_excelsior_auxglow")`. The Starlight Bunny hull removed the decorative `WS0004` slot. Leaving the auxglow lookup pointing at a non-existent template weapon is a latent bug; delete or adapt that block.
- **Stale projectile prefix guard.** The stats, AI, and Reactor scripts check `proj.getProjectileSpecId().startsWith("swp_excelsiorcannon_shot")`. Every own projectile ID must share the new prefix (`SHIT_SLB_Cannon_shot...`) and every guard must test the new prefix. A stale prefix makes the cannon feed its own shots into the ship's flux logic or skips friendly shots.
- **Stale weapon prefix guard.** The Phase Shunt AI checks `shipWeapon.getId().startsWith("swp_excelsiorcannon")`. Change it to the new weapon prefix (`SHIT_SLB_Cannon`) so tier weapons are recognized.
- **Sound IDs in Java.** `OnFireEffect` plays sound keys for each tier. Point them at new keys (`SHIT_SLB_Cannon_Fire_60` and so on) and add those keys to `data/config/sounds.json`. Stale SWP sound keys either play the wrong sound or fail silently. SWP sound keys you intentionally keep, such as `swp_excelsior_boom1` and `swp_excelsior_vent`, are fine only because SWP is a declared dependency.
- **Data keys colliding.** Custom data keys (`DATA_KEY`, `DATA_KEY2`, `DATA_KEY3`, custom-data map keys) should carry the new hull prefix so two clones or the template cannot share state.

## Sounds and JSON config

- **Pointing SHIT `sounds.json` at `sounds/swp/...`.** A mod's `sounds.json` paths must resolve within that mod or core. Use existing SHIT files (`sounds/SHIT/...`) or core files (`sounds/sfx_systems/...`). If you want an SWP sound, call the SWP sound key in code and let SWP's `sounds.json` supply it.
- **Inventing audio.** Do not synthesize or download new audio. Use existing SHIT or SWP files and adjust pitch and volume.
- **Editing JSON as strict JSON.** Mod and core configs use JSONC: `#` comments, `//` comments, trailing commas, and sometimes bare enum values (`ROUGH`, `PROJECTILE_FF`) or numeric suffixes (`0.5f`, `1f`). The core `settings.json` even has a stray `;` and `.5` float. Parse with a JSONC-aware loader. Keep comments intact when editing hand-written files such as `mod_info.json` and `sounds.json`.
- **Hull style sound sets missing.** Keys listed in a hull style (`engineLoopSet`, `engineAccelerateSet`, `empLoopSet`, `fluxLoopSet`, `ventFluxSet`, `shieldBurnoutSet`, `shieldLowerSet`, `shieldRaiseSet`, `explosionShipSet`) must exist in merged `sounds.json` from core, dependencies, or SHIT. `fluxLoopSet` and `ventFluxSet` keys must have sound-set shape with a `sounds` list and hull-size entries, not a flat list.
- **Settings JSON shape.** In `data/config/settings.json`, `graphics` maps category to key to image path, for example `shit_indicators.shit_slb_indicator`. Use an existing image path such as core `graphics/ui/icons/64x_circle.png`.
- **Style key typos.** `.ship.style` must exist in merged `hull_styles.json`; each `engineSlots[].style` must exist in merged `engine_styles.json`. SHIT files add only own keys; do not replace core style files.

## CSV headers and quirks

- **Assuming one header format.** SHIT uses older, narrower headers than SWP and core:
  - `data/hulls/ship_data.csv`: SHIT has 54 columns; SWP has 59. Do not add columns. Map template values by header name and keep the existing header.
  - `data/weapons/weapon_data.csv`: SHIT has 41 columns and no `number` column; SWP has 49 columns including `number`. Map by header name, do not add a `number` column to SHIT.
  - `data/shipsystems/ship_systems.csv`: SHIT was upgraded from 24 to 28 columns to add `isPhaseCloak`. Keep the 28-column header and the mapped `Temporal Shift,M_Drive` row. A phase defense row needs `isPhaseCloak` `TRUE`.
  - `data/hullmods/hull_mods.csv`: 20 columns in SHIT, with `script` as a fully qualified class name. `data/config/hull_mods.csv` is just a template example; do not use it for new rows.
  - `data/strings/descriptions.csv`: SHIT header has 10 columns (`id,type,text1,text2,text3,text4,notes,,,`), SWP has 8. Existing text contains quoted commas, doubled quotes, and multiline cells.
- **Splitting CSV by hand.** Use Python's `csv` module with `newline=""` and write rows with `csv.writer`. Never split on commas; never join and rewrite the whole file from stripped lines. Preserve existing rows, blank lines, and quoting. Append target rows and verify the row field count equals the header field count.

## Weapons and tiers

- **Missing tier `.wpn` rows.** `spawnProjectile` receives a weapon ID (`SHIT_SLB_Cannon_60`). The game needs that ID to exist as a `.wpn` spec and a `weapon_data.csv` row. Every tier the effect spawns needs its own `.wpn`, matching `.proj`, and `weapon_data.csv` row, or the cannon fails to spawn tiers at runtime.
- **Mismatched `projectileSpecId`.** Each `.wpn` must point to a `.proj` whose `id` matches. The dummy base `.proj` carries `onFireEffect`; tier `.proj` files carry the colored projectile visuals.
- **Wrong prefix between guards and tiers.** The Reactor and Phase Shunt scripts count own projectiles by prefix. Base and tier projectile IDs must all start with the same prefix (`SHIT_SLB_Cannon_shot`) and all own weapon IDs with the weapon prefix (`SHIT_SLB_Cannon`).

## Build and jar

- **Calling the bundled `javac` binary.** It is not executable. Use `/Users/van/Downloads/Starsector.app/Contents/Home/bin/java -m jdk.compiler/com.sun.tools.javac.Main`.
- **Using `-cp "$API/*"`.** With `java -m jdk.compiler`, the wildcard did not expand and compile failed with missing `com.fs.starfarer.api`. Build an explicit colon-separated jar list with `find "$API" -maxdepth 1 -name '*.jar' | sort | paste -sd: -`.
- **Putting SWP.jar itself on the javac classpath.** SWP.jar contains `.java` sources next to `.class` files. Extract only `.class` entries to a temp folder and put that folder on the classpath.
- **Missing GraphicsLib/LazyLib classes.** Compilation imports `org.dark.shaders.*` and `org.lazywizard.lazylib.*`. Put LazyLib's `LazyLib.jar` and GraphicsLib's `Graphics.jar` (or compiled GraphicsLib classes) on the compile classpath. For the game test, use the real GraphicsLib mod folder, not compile stubs.
- **Dropping `SHITPlugin` from the jar.** `mod_info.json` names `author.modname.SHITPlugin` as `modPlugin`. Compile all `src/**/*.java`, pack every `.class` (including inner classes) from the temp output into `jars/SHIT.jar`, and verify `author/modname/SHITPlugin.class` is present. A jar without it breaks mod loading.

## Test mission and reporting

- **Leaving test files in the real mod.** Test mission files, `mission_list.csv`, test mission classes in `SHIT.jar`, and `enabled_mods.json` belong only in the temp copy. Never add them to `/Users/van/Projects/Sector_Hulls_n_Intergalactic_Treasures/`.
- **Launching with a stripped-down java command.** It fails with `ClassFormatError` or `add-opens` errors. Copy `starsector_mac.sh`, set `DIR` to the app's `Contents/MacOS`, point saves, screenshots, mods, and logs at temp folders, and launch that copy.
- **Launcher tabs and focus.** The copied script opens the Starsector launcher. It needs GUI clicks (Starsector tab, play, mission select) and window focus. This is flaky to automate; if you cannot get into refit or combat, stop and report static results only.
- **Calling a log line gameplay proof.** `Loading mission [slb_test]` and mod-found lines prove load only. They do not prove visuals, sounds, or feel. Report visual or sound verification only after actually observing it in game or after user confirmation.
- **Overstating results.** Report exact evidence: compile exit status, jar entries, validator output line, and what the game test did or did not show. If launch failed or was skipped, say so.
- **Hiding existing warnings.** The validator prints a warning for the pre-existing duplicate `SHIT_Empyrean_Glow` id between `data/weapons/SHIT_Empyrean_Glow.wpn` and `data/weapons/SHIT_SLB_Glow.wpn`. It is unrelated to Starlight Bunny; report it as a warning, do not edit unrelated weapons unless asked.
