# One-shot requests for non-technical users

You do not need to know hull ids, Java classes, jar files, classpaths, CSV headers, or how the game loads mods. Describe the ship you want in plain language, point to the art, and say what should change and what should stay the same. The agent figures out the rest and handles building, validating, and testing.

If you want a single message that the agent can execute without follow-up questions, use the template below and replace every `[...]` with your answer.

## Copy-paste prompt template

```text
Please add a new ship to the SHIT mod.

Ship name: [ship name]
Template ship: [template ship name] from [source: base game, Ship/Weapon Pack, or another mod]
Art: [path to the sprite file and any glow layers, or attached file, or "same art as the template"]
Look and feel: [colors for phase effects, glow, engine burn, explosions, vent palette, etc., or "same as template"]
Sounds: [which existing sound files or sound style to use for weapons and systems, or "same as template"]
Default loadout: [weapons for each mount, or "same as template"]
Stats and mechanics: [either "keep the template's stats and mechanics unchanged" or the exact changes you want]
How it is obtained: [for example "rare blueprint", or a specific requirement; if omitted, use a rare blueprint]

Make it a separate new hull in SHIT, not a skin, and do not edit the template mod or the base game. Rebuild the mod, run the static validation, and test it in a temporary game copy with a temporary test mission. Do not leave test files in the real mod. Report exactly what you verified; if the game cannot be launched, say so and list what remains untested.
```

Short requests also work. A single paragraph like the Starlight Bunny example below is enough when the name, template, art, changes, and things to keep are all named.

## What the agent decides without asking

The agent handles every technical detail on its own, including:

- Hull id, short code, variant id, Java package and class names, and data keys.
- Which files to create or clone, where they live in the mod, and how ids cross-reference.
- Fitting ship geometry, slots, engines, and bounds to the new sprite.
- Copying needed assets into the mod under new paths and picking sensible existing sound files when asked for a sound change without exact files.
- Rebuilding `jars/SHIT.jar` with all required classes, including the mod plugin.
- Static validation, temporary test copy and mission setup, classpath and dependency setup, launching the game, and checking logs.
- Strings and codex descriptions, and a rare blueprint as the default source.

Never ask the user to choose ids, handle file paths for mod internals, edit data files, run compiler or validation commands, or set up the test mission.

## What to ask about

Ask only when something would change the deliverable or is genuinely missing:

- The ship name is missing.
- No art is given and no suitable existing art can be found in the mod. Look for matching art in the mod first, then ask for the sprite.
- The template ship or its source mod is unclear or ambiguous.
- The user asks for balance or behavior changes but did not say which numbers or which direction and amount. Ask for the specific values; otherwise keep the template's stats and mechanics.

If the request already names the ship, template, art, colors, sounds, and loadout, start building and testing without stopping to ask process questions. Treat "same as template" as a complete answer for that field.

## Example 1: full request with a dependent template (Starlight Bunny)

```text
Add a new ship to SHIT called Starlight Bunny. It should be a separate new hull cloned from the Excelsior in Ship/Weapon Pack (not a skin, and don't edit SWP). Use the Starlight Bunny sprite and glow layers already in the mod at graphics/SHIT/ships/starlightbunny/ (SHIT_SLB.png, SHIT_SLB_glow1.png, SHIT_SLB_glow2.png). Make the phase and glow visuals green and the engine burn blue, keep the Excelsior's magenta vent colors, and make the hull explosions and shield glow green. Give the built-in Hypershunt Cannon its own firing sounds using existing sound files from SHIT (chemrail sounds for the low flux tiers, Quasar_Pulse.ogg, and Chaselight_Seeker.ogg for the top tiers) instead of the Excelsior's cannon sounds. Keep the Excelsior's stats, mechanics, and built-in mods unchanged. The default loadout should be a Prototype-style fit: the built-in cannon linked and twin AMSRM launchers in the two missile slots. Make it obtainable from a rare blueprint and give it codex text. Rebuild the mod, validate it, and test it in the game, then tell me what you checked.
```

## Example 2: simple base game clone with one visual change

```text
Add a new ship to SHIT called Ember Wren. Clone the Lasher from the base game and don't edit the base game files. Use the sprite attached to this message for the hull art. Keep the Lasher's stats, mechanics, and default loadout the same, but change the engine burn color to orange and the hull explosion and shield glow colors to warm orange. Make it a rare blueprint ship with codex text. Rebuild, validate, and test it in game.
```

## Example 3: explicit balance changes

```text
Add a new ship to SHIT called Frostfang. Clone the Wolf from the base game. Use the art at /Users/me/Downloads/frostfang.png and reuse the Wolf's glow layers if glow layers are needed. Give it a pale cyan engine burn; keep everything else about its look the same as the Wolf. For balance, raise its flux capacity and flux dissipation by 15% and give it 10 extra ordnance points; keep all other stats and mechanics unchanged. Keep the Wolf's default loadout. Make it a rare blueprint ship and test it in game.
```

## Before you send

- Include the ship name and which ship it is cloned from, including the mod name if it is not from the base game.
- Give the art as a file path or an attachment. Existing art in the mod can be named by its folder or file name.
- List what should change (colors, sounds, loadout, balance) and say what should stay the same.
- Do not include build instructions, ids, or file layout details; the agent derives those from the template and the request.
