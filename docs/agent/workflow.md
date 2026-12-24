# Clone workflow

Detailed, field-by-field steps for cloning a ship from another Starsector mod into SHIT as a new hull, kept independent in identity but dependent on the source mod for shared behavior. Worked example throughout: Excelsior (`swp_excelsior`) from Ship/Weapon Pack (`swp`) cloned into SHIT as Starlight Bunny (`SHIT_SLB`).

Conventions used by the worked example:

| Item | Rule | Starlight Bunny |
|---|---|---|
| Hull ID | `SHIT_<SHORT>` | `SHIT_SLB` |
| Java package | `shit.<short>` | `shit.slb` |
| Owned IDs | share the `SHIT_<SHORT>` prefix | `SHIT_SLB_Cannon`, `SHIT_SLB_Cannon_shot*`, `SHIT_SLB_PhaseDrive`, `SHIT_SLB_PhaseShunt` |
| Hullmod IDs | lowercase `shit_<short>_<name>` | `shit_slb_reactor`, `shit_slb_phasedrive` |
| Style and sound keys | `SHIT_<SHORT>` or `SHIT_<SHORT>_<name>` | `SHIT_SLB`, `SHIT_SLB_vent_loop` |
| Variant ID | `<HULL_ID>_Prototype` | `SHIT_SLB_Prototype` |

Before you start, read [AGENTS.md](../../AGENTS.md) for rules. Work in place; there is no git repository.

## Phase 0: Recon

Read the template and its source mod before editing anything. All commands in this phase are read-only.

Set the source folder for the commands:

```bash
SWP="/Users/van/Downloads/Ship and Weapon Pack"
ls "$SWP/data"
find "$SWP/data" -iname '*excelsior*' -o -iname '*phaseshunt*' -o -iname '*phasedrive*' | sort
grep -rln 'swp_excelsior' "$SWP/data/scripts" | sort
```

Locate every file the template touches and list the exact paths:

| Item | Where to look | Excelsior result |
|---|---|---|
| Hull definition | `data/hulls/<id>.ship` | `data/hulls/swp_excelsior.ship` |
| Stats row | `data/hulls/ship_data.csv`, match `id` | `swp_excelsior` row, 59-column SWP header |
| Variants | `data/variants/<ship>/*.variant` | `swp_excelsior_pro.variant` (the Prototype fit), plus `_boss`, `_eli`, `_elyon`, `_locked`, `_reward` |
| Hullmod rows | `data/hullmods/hull_mods.csv`, match `id` | `swp_excelsiorreactor`, `swp_phasedrive` |
| Ship system rows | `data/shipsystems/ship_systems.csv`, match `id` | `swp_excelsiorphase`, `swp_phaseshuntdrive` |
| Ship system JSON | `data/shipsystems/<id>.system` | `swp_excelsiorphase.system`, `swp_phaseshuntdrive.system` |
| Weapons | `data/weapons/*.wpn` and `data/weapons/weapon_data.csv` | `swp_excelsiorcannon.wpn`, tiers `_0`, `_4`, `_12`, `_24`, `_40`, `_60`; decorative `swp_excelsior_auxglow.wpn` |
| Projectiles | `data/weapons/proj/*.proj` | `swp_excelsiorcannon_shot.proj` (dummy) and tiers `_0` to `_60` |
| Weapon scripts | `onFireEffect` in the dummy `.proj` | `data.scripts.weapons.SWP_FluxShuntOnFireEffect` |
| System and hullmod scripts | `script`/`statsScript`/`aiScript` fields and names | `SWP_ExcelsiorReactor`, `SWP_PhaseDrive`, `SWP_ExcelsiorPhaseStats`, `SWP_PhaseShuntDriveStats`, `SWP_PhaseShuntDriveAI` |
| Engine style | `data/config/engine_styles.json` | key `SWP_EXCELSIOR` |
| Hull style | `data/config/hull_styles.json` | key `EXCELSIOR` |
| Indicator sprite | `data/config/settings.json` | `swp_indicators.swp_excelsiorindicator` |
| Sound keys | `data/config/sounds.json` | `swp_excelsior_vent`, `swp_excelsior_boom1..4`, `swp_excelsiorphase_*`, `swp_phaseshuntdrive_activate`, `swp_phaseshuntdrive_impact`, `swp_engine_loop` and other `swp_` style sets |
| Strings | `data/strings/descriptions.csv` | `swp_excelsior`, `swp_excelsiorcannon`, `swp_excelsiorphase`, `swp_phaseshuntdrive` |
| Art and audio | `graphics/`, `sounds/` paths from the files above | ship sprite and glows, engine fx, cannon sprites, sounds |

Find hardcoded IDs in the scripts before copying them:

```bash
grep -n 'swp_\|startsWith\|contentEquals\|getSprite\|playSound\|new Color\|DATA_KEY' \
  "$SWP/data/scripts/hullmods/SWP_ExcelsiorReactor.java" \
  "$SWP/data/scripts/hullmods/SWP_PhaseDrive.java" \
  "$SWP/data/scripts/shipsystems/SWP_ExcelsiorPhaseStats.java" \
  "$SWP/data/scripts/shipsystems/SWP_PhaseShuntDriveStats.java" \
  "$SWP/data/scripts/shipsystems/ai/SWP_PhaseShuntDriveAI.java" \
  "$SWP/data/scripts/weapons/SWP_FluxShuntOnFireEffect.java"
```

