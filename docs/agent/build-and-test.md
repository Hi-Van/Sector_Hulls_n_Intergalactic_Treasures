# Build and test

This is the build and in-game test procedure that was used for the Starlight Bunny (`SHIT_SLB`) update. Use it for every clone added to SHIT. See [pitfalls.md](pitfalls.md) for failure symptoms and fixes, [workflow.md](workflow.md) for cloning steps, and [one-shot-prompt.md](one-shot-prompt.md) for the user-facing request format.

Run commands from a bash shell. All paths below were checked on this machine.

## Environment paths

| Item | Path |
|---|---|
| Mod root | `/Users/van/Projects/Sector_Hulls_n_Intergalactic_Treasures` |
| Game Java root (API jars, core data) | `/Users/van/Downloads/Starsector.app/Contents/Resources/Java` |
| Bundled Java (OpenJDK 17 x86_64 under Rosetta on Apple Silicon) | `/Users/van/Downloads/Starsector.app/Contents/Home/bin/java` |
| Bundled `javac` | `/Users/van/Downloads/Starsector.app/Contents/Home/bin/javac` (not executable, do not call directly) |
| Launcher script to copy for tests | `/Users/van/Downloads/Starsector.app/Contents/MacOS/starsector_mac.sh` |
| Ship/Weapon Pack folder | `/Users/van/Downloads/Ship and Weapon Pack` |
| SWP jar | `/Users/van/Downloads/Ship and Weapon Pack/jars/SWP.jar` |
| OpenCode temp root | `/private/var/folders/fm/sj61zh190dd58d1765x2ff880000gn/T/opencode` |
| Prepared LazyLib jar (from LazyLib 3.0) | `/private/var/folders/fm/sj61zh190dd58d1765x2ff880000gn/T/opencode/deps/lazylib/LazyLib/jars/LazyLib.jar` |
| Prepared GraphicsLib classes for compile only | `/private/var/folders/fm/sj61zh190dd58d1765x2ff880000gn/T/opencode/deps/graphics_out_real` |
| Prepared GraphicsLib mod for the temp test | `/private/var/folders/fm/sj61zh190dd58d1765x2ff880000gn/T/opencode/slb_game_test/mods/GraphicsLib` |

The bundled Java is the compiler. `bin/javac` exists but is not executable, so invoke the compiler module with `java -m jdk.compiler/com.sun.tools.javac.Main`.

`deps/` and `slb_game_test/mods/GraphicsLib` are working caches inside the OpenCode temp folder. They are not part of the mod. If that temp path does not exist, use a new directory from `mktemp -d` for `OPENCODE_TMP`. If the dependency caches are gone, see "Dependency mods for the temp test" below.

## Set up the build directory

Start a fresh shell block with these variables. `WORK` is only for compile and packaging outputs.

```bash
OPENCODE_TMP="/private/var/folders/fm/sj61zh190dd58d1765x2ff880000gn/T/opencode"
GAME_ROOT="/Users/van/Downloads/Starsector.app/Contents/Resources/Java"
JAVA="/Users/van/Downloads/Starsector.app/Contents/Home/bin/java"
MOD="/Users/van/Projects/Sector_Hulls_n_Intergalactic_Treasures"
SWP_JAR="/Users/van/Downloads/Ship and Weapon Pack/jars/SWP.jar"
SWP_MOD="/Users/van/Downloads/Ship and Weapon Pack"
LAZY_JAR="$OPENCODE_TMP/deps/lazylib/LazyLib/jars/LazyLib.jar"
GLIB_CLASSES="$OPENCODE_TMP/deps/graphics_out_real"
WORK="$OPENCODE_TMP/shit-clone-build"

rm -rf "$WORK"
mkdir -p "$WORK/swp_classes" "$WORK/out"
```

## Compile the Java sources

### Step 1: extract only the class files from SWP.jar

