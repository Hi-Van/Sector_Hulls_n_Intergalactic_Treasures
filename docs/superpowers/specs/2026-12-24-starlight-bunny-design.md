# Starlight Bunny Design

## Intent

Add a separate, SWP-dependent clone of the Excelsior to the **Sector Hulls N' Intergalactic Treasures (SHIT)** mod, built around the Starlight Bunny sprite that already exists in the mod. It must retain the Excelsior's reverse-flux handling and mechanics while having its own identity, hull, systems, visuals, sounds, and default fit.

## Goals

- New hull `SHIT_SLB` ("Starlight Bunny") in SHIT, not a skin override and not an edit to SWP.
- Copy Excelsior's combat behavior and stats: hull/flux/OP/speed/turn, Phase Drive, Phase Shunt, Experimental Reactor behavior, built-in flux-scaling Hypershunt Cannon, and hullmods.
- Use the existing Starlight Bunny sprite and glow layers.
- Green phase/glow visuals, blue engine burn, Excelsior vent palette unchanged.
- Different Hypershunt Cannon sounds using existing sound files already shipped in SHIT.
- Default "Prototype"-style fit with twin vanilla `amsrm` launchers in the two missile slots.
- Obtainable via a rare blueprint and documented in codex/strings.

## Non-goals

- No edits to SWP files, no replacement of SWP hull `swp_excelsior`.
- No new recording/synthesis of audio and no new external art dependencies beyond sprites copied/recolored from assets already in the installed packs.
- No stat-balance pass: performance values stay identical to Excelsior unless geometry must fit the new sprite.

## Approaches

1. **SWP-dependent clone (chosen)** — own SHIT hull, configs, variants, styles, sounds and cloned behavior scripts that depend on SWP/GraphicsLib/LazyLib. Preserves exact Excelsior handling while allowing independent looks, sounds, and future balance changes.
2. **Standalone reimplementation** — replace SWP scripts/hullmods/weapons with independent code. Too large for this request and risks changing feel.
3. **Skin-only .skin file on top of `swp_excelsior`** — least work, but not a separate ship and cannot own sounds/systems/base kit.

## Constraints

- Game version: Starsector 0.98.5a-RC10 (`mod_info.json` currently `0.98`).
- Required dependency: Ship/Weapon Pack (`id: swp`, tested against 1.17.0), which in turn requires LazyLib and GraphicsLib.
- Jar output: `jars/SHIT.jar`; source in `src/`.
- No git repository in the mod folder; work is done in place without commits.

## Design

### Identity

- Display name: **Starlight Bunny**; hull id `SHIT_SLB`; hull size `FRIGATE`; style `SHIT_SLB`.
- Sprite: `graphics/SHIT/ships/starlightbunny/SHIT_SLB.png` (102x107), with existing `SHIT_SLB_glow1.png` / `SHIT_SLB_glow2.png`.
- `ship_data.csv` row: copy Excelsior values (16 fleet points, 750 hull, 150 armor, 5000 flux, 625 capacity, 50 dissipation, 35 OP, 200 speed / 200 accel / 150 decel, 90 turn / 360 turn accel, mass 100, PHASE shield, phase cost 0 / upkeep -0.25, crew 1/5, cargo 10, fuel 20, 1 fuel/ly, range 20, max burn 11, value 90000, CR 10/40/120/0.25, supplies 20/20). Manufacturer/designation: `Domain Culminum` / `Superfrigate`. Tags: `rare_bp, no_autofit, req_military, no_dealer`. Hints: `PHASE`. Unique row number `506`.
- `system id`: `SHIT_SLB_PhaseShunt`; `defense id`: `SHIT_SLB_PhaseDrive`.
- Geometry for new sprite: center `[51, 54]`, collisionRadius `60`, shieldCenter `[4, 0]`, shieldRadius `52.5`. Weapon slots: built-in cannon `WS0001` at ship-local `[19, 0]` (forward center on new nose), missile hardpoints `WS0002`/`WS0003` at `[9.5, 23]` / `[9.5, -23]` (unchanged positions; map to the new shoulders). Engine slots unchanged from Excelsior (`[-31,0]`, `[-24, ±16.5]`) using style `SHIT_SLB`. Bounds polygon traced from the SLB alpha silhouette.
- Built-in mods: `shit_slb_reactor`, `shit_slb_phasedrive`, `high_maintenance`, `phasefield`, `delicate`.
- Built-in weapon: `WS0001` -> `SHIT_SLB_Cannon`. No decorative auxglow weapon; the reactor glow block is adapted/removed since the Excelsior overlay art does not fit the new sprite.

### Visuals

- Phase Drive: `phaseHighlight: "_glow1"`, `phaseDiffuse: "_glow2"` selects existing `SHIT_SLB_glow1/2.png`; effect colors green (`[120,255,170,255]`, `[0,220,130,255]`); phase engine glow blue.
- Reactor clone (`SHIT_SLB_Reactor`): weapon/explosion/indicator glow colors are green (`GLOW_COLOR_400 = (0,100,50)`, `GLOW_COLOR_6000 = (100,255,170)`); vent colors keep Excelsior's original magenta palette (`VENT_COLOR_*` unchanged); indicator color green; sound IDs keep Excelsior's SWP sound keys for vent/death (SWP is a dependency).
- Engine style `SHIT_SLB`: cloned from `SWP_EXCELSIOR`, blue engine color (`[90,170,255,255]`), blue contrail, copied engine glow/flame textures under `graphics/SHIT/fx/SHIT_SLB_engineglow.png` / `SHIT_SLB_engineflame.png`.
- Hull style `SHIT_SLB`: green explosions/jitter/shield-inner; vent colors unchanged (`[255,100,175,255]` core, `[225,0,200,255]` fringe); engine loop/accelerate/EMP/shield sound sets from SWP; `fluxLoopSet: SHIT_SLB_vent_loop`, `ventFluxSet: SHIT_SLB_vent_start` using SHIT's own copies in `sounds/SHIT/fx/SHIT_Systems/`.
- Weapon sprites for the built-in cannon copied into SHIT graphics; cannon projectile/muzzle/glow colors changed to green.

