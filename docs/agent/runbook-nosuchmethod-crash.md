# Runbook: debug NoSuchMethodError from a dependency call

Use this when a SHIT ship script throws `java.lang.NoSuchMethodError` during combat, or when `jars/SHIT.jar` calls a GraphicsLib, SWP, or LazyLib method with the wrong parameter types. Issue #1 is the worked example: Phase Shunt crashed at `SHIT_SLB_PhaseShuntStats.apply` line 46 with `NoSuchMethodError` for `StandardLight(Vector2f, Vector2f, Vector2f, Object)`, while the real GraphicsLib only has the same constructor with `CombatEntityAPI` as the fourth parameter.

## What the error means

Java matches a called method by class, name, and exact parameter types. If the shipped jar was compiled against a stub or wrong dependency version that declares `Object`, the bytecode asks for `(Vector2f, Vector2f, Vector2f, Object)`. The real `Graphics.jar` in the game only has `(Vector2f, Vector2f, Vector2f, CombatEntityAPI)`. The method exists, but the exact call does not, so the JVM throws `NoSuchMethodError` before the code runs.

Do not edit gameplay logic, add a fake overload, or weaken types to match a stub. Fix the compile classpath and rebuild the jar.

## Paths

Adjust these if the machine layout changes.

```bash
MOD="/Users/van/Projects/Sector_Hulls_n_Intergalactic_Treasures"
GAME_ROOT="/Users/van/Downloads/Starsector.app/Contents/Resources/Java"
JAVA="/Users/van/Downloads/Starsector.app/Contents/Home/bin/java"
SWP_JAR="/Users/van/Downloads/Ship and Weapon Pack/jars/SWP.jar"
LAZY_JAR="/private/var/folders/fm/sj61zh190dd58d1765x2ff880000gn/T/opencode/deps/lazylib/LazyLib/jars/LazyLib.jar"
GRAPHICS_JAR="/private/var/folders/fm/sj61zh190dd58d1765x2ff880000gn/T/opencode/slb_game_test/mods/GraphicsLib/jars/Graphics.jar"
WORK="/private/var/folders/fm/sj61zh190dd58d1765x2ff880000gn/T/opencode/shit-debug"
```

Use a real GraphicsLib jar for compile and verification. The temp folders `deps/graphics_out`, `deps/glib_extra_stubs`, and `slb_build/glib_classes` are stubs or incomplete copies and caused issue #1. If `GRAPHICS_JAR` is missing, locate the installed GraphicsLib jar under the game's mods folder and use that path.

## Steps

### 1. Capture the exact missing method

Read the full stack trace and copy the whole `NoSuchMethodError` line, including every parameter type. Note the class, method, and source line in the `at ...` frames.

Example from issue #1:

```text
java.lang.NoSuchMethodError: 'void org.dark.shaders.light.StandardLight.<init>(org.lwjgl.util.vector.Vector2f, org.lwjgl.util.vector.Vector2f, org.lwjgl.util.vector.Vector2f, java.lang.Object)'
    at shit.slb.shipsystems.SHIT_SLB_PhaseShuntStats.apply(SHIT_SLB_PhaseShuntStats.java:46)
```

The last parameter is the clue: `java.lang.Object` appears in the call, but the real library may expect a more specific type.

### 2. Inspect the source and the shipped jar bytecode

Read the source line to see the call. Then inspect what the shipped jar actually compiled to.

```bash
cd "$MOD"
sed -n '40,52p' src/shit/slb/shipsystems/SHIT_SLB_PhaseShuntStats.java
"$JAVA" -m jdk.jdeps/com.sun.tools.javap.Main -c -p -cp jars/SHIT.jar \
  shit.slb.shipsystems.SHIT_SLB_PhaseShuntStats | grep -A3 -B3 StandardLight
```

Look for the `invokespecial` or `invokevirtual` line after `StandardLight`. The descriptor at the end must match the runtime signature, not the source text.

For issue #1 the old jar contained:

```text
Method org/dark/shaders/light/StandardLight."<init>":(...;Ljava/lang/Object;)V
```

The fixed jar contains:

```text
Method org/dark/shaders/light/StandardLight."<init>":(...;Lcom/fs/starfarer/api/combat/CombatEntityAPI;)V
```

### 3. Inspect the real runtime dependency

Check the constructors or methods that the real jar in the game exposes.

```bash
"$JAVA" -m jdk.jdeps/com.sun.tools.javap.Main -cp "$GRAPHICS_JAR" \
  org.dark.shaders.light.StandardLight | grep 'StandardLight('
```

For issue #1 this lists `StandardLight(Vector2f, Vector2f, Vector2f, CombatEntityAPI)` and has no `Object` overload. If the real jar lacks the method entirely, find which dependency version the player runs before changing anything.

### 4. Find the wrong compile classpath