`SWP.jar` contains both `.class` and `.java` entries (216 classes and 130 Java sources in SWP 1.17.0). If `SWP.jar` is put directly on the javac classpath, javac finds the `.java` entries and tries to compile SWP sources, which then fails on missing MagicLib, LunaLib, and XStream classes. Extract only `*.class` entries into a temp directory and put that directory on the classpath instead.

```bash
python3 - "$SWP_JAR" "$WORK/swp_classes" <<'PY'
import sys, zipfile
jar, out = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(jar) as z:
    n = 0
    for name in z.namelist():
        if name.endswith(".class"):
            z.extract(name, out)
            n += 1
print("extracted classes:", n)
PY
```

Expected output for SWP 1.17.0: `extracted classes: 216`.

Never put `SWP.jar` itself on the javac classpath. Never copy extracted SWP classes into `jars/SHIT.jar`.

### Step 2: list all mod sources

Compile the whole `src/` tree, including the existing plugin `src/author/modname/SHITPlugin.java` and every new `src/shit/...` class. Missing `SHITPlugin.class` breaks mod load because `mod_info.json` names it as `modPlugin`.

```bash
cd "$MOD"
find src -name '*.java' | sort > "$WORK/sources.txt"
cat "$WORK/sources.txt"
```

For the Starlight Bunny tree the list has 7 files: `src/author/modname/SHITPlugin.java`, `src/shit/slb/hullmods/SHIT_SLB_PhaseDrive.java`, `src/shit/slb/hullmods/SHIT_SLB_Reactor.java`, `src/shit/slb/shipsystems/SHIT_SLB_PhaseStats.java`, `src/shit/slb/shipsystems/SHIT_SLB_PhaseShuntStats.java`, `src/shit/slb/shipsystems/ai/SHIT_SLB_PhaseShuntAI.java`, and `src/shit/slb/weapons/SHIT_SLB_CannonOnFireEffect.java`.

### Step 3: compile

List the API jars explicitly. In this environment `-cp "$GAME_ROOT/*"` did not resolve the API classes, while the explicit list below compiled cleanly.

```bash
GAME_CP="$GAME_ROOT/starfarer.api.jar:$GAME_ROOT/starfarer_obf.jar:$GAME_ROOT/fs.common_obf.jar:$GAME_ROOT/fs.sound_obf.jar:$GAME_ROOT/lwjgl.jar:$GAME_ROOT/lwjgl_util.jar:$GAME_ROOT/json.jar:$GAME_ROOT/log4j-1.2.9.jar:$GAME_ROOT/commons-compiler.jar:$GAME_ROOT/janino.jar:$GAME_ROOT/jinput.jar:$GAME_ROOT/jogg-0.0.7.jar:$GAME_ROOT/jorbis-0.0.15.jar:$GAME_ROOT/xstream-1.4.10.jar:$GAME_ROOT/txw2-3.0.2.jar:$GAME_ROOT/jaxb-api-2.4.0-b180830.0359.jar:$GAME_ROOT/webp-imageio-0.1.6.jar"
CP="$GAME_CP:$LAZY_JAR:$WORK/swp_classes:$GLIB_CLASSES"

"$JAVA" -m jdk.compiler/com.sun.tools.javac.Main -nowarn \
  -d "$WORK/out" -cp "$CP" @"$WORK/sources.txt"
echo "javac exit: $?"
```

Expected: `javac exit: 0` and no error lines. List the output:

```bash
find "$WORK/out" -name '*.class' | sort
```

The compile produces `author/modname/SHITPlugin.class`, the new `shit/...` classes, and their inner classes such as `SHIT_SLB_Reactor$IndicatorRenderer.class` and `SHIT_SLB_PhaseShuntAI$1.class`.

Compile-only dependencies: LazyLib comes from `$LAZY_JAR`; GraphicsLib classes come from `$GLIB_CLASSES`; SWP helper classes (`SWP_Util`, `SWP_Multi`, `SWP_Trails`, `SWP_AnamorphicFlare`, and similar) come from `$WORK/swp_classes`. None of those dependency classes belong in `SHIT.jar`.

