# Starlight Bunny Implementation Plan

> **For agentic workers:** Follow the steps in order using checkboxes. This plan is executed in place — the mod folder is not a git repository, so skip commit steps.

**Goal:** Add the SWP-dependent Starlight Bunny (`SHIT_SLB`) clone of the Excelsior to SHIT with independent hull/systems/hullmods, green phase/glow visuals, blue engine burn, preserved vent palette, custom Hypershunt Cannon sounds from existing SHIT assets, and the Prototype-style AMSRM default fit.

**Architecture:** Clone SWP's Excelsior data/configs/scripts under `SHIT_SLB` identifiers; keep SWP as a required dependency for shared behavior helpers (`SWP_Util`, `SWP_Multi`, SWP sounds). All SHIT-owned scripts live in package `shit.slb.*` and compile into `jars/SHIT.jar`. No SWP file is edited.

**Tech Stack:** Starsector 0.98.5a-RC10 JSON/CSV/projectile/weapon configs, Java 17 bundled JDK invoked via `Contents/Home/bin/java -m jdk.compiler/com.sun.tools.javac.Main`, Python 3.13 for static validation and image generation.

**Spec:** `docs/superpowers/specs/2026-12-24-starlight-bunny-design.md`

## Global Constraints

- Required dependency: `swp` (Ship/Weapon Pack) version `1.17.0` in `mod_info.json`; SWP itself requires LazyLib and GraphicsLib.
- Keep all numbers from Excelsior unchanged except geometry fitting the 102x107 sprite and visual IDs.
- Existing SHIT files use older CSV headers (54-col `ship_data.csv`, 24-col `ship_systems.csv`). Preserve existing rows; upgrade `ship_systems.csv` header to the 0.98 columns only so `isPhaseCloak` can be expressed.
- No new audio synthesis; use existing files under `sounds/SHIT/fx/` and core paths only.
- Copy reference sources from extracted SWP archive at `/private/var/folders/fm/sj61zh190dd58d1765x2ff880000gn/T/opencode/swp_ref/Ship and Weapon Pack/` for authoring; never modify that extraction or SWP in the user's install.
- Bundled JDK: `/Users/van/Downloads/Starsector.app/Contents/Home/bin/java`; game classpath root `/Users/van/Downloads/Starsector.app/Contents/Resources/Java`; LazyLib jar prepared at `/private/var/folders/fm/sj61zh190dd58d1765x2ff880000gn/T/opencode/deps/lazylib/LazyLib/jars/LazyLib.jar`; SWP jar at `/private/var/folders/fm/sj61zh190dd58d1765x2ff880000gn/T/opencode/swp_ref/Ship and Weapon Pack/jars/SWP.jar`.

## Review Focus

- Hullmod/system class names in `.ship`, `ship_data.csv`, `.system`, `hull_mods.csv`, `ship_systems.csv` must match exactly or the game silently misses scripts/hullmods.
- All own projectile IDs must start with `SHIT_SLB_Cannon_shot` and all own weapon IDs with `SHIT_SLB_Cannon`; the cloned phase shunt/reactor guards rely on these prefixes.
- `SHIT_SLB_PhaseDrive` and `SHIT_SLB_PhaseShunt` must appear in `data/shipsystems/ship_systems.csv` with exactly the namespaced ids; phase drive row needs `isPhaseCloak` TRUE.
- Every path referenced by `.ship`, `.wpn`, `.proj`, `.system`, styles, sounds and settings must exist under the SHIT mod or Starsector core; do not leave `swp_*` sprite paths for new visuals.
- `jars/SHIT.jar` must contain both existing `author/modname/SHITPlugin.class` and all new `shit/slb/**` classes; missing `SHITPlugin` would break mod load.

---

### Task 1: Hull, stats, strings, variant, dependency