Check the build command and classpath used for the shipped jar. If there is a stub source tree under the temp folder, compare it with the real API.

```bash
grep -rn "class StandardLight\|StandardLight(" \
  /private/var/folders/fm/sj61zh190dd58d1765x2ff880000gn/T/opencode/deps \
  /private/var/folders/fm/sj61zh190dd58d1765x2ff880000gn/T/opencode/slb_build 2>/dev/null
```

In issue #1 the stub declared `StandardLight(Vector2f, Vector2f, Vector2f, Object owner)`. javac accepted the call against the stub, and the jar shipped with the `Object` descriptor.

### 5. Check every dependency call in the jar

Do not stop at the line in the crash log. A jar built against bad stubs usually has more than one wrong call. In issue #1 the old jar also called `LightShader.addLight(StandardLight)` instead of `addLight(LightAPI)` and `DistortionShader.addDistortion(RippleDistortion)` instead of `addDistortion(DistortionAPI)`. Fixing only `StandardLight` would have crashed again on the next line.

List every external GraphicsLib, SWP, and LazyLib reference in the jar:

```bash
cd "$MOD"
for c in $(unzip -Z1 jars/SHIT.jar | grep '\.class$' | sed 's#/#.#g;s#\.class$##'); do
  "$JAVA" -m jdk.jdeps/com.sun.tools.javap.Main -c -p -cp jars/SHIT.jar "$c"
done | grep -oE '(Method|InterfaceMethod|Field) (org/dark|data/scripts|org/lazywizard)[^ ]*' | sort -u
```

Check each printed method or field against the matching real jar with `javap`. Constructors print as `"<init>"`; verify those separately with `javap` on the target class. In the issue #1 fix this covered 46 references across 20 classes.

### 6. Rebuild from the full source tree with real jars

Follow the exact compile and packaging commands in [build-and-test.md](build-and-test.md). The rules that matter for this failure:

- Compile every file under `src/`, including `src/author/modname/SHITPlugin.java`.
- Put the game API jars, LazyLib jar, extracted SWP `.class` files, and real GraphicsLib classes on the javac classpath.
- Never put `SWP.jar` directly on the javac classpath. It contains `.java` entries that fail to compile.
- Never use a stub GraphicsLib directory on the classpath.
- Package only the compiled classes from the work output directory into `jars/SHIT.jar`.

If the prepared real GraphicsLib class directory is missing, extract classes from the real jar:

```bash
mkdir -p "$WORK/glib_classes"
(cd "$WORK/glib_classes" && unzip -q "$GRAPHICS_JAR")
```

Then put `$WORK/glib_classes` on the compile classpath. Extract only `*.class` from `SWP.jar` into a separate folder for the same reason described in build-and-test.md.

### 7. Verify the rebuilt jar before reporting

Check the bytecode descriptor again:

```bash
"$JAVA" -m jdk.jdeps/com.sun.tools.javap.Main -c -p -cp jars/SHIT.jar \
  shit.slb.shipsystems.SHIT_SLB_PhaseShuntStats shit.slb.hullmods.SHIT_SLB_Reactor \
  | grep -E 'StandardLight\."<init>"|LightShader.addLight|DistortionShader.addDistortion'
```

Confirm the calls now use the real parameter types, for example `CombatEntityAPI`, `LightAPI`, and `DistortionAPI`.

Check the jar contents and the static validator:

```bash
unzip -l jars/SHIT.jar
python3 scripts/validate_mod.py --ship SHIT_SLB
```

The jar must contain `author/modname/SHITPlugin.class` and every script the data files name. It must not contain `org/dark/shaders/` classes, SWP classes, or test classes. The validator must exit 0 and print `VALIDATION OK`. Report any warnings it prints even when the check passes, such as the duplicate `SHIT_Empyrean_Glow` weapon id warning.

If you launch the game to test the ship in a temporary copy, record what you observed. If you do not launch the game, say so and limit the claim to bytecode and validator checks.

### 8. Report

State the root cause, the files changed, every command run with its result, and what remains unverified. For this failure the key facts are:

- The old jar requested a method signature that does not exist in the real dependency.
- The wrong call came from compiling against a stub, not from a gameplay script bug.
- The rebuilt jar requests the real signatures.
- Sibling calls were checked and fixed too.

## Traps

- A source line that looks correct can still produce a bad call when compiled against a stub.
- `NoSuchMethodError` names the exact parameter list in the error; use it instead of guessing.
- `LightShader.addLight` and `DistortionShader.addDistortion` take interface types in the real library (`LightAPI`, `DistortionAPI`), not concrete classes.
- Putting `SWP.jar` on the javac classpath compiles SWP's bundled `.java` sources and fails on missing libraries.
- Do not ship dependency classes inside `SHIT.jar`.
- Do not claim the crash is fixed in game without a launch or without stating the limitation.