## Package jars/SHIT.jar

Package every `.class` file under `$WORK/out`, preserving package directories. Do not include stub GraphicsLib classes or extracted SWP classes.

```bash
python3 - "$WORK/out" "$MOD/jars/SHIT.jar" <<'PY'
import sys, os, zipfile
out_dir, jar_path = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(jar_path, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(out_dir):
        for f in sorted(files):
            if f.endswith(".class"):
                full = os.path.join(root, f)
                z.write(full, os.path.relpath(full, out_dir).replace(os.sep, "/"))
PY

unzip -l "$MOD/jars/SHIT.jar"
```

Check the listing before moving on. The jar must contain `author/modname/SHITPlugin.class` and every new script class, and must not contain any `MissionDefinition.class` or `org/dark/shaders/` entries:

```bash
unzip -l "$MOD/jars/SHIT.jar" | grep -E 'author/modname/SHITPlugin\.class|shit/slb/'
unzip -l "$MOD/jars/SHIT.jar" | grep -E 'MissionDefinition|org/dark/shaders|data/scripts' || echo "no test or dependency classes in jar"
```

The Starlight Bunny jar has 15 entries, all under `author/` or `shit/slb/`.

## Static validation

Run the mod validator from the mod root with the new hull id and confirm both the exit code and the `VALIDATION OK` line:

```bash
cd "$MOD"
python3 scripts/validate_mod.py --ship SHIT_SLB
echo "validator exit: $?"
```

Expected for the shipped validator on Starlight Bunny: a pre-existing warning that `data/weapons/SHIT_SLB_Glow.wpn` duplicates id `SHIT_Empyrean_Glow` from `data/weapons/SHIT_Empyrean_Glow.wpn`, then `VALIDATION OK (227 checks)` and `validator exit: 0`. Report that warning; do not edit those pre-existing weapons as part of a clone. The earlier temporary validation script used during implementation reported 451 checks, so its count differs from the shipped validator. Replace `SHIT_SLB` with the new hull id for other clones.

If `scripts/validate_mod.py` is missing or fails, report that exact result. Do not edit generated validation output and do not claim the check passed. Fix the mod data or jar instead.

## Temporary copy for the game test

Never test in the real mod folder and never launch the game directly against it. Build a temporary tree with its own `mods`, `logs`, `saves`, and `shots` folders. Test-only files (test mission, dependency mods, launcher script) live under this temp tree and are deleted afterwards.

```bash
T="$OPENCODE_TMP/shit-clone-game-test"
rm -rf "$T"
mkdir -p "$T/mods" "$T/logs" "$T/saves" "$T/shots"
```

### Copy SHIT without dev files

```bash
rsync -a \
  --exclude '.idea' --exclude 'out' --exclude 'src' --exclude 'docs' \
  --exclude 'scripts' --exclude '.opencode' --exclude '*.iml' \
  "$MOD/" "$T/mods/Sector_Hulls_n_Intergalactic_Treasures/"
```

The folder name inside `mods/` does not set the mod id; `mod_info.json` does (`"id": "SHIT"`). The temp copy has the real `jars/SHIT.jar` at this point, with no test mission in it.

### Dependency mods for the temp test

SWP 1.17.0 requires `lw_lazylib` 3.0.0 and `shaderLib` (GraphicsLib) 1.12.4. The test needs all three enabled:

```bash
cp -R "$OPENCODE_TMP/deps/lazylib/LazyLib" "$T/mods/LazyLib"
cp -R "$SWP_MOD" "$T/mods/Ship and Weapon Pack"
rsync -a --exclude cache "$OPENCODE_TMP/slb_game_test/mods/GraphicsLib/" "$T/mods/GraphicsLib/"
```

Notes about the dependency copies:

- LazyLib: the prepared copy is the LazyLib 3.0 release (mod id `lw_lazylib`, jar under `jars/LazyLib.jar`). A normal installed LazyLib mod folder can replace it.
- SWP: always copy the folder or extract the archive into temp. Never edit or launch against `/Users/van/Downloads/Ship and Weapon Pack` in place.
- GraphicsLib: the game had no full GraphicsLib install, so the prepared temp copy was built from the GraphicsLib source archive under `$OPENCODE_TMP/deps/graphicslib`. It carries mod id `shaderLib`, its `mod_info.json` version is set to `1.12.4` so it satisfies SWP's dependency check, `GRAPHICS_OPTIONS.ini` sits at the mod root (otherwise the mod reports a missing shader settings error), and `jars/Graphics.jar` holds the compiled classes. If the prepared copy is still present, reuse it. If `$OPENCODE_TMP/deps` is gone, rebuild from `deps/graphicslib.zip` only if that archive also survives; otherwise ask the user for LazyLib 3.0 and GraphicsLib 1.12.4 release folders, copy them into the temp area, and update `LAZY_JAR`, `GLIB_CLASSES`, and the copy commands. Never install into the game bundle or write into the real SWP folder.

For compile-only work, `$GLIB_CLASSES` plus `$LAZY_JAR` is enough; the game test additionally needs the real GraphicsLib mod files above.

### Enable the mods

```bash
cat > "$T/mods/enabled_mods.json" <<'JSON'
{"enabledMods": ["lw_lazylib", "SHIT", "swp", "shaderLib"]}
JSON
```

The ids are the mod ids from each `mod_info.json`: `lw_lazylib`, `SHIT`, `swp`, `shaderLib`. Alternatively the user can tick the same four mods in the launcher; the launcher rewrites `enabled_mods.json` when the game starts.

## Add a temporary test mission

All of this goes into the temp copy (`$T/mods/Sector_Hulls_n_Intergalactic_Treasures`), never into `$MOD`. The mission id `slb_test` and title "Starlight Bunny Test" match the worked session; change the hull id, variant id, and title for another clone.

### Step 1: write and compile MissionDefinition.java

```bash
SHIP_MOD="$T/mods/Sector_Hulls_n_Intergalactic_Treasures"
mkdir -p "$SHIP_MOD/data/missions/slb_test" \
         "$T/mission_src/data/missions/slb_test" \
         "$T/mission_out"

cat > "$T/mission_src/data/missions/slb_test/MissionDefinition.java" <<'JAVA'
package data.missions.slb_test;
import com.fs.starfarer.api.fleet.FleetGoal;
import com.fs.starfarer.api.fleet.FleetMemberType;
import com.fs.starfarer.api.mission.FleetSide;
import com.fs.starfarer.api.mission.MissionDefinitionAPI;
import com.fs.starfarer.api.mission.MissionDefinitionPlugin;
public class MissionDefinition implements MissionDefinitionPlugin {
  @Override public void defineMission(MissionDefinitionAPI api) {
    api.initFleet(FleetSide.PLAYER, "SHIT", FleetGoal.ATTACK, false, 5);
    api.initFleet(FleetSide.ENEMY, "SWP", FleetGoal.ATTACK, true, 5);
    api.setFleetTagline(FleetSide.PLAYER, "Starlight Bunny prototype");
    api.setFleetTagline(FleetSide.ENEMY, "Target dummies");
    api.addBriefingItem("Starlight Bunny test mission");
    api.addToFleet(FleetSide.PLAYER, "SHIT_SLB_Prototype", FleetMemberType.SHIP, true);
    api.addToFleet(FleetSide.ENEMY, "lasher_Standard", FleetMemberType.SHIP, false);
    api.addToFleet(FleetSide.ENEMY, "hammerhead_Standard", FleetMemberType.SHIP, false);
    float w = 14000f, h = 10000f;
    api.initMap(-w/2f, w/2f, -h/2f, h/2f);
  }
}
JAVA
```