**Files:**
- Create: `data/hulls/SHIT_SLB.ship`
- Modify: `data/hulls/ship_data.csv`
- Modify: `data/strings/descriptions.csv`
- Create: `data/variants/SHIT_SLB/SHIT_SLB_Prototype.variant`
- Modify: `mod_info.json`

**Interfaces:**
- Produces hull id `SHIT_SLB`, system id `SHIT_SLB_PhaseShunt`, defense id `SHIT_SLB_PhaseDrive`, built-in mods `shit_slb_reactor`/`shit_slb_phasedrive`, built-in weapon `SHIT_SLB_Cannon`, variant `SHIT_SLB_Prototype`.

- [ ] **Step 1: Create `data/hulls/SHIT_SLB.ship`** by copying the extracted `swp_excelsior.ship` and applying exactly these value changes:
  - `hullName: "Starlight Bunny"`, `hullId: "SHIT_SLB"`, `spriteName: "graphics/SHIT/ships/starlightbunny/SHIT_SLB.png"`, `style: "SHIT_SLB"`, `width: 102`, `height: 107`, `center: [51, 54]`, `collisionRadius: 60`, `shieldCenter: [4, 0]`, `shieldRadius: 52.5`.
  - `builtInMods: ["shit_slb_reactor", "shit_slb_phasedrive", "high_maintenance", "phasefield", "delicate"]`.
  - `builtInWeapons: {"WS0001": "SHIT_SLB_Cannon"}` and remove `WS0004` from both `builtInWeapons` and `weaponSlots`.
  - Keep `WS0001` size MEDIUM, type BUILT_IN, mount HARDPOINT, arc 5, angle 0; set `locations: [19, 0]`.
  - Keep `WS0002`/`WS0003` exactly as in Excelsior (`SMALL`, `MISSILE`, `HARDPOINT`, arc 5, angle 0, locations `[9.5, 23]` and `[9.5, -23]`).
  - Keep engine slots locations/lengths/widths/angles/contrail values exactly as Excelsior; set each `style: "SHIT_SLB"`.
  - Replace `bounds` with a simplified polygon traced from the alpha contour of `SHIT_SLB.png` converted to ship-local coords `x = center_y - pixel_y`, `y = center_x - pixel_x` (use center `[51,54]`, 20-40 points, counterclockwise or matching SWP convention).
- [ ] **Step 2: Add the `ship_data.csv` row** using the existing 54-column header. Values: `Starlight Bunny,SHIT_SLB,Superfrigate,Domain Culminum,SHIT_SLB_PhaseShunt,16,750,150,5000,625,50,35,,200,200,150,90,360,100,PHASE,SHIT_SLB_PhaseDrive,,,,0,-0.25,1,5,10,20,1,20,11,90000,10,40,120,0.25,20,20,,,,,,,,"rare_bp, no_autofit, req_military, no_dealer",,0,2,2,,506` (verify column positions, blank optional fields; use CSV parser, not blind split, if quoting differs).
- [ ] **Step 3: Add string rows to `data/strings/descriptions.csv`**: `SHIT_SLB,SHIP,...`, `SHIT_SLB_Cannon,WEAPON,...`, `SHIT_SLB_PhaseDrive,SHIP_SYSTEM,...`, `SHIT_SLB_PhaseShunt,SHIP_SYSTEM,...` with own concise Starlight Bunny/Excelsior-clone lore; keep 5 typed columns + trailing blanks matching existing rows.
- [ ] **Step 4: Create the Prototype variant** at `data/variants/SHIT_SLB/SHIT_SLB_Prototype.variant` with exact JSON: displayName `Prototype`, fluxCapacitors `10`, fluxVents `0`, goalVariant `true`, hullId `SHIT_SLB`, hullMods `fluxbreakers`,`autorepair`,`hardened_subsystems`, permaMods/sMods empty, variantId `SHIT_SLB_Prototype`, groups LINKED `WS0001:SHIT_SLB_Cannon` and ALTERNATING `WS0002:amsrm, WS0003:amsrm`.
- [ ] **Step 5: Update `mod_info.json`** to add an active dependency object `{"id":"swp","name":"Ship/Weapon Pack","version":"1.17.0"}` and keep existing `jars`/plugin fields.
- [ ] **Step 6: Validate** with Python: JSON-ish parse of `.ship`/variant/mod_info, find row in ship_data for `SHIT_SLB` with 54 fields, strings present, `mod_info` has `swp`. Expected: exit 0, all four IDs found.