Write down every hit: data keys, hull base-id checks, indicator sprite keys, sound keys, color constants, projectile ID prefixes, and weapon ID prefixes. Every one of them must become SHIT-owned in the clone, except sound keys kept in code on purpose because the dependency supplies them.

Do not extract or edit SWP inside the game install. If you need the SWP jar for compiling, copy it or point the classpath at the existing file read-only.

## Phase 1: Identity and data

Derive the IDs first. For Starlight Bunny: hull ID `SHIT_SLB`, Java package `shit.slb`, variant ID `SHIT_SLB_Prototype`, system IDs `SHIT_SLB_PhaseDrive` and `SHIT_SLB_PhaseShunt`, hullmod IDs `shit_slb_reactor` and `shit_slb_phasedrive`, weapon prefix `SHIT_SLB_Cannon`, projectile prefix `SHIT_SLB_Cannon_shot`, style key `SHIT_SLB`.

### Hull file

Create `data/hulls/<HULL_ID>.ship` as a copy of the template `.ship` and change these fields:

| Field | Excelsior | Starlight Bunny |
|---|---|---|
| `hullName` | Excelsior | Starlight Bunny |
| `hullId` | `swp_excelsior` | `SHIT_SLB` |
| `hullSize` | `FRIGATE` | `FRIGATE` (unchanged) |
| `spriteName` | `graphics/swp/ships/phase/swp_excelsior.png` | `graphics/SHIT/ships/starlightbunny/SHIT_SLB.png` |
| `style` | `EXCELSIOR` | `SHIT_SLB` |
| `height`, `width` | 116, 92 | 107, 102 (actual sprite size) |
| `center` | `[46, 49]` | `[51, 54]` (sprite center) |
| `collisionRadius` | 65 | 60 |
| `shieldCenter` | `[6, -0]` | `[4, 0]` |
| `shieldRadius` | 57.5 | 52.5 |
| `builtInMods` | `swp_excelsiorreactor`, `swp_phasedrive`, `high_maintenance`, `phasefield`, `delicate` | `shit_slb_reactor`, `shit_slb_phasedrive`, `high_maintenance`, `phasefield`, `delicate` |
| `builtInWeapons` | `WS0001`: `swp_excelsiorcannon`, `WS0004`: `swp_excelsior_auxglow` | `WS0001`: `SHIT_SLB_Cannon` |
| `viewOffset` | 0 | 0 |

Weapon slots and mounts in `SHIT_SLB.ship`:

| Slot | Size | Type | Mount | Arc | Angle | Location | Note |
|---|---|---|---|---|---|---|---|
| `WS0001` | `MEDIUM` | `BUILT_IN` | `HARDPOINT` | 5 | 0 | `[19, 0]` | move to the new nose; was `[10.25, -0]` |
| `WS0002` | `SMALL` | `MISSILE` | `HARDPOINT` | 5 | 0 | `[9.5, 23]` | unchanged, maps to the new shoulder |
| `WS0003` | `SMALL` | `MISSILE` | `HARDPOINT` | 5 | 0 | `[9.5, -23]` | unchanged, maps to the new shoulder |
| `WS0004` | `MEDIUM` | `DECORATIVE` | `TURRET` | 0 | 0 | `[21, -0]` | removed with the auxglow weapon |

Remove `WS0004` from both `builtInWeapons` and `weaponSlots`. Excelsior uses it to draw the decorative `swp_excelsior_auxglow` overlay, and the Starlight Bunny sprite has no matching overlay art. The cloned reactor still looks up a weapon named `SHIT_SLB_auxglow`; because no hull slot provides one, that overlay code stays inactive. Do not add an auxglow weapon unless matching overlay sprites exist.

Engine slots: keep Excelsior's locations, lengths, widths, angles, and contrail sizes exactly (`[-31, 0]` length 80 width 26 contrail 26 angle 180; `[-24, 16.5]` and `[-24, -16.5]` length 48 width 14 contrail 14 angle 172 / -172) and set every engine `style` to `SHIT_SLB`.

### Geometry mapping

Ship files use ship-local coordinates: x points forward (toward the nose), y points to the ship's left. Sprite pixels use x right and y down. Convert between them with the sprite center:

- pixel to local: `local_x = center.y - pixel_y`, `local_y = center.x - pixel_x`
- local to pixel: `pixel_x = center.x - local_y`, `pixel_y = center.y - local_x`

Use pixel checks to fit slots and engines onto the new sprite. With center `[51, 54]`, `WS0001` at `[19, 0]` lands on pixel `(51, 35)`, the missile slots at `(28, 44.5)` and `(74, 44.5)`, and the center engine at `(51, 85)`. Open the sprite, confirm each mount sits on visible hardpoint art, and nudge slot locations or engine positions only as needed to fit the new art.

`bounds` is a flat array `[x1, y1, x2, y2, ...]` forming the collision/bounds polygon in the same local coordinates. Trace it from the alpha silhouette of the new sprite: threshold alpha, extract the outer contour, simplify it to roughly 20 to 50 points, convert each pixel point with the formula above, and order the points consistently with the template's winding. Replace the template polygon completely; do not keep Excelsior bounds.

### Stats row in `ship_data.csv`

`data/hulls/ship_data.csv` uses SHIT's existing 54-column header:

```text
name,id,designation,tech/manufacturer,system id,fleet pts,hitpoints,armor rating,max flux,8/6/5/4%,flux dissipation,ordnance points,fighter bays,max speed,acceleration,deceleration,max turn rate,turn acceleration,mass,shield type,defense id,shield arc,shield upkeep,shield efficiency,phase cost,phase upkeep,min crew,max crew,cargo,fuel,fuel/ly,range,max burn,base value,cr %/day,CR to deploy,peak CR sec,CR loss/sec,supplies/rec,supplies/mo,c/s,c/f,f/s,f/f,crew/s,crew/f,hints,tags,rarity,breakProb,minPieces,maxPieces,travel drive,number
```

SWP's header has extra columns (`parts/dmod`, `salary`, `salMult`, `logistics n/a reason`, `codex variant id`) and a different order. Do not copy SWP's header. Keep SHIT's header and add one row whose values are mapped by column name with Python `csv`:

```python
import csv

path = "data/hulls/ship_data.csv"
with open(path, newline="", encoding="utf-8") as f:
    rows = list(csv.reader(f))
header = rows[0]
assert len(header) == 54

values = {
    "name": "Starlight Bunny",
    "id": "SHIT_SLB",
    "designation": "Superfrigate",
    "tech/manufacturer": "Domain Culminum",
    "system id": "SHIT_SLB_PhaseShunt",
    "fleet pts": "16",
    "hitpoints": "750",
    "armor rating": "150",
    "max flux": "5000",
    "8/6/5/4%": "625",
    "flux dissipation": "50",
    "ordnance points": "35",
    "max speed": "200",
    "acceleration": "200",
    "deceleration": "150",
    "max turn rate": "90",
    "turn acceleration": "360",
    "mass": "100",
    "shield type": "PHASE",
    "defense id": "SHIT_SLB_PhaseDrive",
    "phase cost": "0",
    "phase upkeep": "-0.25",
    "min crew": "1",
    "max crew": "5",
    "cargo": "10",
    "fuel": "20",
    "fuel/ly": "1",
    "range": "20",
    "max burn": "11",
    "base value": "90000",
    "cr %/day": "10",
    "CR to deploy": "40",
    "peak CR sec": "120",
    "CR loss/sec": "0.25",
    "supplies/rec": "20",
    "supplies/mo": "20",
    "hints": "PHASE",
    "tags": "rare_bp, no_autofit, req_military, no_dealer",
    "breakProb": "0",
    "minPieces": "2",
    "maxPieces": "2",
    "number": "506",
}
row = [values.get(col, "") for col in header]
assert len(row) == 54
if not any(r and r[1] == "SHIT_SLB" for r in rows[1:]):
    rows.append(row)
with open(path, "w", newline="", encoding="utf-8") as f:
    csv.writer(f, lineterminator="\n").writerows(rows)
```

Key fields to keep consistent: `system id` must match the `id` in `SHIT_SLB_PhaseShunt.system` and its row in `ship_systems.csv`; `defense id` must match `SHIT_SLB_PhaseDrive.system` and its `ship_systems.csv` row; `tags` carries `rare_bp` for the rare blueprint; `hints` carries `PHASE`. `number` should be unique across rows (506 for SLB). The CSV has blank rows and comment-like lines in places; if you rewrite the file with `csv`, keep all existing rows untouched.

### Variant

Create `data/variants/SHIT_SLB/SHIT_SLB_Prototype.variant`, cloned from `swp_excelsior_pro.variant`:

```json
{
    "displayName": "Prototype",
    "fluxCapacitors": 10,
    "fluxVents": 0,
    "hullId": "SHIT_SLB",
    "hullMods": ["fluxbreakers", "autorepair", "hardened_subsystems"],
    "permaMods": [],
    "sMods": [],
    "variantId": "SHIT_SLB_Prototype",
    "weaponGroups": [
        {"mode": "LINKED", "weapons": {"WS0001": "SHIT_SLB_Cannon"}},
        {"mode": "ALTERNATING", "weapons": {"WS0002": "amsrm", "WS0003": "amsrm"}}
    ]
}
```

Keep `goalVariant: true` as well if the template sets it. `amsrm` is the vanilla antimatter SRM launcher; both missile hardpoints use it. Weapon keys in the variant must match slot IDs in the `.ship` file.

### Strings

Add rows to `data/strings/descriptions.csv`. SHIT's header is `id,type,text1,text2,text3,text4,notes,,,` (10 columns). Types are `SHIP`, `WEAPON`, and `SHIP_SYSTEM`. Follow the existing SHIT rows: description in `text1`, short ship-system name in `text2` for systems, manufacturer `Domain Culminum` in column 8 (index 7), and trailing blanks padded to 10 fields. Starlight Bunny adds:

- `SHIT_SLB,SHIP,...`
- `SHIT_SLB_Cannon,WEAPON,...`
- `SHIT_SLB_PhaseDrive,SHIP_SYSTEM,...`
- `SHIT_SLB_PhaseShunt,SHIP_SYSTEM,...`

Write SHIT-owned lore text. Use Python `csv` so quotes and newlines stay valid; the file has `#` comment lines, so do not rewrite existing rows.

### Dependency in `mod_info.json`

Add the source mod as an active dependency object, keeping `jars`, `modPlugin`, and existing fields:

```json
"dependencies": [
    {
        "id": "swp",
        "name": "Ship/Weapon Pack",
        "version": "1.17.0"
    },
],
```

