# Build and test

This file gives the commands verified in the Starlight Bunny job. Run all commands from the mod root:

```bash
cd "/Users/van/Projects/Sector_Hulls_n_Intergalactic_Treasures"
```

Set these variables first. `T` is the approved temp root. The dependency files under `T` are leftovers from the Starlight Bunny job. They may be cleared by the system; if one is missing, ask the user for a LazyLib and GraphicsLib release or point `LAZY` and `GLIB_JAR` at their real mod folders.

```bash
T=/private/var/folders/fm/sj61zh190dd58d1765x2ff880000gn/T/opencode
JDK_JAVA=/Users/van/Downloads/Starsector.app/Contents/Home/bin/java
API=/Users/van/Downloads/Starsector.app/Contents/Resources/Java
LAZY="$T/deps/lazylib/LazyLib/jars/LazyLib.jar"
GLIB_JAR="$T/slb_game_test/mods/GraphicsLib/jars/Graphics.jar"
```

Known dependency locations on this machine:

| Item | Path | Used for |
|---|---|---|
| Bundled JDK | `/Users/van/Downloads/Starsector.app/Contents/Home/bin/java` | Running javac and the game |
| Game API jars | `/Users/van/Downloads/Starsector.app/Contents/Resources/Java` | Compile classpath |
| SWP mod and jar | `/Users/van/Downloads/Ship and Weapon Pack`, `jars/SWP.jar` | Reference data, SWP classes, test mod |
| LazyLib jar | `$T/deps/lazylib/LazyLib/jars/LazyLib.jar` | Compile classpath |
| LazyLib mod folder | `$T/deps/lazylib/LazyLib` | Game test copy |
| GraphicsLib classes | `$T/slb_game_test/mods/GraphicsLib/jars/Graphics.jar` (or compiled classes in `$T/deps/graphics_out_real`) | Compile classpath |
| GraphicsLib real mod | `$T/slb_game_test/mods/GraphicsLib` | Game test copy |
| SWP extracted classes | `$T/swp_classes` (created below) | Compile classpath |

Notes about the bundled JDK:

- `.../Home/bin/java` is an x86_64 binary. It runs under Rosetta on Apple Silicon and works.
- `.../Home/bin/javac` is not executable (`permission denied`). Do not call it. Call the compiler module through `java`:

```bash
"$JDK_JAVA" -m jdk.compiler/com.sun.tools.javac.Main -version
```

- Do not use `-cp "$API/*"` with `java -m jdk.compiler/...`. The wildcard did not expand in this job and caused hundreds of "package com.fs.starfarer.api does not exist" errors. Build the jar list explicitly as shown below.

## Step 1: Prepare the compile classpath

SWP's jar contains both `.class` files and `.java` source entries. Extract only `.class` files to a temp directory and put that directory on the classpath instead of the raw jar:

```bash
SWP_CLASSES="$T/swp_classes"
rm -rf "$SWP_CLASSES"
mkdir -p "$SWP_CLASSES"
python3 - "$SWP_CLASSES" <<'PY'
import sys, zipfile
out = sys.argv[1]
with zipfile.ZipFile('/Users/van/Downloads/Ship and Weapon Pack/jars/SWP.jar') as zf:
    n = 0
    for name in zf.namelist():
        if name.endswith('.class'):
            zf.extract(name, out)
            n += 1
print(f'extracted {n} SWP class files')
PY

CP=$(find "$API" -maxdepth 1 -name '*.jar' | sort | paste -sd: -)
CP="$CP:$LAZY:$SWP_CLASSES:$GLIB_JAR"
```

This was verified: 216 class files were extracted from `SWP.jar` and compilation succeeded with `Graphics.jar` on the classpath. `Graphics.jar` is the real mod jar from the GraphicsLib release; the prior job also compiled GraphicsLib sources to `$T/deps/graphics_out_real` and used that directory on the classpath. Either jar or classes directory works for compilation. For the game test, the real GraphicsLib mod folder must be present.

## Step 2: Compile all mod sources

Compile every `.java` file under `src/` into a fresh temp output directory. This includes `src/author/modname/SHITPlugin.java` and all `src/shit/**` classes.

```bash
OUT="$T/slb_out"
rm -rf "$OUT"
mkdir -p "$OUT"
find src -name '*.java' | sort > "$T/slb_sources.txt"
"$JDK_JAVA" -m jdk.compiler/com.sun.tools.javac.Main \
  -encoding UTF-8 -d "$OUT" -cp "$CP" @"$T/slb_sources.txt"
```

Expected result: exit code 0 and class files under `$OUT/author/modname/` and `$OUT/shit/...`, including inner classes such as `SHIT_SLB_Reactor$IndicatorRenderer.class`. If compilation prints errors, fix them before packaging. Do not claim compile success without pasting the exit status.

## Step 3: Package `jars/SHIT.jar`