### Task 2: Visual configs, textures, sounds for hull

**Files:**
- Create: `data/config/engine_styles.json`, `data/config/hull_styles.json`
- Modify: `data/config/settings.json`, `data/config/sounds.json`
- Create: `graphics/SHIT/fx/SHIT_SLB_engineglow.png`, `graphics/SHIT/fx/SHIT_SLB_engineflame.png` (copied from SWP fx)
- Create: `data/hullmods/hull_mods.csv`
- Modify: `data/shipsystems/ship_systems.csv`, `data/shipsystems/SHIT_SLB_PhaseDrive.system`, `data/shipsystems/SHIT_SLB_PhaseShunt.system` (create later tasks for scripts, but config files can be created here or Task 3)

**Interfaces:**
- Produces style keys `SHIT_SLB` in both style files; settings sprite `shit_indicators/shit_slb_indicator`; sound keys `SHIT_SLB_vent_loop`, `SHIT_SLB_vent_start`, `SHIT_SLB_phase_activate`, `SHIT_SLB_phase_deactivate`, `SHIT_SLB_phase_collision`, `SHIT_SLB_PhaseShunt_activate`, `SHIT_SLB_PhaseShunt_impact`; hullmod IDs `shit_slb_reactor`, `shit_slb_phasedrive`.

- [ ] **Step 1: Copy SWP `swp_exengineglow.png` + `swp_exengineflame.png`** to the two SHIT fx paths above (byte-identical copies).
- [ ] **Step 2: Add `data/config/engine_styles.json`** with key `SHIT_SLB`: clone `SWP_EXCELSIOR` values, change `glowSprite`/`glowOutline` to the new SHIT paths, set `engineColor: [90,170,255,255]`, `contrailColor: [90,170,255,25]`, campaign contrail color blue; keep all mults/type `GLOW`.
- [ ] **Step 3: Add `data/config/hull_styles.json`** with key `SHIT_SLB`: clone `EXCELSIOR` values; set green for `hyperspaceJitterColor`, `baseCampaignExplosionColor`, `baseCombatExplosionColor`, `combatExplosionNonFlashColorOverride`, `fighterRepairFlickerColor`, `fighterChipIconColor`, `weaponDisabledExplosionColor`, `shieldInnerColor` (e.g. `[120,255,170,200]`, `[100,255,160,255]`, `[90,220,150,255]`, `[100,255,160,75]`); keep `fluxVentCoreColor [255,100,175,255]`, `fluxVentFringeColor [225,0,200,255]`, vent texture, damage decals and slot covers identical; keep engine/emp/shield/explosion sound set keys from EXCELSIOR; set `fluxLoopSet: "SHIT_SLB_vent_loop"`, `ventFluxSet: "SHIT_SLB_vent_start"`.
- [ ] **Step 4: Update `data/config/settings.json`** `graphics` block: add `"shit_indicators": {"shit_slb_indicator": "graphics/ui/icons/64x_circle.png"}`; keep existing trail entry.
- [ ] **Step 5: Extend `data/config/sounds.json`**: add the four phase drive entries (`sounds/sfx_systems/phase_cloak_activate.ogg` / `_deactivate.ogg` / `_collision.ogg` pitch 1.25), two vent entries pointing at `sounds/SHIT/fx/SHIT_Systems/excelsior_vent_loop.ogg` / `excelsior_vent_start.ogg` with sound-set shape for FRIGATE and SHIT_SLB (copy SWP hull-size map shape), phase shunt activate using `sounds/SHIT/fx/SHIT_Systems/temporal_shift.ogg` (pitch ~0.95-1.05, vol ~0.8-0.9), and phase shunt impact using `sounds/SHIT/fx/SHIT_Systems/excelsior_vent_start.ogg` pitched 1.15 vol 0.8 (or another SHIT-owned file in that folder). Do not reference non-existent files.
- [ ] **Step 6: Create `data/hullmods/hull_mods.csv`** with exact 20-column header from SWP `hullmods/hull_mods.csv`; add entries:
  - `Starlight Reactor,shit_slb_reactor,,,,codex_require_related,,,,TRUE,,0,0,0,0,shit.slb.hullmods.SHIT_SLB_Reactor,<desc with %s placeholders>`
  - `Starlight Phase Drive,shit_slb_phasedrive,,,,codex_require_related,,,,TRUE,,0,0,0,0,shit.slb.hullmods.SHIT_SLB_PhaseDrive,<desc>` (use SWP `Experimental Reactor`/`Phase Drive` descriptions with multi-line quoted cell support if copying).
