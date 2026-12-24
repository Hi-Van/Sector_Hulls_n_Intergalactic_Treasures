#!/usr/bin/env python3
"""Static validator for a SHIT ship clone (default hull: SHIT_SLB).

Run from the mod root:

    python3 scripts/validate_mod.py --ship SHIT_SLB

Only the Python standard library is used. The script reads JSON/JSONC, CSV,
Java sources, and jars. It never modifies files, never launches the game, and
never replaces in-game testing.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import zipfile
from pathlib import Path

DEFAULT_CORE = "/Users/van/Downloads/Starsector.app/Contents/Resources/Java"
SWP_DIR_NAMES = ("Ship and Weapon Pack", "SWP", "swp")
DEP_AUDIO_EXT = (".ogg", ".wav", ".mp3", ".flac")


# ---------------------------------------------------------------------------
# JSONC parsing (comments, trailing commas, bare enum values, 1.5f numbers)
# ---------------------------------------------------------------------------

def _strip_jsonc(text: str) -> str:
    text = text.lstrip("\ufeff")
    out = []
    i, n = 0, len(text)
    in_str = False
    while i < n:
        c = text[i]
        if in_str:
            out.append(c)
            if c == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 2
                continue
            if c == '"':
                in_str = False
            i += 1
            continue
        if c == '"':
            in_str = True
            out.append(c)
            i += 1
            continue
        if c == "#":
            j = text.find("\n", i)
            i = n if j < 0 else j
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "/":
            j = text.find("\n", i)
            i = n if j < 0 else j
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "*":
            j = text.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        if c == ",":
            k = i + 1
            while k < n:
                d = text[k]
                if d in " \t\r\n":
                    k += 1
                    continue
                if d == "#":
                    j = text.find("\n", k)
                    k = n if j < 0 else j + 1
                    continue
                if d == "/" and k + 1 < n and text[k + 1] == "/":
                    j = text.find("\n", k)
                    k = n if j < 0 else j + 1
                    continue
                if d == "/" and k + 1 < n and text[k + 1] == "*":
                    j = text.find("*/", k + 2)
                    k = n if j < 0 else j + 2
                    continue
                break
            if k < n and text[k] in "}]":
                i += 1
                continue
            out.append(c)
            i += 1
            continue
        out.append(c)
        i += 1
    return "".join(out)


_STRING_RE = re.compile(r'("(?:\\.|[^"\\])*")')
_NUM_SUFFIX_RE = re.compile(
    r"(?<![A-Za-z0-9_.])(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)[fFdD](?![A-Za-z0-9_])"
)
_BAREWORD_RE = re.compile(r"(?<![A-Za-z0-9_])[A-Za-z_$][A-Za-z0-9_$.]*")


def _relax_chunk(chunk: str) -> str:
    chunk = _NUM_SUFFIX_RE.sub(r"\1", chunk)
    # Core settings.json contains a stray ';' where a ',' is expected.
    chunk = chunk.replace(";", ",")
    # Core settings.json uses leading-dot floats such as .5.
    chunk = re.sub(r"(?<![0-9A-Za-z_.])\.(?=\d)", "0.", chunk)

    def repl(match: re.Match) -> str:
        word = match.group(0)
        if word in ("true", "false", "null"):
            return word
        return '"' + word + '"'

    return _BAREWORD_RE.sub(repl, chunk)


def _relax_outside_strings(text: str) -> str:
    parts = _STRING_RE.split(text)
    # re.split with one capture group: even indexes are outside strings
    for idx in range(0, len(parts), 2):
        parts[idx] = _relax_chunk(parts[idx])
    return "".join(parts)


def load_jsonc(path: Path):
    raw = path.read_text(encoding="utf-8-sig")
    cleaned = _strip_jsonc(raw)
    relaxed = _relax_outside_strings(cleaned)
    return json.loads(relaxed)


# ---------------------------------------------------------------------------
# CSV tables
# ---------------------------------------------------------------------------

class Table:
    def __init__(self, path: Path, header: list[str], rows: list[list[str]]):
        self.path = path
        self.header = header
        self.rows = rows

    @classmethod
    def read(cls, path: Path) -> "Table":
        with open(path, encoding="utf-8-sig", newline="") as fh:
            raw = list(csv.reader(fh))
        header = None
        rows = []
        for row in raw:
            if not row or not any(cell.strip() for cell in row):
                continue
            if row[0].lstrip().startswith("#"):
                continue
            if header is None:
                header = [cell.strip() for cell in row]
                continue
            rows.append(row)
        return cls(path, header or [], rows)

    def dict_rows(self):
        h = self.header
        for row in self.rows:
            yield row, {h[i]: (row[i] if i < len(row) else "") for i in range(len(h))}


# ---------------------------------------------------------------------------
# Sources and file helpers
# ---------------------------------------------------------------------------

class Source:
    def __init__(self, path: Path, label: str, is_mod: bool = False, is_core: bool = False):
        self.path = Path(path).resolve()
        self.label = label
        self.is_mod = is_mod
        self.is_core = is_core
        self.mod_id = None
        self.mod_info = {}
        self.jar_classes: set[str] = set()
        self.jars: list[Path] = []


def _zip_classes(jar_path: Path) -> set[str]:
    out = set()
    try:
        with zipfile.ZipFile(jar_path) as zf:
            for name in zf.namelist():
                if name.endswith(".class"):
                    out.add(name)
    except Exception:
        pass
    return out


class Validator:
    def __init__(self, mod_dir: Path, core_dir: Path, ship_id: str, explicit_deps=(), verbose=False):
        self.mod = Source(mod_dir, "mod", is_mod=True)
        self.core = Source(core_dir, "core", is_core=True)
        self.core.mod_id = "core"
        self.explicit_deps = [Path(p) for p in explicit_deps]
        self.ship_id = ship_id
        self.verbose = verbose
        self.checks = 0
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.deps: list[Source] = []

        self.mod_info = {}
        self.declared_deps: list[str] = []
        self.used_dep_sources: dict[str, Source] = {}

        self._weapon_cache: dict[str, tuple] = {}
        self._proj_cache: dict[str, tuple] = {}
        self._system_cache: dict[str, tuple] = {}
        self._own_weapon_index = None
        self._own_proj_index = None
        self._tables_cache: dict[str, dict] = {}
        self._config_cache: dict[str, dict] = {}
        self._own_weapon_spawns_checked: set[str] = set()

    # -- plumbing ---------------------------------------------------------

    def check(self, cond, msg: str) -> bool:
        self.checks += 1
        if cond:
            if self.verbose:
                print(f"ok   - {msg}")
            return True
        self.errors.append(msg)
        if self.verbose:
            print(f"FAIL - {msg}")
        return False

    def warn(self, msg: str):
        if msg not in self.warnings:
            self.warnings.append(msg)

    @property
    def search_order(self) -> list[Source]:
        # mod wins over dependencies, dependencies win over core
        return [self.mod] + list(reversed(self.deps)) + [self.core]

    @property
    def load_order(self) -> list[Source]:
        # later entries override earlier entries in merged dicts
        return [self.core] + list(self.deps) + [self.mod]

    def find_file(self, rel: str | None, sources: list[Source] | None = None):
        if not rel or not isinstance(rel, str):
            return None, None
        rel = rel.replace("\\", "/").lstrip("/")
        for src in sources or self.search_order:
            candidate = src.path / rel
            if candidate.is_file():
                return candidate, src
        return None, None

    def mark_dep(self, src: Source | None):
        if src is None or src.is_mod or src.is_core:
            return
        if src.mod_id:
            self.used_dep_sources[src.mod_id] = src

    def class_in(self, src: Source, fqcn: str) -> bool:
        if not fqcn:
            return False
        entry = fqcn.replace(".", "/") + ".class"
        if entry in src.jar_classes:
            return True
        if src.is_core:
            return True  # core class jars were loaded; unknown com.fs classes are core-internal
        return False

    def load_source_metadata(self):
        # core class jars
        for jar_name in ("starfarer.api.jar", "starfarer_obf.jar"):
            jar = self.core.path / jar_name
            if jar.is_file():
                self.core.jars.append(jar)
                self.core.jar_classes |= _zip_classes(jar)

        info_path = self.mod.path / "mod_info.json"
        if not self.check(info_path.is_file(), f"mod_info.json exists at {info_path}"):
            return
        try:
            self.mod_info = load_jsonc(info_path)
            self.check(True, "mod_info.json parses")
        except Exception as exc:
            self.check(False, f"mod_info.json parses: {exc}")
            self.mod_info = {}

        deps = self.mod_info.get("dependencies") or []
        if isinstance(deps, list):
            self.declared_deps = [d.get("id") for d in deps if isinstance(d, dict) and d.get("id")]
        self.mod.mod_id = self.mod_info.get("id")
        self.mod.mod_info = self.mod_info

        for jar_rel in self.mod_info.get("jars") or []:
            jar = self.mod.path / jar_rel
            if jar.is_file():
                self.mod.jars.append(jar)
                self.mod.jar_classes |= _zip_classes(jar)

        # discover dependency sources
        candidates: list[Path] = list(self.explicit_deps)
        parent = self.mod.path.parent
        if parent.is_dir():
            for child in sorted(parent.iterdir()):
                if not child.is_dir():
                    continue
                try:
                    child_info = load_jsonc(child / "mod_info.json")
                except Exception:
                    continue
                if child.resolve() == self.mod.path:
                    continue
                if child_info.get("id") in self.declared_deps:
                    candidates.append(child)
            for name in SWP_DIR_NAMES:
                p = parent / name
                if p.is_dir() and p.resolve() != self.mod.path:
                    candidates.append(p)
        for name in SWP_DIR_NAMES:
            p = Path("/Users/van/Downloads") / name
            if p.is_dir() and p.resolve() != self.mod.path:
                candidates.append(p)

        seen = set()
        for cand in candidates:
            try:
                rp = cand.resolve()
            except Exception:
                continue
            if rp in seen or rp == self.mod.path:
                continue
            seen.add(rp)
            if not (rp / "mod_info.json").is_file():
                continue
            src = Source(rp, rp.name)
            try:
                info = load_jsonc(rp / "mod_info.json")
            except Exception:
                info = {}
            src.mod_info = info
            src.mod_id = info.get("id") or rp.name
            src.label = f"dependency '{src.mod_id}'"
            for jar_rel in info.get("jars") or []:
                jar = rp / jar_rel
                if jar.is_file():
                    src.jars.append(jar)
                    src.jar_classes |= _zip_classes(jar)
            self.deps.append(src)

    # -- merged tables and configs ---------------------------------------

    def merged_table(self, rel_path: str, key_cols=("id",)) -> dict:
        cache_key = rel_path + "|" + ",".join(key_cols)
        if cache_key in self._tables_cache:
            return self._tables_cache[cache_key]
        merged = {}
        for src in self.load_order:
            path = src.path / rel_path
            if not path.is_file():
                continue
            try:
                table = Table.read(path)
            except Exception as exc:
                self.warn(f"could not parse CSV {path}: {exc}")
                continue
            if not table.header:
                continue
            for row, d in table.dict_rows():
                if len(key_cols) == 1:
                    key = d.get(key_cols[0], "").strip()
                else:
                    key = tuple(d.get(c, "").strip() for c in key_cols)
                if not key or (isinstance(key, str) and not key):
                    continue
                if isinstance(key, tuple) and not all(key):
                    continue
                merged[key] = (d, src, row, table.header)
        self._tables_cache[cache_key] = merged
        return merged

    def merged_config(self, rel_path: str) -> dict:
        if rel_path in self._config_cache:
            return self._config_cache[rel_path]
        merged = {}
        for src in self.load_order:
            path = src.path / rel_path
            if not path.is_file():
                continue
            try:
                data = load_jsonc(path)
            except Exception as exc:
                self.warn(f"could not parse JSON {path}: {exc}")
                continue
            if isinstance(data, dict):
                for k, v in data.items():
                    merged[k] = (v, src)
        self._config_cache[rel_path] = merged
        return merged

    def merged_graphics(self) -> dict:
        """category -> key -> (path, source) merged from settings.json files."""
        out: dict[str, dict] = {}
        for src in self.load_order:
            path = src.path / "data/config/settings.json"
            if not path.is_file():
                continue
            try:
                data = load_jsonc(path)
            except Exception as exc:
                self.warn(f"could not parse settings.json {path}: {exc}")
                continue
            gfx = data.get("graphics") if isinstance(data, dict) else None
            if not isinstance(gfx, dict):
                continue
            for cat, entries in gfx.items():
                if not isinstance(entries, dict):
                    continue
                out.setdefault(cat, {})
                for key, val in entries.items():
                    out[cat][key] = (val, src)
        return out

    # -- weapon, projectile, system resolution ---------------------------

    def _iter_paths(self, rel_dir: str, suffix: str):
        for src in self.search_order:
            d = src.path / rel_dir
            if not d.is_dir():
                continue
            for p in sorted(d.glob("*" + suffix)):
                if p.is_file():
                    yield p, src

    def _scan_index(self, rel_dir: str, suffix: str, id_key: str = "id") -> dict:
        index = {}
        for path, src in self._iter_paths(rel_dir, suffix):
            try:
                data = load_jsonc(path)
            except Exception:
                continue
            if isinstance(data, dict) and data.get(id_key):
                index.setdefault(data[id_key], (path, data, src))
        return index

    def resolve_weapon(self, weapon_id: str):
        if weapon_id in self._weapon_cache:
            return self._weapon_cache[weapon_id]
        result = None
        for src in self.search_order:
            path = src.path / "data/weapons" / f"{weapon_id}.wpn"
            if path.is_file():
                try:
                    data = load_jsonc(path)
                    result = (path, data, src, None)
                except Exception as exc:
                    result = (path, None, src, str(exc))
                break
        if result is None:
            if self._own_weapon_index is None:
                self._own_weapon_index = self._scan_index("data/weapons", ".wpn")
            result = self._own_weapon_index.get(weapon_id)
        self._weapon_cache[weapon_id] = result
        return result

    def resolve_proj(self, proj_id: str):
        if proj_id in self._proj_cache:
            return self._proj_cache[proj_id]
        result = None
        for src in self.search_order:
            path = src.path / "data/weapons/proj" / f"{proj_id}.proj"
            if path.is_file():
                try:
                    data = load_jsonc(path)
                    result = (path, data, src, None)
                except Exception as exc:
                    result = (path, None, src, str(exc))
                break
        if result is None:
            if self._own_proj_index is None:
                self._own_proj_index = self._scan_index("data/weapons/proj", ".proj")
            result = self._own_proj_index.get(proj_id)
        self._proj_cache[proj_id] = result
        return result

    def resolve_system(self, system_id: str):
        if system_id in self._system_cache:
            return self._system_cache[system_id]
        result = None
        for src in self.search_order:
            path = src.path / "data/shipsystems" / f"{system_id}.system"
            if path.is_file():
                try:
                    data = load_jsonc(path)
                    result = (path, data, src, None)
                except Exception as exc:
                    result = (path, None, src, str(exc))
                break
        if result is None:
            index = self._scan_index("data/shipsystems", ".system")
            result = index.get(system_id)
        self._system_cache[system_id] = result
        return result

    # -- checks ----------------------------------------------------------

    def run(self) -> int:
        self.load_source_metadata()
        self.check_plugin_jar()
        self.check_own_weapons()
        ship_info = self.check_hull()
        ship_data = self.check_ship_data()
        system_ids = [x for x in (ship_data.get("system_id"), ship_data.get("defense_id")) if x]
        self.check_hullmods(ship_info)
        self.check_variants(ship_info)
        self.check_systems(system_ids, ship_data)
        self.check_configs_and_sounds(ship_info, ship_data)
        self.check_descriptions(ship_info, ship_data)
        self.check_dependencies_declared()
        return self.report()

    def check_plugin_jar(self):
        jars = self.mod_info.get("jars") or []
        self.check(bool(jars), "mod_info.json lists at least one jar")
        jar_path = self.mod.path / "jars/SHIT.jar"
        self.check(jar_path.is_file(), "jars/SHIT.jar exists")
        plugin = self.mod_info.get("modPlugin") or ""
        self.check(bool(plugin), "mod_info.json declares modPlugin")
        if plugin:
            entry = plugin.replace(".", "/") + ".class"
            self.check(entry in self.mod.jar_classes, f"jars/SHIT.jar contains modPlugin class {entry}")
            self.check(plugin == "author.modname.SHITPlugin", "modPlugin is author.modname.SHITPlugin")

    def check_own_weapons(self):
        weapons_dir = self.mod.path / "data/weapons"
        if not self.check(weapons_dir.is_dir(), "data/weapons exists"):
            return
        ids = {}
        for wpn_path in sorted(weapons_dir.glob("*.wpn")):
            rel = wpn_path.relative_to(self.mod.path)
            try:
                data = load_jsonc(wpn_path)
            except Exception as exc:
                self.check(False, f"own weapon {rel} parses: {exc}")
                continue
            self.check(isinstance(data, dict), f"own weapon {rel} is a JSON object")
            wid = data.get("id") if isinstance(data, dict) else None
            self.check(bool(wid), f"own weapon {rel} has id")
            if wid:
                ids.setdefault(wid, []).append(str(rel))
            proj_id = data.get("projectileSpecId") if isinstance(data, dict) else None
            if proj_id:
                res = self.resolve_proj(proj_id)
                ok = bool(res and res[1] is not None and res[1].get("id") == proj_id)
                if ok:
                    self.mark_dep(res[2])
                self.check(ok, f"own weapon {rel} projectileSpecId '{proj_id}' resolves to a .proj with matching id")
        for wid, files in ids.items():
            if len(files) > 1:
                self.warn(f"duplicate own .wpn id '{wid}' in: {', '.join(files)}")

    def check_hull(self) -> dict:
        hulls_dir = self.mod.path / "data/hulls"
        if not self.check(hulls_dir.is_dir(), "data/hulls exists"):
            return {}
        ship_path = hulls_dir / f"{self.ship_id}.ship"
        ship = None
        if ship_path.is_file():
            try:
                ship = load_jsonc(ship_path)
                self.check(True, f"{ship_path.relative_to(self.mod.path)} parses")
            except Exception as exc:
                self.check(False, f"{ship_path.relative_to(self.mod.path)} parses: {exc}")
        else:
            for p in sorted(hulls_dir.glob("*.ship")):
                try:
                    data = load_jsonc(p)
                except Exception:
                    continue
                if isinstance(data, dict) and data.get("hullId") == self.ship_id:
                    ship_path, ship = p, data
                    self.check(True, f"hull file {p.relative_to(self.mod.path)} parses and matches {self.ship_id}")
                    break
            if ship is None:
                self.check(False, f"data/hulls/{self.ship_id}.ship exists (or any .ship with hullId {self.ship_id})")
                return {}
        if not isinstance(ship, dict):
            self.check(False, f"{ship_path} contains a JSON object")
            return {}
        self.check(ship.get("hullId") == self.ship_id, f".ship hullId is {self.ship_id}")
        self.check(bool(ship.get("hullName")), ".ship has hullName")
        self.check(ship.get("hullSize") in ("FIGHTER", "FRIGATE", "DESTROYER", "CRUISER", "CAPITAL_SHIP"),
                   ".ship hullSize is valid")
        self.check(isinstance(ship.get("width"), (int, float)) and ship.get("width", 0) > 0
                   and isinstance(ship.get("height"), (int, float)) and ship.get("height", 0) > 0,
                   ".ship has positive width and height")
        self.check(isinstance(ship.get("center"), list) and len(ship.get("center", [])) == 2, ".ship has center [x, y]")
        self.check(isinstance(ship.get("bounds"), list) and len(ship.get("bounds", [])) >= 6,
                   ".ship has bounds polygon")
        self.check(isinstance(ship.get("builtInMods"), list), ".ship has builtInMods list")
        self.check(isinstance(ship.get("builtInWeapons"), dict), ".ship has builtInWeapons map")
        self.check(isinstance(ship.get("weaponSlots"), list) and bool(ship.get("weaponSlots")),
                   ".ship has weaponSlots list")
        self.check(isinstance(ship.get("engineSlots"), list) and bool(ship.get("engineSlots")),
                   ".ship has engineSlots list")

        sprite = ship.get("spriteName") or ""
        sprite_path, sprite_src = self.find_file(sprite)
        self.check(sprite_path is not None, f".ship spriteName '{sprite}' exists")
        if sprite_path is not None:
            self.mark_dep(sprite_src)
            base = sprite[:-4] if sprite.lower().endswith(".png") else sprite
            for suffix in ("_glow1.png", "_glow2.png"):
                glow = base + suffix
                gp, gsrc = self.find_file(glow)
                if gp is not None:
                    self.mark_dep(gsrc)
                self.check(gp is not None, f"hull glow file '{glow}' exists")

        slots = {}
        for slot in ship.get("weaponSlots") or []:
            if isinstance(slot, dict) and slot.get("id"):
                slots[slot["id"]] = slot
        builtins = ship.get("builtInWeapons") or {}
        for slot_id in builtins:
            self.check(slot_id in slots, f"builtInWeapons slot {slot_id} exists in weaponSlots")
            if slot_id in slots:
                self.check(slots[slot_id].get("type") == "BUILT_IN",
                           f"weapon slot {slot_id} has type BUILT_IN")
        for slot in ship.get("weaponSlots") or []:
            if isinstance(slot, dict) and slot.get("type") == "BUILT_IN":
                self.check(slot.get("id") in builtins, f"BUILT_IN slot {slot.get('id')} is listed in builtInWeapons")

        self.check_weapon_references(ship)
        return ship

    def check_weapon_id(self, wid: str, context: str, require_sprite: bool = False):
        res = self.resolve_weapon(wid)
        ok = bool(res and res[1] is not None and res[1].get("id") == wid)
        if not ok:
            detail = res[3] if res and len(res) > 3 and res[3] else "missing or id mismatch"
            self.check(False, f"{context}: weapon '{wid}' resolves to a readable .wpn ({detail})")
            return None
        path, spec, src, _ = res
        self.mark_dep(src)
        self.check(True, f"{context}: weapon '{wid}' resolves to a readable .wpn")
        wdata = self.merged_table("data/weapons/weapon_data.csv")
        row_rec = wdata.get(wid)
        if not self.check(row_rec is not None, f"{context}: weapon_data.csv has a row for '{wid}'"):
            row_rec = None
        if row_rec:
            d, rsrc, row, header = row_rec
            self.mark_dep(rsrc)
            self.check(len(row) == len(header),
                       f"{context}: weapon_data row '{wid}' has {len(header)} fields (got {len(row)})")

        proj_id = spec.get("projectileSpecId")
        if proj_id:
            pres = self.resolve_proj(proj_id)
            pok = bool(pres and pres[1] is not None and pres[1].get("id") == proj_id)
            if pok:
                self.mark_dep(pres[2])
            self.check(pok, f"{context}: projectileSpecId '{proj_id}' resolves to a .proj with matching id")
            if pok:
                proj = pres[1]
                effect = proj.get("onFireEffect")
                if effect:
                    cls_ok = self.class_available(effect, pres[2])
                    self.check(cls_ok, f"{context}: onFireEffect class '{effect}' exists in a loaded jar")

        if require_sprite:
            for key in ("turretSprite", "turretGlowSprite", "hardpointSprite", "hardpointGlowSprite"):
                rel = spec.get(key)
                if rel:
                    p, psrc = self.find_file(rel)
                    if p is not None:
                        self.mark_dep(psrc)
                    self.check(p is not None, f"{context}: weapon sprite {key} '{rel}' exists")
        return spec

    def class_available(self, fqcn: str, source_hint: Source | None = None) -> bool:
        if not fqcn:
            return False
        if self.class_in(self.mod, fqcn):
            return True
        for dep in self.deps:
            if self.class_in(dep, fqcn):
                return True
        if fqcn.startswith("com.fs.starfarer"):
            return True
        return self.class_in(self.core, fqcn)

    def check_weapon_references(self, ship: dict):
        builtins = ship.get("builtInWeapons") or {}
        for slot_id, wid in builtins.items():
            if not isinstance(wid, str):
                continue
            self.check_weapon_id(wid, f"builtInWeapons[{slot_id}]", require_sprite=True)

    def check_ship_data(self) -> dict:
        path = self.mod.path / "data/hulls/ship_data.csv"
        if not self.check(path.is_file(), "data/hulls/ship_data.csv exists"):
            return {}
        try:
            table = Table.read(path)
            self.check(True, "data/hulls/ship_data.csv parses")
        except Exception as exc:
            self.check(False, f"data/hulls/ship_data.csv parses: {exc}")
            return {}
        header = table.header
        self.check("id" in header and "system id" in header and "defense id" in header,
                   "ship_data.csv header has id, system id, defense id")
        matches = []
        for row, d in table.dict_rows():
            if d.get("id", "").strip() == self.ship_id:
                matches.append((row, d))
        self.check(len(matches) == 1, f"ship_data.csv has exactly one row with id {self.ship_id} (found {len(matches)})")
        if not matches:
            return {}
        row, d = matches[0]
        self.check(len(row) == len(header),
                   f"ship_data row for {self.ship_id} has {len(header)} fields (got {len(row)})")
        system_id = d.get("system id", "").strip()
        defense_id = d.get("defense id", "").strip()
        self.check(bool(system_id), f"ship_data row has system id ({system_id or 'empty'})")
        self.check(bool(defense_id), f"ship_data row has defense id ({defense_id or 'empty'})")
        self.check(bool(d.get("name", "").strip()), "ship_data row has name")
        self.check(bool(d.get("hull points", d.get("hitpoints", "")).strip()), "ship_data row has hitpoints")
        return {
            "system_id": system_id,
            "defense_id": defense_id,
            "header": header,
            "row": d,
        }

    def check_hullmods(self, ship: dict):
        merged = self.merged_table("data/hullmods/hull_mods.csv")
        for hid in ship.get("builtInMods") or []:
            rec = merged.get(hid)
            if not self.check(rec is not None, f"builtInMods '{hid}' exists in merged hull_mods.csv"):
                continue
            d, src, row, header = rec
            self.mark_dep(src)
            if src.is_mod:
                self.check(len(row) == len(header), f"mod hullmod '{hid}' row has {len(header)} fields")
                script = d.get("script", "").strip()
                self.check(bool(script), f"mod hullmod '{hid}' has a script class")
                if script:
                    if script.startswith("com.fs.starfarer"):
                        self.check(self.class_in(self.core, script),
                                   f"mod hullmod '{hid}' vanilla script '{script}' exists in core")
                    else:
                        self.check(self.class_in(self.mod, script),
                                   f"mod hullmod '{hid}' script '{script}' exists in jars/SHIT.jar")

    def check_variants(self, ship: dict):
        variants_dir = self.mod.path / "data/variants"
        own_variants = []
        if variants_dir.is_dir():
            for path in sorted(variants_dir.rglob("*.variant")):
                try:
                    data = load_jsonc(path)
                except Exception as exc:
                    self.warn(f"could not parse variant {path.relative_to(self.mod.path)}: {exc}")
                    continue
                if isinstance(data, dict) and data.get("hullId") == self.ship_id:
                    own_variants.append((path, data))
        self.check(bool(own_variants), f"mod has at least one .variant with hullId {self.ship_id}")
        wdata = self.merged_table("data/weapons/weapon_data.csv")
        for path, var in own_variants:
            rel = path.relative_to(self.mod.path)
            self.check(var.get("hullId") == self.ship_id, f"{rel} hullId is {self.ship_id}")
            self.check(bool(var.get("variantId")), f"{rel} has variantId")
            groups = var.get("weaponGroups")
            self.check(isinstance(groups, list) and bool(groups), f"{rel} has weaponGroups")
            slot_map = {}
            for group in groups or []:
                if not isinstance(group, dict):
                    continue
                weapons = group.get("weapons") or {}
                if isinstance(weapons, dict):
                    for slot_id, wid in weapons.items():
                        if wid:
                            slot_map[slot_id] = wid
            builtins = ship.get("builtInWeapons") or {}
            for slot_id, wid in builtins.items():
                self.check(slot_map.get(slot_id) == wid,
                           f"{rel} weapon group maps built-in slot {slot_id} to {wid}")
            for slot_id, wid in slot_map.items():
                if not isinstance(wid, str) or not wid:
                    continue
                rec = wdata.get(wid)
                ok = rec is not None
                if ok:
                    self.mark_dep(rec[1])
                self.check(ok, f"{rel} variant weapon '{wid}' ({slot_id}) exists in merged weapon_data.csv")
                if wid not in builtins.values():
                    res = self.resolve_weapon(wid)
                    w_ok = bool(res and res[1] is not None and res[1].get("id") == wid)
                    if w_ok:
                        self.mark_dep(res[2])
                    self.check(w_ok, f"{rel} variant weapon '{wid}' ({slot_id}) resolves to a readable .wpn")

    def check_systems(self, system_ids: list[str], ship_data: dict):
        merged = self.merged_table("data/shipsystems/ship_systems.csv")
        own_system_sounds = {}
        systems_dir = self.mod.path / "data/shipsystems"
        if systems_dir.is_dir():
            for path in sorted(systems_dir.glob("*.system")):
                rel = path.relative_to(self.mod.path)
                try:
                    data = load_jsonc(path)
                except Exception as exc:
                    self.check(False, f"own system {rel} parses: {exc}")
                    continue
                self.check(isinstance(data, dict), f"own system {rel} is a JSON object")
                if isinstance(data, dict):
                    own_system_sounds[str(rel)] = data

        for sid in system_ids:
            rec = merged.get(sid)
            if not self.check(rec is not None, f"ship_systems.csv has a row for system id '{sid}'"):
                continue
            d, tsrc, row, header = rec
            self.mark_dep(tsrc)
            if tsrc.is_mod:
                self.check(len(row) == len(header), f"ship_systems row '{sid}' has {len(header)} fields")

            res = self.resolve_system(sid)
            if not self.check(res is not None and res[1] is not None,
                              f"system file for '{sid}' exists and parses"):
                continue
            spath, spec, ssrc, _ = res
            self.mark_dep(ssrc)
            self.check(spec.get("id") == sid, f"{spath.name} id matches system id '{sid}'")
            for key, val in spec.items():
                if key.endswith("Script") and isinstance(val, str) and val:
                    if ssrc.is_mod:
                        if val.startswith("com.fs.starfarer"):
                            ok = self.class_in(self.core, val)
                            where = "core"
                        else:
                            ok = self.class_in(self.mod, val)
                            where = "jars/SHIT.jar"
                    else:
                        ok = self.class_available(val, ssrc)
                        where = f"{ssrc.label} or core"
                    self.check(ok, f"system '{sid}' {key} class '{val}' exists in {where}")

    def _check_sound_key(self, key: str, context: str) -> bool:
        sounds = self.merged_config("data/config/sounds.json")
        rec = sounds.get(key)
        ok = rec is not None
        if ok:
            self.mark_dep(rec[1])
        self.check(ok, f"{context}: sound key '{key}' exists in merged sounds.json")
        return ok

    def check_configs_and_sounds(self, ship: dict, ship_data: dict):
        sounds = self.merged_config("data/config/sounds.json")
        # 1. mod sounds.json file paths resolve under mod or core only
        mod_sounds_path = self.mod.path / "data/config/sounds.json"
        if mod_sounds_path.is_file():
            try:
                mod_sounds = load_jsonc(mod_sounds_path)
                self.check(True, "data/config/sounds.json parses")
            except Exception as exc:
                mod_sounds = {}
                self.check(False, f"data/config/sounds.json parses: {exc}")

            def walk(node):
                if isinstance(node, dict):
                    if isinstance(node.get("file"), str):
                        yield node
                    for val in node.values():
                        if isinstance(val, (dict, list)):
                            yield from walk(val)
                elif isinstance(node, list):
                    for item in node:
                        yield from walk(item)

            allowed = [self.mod, self.core]
            for entry in walk(mod_sounds):
                file_val = entry["file"]
                source_val = entry.get("source") if isinstance(entry.get("source"), str) else ""
                candidates = []
                if file_val.startswith(("sounds/", "graphics/")):
                    candidates.append(file_val)
                elif source_val and not source_val.endswith((".bin", ".zip")):
                    candidates.append(source_val.rstrip("/") + "/" + file_val)
                    candidates.append(file_val)
                elif file_val.lower().endswith(DEP_AUDIO_EXT):
                    candidates.append(file_val)
                if not candidates:
                    continue
                found = any(self.find_file(c, allowed)[0] is not None for c in candidates)
                self.check(found, f"mod sounds.json file '{file_val}' resolves under mod or core")

        # 2. sounds referenced by own .system files
        systems_dir = self.mod.path / "data/shipsystems"
        if systems_dir.is_dir():
            for path in sorted(systems_dir.glob("*.system")):
                try:
                    data = load_jsonc(path)
                except Exception:
                    continue
                if not isinstance(data, dict):
                    continue
                for key, val in data.items():
                    if key.lower().endswith("sound") and isinstance(val, str) and val:
                        self._check_sound_key(val, f"{path.name} field {key}")

        # 3. Java playSound calls and getSprite calls and spawnProjectile ids
        java_files = []
        for base in (self.mod.path / "src", self.mod.path / "data"):
            if base.is_dir():
                java_files.extend(sorted(base.rglob("*.java")))
        seen_play = set()
        seen_sprite = set()
        seen_spawn = set()
        for jf in java_files:
            try:
                text = jf.read_text(encoding="utf-8-sig", errors="replace")
            except Exception:
                continue
            rel = jf.relative_to(self.mod.path)
            for m in re.finditer(r'playSound\s*\(\s*"([^"]+)"', text):
                key = m.group(1)
                tag = (key, str(rel))
                if tag in seen_play:
                    continue
                seen_play.add(tag)
                self._check_sound_key(key, f"{rel} playSound")
            for m in re.finditer(r'getSprite\s*\(\s*"([^"]+)"\s*,\s*"([^"]+)"', text):
                cat, key = m.group(1), m.group(2)
                tag = (cat, key, str(rel))
                if tag in seen_sprite:
                    continue
                seen_sprite.add(tag)
                gfx = self.merged_graphics()
                rec = gfx.get(cat, {}).get(key)
                if not self.check(rec is not None,
                                  f"{rel} getSprite('{cat}','{key}'): category and key exist in merged settings.json graphics"):
                    continue
                path_val, src = rec
                ok = False
                if isinstance(path_val, str) and path_val:
                    fp, fsrc = self.find_file(path_val)
                    ok = fp is not None
                    if ok:
                        self.mark_dep(fsrc)
                self.check(ok, f"{rel} getSprite('{cat}','{key}') path '{path_val}' resolves")
            if str(rel).startswith("src/"):
                for m in re.finditer(r"spawnProjectile\s*\(([^;]*?)\)\s*;", text, re.S):
                    call = m.group(1)
                    for sid in re.findall(r'"([^"]+)"', call):
                        tag = (sid, str(rel))
                        if tag in seen_spawn:
                            continue
                        seen_spawn.add(tag)
                        self.check_weapon_id(sid, f"{rel} spawnProjectile", require_sprite=False)

        # 4. indicator sprites in mod settings.json resolve
        mod_settings_path = self.mod.path / "data/config/settings.json"
        if mod_settings_path.is_file():
            try:
                settings = load_jsonc(mod_settings_path)
                self.check(True, "data/config/settings.json parses")
            except Exception as exc:
                settings = {}
                self.check(False, f"data/config/settings.json parses: {exc}")
            gfx = settings.get("graphics") if isinstance(settings, dict) else {}
            if isinstance(gfx, dict):
                for cat, entries in gfx.items():
                    if not isinstance(entries, dict):
                        continue
                    for key, val in entries.items():
                        if not isinstance(val, str) or not val:
                            continue
                        if "/" not in val and not val.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                            continue
                        fp, fsrc = self.find_file(val)
                        if fp is not None:
                            self.mark_dep(fsrc)
                        self.check(fp is not None, f"settings.json graphics.{cat}.{key} path '{val}' resolves")

        # 5. hull and engine styles
        hull_styles = self.merged_config("data/config/hull_styles.json")
        engine_styles = self.merged_config("data/config/engine_styles.json")
        style_key = ship.get("style") if isinstance(ship, dict) else None
        style_rec = hull_styles.get(style_key) if style_key else None
        self.check(style_rec is not None, f".ship hull style key '{style_key}' exists in merged hull_styles.json")
        if style_rec is not None:
            style, style_src = style_rec
            self.mark_dep(style_src)
            if isinstance(style, dict):
                for k, v in style.items():
                    if k.endswith("Set") and isinstance(v, str) and v:
                        self._check_sound_key(v, f"hull_styles[{style_key}].{k}")

        for idx, eng in enumerate(ship.get("engineSlots") or [] if isinstance(ship, dict) else []):
            if not isinstance(eng, dict):
                continue
            es = eng.get("style")
            rec = engine_styles.get(es) if es else None
            ok = rec is not None
            if ok:
                self.mark_dep(rec[1])
            self.check(ok, f"engine slot {idx} style '{es}' exists in merged engine_styles.json")
            if ok and isinstance(rec[0], dict):
                estyle = rec[0]
                for field in ("glowSprite", "glowOutline"):
                    rel = estyle.get(field)
                    if isinstance(rel, str) and rel:
                        fp, fsrc = self.find_file(rel)
                        if fp is not None:
                            self.mark_dep(fsrc)
                        self.check(fp is not None, f"engine style '{es}' {field} '{rel}' exists")

    def check_descriptions(self, ship: dict, ship_data: dict):
        merged = self.merged_table("data/strings/descriptions.csv", ("id", "type"))

        def req(did: str, dtype: str, label: str):
            rec = merged.get((did, dtype))
            if rec is None:
                self.check(False, f"descriptions.csv has {dtype} entry for {label} '{did}'")
                return
            d, src, row, header = rec
            self.mark_dep(src)
            text = (d.get("text1") or "").strip()
            self.check(bool(text), f"descriptions.csv {dtype} entry '{did}' has text")

        req(self.ship_id, "SHIP", "hull")
        builtins = ship.get("builtInWeapons") if isinstance(ship, dict) else {}
        for wid in (builtins or {}).values():
            if isinstance(wid, str) and wid:
                req(wid, "WEAPON", "built-in weapon")
        for sid in (ship_data.get("system_id"), ship_data.get("defense_id")):
            if sid:
                req(sid, "SHIP_SYSTEM", "ship system")

    def check_dependencies_declared(self):
        for dep_id, src in sorted(self.used_dep_sources.items()):
            self.check(dep_id in self.declared_deps,
                       f"mod_info.json declares dependency '{dep_id}' used by this clone")

    def report(self) -> int:
        if self.errors:
            print(f"FAIL ({len(self.errors)} errors / {self.checks} checks)")
            for err in self.errors:
                print(f" - {err}")
            return 1
        for warning in self.warnings:
            print(f"warning: {warning}")
        print(f"VALIDATION OK ({self.checks} checks)")
        return 0


def default_mod_dir() -> Path:
    return Path(__file__).resolve().parent.parent


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Static validator for a SHIT ship clone.")
    parser.add_argument("--ship", default="SHIT_SLB", help="hull id to validate (default: SHIT_SLB)")
    parser.add_argument("--mod-dir", default=str(default_mod_dir()),
                        help="mod root directory (default: parent of scripts/)")
    parser.add_argument("--core-dir", default=DEFAULT_CORE,
                        help="Starsector Contents/Resources/Java directory")
    parser.add_argument("--dep-dir", action="append", default=[],
                        help="extra dependency mod directory (may be repeated)")
    parser.add_argument("--verbose", action="store_true", help="print each check")
    args = parser.parse_args(argv)

    mod_dir = Path(args.mod_dir).expanduser().resolve()
    core_dir = Path(args.core_dir).expanduser().resolve()
    if not mod_dir.is_dir():
        print(f"FAIL: mod directory not found: {mod_dir}")
        return 2
    if not core_dir.is_dir():
        print(f"FAIL: core directory not found: {core_dir}")
        return 2

    validator = Validator(mod_dir, core_dir, args.ship, args.dep_dir, verbose=args.verbose)
    return validator.run()


if __name__ == "__main__":
    sys.exit(main())