Variant id warning: in the completed run this exact template logged `java.lang.RuntimeException: [hammerhead_Standard] is not a valid ship variant id` from `data.missions.slb_test.MissionDefinition.defineMission`. Core 0.98 has `hammerhead_Balanced.variant`, `hammerhead_Elite.variant`, `hammerhead_Support.variant`, and others, but no `hammerhead_Standard.variant`. `lasher_Standard` exists. Run this one-line fix before compiling to avoid the exception:

```bash
sed -i '' 's/"hammerhead_Standard"/"hammerhead_Balanced"/' "$T/mission_src/data/missions/slb_test/MissionDefinition.java"
```

Compile the mission class into `$T/mission_out`:

```bash
MISSION_CP="$GAME_ROOT/starfarer.api.jar:$GAME_ROOT/starfarer_obf.jar:$GAME_ROOT/fs.common_obf.jar:$GAME_ROOT/lwjgl.jar:$GAME_ROOT/lwjgl_util.jar:$GAME_ROOT/json.jar"
"$JAVA" -m jdk.compiler/com.sun.tools.javac.Main -nowarn \
  -d "$T/mission_out" -cp "$MISSION_CP" \
  "$T/mission_src/data/missions/slb_test/MissionDefinition.java"
echo "mission javac exit: $?"
find "$T/mission_out" -name '*.class'
```

Expected: exit 0 and `$T/mission_out/data/missions/slb_test/MissionDefinition.class`.

### Step 2: append the mission class to the temp jar only

`MissionDefinition.class` is not compiled into `SHIT.jar`; it is appended to the temp copy's jar at `data/missions/slb_test/MissionDefinition.class` so the game loads it as a mission plugin.

```bash
python3 - "$T/mission_out" "$SHIP_MOD/jars/SHIT.jar" <<'PY'
import sys, os, zipfile
src, jar = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(jar, "a", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(src):
        for f in sorted(files):
            if f.endswith(".class"):
                full = os.path.join(root, f)
                z.write(full, os.path.relpath(full, src).replace(os.sep, "/"))
PY

unzip -l "$SHIP_MOD/jars/SHIT.jar" | grep -E 'MissionDefinition|SHITPlugin'
unzip -l "$MOD/jars/SHIT.jar" | grep -i MissionDefinition || echo "real jar has no mission class"
```

The temp jar must list `data/missions/slb_test/MissionDefinition.class` and `author/modname/SHITPlugin.class`. The real `$MOD/jars/SHIT.jar` must not list any mission class.

### Step 3: write mission descriptor, icon, text, and list

```bash
cat > "$SHIP_MOD/data/missions/slb_test/descriptor.json" <<'JSON'
{
    "title": "Starlight Bunny Test",
    "difficulty": "EASY",
    "icon": "icon.jpg",
    "background": "graphics/backgrounds/background1.jpg"
}
JSON

cp "$GAME_ROOT/data/missions/randombattle1/icon.jpg" "$SHIP_MOD/data/missions/slb_test/icon.jpg"

cat > "$SHIP_MOD/data/missions/slb_test/mission_text.txt" <<'TXT'
Starlight Bunny test mission. Check refit, phase glow, engine burn, vent colors, cannon sounds, and AMSRM launchers.
TXT

cat > "$SHIP_MOD/data/missions/mission_list.csv" <<'CSV'
mission,
slb_test,
CSV
```

`icon.jpg` is copied from the core random battle mission folder. `background` and `icon` resolve from the temp SHIT mod and then from core game data; `graphics/backgrounds/background1.jpg` exists under `$GAME_ROOT`. `mission_text.txt` is optional. Keep the trailing commas in `mission_list.csv`; the header is `mission,` and the row is `slb_test,`.

## Launch the test game