- [ ] **Step 7: Upgrade `data/shipsystems/ship_systems.csv`** to the 28-column 0.98 header; rewrite existing `Temporal Shift,M_Drive` row into the new column positions; append rows `Phase Shunt` id `SHIT_SLB_PhaseShunt` and `Phase Drive` id `SHIT_SLB_PhaseDrive` copied value-for-value from SWP `swp_phaseshuntdrive` / `swp_excelsiorphase` rows by column name, with icons kept.
- [ ] **Step 8: Validate**: strict JSON for new style/settings files after stripping comments if needed; CSV parse with exact column counts; ensure each sound file path exists relative to SHIT mod or core game; ensure images exist. Expected exit 0.

### Task 3: Clone systems, hullmods, and reactor Java

**Files:**
- Create: `src/shit/slb/hullmods/SHIT_SLB_PhaseDrive.java`
- Create: `src/shit/slb/hullmods/SHIT_SLB_Reactor.java`
- Create: `src/shit/slb/shipsystems/SHIT_SLB_PhaseStats.java`
- Create: `src/shit/slb/shipsystems/SHIT_SLB_PhaseShuntStats.java`
- Create: `src/shit/slb/shipsystems/ai/SHIT_SLB_PhaseShuntAI.java`
- Create: `data/shipsystems/SHIT_SLB_PhaseDrive.system`, `data/shipsystems/SHIT_SLB_PhaseShunt.system`
- Modify: `src/author/modname/SHITPlugin.java` only if compilation requires no change (leave it otherwise)

**Interfaces:**
- Produces classes used by system JSON: `shit.slb.shipsystems.SHIT_SLB_PhaseStats`, `shit.slb.shipsystems.SHIT_SLB_PhaseShuntStats`, `shit.slb.shipsystems.ai.SHIT_SLB_PhaseShuntAI`; by hullmod rows: `shit.slb.hullmods.SHIT_SLB_Reactor`, `shit.slb.hullmods.SHIT_SLB_PhaseDrive`.