### Mechanics clone

- `SHIT_SLB_PhaseShuntStats` + `SHIT_SLB_PhaseShuntAI`: exact copies of `SWP_PhaseShuntDriveStats` / `SWP_PhaseShuntDriveAI` with: colors changed to green, own base-range constant, own projectile/weapon prefix (`SHIT_SLB_Cannon`) in the friendly-shot guards, and own system id. Logic, cooldowns, flux gain rules and AI behavior unchanged.
- `SHIT_SLB_PhaseStats`: copy of `SWP_ExcelsiorPhaseStats` with green spark/glow colors and own system ID; repair/time-flux behavior unchanged.
- `SHIT_SLB_Reactor`: copy of `SWP_ExcelsiorReactor` with own data keys, own hull base-id check (`SHIT_SLB`), own indicator sprite category `shit_indicators`/`shit_slb_indicator`, own projectile prefix guards, green glow, original vent colors, original sound keys for vent/death. Beam/EMP damage mods, overload, vent rate, death explosion flux arcs, weapon-glow behavior and shot guards preserved.
- `SHIT_SLB_PhaseDrive` hullmod: copy of `SWP_PhaseDrive` under own id (phase cooldown reduction 60%, blocks `adaptive_coils`).
- `SWP_Util` and `SWP_Multi` helper calls remain SWP-library dependencies.

### Hypershunt Cannon clone

- Own weapon/projectile specs, cloned from SWP:
  - Base `SHIT_SLB_Cannon.wpn` with `projectileSpecId: SHIT_SLB_Cannon_shot`.
  - Dummy `SHIT_SLB_Cannon_shot.proj` with `onFireEffect: shit.slb.weapons.SHIT_SLB_CannonOnFireEffect`.
  - Tier weapons `SHIT_SLB_Cannon_0`, `_4`, `_12`, `_24`, `_40`, `_60` and matching `SHIT_SLB_Cannon_shot_0/4/12/24/40/60.proj`.
- `SHIT_SLB_CannonOnFireEffect` is a copy of `SWP_FluxShuntOnFireEffect` with the same flux thresholds (400/1200/2400/4000/6000), same flux decreases, particle counts and arcs scaled unchanged; spawns own tier weapons; plays SHIT sound keys; colors changed to green.
- Weapon data rows copied from SWP rows (same numbers: range 600-725, damage 20-220, EMP 20-220, energy/shot 20-120, charge 0.25s, OPs 25) with own IDs; base weapon row kept in codex.
- Cannon sound keys in `data/config/sounds.json` use only existing SHIT sound files:
  - `SHIT_SLB_Cannon_Fire_0` -> `chemrail_lv1_fire1.ogg`, `_4` -> `chemrail_lv2_fire1.ogg`, `_12` -> `chemrail_lv3_fire1.ogg`, `_24` -> `chemrail_lv4_fire1.ogg`, `_40` -> `Quasar_Pulse.ogg` (pitch 1.05), `_60` -> `Chaselight_Seeker.ogg` (pitch 1.10), each with small pitch variation sets and moderate volume.
- Projectile spec colors changed from pink (`255,100,150`) to green (`90,255,150` fringe, `[255,255,255]` core, `[90,255,150]` glow with same alpha progression); muzzle flash particleColor green.

### Base variant & strings

- `data/variants/SHIT_SLB/SHIT_SLB_Prototype.variant`: `displayName: "Prototype"`, `hullId: SHIT_SLB`, `fluxCapacitors: 10`, `fluxVents: 0`, `goalVariant: true`, hullMods `["fluxbreakers","autorepair","hardened_subsystems"]`, `permaMods: []`, `sMods: []`, weapon groups: linked `WS0001: SHIT_SLB_Cannon`; alternating `WS0002: amsrm`, `WS0003: amsrm`.
- Strings in `data/strings/descriptions.csv` for `SHIT_SLB` (ship), `SHIT_SLB_Cannon` (weapon), `SHIT_SLB_PhaseDrive` and `SHIT_SLB_PhaseShunt` (ship systems). Own short lore copy referencing the Starlight Bunny.
- Hullmod definitions in new `data/hullmods/hull_mods.csv` for `shit_slb_reactor` and `shit_slb_phasedrive`; own indicator mapping added to `data/config/settings.json`.

## Success criteria

- Static validation: all new JSON/CSV parse, IDs cross-reference consistently (hull, mods, systems, weapons, projectiles, sounds, sprites, variant), SWP dependency declared.
- Java sources compile with 0 errors into `jars/SHIT.jar` against Starsector 0.98.5a API + LazyLib + compiled GraphicsLib + SWP.jar.
- If the full game test can be launched with deps present, mod loads without errors; otherwise state that in-game visual/feel verification remains for the user.