`mod_info.json`, `settings.json`, and `sounds.json` accept `#` comments and trailing commas. Keep what is already there.

## Phase 2: Styles, sounds, assets

### Engine style

Add only a new key `SHIT_SLB` to `data/config/engine_styles.json`, cloned from `SWP_EXCELSIOR`. Do not touch existing keys. Copy the engine fx textures from SWP into SHIT as new files:

- `graphics/SHIT/fx/SHIT_SLB_engineglow.png` (copied from `graphics/swp/fx/swp_exengineglow.png`)
- `graphics/SHIT/fx/SHIT_SLB_engineflame.png` (copied from `graphics/swp/fx/swp_exengineflame.png`)

Point `glowSprite` and `glowOutline` at those SHIT paths. Keep all multiplier values and `"type": "GLOW"`. Starlight Bunny changes engine color to blue: `engineColor` `[90, 170, 255, 255]`, `contrailColor` `[90, 170, 255, 25]`, `contrailCampaignColor` `[90, 170, 255, 75]`.

### Hull style

Add a new key `SHIT_SLB` to `data/config/hull_styles.json`, cloned from `EXCELSIOR`, without changing existing keys. Colors live here, in system JSON, and in Java constants. For Starlight Bunny:

- Green: `hyperspaceJitterColor` `[120, 255, 170, 200]`, `baseCampaignExplosionColor` / `baseCombatExplosionColor` / `combatExplosionNonFlashColorOverride` `[100, 255, 160, 255]`, `fighterRepairFlickerColor` / `fighterChipIconColor` / `weaponDisabledExplosionColor` `[100, 255, 170, 255]`, `shieldInnerColor` `[100, 255, 160, 75]`.
- Vent palette preserved from Excelsior: `fluxVentCoreColor` `[255, 100, 175, 255]`, `fluxVentFringeColor` `[225, 0, 200, 255]`.
- Keep `fluxVentTextureSheet`, damage decals, slot covers, shield ring color, and the SWP sound style sets (`engineLoopSet` `swp_engine_loop`, `engineAccelerateSet`, `empLoopSet`, shield and explosion sets) as they are, since SWP is a dependency.
- Set SHIT-owned vent sets: `"fluxLoopSet": "SHIT_SLB_vent_loop"`, `"ventFluxSet": "SHIT_SLB_vent_start"`.

### Settings and indicator

In `data/config/settings.json`, under `graphics`, add a new category with the indicator mapping used by the reactor renderer:

```json
"shit_indicators": {
    "shit_slb_indicator": "graphics/ui/icons/64x_circle.png"
}
```

Keep existing entries such as `fx.trail_clean`. The Java renderer calls `Global.getSettings().getSprite("shit_indicators", "shit_slb_indicator")`; the category and key must match exactly.

### Sounds

`data/config/sounds.json` uses `#` comments and trailing commas. Add new keys only, mapped to files that already exist in SHIT or the base game. Do not synthesize or add audio files. Starlight Bunny adds:

| Key | File | Pitch / volume |
|---|---|---|
| `SHIT_SLB_phase_activate` | `sounds/sfx_systems/phase_cloak_activate.ogg` (core) | 1.25 / 1.0 |
| `SHIT_SLB_phase_deactivate` | `sounds/sfx_systems/phase_cloak_deactivate.ogg` (core) | 1.25 / 1.0 |
| `SHIT_SLB_phase_collision` | `sounds/sfx_systems/phase_cloak_collision.ogg` (core) | 1.25 / 1.0 |
| `SHIT_SLB_vent_loop` | `sounds/SHIT/fx/SHIT_Systems/excelsior_vent_loop.ogg` | 1 / 1 |
| `SHIT_SLB_vent_start` | `sounds/SHIT/fx/SHIT_Systems/excelsior_vent_start.ogg` | 1 / 1 |
| `SHIT_SLB_PhaseShunt_activate` | `sounds/SHIT/fx/SHIT_Systems/temporal_shift.ogg` | 0.95 to 1.05 / 0.85 |
| `SHIT_SLB_PhaseShunt_impact` | `sounds/SHIT/fx/SHIT_Systems/excelsior_vent_start.ogg` | 1.12 to 1.18 / 0.8 |
| `SHIT_SLB_Cannon_Fire_0` | `sounds/SHIT/fx/SHIT_Weapons/chemrail_lv1_fire1.ogg` | 0.97 to 1.03 / 0.65 to 0.70 |
| `SHIT_SLB_Cannon_Fire_4` | `sounds/SHIT/fx/SHIT_Weapons/chemrail_lv2_fire1.ogg` | 0.97 to 1.03 / 0.70 to 0.76 |
| `SHIT_SLB_Cannon_Fire_12` | `sounds/SHIT/fx/SHIT_Weapons/chemrail_lv3_fire1.ogg` | 0.97 to 1.03 / 0.78 to 0.84 |
| `SHIT_SLB_Cannon_Fire_24` | `sounds/SHIT/fx/SHIT_Weapons/chemrail_lv4_fire1.ogg` | 0.97 to 1.03 / 0.86 to 0.92 |
| `SHIT_SLB_Cannon_Fire_40` | `sounds/SHIT/fx/SHIT_Weapons/Quasar_Pulse.ogg` | 0.97 to 1.03 / 0.75 to 0.82 |
| `SHIT_SLB_Cannon_Fire_60` | `sounds/SHIT/fx/SHIT_Weapons/Chaselight_Seeker.ogg` | 0.97 to 1.03 / 0.85 to 0.92 |