- [ ] **Step 1: Copy `SWP_PhaseDrive.java` -> `SHIT_SLB_PhaseDrive.java`**: change package to `shit.slb.hullmods`, class name, and keep behavior identical (`PHASE_COOLDOWN_REDUCTION = 60f`, block `adaptive_coils`). Ensure no import of SWP class remains.
- [ ] **Step 2: Copy `SWP_ExcelsiorPhaseStats.java` -> `SHIT_SLB_PhaseStats.java`**: package `shit.slb.shipsystems`, class rename; `SPARK_COLOR = new Color(80,255,150)`, `GLOW_COLOR = new Color(20,200,100,75)`; keep `SWP_Util` import and all mechanics/time/repair numbers identical; status strings keep "Phase Drive".
- [ ] **Step 3: Copy `SWP_PhaseShuntDriveStats.java` -> `SHIT_SLB_PhaseShuntStats.java`**: package, class rename; `BASE_RANGE = 700f`; `COLOR1 = new Color(120,255,170,150)`, `COLOR2 = new Color(40,230,130)`, `COLOR3 = new Color(140,255,190)`; replace both `startsWith("swp_excelsiorcannon_shot")` with `startsWith("SHIT_SLB_Cannon_shot")`; change sound `playSound("swp_phaseshuntdrive_impact"` to `playSound("SHIT_SLB_PhaseShunt_impact"`; keep `SWP_AnamorphicFlare`/`SWP_Util` deps; keep all mechanics identical.
- [ ] **Step 4: Copy `SWP_PhaseShuntDriveAI.java` -> `SHIT_SLB_PhaseShuntAI.java`**: package `shit.slb.shipsystems.ai`, class rename; import/use `SHIT_SLB_PhaseShuntStats.BASE_RANGE`; replace projectile guard prefix `swp_excelsiorcannon_shot` with `SHIT_SLB_Cannon_shot`; replace weapon prefix `swp_excelsiorcannon` with `SHIT_SLB_Cannon`; keep AI logic identical.
- [ ] **Step 5: Copy `SWP_ExcelsiorReactor.java` -> `SHIT_SLB_Reactor.java`**: package `shit.slb.hullmods`, class rename; data keys rename with `SHIT_SLB`; `GLOW_COLOR_400 = new Color(0,100,50)`, `GLOW_COLOR_6000 = new Color(100,255,170)`; keep `VENT_COLOR_*` values unchanged; overload arcs colors changed to green pair `[120,255,170]`, `[80,240,140]`; indicator `INDICATOR_COLOR = new Color(80,255,150,255)`; indicator sprite call `getSprite("shit_indicators", "shit_slb_indicator")`; hull base-id check `startsWith("SHIT_SLB")` (remove swp checks); projectile guard prefix `SHIT_SLB_Cannon_shot`; remove or adapt auxglow block so it checks `SHIT_SLB_auxglow` (no such weapon will exist; prefer deleting the whole `glow` lookup/fade block and just keep status/weaponGlow behavior). Keep all sound keys `swp_excelsior_boom*`, `swp_excelsior_vent` (SWP dependency). Keep beam/EMP reductions, overload/vent logic and death arc behavior unchanged.
- [ ] **Step 6: Create `.system` files**:
  - `SHIT_SLB_PhaseDrive.system`: exact clone of `swp_excelsiorphase.system` with `id: "SHIT_SLB_PhaseDrive"`, `statsScript: "shit.slb.shipsystems.SHIT_SLB_PhaseStats"`, `effectColor1: [120,255,170,255]`, `effectColor2: [0,220,130,255]`, `engineGlowColor: [90,170,255,255]`, `engineGlowContrailColor: [90,170,255,0]`, `useSound: "SHIT_SLB_phase_activate"`, `deactivateSound: "SHIT_SLB_phase_deactivate"`, `outOfUsesSound: "SHIT_SLB_phase_collision"`, keep `phaseHighlight "_glow1"`, `phaseDiffuse "_glow2"`, rest same.
  - `SHIT_SLB_PhaseShunt.system`: clone `swp_phaseshuntdrive.system` with `id: "SHIT_SLB_PhaseShunt"`, `aiScript: "shit.slb.shipsystems.ai.SHIT_SLB_PhaseShuntAI"`, `statsScript: "shit.slb.shipsystems.SHIT_SLB_PhaseShuntStats"`, `jitterColor: [120,255,170,50]`, `useSound: "SHIT_SLB_PhaseShunt_activate"`, `fadeActivationSoundOnChargedown: false`, rest same.