Build the jar with Python's `zipfile`, taking every `.class` file from `$OUT`. Do not include `.java` files. The jar must contain `author/modname/SHITPlugin.class`; `mod_info.json` names it as `modPlugin`, and a jar without it breaks mod loading.

```bash
python3 - "$OUT" "jars/SHIT.jar" <<'PY'
import os, sys, zipfile
out, jar = sys.argv[1], sys.argv[2]
count = 0
with zipfile.ZipFile(jar, 'w', zipfile.ZIP_DEFLATED) as zf:
    for root, _, files in os.walk(out):
        for name in sorted(files):
            if name.endswith('.class'):
                path = os.path.join(root, name)
                zf.write(path, os.path.relpath(path, out))
                count += 1
print(f'wrote {count} classes to {jar}')
PY
unzip -l jars/SHIT.jar | grep -E 'SHITPlugin|slb/' | head -30
```

Expected jar entries include `author/modname/SHITPlugin.class` plus the new clone classes and their inner classes. The packaging command was verified into a temp jar in this job and produced 15 classes for the current sources.

## Step 4: Run the static validator

```bash
python3 scripts/validate_mod.py --ship SHIT_SLB
```

Expected output for the current mod: one warning about the existing duplicate `SHIT_Empyrean_Glow` id in `data/weapons/*.wpn` (unrelated to Starlight Bunny), then:

```
VALIDATION OK (227 checks)
```

Exit code is 0. The validator accepts `--ship <HULL_ID>` (default `SHIT_SLB`), `--mod-dir`, `--core-dir`, and repeatable `--dep-dir`. It auto-detects the sibling `Ship and Weapon Pack` folder and declared dependency folders. If it prints `FAIL`, fix the listed issues and rerun. Do not suppress real failures.

## Step 5: Temporary in-game test

All test files below go into a temp directory, never into the real mod folder. The real mod must not gain `data/missions/`, test classes in `jars/SHIT.jar`, or test-only dependencies.

### 5.1 Make a temp copy of the mods

```bash
TEST=$(mktemp -d "$T/slb_test.XXXXXX")
mkdir -p "$TEST/mods" "$TEST/saves" "$TEST/shots" "$TEST/logs"
cp -R "/Users/van/Projects/Sector_Hulls_n_Intergalactic_Treasures" "$TEST/mods/Sector_Hulls_n_Intergalactic_Treasures"
cp -R "/Users/van/Downloads/Ship and Weapon Pack" "$TEST/mods/Ship and Weapon Pack"
cp -R "$T/deps/lazylib/LazyLib" "$TEST/mods/LazyLib"
cp -R "$T/slb_game_test/mods/GraphicsLib" "$TEST/mods/GraphicsLib"
cat > "$TEST/mods/enabled_mods.json" <<'JSON'
{"enabledMods": ["lw_lazylib", "SHIT", "swp", "shaderLib"]}
JSON
```

The ids matter: `lw_lazylib`, `SHIT`, `swp`, `shaderLib`. An SWP-dependent clone needs SWP enabled together with LazyLib and GraphicsLib. Testing with SWP disabled is the wrong test.

### 5.2 Write the temporary mission class

Create a test mission package in the temp folder only. The package below is `data.missions.slb_test` and adds the `SHIT_SLB_Prototype` variant for the player against two vanilla ships. For another clone, replace the variant id and mission names.

```bash
MISSION_PKG="$TEST/mission_src/data/missions/slb_test"
mkdir -p "$MISSION_PKG"
cat > "$MISSION_PKG/MissionDefinition.java" <<'JAVA'
package data.missions.slb_test;

import com.fs.starfarer.api.fleet.FleetGoal;
import com.fs.starfarer.api.fleet.FleetMemberType;
import com.fs.starfarer.api.mission.FleetSide;
import com.fs.starfarer.api.mission.MissionDefinitionAPI;
import com.fs.starfarer.api.mission.MissionDefinitionPlugin;

public class MissionDefinition implements MissionDefinitionPlugin {
    @Override
    public void defineMission(MissionDefinitionAPI api) {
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
        for (int i = 0; i < 8; i++) {
            api.addNebula((float)Math.random()*w - w/2f, (float)Math.random()*h - h/2f, 100f + (float)Math.random()*250f);
        }
    }
}
JAVA

MISSION_OUT="$TEST/mission_out"
mkdir -p "$MISSION_OUT"
"$JDK_JAVA" -m jdk.compiler/com.sun.tools.javac.Main \
  -encoding UTF-8 -d "$MISSION_OUT" -cp "$CP" "$MISSION_PKG/MissionDefinition.java"
```

This mission class compiled cleanly in the prior job. Add the compiled class to the temp copy of `SHIT.jar` only (the game loads mission classes from mod jars when they live under `data/missions/<mission>/`):

```bash
python3 - "$TEST/mods/Sector_Hulls_n_Intergalactic_Treasures/jars/SHIT.jar" "$MISSION_OUT/data/missions/slb_test/MissionDefinition.class" <<'PY'
import sys, zipfile
jar, cls = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(jar, 'a', zipfile.ZIP_DEFLATED) as zf:
    zf.write(cls, 'data/missions/slb_test/MissionDefinition.class')
print('added', cls, 'to', jar)
PY
```