Vent loop and vent start use the object shape, not a flat list. They contain a `sounds` list and one entry per hull style key, including the ship's own style and the standard sizes:

```json
"SHIT_SLB_vent_loop": {
    "sounds": [
        {"file": "sounds/SHIT/fx/SHIT_Systems/excelsior_vent_loop.ogg", "pitch": 1, "volume": 1}
    ],
    "SHIT_SLB": {"sounds": [0], "pitch": 1, "volume": 1},
    "FIGHTER": {"sounds": [0], "pitch": 1, "volume": 1},
    "FRIGATE": {"sounds": [0], "pitch": 1, "volume": 1},
    "DESTROYER": {"sounds": [0], "pitch": 1, "volume": 1},
    "CRUISER": {"sounds": [0], "pitch": 1, "volume": 1},
    "CAPITAL_SHIP": {"sounds": [0], "pitch": 1, "volume": 1}
}
```

The number in `"sounds": [0]` is the index into the `sounds` list. Use `[0]` for every entry when there is one file.

Keep SWP sound keys that remain in cloned code only when SWP provides them. The Starlight Bunny reactor plays `swp_excelsior_boom1` to `swp_excelsior_boom4` on death and `swp_excelsior_vent` while venting; those keys are defined in SWP's `sounds.json`, not in SHIT.

## Phase 3: Java clones

### Why and which classes

Template behavior often hardcodes visual colors, hull base-id checks, sprite keys, sound keys, and ID prefixes in Java. Those classes cannot be reused unchanged by a clone with its own identity. Clone only the classes that need owned visuals or IDs, keep every number, threshold, and AI branch identical, and keep SWP helper calls through the dependency.

For Starlight Bunny:

| Clone source (SWP) | New SHIT file | New fully qualified class |
|---|---|---|
| `data/scripts/hullmods/SWP_ExcelsiorReactor.java` | `src/shit/slb/hullmods/SHIT_SLB_Reactor.java` | `shit.slb.hullmods.SHIT_SLB_Reactor` |
| `data/scripts/hullmods/SWP_PhaseDrive.java` | `src/shit/slb/hullmods/SHIT_SLB_PhaseDrive.java` | `shit.slb.hullmods.SHIT_SLB_PhaseDrive` |
| `data/scripts/shipsystems/SWP_ExcelsiorPhaseStats.java` | `src/shit/slb/shipsystems/SHIT_SLB_PhaseStats.java` | `shit.slb.shipsystems.SHIT_SLB_PhaseStats` |
| `data/scripts/shipsystems/SWP_PhaseShuntDriveStats.java` | `src/shit/slb/shipsystems/SHIT_SLB_PhaseShuntStats.java` | `shit.slb.shipsystems.SHIT_SLB_PhaseShuntStats` |
| `data/scripts/shipsystems/ai/SWP_PhaseShuntDriveAI.java` | `src/shit/slb/shipsystems/ai/SHIT_SLB_PhaseShuntAI.java` | `shit.slb.shipsystems.ai.SHIT_SLB_PhaseShuntAI` |
| `data/scripts/weapons/SWP_FluxShuntOnFireEffect.java` | `src/shit/slb/weapons/SHIT_SLB_CannonOnFireEffect.java` | `shit.slb.weapons.SHIT_SLB_CannonOnFireEffect` |

### What to change in each clone

Change imports, `package`, class name, and constructor names if any. Then replace every template-specific literal:

- Hullmod and system IDs and data keys: `SHIT_SLB_Reactor`, `SHIT_SLB_IndicatorRendererObject`, `SHIT_SLB_IndicatorRenderer`, `SHIT_SLB_death`, `SHIT_SLB_PhaseShunt`, and the hull base-id check `getHullSpec().getBaseHullId().startsWith("SHIT_SLB")`. Remove any `swp_excelsior` alternatives from hull checks.
- Indicator sprite: `Global.getSettings().getSprite("shit_indicators", "shit_slb_indicator")`. Indicator color constant to green `new Color(80, 255, 150, 255)`; keep start color white.
- Projectile ownership guards: every `startsWith("swp_excelsiorcannon_shot")` becomes `startsWith("SHIT_SLB_Cannon_shot")`. These appear in `SHIT_SLB_Reactor`, `SHIT_SLB_PhaseShuntStats` (two places), and `SHIT_SLB_PhaseShuntAI`.
- Weapon ID guard in the AI: `startsWith("swp_excelsiorcannon")` becomes `startsWith("SHIT_SLB_Cannon")`.
- System constants: `SHIT_SLB_PhaseShuntStats.BASE_RANGE = 700f`; AI imports and uses `SHIT_SLB_PhaseShuntStats.BASE_RANGE`.
- Colors: reactor glow `GLOW_COLOR_400 = new Color(0, 100, 50)`, `GLOW_COLOR_6000 = new Color(100, 255, 170)`; overload arc colors to green pair `[120, 255, 170]` and `[80, 240, 140]`. Keep reactor vent colors unchanged (`VENT_COLOR_CORE` `255, 100, 175`, `VENT_COLOR_CORE_DARK` `150, 0, 50`, `VENT_COLOR_FRINGE` `225, 0, 200`, `VENT_COLOR_FRINGE_DARK` `125, 0, 75`). Phase stats: `SPARK_COLOR = new Color(80, 255, 150)`, `GLOW_COLOR = new Color(20, 200, 100, 75)`. Phase shunt stats: `COLOR1 = new Color(120, 255, 170, 150)`, `COLOR2 = new Color(40, 230, 130)`, `COLOR3 = new Color(140, 255, 190)`.
- Sound IDs: `SHIT_SLB_PhaseShunt_impact` in `SHIT_SLB_PhaseShuntStats`. Keep `swp_excelsior_boom1` to `swp_excelsior_boom4` and `swp_excelsior_vent` in the reactor, since they resolve through the SWP dependency.
- Aux glow: the reactor still searches for a weapon named `SHIT_SLB_auxglow`. Because the hull defines no such slot, the block is inert; keep it or remove the lookup block, but do not leave a `swp_excelsior_auxglow` string.