- [ ] **Step 7: Compile** all `src/**/*.java` to a fresh `out/` directory with bundled JDK javac and classpath API jars + LazyLib + SWP.jar + compiled GraphicsLib classes; expected exit 0, no errors. If SWP helpers need missing org.magiclib only for SWP_Trails at runtime, compile step still must succeed.
- [ ] **Step 8: Static grep** confirms no `swp_excelsior` prefixes remain as active guards in new `shit/slb` files (except sound keys/explanatory), and all `.system` script paths resolve to compiled class files under `out/`. Expected: grep exceptions list only allowed SWP sound IDs/helper imports.

### Task 4: Cannon clone, green projectiles, weapon data, cannon sounds

**Files:**
- Create: `data/weapons/SHIT_SLB_Cannon.wpn`
- Create: `data/weapons/SHIT_SLB_Cannon_0.wpn`, `_4`, `_12`, `_24`, `_40`, `_60`
- Create: `data/weapons/proj/SHIT_SLB_Cannon_shot.proj`
- Create: `data/weapons/proj/SHIT_SLB_Cannon_shot_0.proj`, `_4`, `_12`, `_24`, `_40`, `_60`
- Create: `src/shit/slb/weapons/SHIT_SLB_CannonOnFireEffect.java`
- Modify: `data/weapons/weapon_data.csv`
- Modify: `data/config/sounds.json`
- Create: `graphics/SHIT/weapons/SHIT_SLB_Cannon.png`, `SHIT_SLB_Cannon_Glow.png` (copies of SWP weapon sprites)

**Interfaces:**
- Produces weapon ids `SHIT_SLB_Cannon` + tier suffix ids and projectile ids `SHIT_SLB_Cannon_shot` + tier `_0/_4/_12/_24/_40/_60`; effect class `shit.slb.weapons.SHIT_SLB_CannonOnFireEffect`; sound keys `SHIT_SLB_Cannon_Fire_0/4/12/24/40/60`.

- [ ] **Step 1: Copy sprites** from SWP `graphics/swp/weapons/swp_excelsiorcannon.png` and `_glow.png` to new SHIT paths.
- [ ] **Step 2: Create base and tier `.wpn` files** by cloning SWP base/tier weapon files: rename ids and projectile spec ids (`SHIT_SLB_Cannon_*`, `SHIT_SLB_Cannon_shot*`), set `turretSprite`/`turretGlowSprite` paths to new SHIT sprites (base only; tiers keep empty sprites), `glowColor` `[90,255,150,255]`, muzzle flash `particleColor` `[90,255,150,255]`, `projectileSpecId` own; keep all offsets/flags same.
- [ ] **Step 3: Create `.proj` files** cloning SWP: dummy `SHIT_SLB_Cannon_shot.proj` changes id and `onFireEffect` to `shit.slb.weapons.SHIT_SLB_CannonOnFireEffect`; tier projectiles change ids and colors to green: `fringeColor [90,255,150,255]`, `coreColor [255,255,255,255]`, `glowColor [90,255,150,<original alpha>]`, keep `hitGlowRadius`, length, width, fade/scroll fields identical.
- [ ] **Step 4: Write `SHIT_SLB_CannonOnFireEffect.java`** cloning SWP effect: package `shit.slb.weapons`; class rename; colors `COLOR_1 = (120,255,170)`, `COLOR_2 = (60,240,140)`, `COLOR_3 = (0,120,70)`; spawn own tier weapon IDs `SHIT_SLB_Cannon_60/40/24/12/4/0`; play sound keys `SHIT_SLB_Cannon_Fire_60/40/24/12/4/0`; keep `SWP_Trails.createIfNeeded()`, all flux thresholds/decrease amounts, arcs/particles/distortion and `engine.removeEntity(projectile)` unchanged.
- [ ] **Step 5: Add `weapon_data.csv` rows** for all 7 weapon ids using existing SHIT 41-col header names and values copied from SWP's corresponding rows mapped by header name; change name to `Hypershunt Cannon` (keep), tech/manufacturer `Domain Culminum`, id own, `number` set unique e.g. `4460`..`4466`, `hints` keep `SYSTEM, SHOW_IN_CODEX` on base and `SYSTEM` on tiers, `tags` `restricted` for base, `groupTag` empty.
- [ ] **Step 6: Add cannon fire sound entries** to `data/config/sounds.json` using existing SHIT files: `SHIT_SLB_Cannon_Fire_0` -> `sounds/SHIT/fx/SHIT_Weapons/chemrail_lv1_fire1.ogg`; `_4` -> `chemrail_lv2_fire1.ogg`; `_12` -> `chemrail_lv3_fire1.ogg`; `_24` -> `chemrail_lv4_fire1.ogg`; `_40` -> `Quasar_Pulse.ogg` pitch 1.05; `_60` -> `Chaselight_Seeker.ogg` pitch 1.10. Each key has 3 pitch variants around base (e.g. 0.97/1.0/1.03) and sensible volumes 0.6-1.0.
- [ ] **Step 7: Compile the new effect class** with Task 3 classpath; expected exit 0.
- [ ] **Step 8: Static validation** resolves every `.wpn`'s `projectileSpecId` to a `.proj` file, every tier `.proj` id matches its file, all new weapon rows have 41 fields, all sound files exist. Expected exit 0.