Do not use a stripped-down direct java command. That failed earlier with `ClassFormatError: Illegal method name "do.new"` and missing `--add-opens` flags. Copy the official launcher script into the temp tree, point it at the temp folders, and keep every flag in it (including `-noverify` and all `--add-opens` / `--add-exports` flags).

### Step 1: rewrite a copy of starsector_mac.sh

```bash
python3 - "$T" "$T/run_test.sh" <<'PY'
import sys
t, out = sys.argv[1], sys.argv[2]
s = open("/Users/van/Downloads/Starsector.app/Contents/MacOS/starsector_mac.sh").read()
old = 'DIR="$( cd "$( dirname "$BASH_SOURCE[0]}" )" && pwd )"'
assert old in s, "launcher DIR line not found"
s = s.replace(old, 'DIR="/Users/van/Downloads/Starsector.app/Contents/MacOS"')
s = s.replace('echo $DIR  > /tmp/out.txt', 'echo "$DIR" > "' + t + '/dir.txt"')
s = s.replace('../../../saves', t + '/saves')
s = s.replace('../../../screenshots', t + '/shots')
s = s.replace('../../../mods', t + '/mods')
s = s.replace('../../../logs', t + '/logs')
open(out, "w").write(s)
PY

grep -n '^DIR=\|paths\.' "$T/run_test.sh"
bash -n "$T/run_test.sh" && echo "launcher syntax ok"
```

Check that the script now has absolute `DIR="/Users/van/Downloads/Starsector.app/Contents/MacOS"` and absolute `paths.saves`, `paths.screenshots`, `paths.mods`, and `paths.logs` values pointing inside `$T`. The script's working directory logic (`cd "$DIR"`, `cd "../Resources/Java"`, `JAVA_HOME=../../Home`, relative `-cp ../../Resources/Java/...`) still resolves against the real app bundle, so the game and its libraries load from the install while saves, mods, logs, and screenshots stay in temp.

### Step 2: start detached and let the user click through

```bash
nohup bash "$T/run_test.sh" > "$T/stdout.log" 2>&1 < /dev/null &
disown 2>/dev/null || true
```

The game opens a launcher window and takes keyboard focus. Do not click through the game on the user's behalf. Tell the user exactly what to do:

1. In the Starsector launcher, confirm LazyLib, SHIT, Ship/Weapon Pack, and GraphicsLib are enabled if shown, then click Play.
2. On the main menu, open Missions.
3. Choose Starlight Bunny Test.
4. In the refit screen that follows, check the hull sprite, built-in cannon, and the two AMSRM missile mounts, then click Start.
5. In combat, test the phase system, engine burn color, vent colors, cannon fire at different flux levels, and reactor indicator/overload behavior.

The game may take a while to load. Wait for the window instead of polling the log every second. To see whether the process is alive:

```bash
pgrep -fl "paths.mods=$T/mods"
```

## What to check in the logs

Run these checks after the user has reached the main menu or after they finish testing. Check both `starsector.log` and `stdout.log`: mission script stack traces go to `stdout.log`, not only to `starsector.log`.

```bash
grep -n 'Found mod' "$T/logs/starsector.log"
grep -n 'Loading mission \[slb_test\]' "$T/logs/starsector.log"
grep -nE ' ERROR |Exception|ClassFormatError|NoClassDefFoundError|ClassNotFoundException' \
  "$T/logs/starsector.log" "$T/stdout.log" | head -40
grep -nE 'SHIT_SLB|shit\.slb' "$T/logs/starsector.log" "$T/stdout.log" | grep -iE 'error|exception|missing|not found|fail' | head -20
```

What a healthy run looks like, based on the completed Starlight Bunny session:

- `starsector.log` contains `Found mod: lw_lazylib [...]`, `Found mod: swp [...]`, `Found mod: SHIT [...]`, and `Found mod: shaderLib [...]`, each pointing inside the temp `mods` folder.
- `starsector.log` contains `Loading mission [slb_test] from [data/missions/slb_test/descriptor.json] (source: .../mods/Sector_Hulls_n_Intergalactic_Treasures/data/missions/mission_list.csv)`. This proves the temp mission registered with the game.
- The launch log lists the four enabled mods and `Getting ready to load jar file [.../SHIT.jar]`.
- In the completed run `starsector.log` had only two `ERROR` lines: `Ship hull spec [flare] not found in ship_data.csv` and `Ship hull spec [module_hightech_decor] not found in ship_data.csv`. Those are baseline log noise also seen without SHIT_SLB work, not caused by the clone, but still mention them if they appear.
- `stdout.log` from that same run also showed three `java.lang.RuntimeException: [hammerhead_Standard] is not a valid ship variant id` traces from `data.missions.slb_test.MissionDefinition.defineMission`. Those come from the test mission template, not from the ship mod; use `hammerhead_Balanced` in the template as noted above.
- No error, exception, missing class, missing sprite, or missing sound line should mention the new hull id, `shit.<short>` classes, `SHIT.jar`, or the temp SHIT folder.

Do not claim more than the logs show. A `Found mod` line and `Loading mission [slb_test]` line prove mod discovery and mission registration. They do not prove how the ship looks, sounds, or handles in combat. In-game visual, audio, and feel checks need either direct observation or the user's confirmation. For the Starlight Bunny job the user confirmed the ship worked in game; say that the user confirmed it rather than deriving it from log lines.

## Stop and clean up

Ask the user to quit the game normally (or to say when they are done) before stopping the process yourself. Do not silently kill the game while the user is using it. To find and stop only the temp test process:

```bash
pgrep -fl "paths.mods=$T/mods"
pkill -f "paths.mods=$T/mods"
```

`pkill` matches the full command line, and the temp mods path appears in the game's `-Dcom.fs.starfarer.settings.paths.mods=$T/mods` flag, so this does not match a game launched from the real install.

After the process has exited and any log evidence you need has been recorded, delete the temp tree:

```bash
rm -rf "$T"
```

Some mod asset folders (for example `graphics/SHIT/ships/starlightbunny/`) are read-only in the real mod, and `rsync -a` keeps those permissions in the temp copy. If `rm -rf "$T"` fails with `Permission denied`, run `chmod -R u+w "$T"` and then `rm -rf "$T"` again. Apply `chmod` only to the temp tree `$T`, never to the real mod.

Confirm the real mod was not polluted by test files:

```bash
find "$MOD/data/missions" -name '*slb_test*' 2>/dev/null || true
ls "$MOD/data/missions" 2>/dev/null || echo "no missions folder in the real mod"
unzip -l "$MOD/jars/SHIT.jar" | grep -iE 'MissionDefinition|org/dark/shaders' || echo "real jar clean"
```

`$MOD/data/missions` should not exist (the real mod has no missions folder), and the real jar must not contain `MissionDefinition` or GraphicsLib classes. Cleanup is limited to `$T` and `$WORK`; never delete or move files in the real mod, in `/Users/van/Downloads/Ship and Weapon Pack`, or in the game bundle.

## Limits and what to report when the game cannot run

- This procedure launches a GUI game and expects the user to click through launcher, mission select, refit, and combat. An agent cannot fully verify visuals, sounds, or feel without a real run or user confirmation.
- If dependencies cannot be assembled, the launcher fails, no window appears, or the user is unavailable, state that the in-game test was not completed. Do not imply it ran.
- When the game cannot run, report: the exact blocking error from `$T/stdout.log` or `$T/logs/starsector.log`; what was verified locally (javac exit code, jar entries checked, static validator output including check count); what remains unverified (mod load, mission load, refit appearance, combat visuals, sounds, and feel); and what the user can do to unblock it (for example install LazyLib and GraphicsLib 1.12.4, or enable the four mods in the launcher).
- Compile success, jar contents, and `VALIDATION OK` are static evidence only. Report each command you actually ran with its result, and list any check you skipped as skipped.