### 5.3 Write the mission data files in the temp mod copy

```bash
MISSION_DIR="$TEST/mods/Sector_Hulls_n_Intergalactic_Treasures/data/missions/slb_test"
mkdir -p "$MISSION_DIR"
printf 'mission,\nslb_test,\n' > "$TEST/mods/Sector_Hulls_n_Intergalactic_Treasures/data/missions/mission_list.csv"
cp "$API/data/missions/hornetsnest/icon.jpg" "$MISSION_DIR/icon.jpg"
cat > "$MISSION_DIR/descriptor.json" <<'JSON'
{
    "title": "Starlight Bunny Test",
    "difficulty": "EASY",
    "icon": "icon.jpg",
    "background": "graphics/backgrounds/background1.jpg"
}
JSON
cat > "$MISSION_DIR/mission_text.txt" <<'TXT'
Starlight Bunny test mission. Check refit, phase glow, engine burn, vent colors, cannon sounds, and AMSRM launchers.
TXT
```

This is the known-good test descriptor. The background path exists in core (`graphics/backgrounds/background1.jpg`). The icon is any JPEG; the copy above comes from a core mission.

### 5.4 Launch through a copy of `starsector_mac.sh`

Do not launch with a stripped-down `java` command. In this job that failed with `ClassFormatError` or `add-opens` errors. The launcher needs the flags, classpath, and relative paths from the app script. Copy the script and patch only the `DIR` line and the four temp paths:

```bash
cp "/Users/van/Downloads/Starsector.app/Contents/MacOS/starsector_mac.sh" "$TEST/run_test.sh"
python3 - "$TEST/run_test.sh" "$TEST" <<'PY'
import sys
path, test = sys.argv[1], sys.argv[2]
s = open(path, encoding='utf-8').read()
s = s.replace(
    'DIR="$( cd "$( dirname "$BASH_SOURCE[0]}" )" && pwd )"',
    'DIR="/Users/van/Downloads/Starsector.app/Contents/MacOS"'
)
s = s.replace('-Dcom.fs.starfarer.settings.paths.saves=../../../saves',
              f'-Dcom.fs.starfarer.settings.paths.saves={test}/saves')
s = s.replace('-Dcom.fs.starfarer.settings.paths.screenshots=../../../screenshots',
              f'-Dcom.fs.starfarer.settings.paths.screenshots={test}/shots')
s = s.replace('-Dcom.fs.starfarer.settings.paths.mods=../../../mods',
              f'-Dcom.fs.starfarer.settings.paths.mods={test}/mods')
s = s.replace('-Dcom.fs.starfarer.settings.paths.logs=../../../logs',
              f'-Dcom.fs.starfarer.settings.paths.logs={test}/logs')
open(path, 'w', encoding='utf-8').write(s)
PY
grep -n 'DIR=\|settings.paths' "$TEST/run_test.sh"
bash "$TEST/run_test.sh" > "$TEST/stdout.log" 2>&1 &
echo "launcher pid $!"
```

The copied script still writes `/tmp/out.txt` (original script behavior) and starts the Starsector launcher. The launcher needs GUI interaction and focus: bring the window forward, pick the Starsector tab if needed, start the game, select `slb_test` under Missions, then open refit and combat to check visuals, sounds, phase behavior, cannon sounds, and launchers. Launcher focus and tabs are the fiddly part; do not spend the whole session on GUI automation.

Inspect logs for mod and mission loading:

```bash
rg -n "Found mod: SHIT|\[id: SHIT\]|Loading mission \[slb_test\]|ERROR|Exception" "$TEST/logs/starsector.log" | head -40
rg -n "ERROR|Exception" "$TEST/stdout.log" | head -20
```

The prior job's log confirmed all four mods were found and listed (`LazyLib`, `SHIT`, `swp`, `GraphicsLib`), SHIT jars were loaded, and `Loading mission [slb_test]` appeared. That is a load check only. It does not prove visual looks, sound playback, or combat feel. Only claim in-game visual or sound verification if you actually observed it in refit or combat or the user confirmed it.

Stop the game when finished by closing the window or killing the launcher/game process you started. Keep the temp path in your report so the user can inspect logs and screenshots.

### 5.5 If launching fails

If the app cannot launch, dependencies are missing, the GUI is unavailable, or the mission cannot be reached, report static checks only: compile exit status, jar contents, validator output. State plainly that in-game visual, sound, and gameplay verification was not run. Never present a log-load check as full gameplay verification.

## Report checklist

- Files created or changed.
- Compile command result and exit status.
- Jar contents showing `author/modname/SHITPlugin.class` plus new classes.
- Exact validator output.
- Game test status: what was launched, what the log showed, what you observed, and what remains for the user.
