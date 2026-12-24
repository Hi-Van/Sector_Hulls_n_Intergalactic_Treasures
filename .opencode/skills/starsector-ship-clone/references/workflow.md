# Ship clone workflow

This file is the field-level guide for adding a new ship clone to SHIT. Read `../SKILL.md` first. The worked example is Starlight Bunny (`SHIT_SLB`, a clone of SWP's Excelsior): design in `../../../../docs/superpowers/specs/2026-12-24-starlight-bunny-design.md` and plan in `../../../../docs/superpowers/plans/2026-12-24-starlight-bunny.md`.

## Ground rules

- Work only inside `/Users/van/Projects/Sector_Hulls_n_Intergalactic_Treasures/`. Do not edit the template mod, `/Users/van/Downloads/Ship and Weapon Pack/`, or `/Users/van/Downloads/Starsector.app/`.
- The SHIT folder is not a git repository. Do not run git commands that need a repository. Do not touch `.idea/` or `out/`.
- A clone is a new hull with new IDs. It is not a `.skin` file on the template hull. A skin reuses the template hull ID and cannot own its own systems, weapons, sounds, styles, or variant.
- Keep template stats and logic identical unless the user asks for balance changes. Put every visual, sound, and identity change under SHIT-owned names.
- If the template comes from SWP, the clone stays dependent on SWP (`swp`) and does not copy the whole mod. SWP in turn needs LazyLib (`lw_lazylib`) and GraphicsLib (`shaderLib`).
- Use Python's `csv` module for CSV edits and a JSONC-aware parser for JSON edits. Never split CSV lines by hand.

## Files you will touch for a clone

Paths are relative to the SHIT mod root.

| Path | Action |
|---|---|
| `data/hulls/<HULL_ID>.ship` | Create the new hull |
| `data/hulls/ship_data.csv` | Append one stats row using SHIT's existing 54-column header |
| `data/variants/<HULL_ID>/<VARIANT_ID>.variant` | Create the default loadout |
| `data/strings/descriptions.csv` | Append ship, weapon, and ship-system entries |
| `mod_info.json` | Add the source mod dependency |
| `data/config/hull_styles.json` | Add a new hull style key |
| `data/config/engine_styles.json` | Add a new engine style key |
| `data/config/settings.json` | Add indicator sprite mapping |
| `data/config/sounds.json` | Add new sound keys mapped to existing files |
| `graphics/SHIT/...` | Copy or place new sprites, glows, and fx |
| `data/hullmods/hull_mods.csv` | Add rows for SHIT-owned hullmods |
| `data/shipsystems/ship_systems.csv` | Append rows for new ship systems |
| `data/shipsystems/<NAME>.system` | Create new ship system specs |
| `data/weapons/<NAME>.wpn` and `data/weapons/proj/<NAME>.proj` | Create cloned built-in weapon specs |
| `data/weapons/weapon_data.csv` | Append weapon rows using SHIT's 41-column header |
| `src/shit/<short>/...` | Add cloned Java scripts |
| `jars/SHIT.jar` | Rebuild with all scripts plus `author/modname/SHITPlugin.class` |

Do not edit `src/author/modname/SHITPlugin.java` unless a new feature truly needs it. Always compile it into the jar.

## Step 1: Recon the template

Find the template hull ID and its source mod. For an SWP ship, use the sibling folder `/Users/van/Downloads/Ship and Weapon Pack/`.

1. Read `data/hulls/<template_id>.ship` in the source mod. Note `hullSize`, `spriteName`, `style`, `builtInMods`, `builtInWeapons`, `weaponSlots`, `engineSlots`, and `bounds`.
2. Find the template row in `data/hulls/ship_data.csv` of the source mod. Read it by column name (`system id`, `defense id`, `shield type`, `tags`, `hints`, stats). SWP has 59 columns; SHIT has 54.
3. Find variants under `data/variants/` with matching `hullId`. Read the base variant (`goalVariant: true`) and copy its fit.
4. Find hullmods in `data/hullmods/hull_mods.csv` by `id`. Note each `script` class.
5. Find systems in `data/shipsystems/ship_systems.csv` by the hull's `system id` and `defense id`, then open the matching `data/shipsystems/*.system` files. Note `statsScript`, `aiScript`, colors, glow suffixes, and sound keys.
6. Find built-in weapons: read each `.wpn`, its `projectileSpecId`, the matching `.proj`, the `onFireEffect` class if present, the `weapon_data.csv` rows for the base and every tier, and sprites under `graphics/`.
7. Read the template's style keys in `data/config/hull_styles.json` and `data/config/engine_styles.json`, and its sound keys in `data/config/sounds.json`.
8. Search source Java for hardcoded template IDs, prefixes, colors, and sound keys:

```bash
rg -n "<template_id>|startsWith|getSprite|playSound|new Color" \
  "/Users/van/Downloads/Ship and Weapon Pack/data/scripts" \
  "/Users/van/Downloads/Ship and Weapon Pack/data/shipsystems"
```

For a non-SWP template, search the core game files under `/Users/van/Downloads/Starsector.app/Contents/Resources/Java/`.

Write down every ID and prefix the template scripts test. They become your rename checklist.

## Step 2: Choose names and IDs

Pick one short uppercase token, for example `SLB` for Starlight Bunny, and use it everywhere.

| Item | Pattern | Example |
|---|---|---|
| Hull ID | `SHIT_<SHORT>` | `SHIT_SLB` |
| Hull file | `data/hulls/SHIT_<SHORT>.ship` | `data/hulls/SHIT_SLB.ship` |
| Java package | `shit.<short>.<kind>` | `shit.slb.hullmods`, `shit.slb.shipsystems`, `shit.slb.shipsystems.ai`, `shit.slb.weapons` |
| Hullmod IDs | lowercase `shit_<short>_<name>` | `shit_slb_reactor`, `shit_slb_phasedrive` |
| System IDs | `SHIT_<SHORT>_<Name>` | `SHIT_SLB_PhaseDrive`, `SHIT_SLB_PhaseShunt` |
| Style keys | `SHIT_<SHORT>` | `SHIT_SLB` in both style files |
| Weapon IDs | own prefix, tiers as suffix | `SHIT_SLB_Cannon`, `SHIT_SLB_Cannon_0`, `_4`, `_12`, `_24`, `_40`, `_60` |
| Projectile IDs | weapon-style prefix + `_shot` | `SHIT_SLB_Cannon_shot`, `SHIT_SLB_Cannon_shot_0` ... |
| Sound keys | own prefix | `SHIT_SLB_vent_loop`, `SHIT_SLB_Cannon_Fire_0` |
| Variant | `data/variants/SHIT_<SHORT>/SHIT_<SHORT>_Prototype.variant` | `SHIT_SLB_Prototype` |

Choose a unique `number` for the `ship_data.csv` row and for any `weapon_data.csv` header that has a `number` column. The SHIT headers do not have a `number` column in `weapon_data.csv` and do have one in `ship_data.csv`. For Starlight Bunny the ship row uses `506`. Check existing values with `rg -n ",506$" data/hulls/ship_data.csv`.

## Step 3: Create the hull file

Create `data/hulls/SHIT_<SHORT>.ship` as JSON. Clone the template file's structure, then change:

- `hullName`: display name.
- `hullId`: new hull ID.
- `hullSize`: copy from template unless the user asks otherwise (`FRIGATE`, `DESTROYER`, `CRUISER`, `CAPITAL_SHIP`).
- `spriteName`: new sprite path, for example `graphics/SHIT/ships/starlightbunny/SHIT_SLB.png`.
- `style`: new hull style key.
- `width`, `height`: sprite pixel dimensions.
- `center`: `[half_width, half_height]` for the sprite, for example `[51, 54]` for a 102x107 sprite.
- `collisionRadius`, `shieldCenter`, `shieldRadius`: fit to the new silhouette. Keep the template's values when proportions are close.
- `viewOffset`: keep `0` unless there is a reason to change it.
- `builtInMods`: list of hullmod IDs that exist in merged `hull_mods.csv`. Use SHIT-owned clones for hullmods whose look or logic changes, and vanilla IDs for unchanged vanilla mods such as `high_maintenance`, `phasefield`, `delicate`.
- `builtInWeapons`: map of weapon slot ID to weapon spec ID. Each key must exist in `weaponSlots`.
- `weaponSlots`: list of slots with `id`, `size`, `type`, `mount`, `arc`, `angle`, `locations`. Slot `locations` is `[x, y]` in ship-local coordinates (forward is positive x). Keep `WS0001` as the built-in cannon slot and missile hardpoints `WS0002` and `WS0003` for the Starlight Bunny pattern. Remove decorative slots you are not cloning, such as SWP's `WS0004` auxglow slot.
- `engineSlots`: list of engines with `location`, `length`, `width`, `angle`, `contrailSize`, `style`. Keep the template engine geometry when it fits and set `style` to the new engine style key.
- `bounds`: flat list `[x1, y1, x2, y2, ...]` tracing the new sprite's opaque silhouette. For the Starlight Bunny, points were traced from the alpha outline and converted with `x = center_y - pixel_y`, `y = center_x - pixel_x` using center `[51, 54]`. Use 20 to 40 points.

Create the sprite and glow layers under `graphics/SHIT/ships/<short>/`. The hull sprite and both glow layers must exist: `<base>.png`, `<base>_glow1.png`, `<base>_glow2.png`. Phase systems select them with `phaseHighlight: "_glow1"` and `phaseDiffuse: "_glow2"`.

Geometry that came from the worked example: `WS0001` at `[19, 0]`, `WS0002` at `[9.5, 23]`, `WS0003` at `[9.5, -23]`, engines at `[-31, 0]` (length 80, width 26, angle 180), `[-24, 16.5]` and `[-24, -16.5]` (length 48, width 14, angles 172 and -172).

## Step 4: Add the `ship_data.csv` row

SHIT's `data/hulls/ship_data.csv` header has 54 columns in the older format. Do not upgrade or reorder the header. Append one row with exactly 54 fields, using a CSV writer so quoting is correct. Preserve every existing row and blank line.

Map values from the SWP template row by column name where the names overlap. Blank cells are allowed. Important columns:

| Column | Rule |
|---|---|
| `name` | Display name |
| `id` | New hull ID |
| `designation` | Copy template designation, for example `Superfrigate` |
| `tech/manufacturer` | Copy template or user choice, for example `Domain Culminum` |
| `system id` | `SHIT_<SHORT>_<System>` |
| `defense id` | `SHIT_<SHORT>_<Defense>` (for a phase ship, the phase system ID) |
| `fleet pts` through `ordnance points` | Copy template numbers |
| `shield type`, `phase cost`, `phase upkeep` | Copy template values (`PHASE`, `0`, `-0.25` for Starlight Bunny) |
| `min crew`, `max crew`, `cargo`, `fuel`, `fuel/ly`, `range`, `max burn` | Copy template values |
| `base value`, `cr %/day`, `CR to deploy`, `peak CR sec`, `CR loss/sec`, `supplies/rec`, `supplies/mo` | Copy template values |
| `hints` | Copy template hints, for example `PHASE` |
| `tags` | For a rare blueprint clone use `rare_bp, no_autofit, req_military, no_dealer` |
| `number` | Unique integer, for example `506` |

Check that `system id` and `defense id` are non-empty and that both exist in `data/shipsystems/ship_systems.csv`.

## Step 5: Create the default variant

Create `data/variants/SHIT_<SHORT>/SHIT_<SHORT>_Prototype.variant` as JSON, cloned from the template's base variant:

```json
{
    "displayName": "Prototype",
    "fluxCapacitors": 10,
    "fluxVents": 0,
    "goalVariant": true,
    "hullId": "SHIT_SLB",
    "hullMods": ["fluxbreakers", "autorepair", "hardened_subsystems"],
    "permaMods": [],
    "sMods": [],
    "variantId": "SHIT_SLB_Prototype",
    "weaponGroups": [
        {"autofire": false, "mode": "LINKED", "weapons": {"WS0001": "SHIT_SLB_Cannon"}},
        {"autofire": false, "mode": "ALTERNATING", "weapons": {"WS0002": "amsrm", "WS0003": "amsrm"}}
    ]
}
```

Rules:

- Every built-in weapon must be mapped from its own slot ID in a weapon group. `weaponGroups[].weapons` is `slot ID -> weapon ID`.
- Group `mode` is `LINKED`, `ALTERNATING`, or the standard game modes.
- Non-built-in weapons such as `amsrm` must exist in merged `weapon_data.csv` (core counts) and resolve to a `.wpn`.
- `hullMods` is the player-editable fit list. `permaMods` and `sMods` are usually `[]`.
- Keep `goalVariant: true` for the default autofit variant.

## Step 6: Add description strings

`data/strings/descriptions.csv` in SHIT has 10 columns: `id,type,text1,text2,text3,text4,notes,,,`. Existing rows include long multiline quoted text. Append rows with a CSV writer, never by splitting lines.

Add entries for:

- The hull: `id` = hull ID, `type` = `SHIP`, lore in `text1`.
- Each built-in weapon: `id` = weapon ID, `type` = `WEAPON`, text in `text1`.
- Each system and defense system: `id` = system ID, `type` = `SHIP_SYSTEM`, text in `text1`.

Tier weapons spawned by an effect do not need their own description rows; the base weapon carries the codex entry.

## Step 7: Declare the dependency

Edit `mod_info.json` (JSONC: `#` comments and trailing commas are used in this file). When the clone calls SWP helper classes, SWP sound keys, or SWP styles, add an active dependency:

```json
{
    "id": "swp",
    "name": "Ship/Weapon Pack",
    "version": "1.17.0"
}
```

Keep the existing `jars` and `modPlugin` fields. SWP itself depends on `lw_lazylib` (LazyLib) and `shaderLib` (GraphicsLib); list them only if the clone directly calls them, but they must be present in any test game.

## Step 8: Add visual config, settings, and sounds

### Hull style

Add one new key to `data/config/hull_styles.json`, cloned from the template hull style (`EXCELSIOR` in SWP for the Excelsior). Do not copy unrelated keys. Values are RGBA arrays `[r, g, b, a]`.

- Change colors the user asked for: explosion colors, `hyperspaceJitterColor`, `shieldInnerColor`, `weaponDisabledExplosionColor`, `fighterRepairFlickerColor`, `fighterChipIconColor`.
- Keep vent colors from the template unless asked: Starlight Bunny keeps `fluxVentCoreColor [255, 100, 175, 255]` and `fluxVentFringeColor [225, 0, 200, 255]`.
- Keep sound set keys that exist in merged sounds (SWP keys such as `swp_engine_loop`, `swp_engine_accelerate`, `swp_emp_loop`, `swp_shield_burnout`, `swp_shield_lower`, `swp_shield_raise`, `swp_explosion_ship` are valid because SWP is a dependency).
- Point `fluxLoopSet` and `ventFluxSet` at SHIT-owned keys such as `SHIT_SLB_vent_loop` and `SHIT_SLB_vent_start` when using SHIT sound files.
- Keep texture, decal, and slot cover paths from the template or point at files that exist in SHIT or core.

### Engine style

Add one new key to `data/config/engine_styles.json`, cloned from the template engine style (`SWP_EXCELSIOR` for Excelsior). Copy the glow and outline textures into `graphics/SHIT/fx/` with new names and point `glowSprite` and `glowOutline` at them. Set `engineColor` and `contrailColor` arrays as requested. Starlight Bunny uses blue `[90, 170, 255, 255]` for `engineColor` and `[90, 170, 255, 25]` for `contrailColor`. Every `engineSlots[].style` in the `.ship` file must match a key in this file.

### Indicator sprites in settings

`data/config/settings.json` holds sprite categories. Add a mapping for any sprite your Java asks for with `getSprite(category, key)`:

```json
"shit_indicators": {
    "shit_slb_indicator": "graphics/ui/icons/64x_circle.png"
}
```

The path must exist in SHIT or core. `graphics/ui/icons/64x_circle.png` is a core file. The Java call and settings keys must match exactly.

### Sounds

Add new keys to `data/config/sounds.json`. The file is JSONC. Two shapes exist:

Simple list:

```json
"SHIT_SLB_Cannon_Fire_0": [
    {"file":"sounds/SHIT/fx/SHIT_Weapons/chemrail_lv1_fire1.ogg","pitch":0.97,"volume":0.65},
    {"file":"sounds/SHIT/fx/SHIT_Weapons/chemrail_lv1_fire1.ogg","pitch":1.0,"volume":0.68}
]
```

Sound set for hull styles and loops:

```json
"SHIT_SLB_vent_loop": {
    "sounds": [{"file":"sounds/SHIT/fx/SHIT_Systems/excelsior_vent_loop.ogg","pitch":1,"volume":1}],
    "SHIT_SLB": {"sounds":[0],"pitch":1,"volume":1},
    "FRIGATE": {"sounds":[0],"pitch":1,"volume":1}
}
```

Rules:

- Each key used by `.system` (`useSound`, `deactivateSound`, `outOfUsesSound`, `loopSound`), by Java `playSound("key", ...)`, or by hull style `*Set` fields must exist in merged sounds (core + dependencies + SHIT).
- `file` paths in SHIT `sounds.json` must resolve inside SHIT or core, for example `sounds/SHIT/fx/...` or `sounds/sfx_systems/phase_cloak_activate.ogg`. Do not write `sounds/swp/...` paths in SHIT `sounds.json`. If you want an SWP sound, keep using the SWP sound key in code (SWP's `sounds.json` is merged when SWP is enabled).
- Existing SHIT sound files available for new keys: `sounds/SHIT/fx/SHIT_Systems/excelsior_vent_loop.ogg`, `excelsior_vent_start.ogg`, `temporal_shift.ogg`; `sounds/SHIT/fx/SHIT_Weapons/chemrail_lv1_fire1.ogg`, `chemrail_lv2_fire1.ogg`, `chemrail_lv3_fire1.ogg`, `chemrail_lv4_fire1.ogg`, `Quasar_Pulse.ogg`, `Chaselight_Seeker.ogg`, `Quasar_Cannon_Fire.ogg`, `Quasar_Cannon_Loop.ogg`, `Quasar_Cannon_Burst.ogg`.
- Do not synthesize new audio. Use existing files.

## Step 9: Add hullmods and ship system rows

### Hullmods

`data/hullmods/hull_mods.csv` has 20 columns: `name,id,tier,rarity,tech/manufacturer,tags,uiTags,base value,unlocked,hidden,hiddenEverywhere,cost_frigate,cost_dest,cost_cruiser,cost_capital,script,desc,short,sModDesc,sprite`.

For each SHIT-owned hullmod, append a row:

- `id`: lowercase hullmod ID.
- `script`: fully qualified class name, for example `shit.slb.hullmods.SHIT_SLB_Reactor`.
- `desc`: quoted text, may span lines, may use `%s` placeholders filled by `getDescriptionParam`.
- Keep 20 fields.

`data/config/hull_mods.csv` is only an example file from the template. Do not edit it for new hullmods.

### Ship systems

`data/shipsystems/ship_systems.csv` was upgraded from 24 to 28 columns so phase systems can set `isPhaseCloak`. Its header is:

```
name,id,flux/second,f/s (base rate),f/s (base cap),flux/use,f/u (base rate),f/u (base cap),cr/u,max uses,regen,charge up,active,down,cooldown,toggle,noDissipation,noHardDissipation,hardFlux,noFiring,noTurning,noStrafing,noAccel,noShield,noVent,isPhaseCloak,tags,icon
```

Keep the existing mapped row `Temporal Shift,M_Drive` intact. Append rows for the new system and defense IDs, copying values from the SWP template rows by column name:

- `SHIT_SLB_PhaseDrive`: clone of `swp_excelsiorphase`, `isPhaseCloak` is `TRUE`, `down` `0.2`, `cooldown` `3`, tags `restricted, defensive, movement`, icon `graphics/icons/hullsys/phase_cloak.png`.
- `SHIT_SLB_PhaseShunt`: clone of `swp_phaseshuntdrive`, `max uses` `3`, regen `0.25`, charge up `0.1`, down `0.25`, cooldown `0.65`, tags `restricted, defensive`, icon `graphics/icons/hullsys/quantum_disruptor.png`.

## Step 10: Clone `.system` files

For each new system create `data/shipsystems/<SYSTEM_ID>.system` (JSON) cloned from the SWP template:

- Set `id` to the same ID used in `ship_systems.csv`.
- `statsScript` and `aiScript` must name classes that exist in `jars/SHIT.jar` (or vanilla core classes), for example `shit.slb.shipsystems.SHIT_SLB_PhaseStats`, `shit.slb.shipsystems.SHIT_SLB_PhaseShuntStats`, `shit.slb.shipsystems.ai.SHIT_SLB_PhaseShuntAI`.
- Update colors in the `.system` file: `effectColor1`, `effectColor2`, `engineGlowColor`, `engineGlowContrailColor`, `jitterColor`. These are not read from `.skin` or hull style files.
- Set sound fields (`useSound`, `deactivateSound`, `outOfUsesSound`) to keys that exist in `sounds.json`.
- Keep `phaseHighlight: "_glow1"` and `phaseDiffuse: "_glow2"` so the hull's glow layers are used. Do not change `soundFilterType` thinking it is a sound key; it is an enum such as `LOWPASS`.
- Keep all timings, costs, and flags from the template unless the user asked for a change.

## Step 11: Clone Java scripts

Copy only the classes whose colors, IDs, guards, or sound keys must change. Shared helper classes stay in SWP and are called as dependencies: `SWP_Util`, `SWP_Multi`, `SWP_AnamorphicFlare`, `SWP_BlockedHullmodDisplayScript`, `SWP_Trails`. Put new classes in `src/shit/<short>/...` and keep the template's logic and numeric constants identical.

Classes in the Starlight Bunny example:

| New class | Cloned from (SWP) | Required edits |
|---|---|---|
| `shit.slb.hullmods.SHIT_SLB_PhaseDrive` | `SWP_PhaseDrive` | Package and class name only; keep 60% phase cooldown reduction and `adaptive_coils` block; remove SWP imports if unused |
| `shit.slb.hullmods.SHIT_SLB_Reactor` | `SWP_ExcelsiorReactor` | Data keys, glow colors, indicator color/sprite, hull base-ID guard, projectile prefix guard, auxglow handling, vent/death sound keys |
| `shit.slb.shipsystems.SHIT_SLB_PhaseStats` | `SWP_ExcelsiorPhaseStats` | Package, class name, spark/glow colors; keep `SWP_Util` usage and all timings |
| `shit.slb.shipsystems.SHIT_SLB_PhaseShuntStats` | `SWP_PhaseShuntDriveStats` | Package, class name, `BASE_RANGE = 700f`, colors, projectile prefix, impact sound key; keep flare/helper calls |
| `shit.slb.shipsystems.ai.SHIT_SLB_PhaseShuntAI` | `SWP_PhaseShuntDriveAI` | Package, class name, import own stats class for `BASE_RANGE`, projectile and weapon prefix guards |
| `shit.slb.weapons.SHIT_SLB_CannonOnFireEffect` | `SWP_FluxShuntOnFireEffect` | Package, class name, colors, own tier weapon IDs, own sound keys; keep flux thresholds and `SWP_Trails.createIfNeeded()` |

Hardcoded values to audit in every copied class:

- Hull guard: `ship.getHullSpec().getBaseHullId().startsWith("swp_excelsior")` becomes `startsWith("SHIT_SLB")`.
- Indicator sprite: `Global.getSettings().getSprite("shit_indicators", "shit_slb_indicator")` must match `data/config/settings.json`.
- Decorative glow weapon: the template checks `weapon.getId().contentEquals("swp_excelsior_auxglow")`. If the clone has no auxglow slot, remove or adapt that block so no template ID remains.
- Projectile guards: `proj.getProjectileSpecId().startsWith("swp_excelsiorcannon_shot")` becomes `startsWith("SHIT_SLB_Cannon_shot")`. This prefix must match every tier projectile ID.
- Weapon guards: `shipWeapon.getId().startsWith("swp_excelsiorcannon")` becomes `startsWith("SHIT_SLB_Cannon")`.
- Sounds: `Global.getSoundPlayer().playSound("key", ...)` keys must exist in merged sounds. SWP keys such as `swp_excelsior_boom1` through `swp_excelsior_boom4` and `swp_excelsior_vent` may stay because SWP is a dependency. Own keys such as `SHIT_SLB_Cannon_Fire_60` must be added to SHIT `sounds.json`.
- Colors: `new Color(r, g, b)` and `new Color(r, g, b, a)` constants in Reactor, PhaseStats, PhaseShuntStats, and OnFireEffect control glow, sparks, flares, and effects. Change them here, not only in JSON.
- Data keys: `DATA_KEY`, `DATA_KEY2`, `DATA_KEY3`, and custom-data string keys should use the new hull prefix so two clones cannot collide.

After copying, check for leftover template strings:

```bash
rg -n "swp_excelsior|SWP_Excelsior|swp_phase|swp_flux" src/shit
```

Allowed leftovers are SWP helper imports, SWP sound keys you intentionally keep, and comments. Every guard or ID must be updated.

## Step 12: Clone built-in weapons and projectiles

Do this when the template has a scripted or visual built-in weapon whose look, sound, or tiers should be owned by SHIT. For Starlight Bunny the Hypershunt Cannon has a base weapon plus flux-scaling tiers driven by `onFireEffect`.

1. Copy weapon sprites into `graphics/SHIT/weapons/`, for example `SHIT_SLB_Cannon.png` and `SHIT_SLB_Cannon_Glow.png`.
2. Clone the base `.wpn` from the template (`swp_excelsiorcannon.wpn`). Change `id`, `projectileSpecId`, `turretSprite`, `turretGlowSprite`, `hardpointSprite`, `hardpointGlowSprite`, `glowColor`, and `muzzleFlashSpec.particleColor`. Keep size, type, offsets, and flags.
3. Clone tier `.wpn` files matching every weapon ID that the `onFireEffect` spawns. Starlight Bunny has `SHIT_SLB_Cannon_0`, `_4`, `_12`, `_24`, `_40`, `_60`. Tier weapons have empty sprites and their own `projectileSpecId`.
4. Clone the dummy `.proj` (`SHIT_SLB_Cannon_shot.proj`). Set `id` and point `onFireEffect` at the new class, for example `shit.slb.weapons.SHIT_SLB_CannonOnFireEffect`. Clone each tier `.proj` with its own `id` and colors (`fringeColor`, `coreColor`, `glowColor`). Starlight Bunny uses green `[90, 255, 150]` fringe, white core, green glow with the template alpha.
5. Clone the effect Java class. Replace spawn IDs (`engine.spawnProjectile(..., "SHIT_SLB_Cannon_60", ...)` and the other tiers) and the matching `playSound("SHIT_SLB_Cannon_Fire_60", ...)` keys. Colors `COLOR_1`, `COLOR_2`, `COLOR_3` become green. Keep flux thresholds, flux changes, particle counts, arcs, and removal logic the same.
6. Append rows to `data/weapons/weapon_data.csv`.

Weapon data rules:

- SHIT's header has 41 columns and does not have a `number` column, SWP's has 49. Map SWP template values into SHIT's header by column name, not by position. Do not add columns.
- Add a row for the base weapon and every tier weapon. Every `spawnProjectile` target needs both a `.wpn` file and a `weapon_data.csv` row. Missing a tier row causes the spawn call to fail at runtime.
- Starlight Bunny rows: `SHIT_SLB_Cannon` has `tags` `restricted`, hints `SYSTEM, SHOW_IN_CODEX`, `tech/manufacturer` `Domain Culminum`, range 600, damage/shot 220, EMP 220, energy/shot 20, OPs 50, chargedown 0.25. Tiers `_0`, `_4`, `_12`, `_24`, `_40`, `_60` carry the template numbers, manufacturer `Domain Culminum`, empty tags, hints `SYSTEM`, and OPs 25. All are `ENERGY` with `proj speed` values from the template.
- Add cannon fire sound keys to `data/config/sounds.json` using existing SHIT files: `SHIT_SLB_Cannon_Fire_0` -> `chemrail_lv1_fire1.ogg`, `_4` -> `chemrail_lv2_fire1.ogg`, `_12` -> `chemrail_lv3_fire1.ogg`, `_24` -> `chemrail_lv4_fire1.ogg`, `_40` -> `Quasar_Pulse.ogg` (pitch around 1.05), `_60` -> `Chaselight_Seeker.ogg` (pitch around 1.10). Give each key a few pitch variants and moderate volume.
- If the template has a decorative glow weapon with no gameplay role, do not clone it unless the new art needs it. Keep the Reactor script consistent with that choice.

## Step 13: Build, validate, and test

Follow `build-and-test.md` for compile, jar packaging, validation, and the temporary game test. The static check command, run from the mod root, is:

```bash
python3 scripts/validate_mod.py --ship SHIT_<SHORT>
```

Do not call the clone done until the validator prints `VALIDATION OK`, the jar contains `author/modname/SHITPlugin.class` plus all new classes, and you have reported exactly what was tested. Static checks do not prove in-game visuals, sounds, or handling. If the game test was not run or failed to launch, say so plainly.