Preserve all numeric logic. Examples from the SLB clone: phase cooldown reduction 60 percent and block on `adaptive_coils`; reactor beam and EMP damage reduction 50 percent, overload multiplier 50 percent, vent bonus 200 percent; phase shunt range 700 divided by `1 + fluxLevel`; cannon flux thresholds 6000, 4000, 2400, 1200, 400 with flux decreases 120, 100, 80, 60, 40, 20; phase stats repair, time flux, and afterimage behavior.

Keep SWP helper imports and calls as they are: `SWP_Util`, `SWP_Multi`, `SWP_AnamorphicFlare`, `SWP_BlockedHullmodDisplayScript`, `SWP_Trails`, plus GraphicsLib (`org.dark.shaders...`) and LazyLib (`org.lazywizard...`). They resolve at compile and run time through the declared dependencies.

### Register hullmods

Add rows to `data/hullmods/hull_mods.csv` using its existing 20-column header (`...,cost_capital,script,desc,short,sModDesc,sprite`). The `script` column holds the full class name. For Starlight Bunny:

- `Starlight Reactor` with id `shit_slb_reactor`, tags `codex_require_related`, `hidden` TRUE, zero cost columns, script `shit.slb.hullmods.SHIT_SLB_Reactor`, and a `%s` description adapted from SWP's Experimental Reactor.
- `Starlight Phase Drive` with id `shit_slb_phasedrive`, same tag and hidden pattern, script `shit.slb.hullmods.SHIT_SLB_PhaseDrive`, description adapted from SWP's Phase Drive.

Keep the multi-line quoted description style if you copy SWP text. Hullmod IDs in this CSV must match `builtInMods` in the `.ship` file.

### Register ship systems and system JSON

`data/shipsystems/ship_systems.csv` currently has the upgraded 28-column header:

```text
name,id,flux/second,f/s (base rate),f/s (base cap),flux/use,f/u (base rate),f/u (base cap),cr/u,max uses,regen,charge up,active,down,cooldown,toggle,noDissipation,noHardDissipation,hardFlux,noFiring,noTurning,noStrafing,noAccel,noShield,noVent,isPhaseCloak,tags,icon
```

Do not drop columns or shift values. Rewrite by header name with Python `csv` so existing rows keep their meaning, especially `Temporal Shift` / `M_Drive` (`max uses` 3, `regen` 0.07, `charge up` 0.04, `active` 0.15, `down` 0.85, `cooldown` 3, `noFiring` true, `noShield` false, icon `graphics/icons/hullsys/maneuvering_jets.png`). Append cloned rows, copying values from SWP rows by column name:

- `Phase Drive` / `SHIT_SLB_PhaseDrive` from `swp_excelsiorphase`: `charge up` 0.2, `down` 0.2, `cooldown` 3, `toggle` TRUE, `noHardDissipation` TRUE, `hardFlux` TRUE, `noFiring` TRUE, `noShield` TRUE, `isPhaseCloak` TRUE, tags `restricted, defensive, movement`, icon `graphics/icons/hullsys/phase_cloak.png`. The `isPhaseCloak` TRUE is required for phase drive behavior.
- `Phase Shunt` / `SHIT_SLB_PhaseShunt` from `swp_phaseshuntdrive`: `f/u (base cap)` 0.05, `max uses` 3, `regen` 0.25, `charge up` 0.1, `down` 0.25, `cooldown` 0.65, `hardFlux` TRUE, tags `restricted, defensive`, icon `graphics/icons/hullsys/quantum_disruptor.png`.

Create `data/shipsystems/SHIT_SLB_PhaseDrive.system`, cloned from `swp_excelsiorphase.system`:

- `id`: `SHIT_SLB_PhaseDrive`, `type`: `PHASE_CLOAK`, `aiType`: `PHASE_CLOAK`
- `statsScript`: `shit.slb.shipsystems.SHIT_SLB_PhaseStats`
- `phaseHighlight`: `_glow1`, `phaseDiffuse`: `_glow2` (selects `SHIT_SLB_glow1.png` and `SHIT_SLB_glow2.png` next to the sprite)
- `effectColor1`: `[120, 255, 170, 255]`, `effectColor2`: `[0, 220, 130, 255]`
- `engineGlowColor`: `[90, 170, 255, 255]`, `engineGlowContrailColor`: `[90, 170, 255, 0]`
- `useSound`: `SHIT_SLB_phase_activate`, `deactivateSound`: `SHIT_SLB_phase_deactivate`, `outOfUsesSound`: `SHIT_SLB_phase_collision`
- keep the remaining flags and multipliers from SWP.