### Task 5: Package jar and integrated verification

**Files:**
- Modify: `jars/SHIT.jar`

- [ ] **Step 1: Compile all sources** (`src/author/modname/SHITPlugin.java` + `src/shit/**/*.java`) to `/private/var/folders/fm/sj61zh190dd58d1765x2ff880000gn/T/opencode/slb_out` using bundled javac, classpath API jars + LazyLib + SWP + compiled GraphicsLib classes; expected exit 0.
- [ ] **Step 2: Build `jars/SHIT.jar`** from compiled classes (`jar cf` or zip); list jar contents and confirm `author/modname/SHITPlugin.class`, `shit/slb/hullmods/SHIT_SLB_Reactor.class`, `SHIT_SLB_PhaseDrive.class`, `shit/slb/shipsystems/SHIT_SLB_PhaseStats.class`, `SHIT_SLB_PhaseShuntStats.class`, `shit/slb/shipsystems/ai/SHIT_SLB_PhaseShuntAI.class`, `shit/slb/weapons/SHIT_SLB_CannonOnFireEffect.class` plus inner classes.
- [ ] **Step 3: Run integrated Python validation** over SHIT mod: parse mod_info (comments tolerated), ship_data row count, `.ship`, variant, `.system` files, `.wpn`/`.proj`, hull_mods.csv, ship_systems.csv, descriptions, sounds/style/settings keys, referenced files exist. Expected: `VALIDATION OK` with no missing ids/paths.
- [ ] **Step 4: Attempt in-game load check if deps available**: create temporary test mods folder with SHIT, extracted SWP, LazyLib, GraphicsLib (built or downloaded), launch bundled Starsector with `-Dcom.fs.starfarer.settings.paths.mods=<temp>` in background and inspect `starsector.log` for mod load and errors; kill process after check. If GUI/launch not possible or deps can't be assembled, record this as not run and tell user in final report; do not claim in-game verification.
- [ ] **Step 5: Report** files changed, exact test results, and what remains for user in-game validation (visual/feel/sound).

## Self-Review notes

- Spec coverage: hull/id/stats/variant/strings -> Task 1; visual configs, engine/hull styles, sounds, hullmods, systems CSV -> Task 2; behavior clones/systems JSON -> Task 3; cannon clone/projectiles/weapon rows/sounds -> Task 4; jar/validation -> Task 5.
- Prefixes and names consistent across tasks (`SHIT_SLB_Cannon_shot*`, `SHIT_SLB_PhaseDrive`, `SHIT_SLB_PhaseShunt`, `shit_slb_reactor`, `shit_slb_phasedrive`).
- Deliberate runtime limit documented: dependent on SWP/LazyLib/GraphicsLib; in-game verification conditional.