Create `data/shipsystems/SHIT_SLB_PhaseShunt.system`, cloned from `swp_phaseshuntdrive.system`:

- `id`: `SHIT_SLB_PhaseShunt`, `type`: `STAT_MOD`, `aiType`: `CUSTOM`
- `aiScript`: `shit.slb.shipsystems.ai.SHIT_SLB_PhaseShuntAI`
- `statsScript`: `shit.slb.shipsystems.SHIT_SLB_PhaseShuntStats`
- `jitterColor`: `[120, 255, 170, 50]`, keep jitter copies and range
- `useSound`: `SHIT_SLB_PhaseShunt_activate`, `fadeActivationSoundOnChargedown`: false
- keep `aiHints` values.

Every script name in a `.system` JSON must be the fully qualified class name matching the compiled package and the `.java` package declaration.

## Phase 4: Weapons and projectiles

Clone weapons only when the built-in weapon's look or sound changes. If the template cannon can stay visually and audibly identical, referencing the template weapon directly may be enough; when it must change, clone the whole tier chain.

For Starlight Bunny, the Hypershunt Cannon gets green projectiles, SHIT sprites, and SHIT sound keys:

| File | Cloned from | Key changes |
|---|---|---|
| `data/weapons/SHIT_SLB_Cannon.wpn` | `swp_excelsiorcannon.wpn` | `id`: `SHIT_SLB_Cannon`; `turretSprite`: `graphics/SHIT/weapons/SHIT_SLB_Cannon.png`; `turretGlowSprite` and `hardpointGlowSprite`: `graphics/SHIT/weapons/SHIT_SLB_Cannon_Glow.png`; `glowColor`: `[90, 255, 150, 255]`; muzzle `particleColor`: `[90, 255, 150, 255]`; `projectileSpecId`: `SHIT_SLB_Cannon_shot` |
| `data/weapons/SHIT_SLB_Cannon_0.wpn`, `_4`, `_12`, `_24`, `_40`, `_60` | matching `swp_excelsiorcannon_*.wpn` | own `id`, `projectileSpecId` `SHIT_SLB_Cannon_shot_<tier>`, muzzle `particleColor` `[90, 255, 150, 255]`; empty sprites and offsets as in SWP |
| `data/weapons/proj/SHIT_SLB_Cannon_shot.proj` | `swp_excelsiorcannon_shot.proj` | `id`: `SHIT_SLB_Cannon_shot`; keep `spawnType` `BALLISTIC_AS_BEAM`, zero size, `collisionClass` `NONE`; `onFireEffect`: `shit.slb.weapons.SHIT_SLB_CannonOnFireEffect` |
| `data/weapons/proj/SHIT_SLB_Cannon_shot_0.proj` to `_60` | matching SWP tier `.proj` | own `id` `SHIT_SLB_Cannon_shot_<tier>`; `fringeColor` `[90, 255, 150, 255]`, `coreColor` `[255, 255, 255, 255]`, `glowColor` `[90, 255, 150, <original alpha>]` (for `_40` it is 70); keep length, width, `hitGlowRadius`, `glowRadius`, fade, scroll, `pixelsPerTexel`, `passThroughMissiles` identical |

Copy the two cannon sprites from SWP (`graphics/swp/weapons/swp_excelsiorcannon.png` and `_glow.png`) to `graphics/SHIT/weapons/SHIT_SLB_Cannon.png` and `SHIT_SLB_Cannon_Glow.png`. Keep the case of filenames exact; the game runs on case-sensitive filesystems for some players.

In the cloned on-fire effect (`SHIT_SLB_CannonOnFireEffect`):

- spawn the owned tier weapon spec IDs: `engine.spawnProjectile(ship, projectile.getWeapon(), "SHIT_SLB_Cannon_60", ...)` and likewise `_40`, `_24`, `_12`, `_4`, `_0`. The second argument to `spawnProjectile` is the weapon spec ID from the `.wpn` file, not a projectile spec ID. Because the dummy projectile is removed right after, the spawned tier projectile is what flies.
- play the owned sound keys `SHIT_SLB_Cannon_Fire_60`, `_40`, `_24`, `_12`, `_4`, `_0`, matching the same thresholds.
- keep flux thresholds 6000 / 4000 / 2400 / 1200 / 400, flux decreases 120 / 100 / 80 / 60 / 40 / 20, particle counts, arc counts, sizes, durations, and `engine.removeEntity(projectile)` unchanged.
- green colors: `COLOR_1 = new Color(120, 255, 170)`, `COLOR_2 = new Color(60, 240, 140)`, `COLOR_3 = new Color(0, 120, 70)`.
- keep `SWP_Trails.createIfNeeded()` and distortion calls through dependencies.

Add weapon rows to `data/weapons/weapon_data.csv`. SHIT's header has 41 columns, no `number` column, and a different order than SWP's 49-column header (for example `energy/shot` sits before `type` in SHIT, `tech/manufacturer` sits near the end, `for weapon tooltip>>` contains `>>`):

```text
name,id,tech/manufacturer,tags,rarity,tier,base value,range,damage/second,damage/shot,emp,impact,turn rate,OPs,ammo,ammo/sec,reload size,energy/shot,type,energy/second,chargeup,chargedown,burst size,burst delay,min spread,max spread,spread/shot,spread decay/sec,beam speed,proj speed,launch speed,flight time,proj hitpoints,customPrimary,customPrimaryHL,for weapon tooltip>>,primaryRoleStr,customAncillaryHL,noDPSInTooltip,hints,groupTag
```

Read SWP rows by id, copy values by column name into SHIT's header, and write with Python `csv` so quoting and embedded newlines survive. Values for Starlight Bunny, all named `Hypershunt Cannon`, manufacturer `Domain Culminum`, tier 3, type `ENERGY`, charge 0.25s down, OPs 25 on tiers:

- Base `SHIT_SLB_Cannon`: tags `restricted`, base value 9000, range 600, damage/shot 220, emp 220, OPs 50, energy/shot 20, hints `SYSTEM,SHOW_IN_CODEX`, and the custom tooltip text about draining flux per shot and scaling damage with flux.
- Tiers `_0`, `_4`, `_12`, `_24`, `_40`, `_60`: range 600, 625, 650, 675, 700, 725; damage/shot and emp 20, 60, 100, 140, 180, 220; energy/shot 20, 40, 60, 80, 100, 120; hints `SYSTEM`; blank tags and blank base value.

Projectile and weapon IDs must keep the shared prefixes `SHIT_SLB_Cannon_shot` and `SHIT_SLB_Cannon`, because the cloned reactor and phase shunt guards match those prefixes.

## Phase 5: Build, test, report

Compilation, jar packaging, validation, the temporary test copy and test mission, launching, and reporting are covered in [build-and-test.md](build-and-test.md). Read [pitfalls.md](pitfalls.md) before finishing; it lists the failure modes seen in this mod. For a one-shot request written by a non-technical user, the matching template is in [one-shot-prompt.md](one-shot-prompt.md). Static checking is done with [scripts/validate_mod.py](../../scripts/validate_mod.py):

```bash
python3 scripts/validate_mod.py --ship SHIT_SLB
```

The optional skill wrapper is [.opencode/skills/starsector-ship-clone/SKILL.md](../../.opencode/skills/starsector-ship-clone/SKILL.md). The reference design and plan for the worked example are [Starlight Bunny design](../superpowers/specs/2026-12-24-starlight-bunny-design.md) and [Starlight Bunny plan](../superpowers/plans/2026-12-24-starlight-bunny.md).

### Worked file list for `SHIT_SLB`

Created:

- `data/hulls/SHIT_SLB.ship`
- `data/variants/SHIT_SLB/SHIT_SLB_Prototype.variant`
- `data/shipsystems/SHIT_SLB_PhaseDrive.system`
- `data/shipsystems/SHIT_SLB_PhaseShunt.system`
- `data/weapons/SHIT_SLB_Cannon.wpn` and `SHIT_SLB_Cannon_0.wpn`, `_4`, `_12`, `_24`, `_40`, `_60`
- `data/weapons/proj/SHIT_SLB_Cannon_shot.proj` and `SHIT_SLB_Cannon_shot_0.proj`, `_4`, `_12`, `_24`, `_40`, `_60`
- `graphics/SHIT/fx/SHIT_SLB_engineglow.png`, `graphics/SHIT/fx/SHIT_SLB_engineflame.png`
- `graphics/SHIT/weapons/SHIT_SLB_Cannon.png`, `graphics/SHIT/weapons/SHIT_SLB_Cannon_Glow.png`
- `src/shit/slb/hullmods/SHIT_SLB_PhaseDrive.java`
- `src/shit/slb/hullmods/SHIT_SLB_Reactor.java`
- `src/shit/slb/shipsystems/SHIT_SLB_PhaseStats.java`
- `src/shit/slb/shipsystems/SHIT_SLB_PhaseShuntStats.java`
- `src/shit/slb/shipsystems/ai/SHIT_SLB_PhaseShuntAI.java`
- `src/shit/slb/weapons/SHIT_SLB_CannonOnFireEffect.java`

Modified:

- `mod_info.json` (adds the `swp` dependency)
- `data/hulls/ship_data.csv` (one `SHIT_SLB` row)
- `data/strings/descriptions.csv` (four `SHIT_SLB*` rows)
- `data/hullmods/hull_mods.csv` (two rows)
- `data/shipsystems/ship_systems.csv` (28-column header, `SHIT_SLB_PhaseDrive` and `SHIT_SLB_PhaseShunt` rows, existing rows preserved by column name)
- `data/weapons/weapon_data.csv` (seven rows)
- `data/config/engine_styles.json` (`SHIT_SLB`)
- `data/config/hull_styles.json` (`SHIT_SLB`)
- `data/config/settings.json` (`shit_indicators.shit_slb_indicator`)
- `data/config/sounds.json` (new keys listed in Phase 2 and Phase 4)
- `jars/SHIT.jar` (rebuilt with `author/modname/SHITPlugin.class` and all `shit/slb/...` classes)

Reused, already present before the clone:

- `graphics/SHIT/ships/starlightbunny/SHIT_SLB.png` and its `_glow1.png` / `_glow2.png`
- `sounds/SHIT/fx/SHIT_Systems/` and `sounds/SHIT/fx/SHIT_Weapons/` audio files listed in Phase 2
- `src/author/modname/SHITPlugin.java`

No new sound files and no edits to SWP were made for this clone.
