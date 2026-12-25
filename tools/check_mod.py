#!/usr/bin/env python3
"""Schnelle, abhängigkeitsfreie Checks für den HoI4-Mod.

Ergänzt CWTools um Fehler, die im Spiel still kaputtgehen:
  * Klammer-Balance in Script-Dateien (.txt, .gui, .gfx)
  * Encoding: Script UTF-8, Lokalisierung UTF-8 MIT BOM
  * Lokalisierung: Dateiname, Header, Zeilenformat, doppelte Keys
  * Doppelte Event- und Fokus-IDs, nicht deklarierte Namespaces
  * Mod-Präfix für Namespaces und Fokus-IDs
  * Fehlende Lokalisierung für Events und Fokusse
  * Erfundene Effekte, Trigger, Modifier und DLC-Namen (siehe check_script.py)
  * has_dlc-Blöcke ohne else-Fallback

Aufruf:  python tools/check_mod.py [MOD_ROOT]
Exit 1 bei Fehlern. In GitHub Actions erscheinen Fehler als Annotationen.
"""
from __future__ import annotations

import os
import re
import sys
from collections import defaultdict
from functools import partial
from pathlib import Path

from check_script import Reference, ScriptCheck
from pdx_script import parse

# ---- Projekt-Einstellungen --------------------------------------------------
MOD_PREFIX = "aot"                 # Präfix für Namespaces, Fokus-IDs, Flags
PRIMARY_LANG = "english"           # fehlende Keys hier = Fehler
SECONDARY_LANGS = ["german"]       # fehlende Keys hier = Warnung
SCRIPT_DIRS = ["common", "events", "history", "interface", "gfx", "map"]
SCRIPT_EXT = {".txt", ".gui", ".gfx"}
# -----------------------------------------------------------------------------

IN_CI = os.environ.get("GITHUB_ACTIONS") == "true"
errors = 0
warnings = 0


def report(level: str, path: Path, line: int, msg: str) -> None:
    global errors, warnings
    if level == "error":
        errors += 1
    else:
        warnings += 1
    rel = path.as_posix()
    if IN_CI:
        print(f"::{level} file={rel},line={line}::{msg}")
    else:
        print(f"{level.upper():7} {rel}:{line}: {msg}")


def strip_comment(line: str) -> str:
    """Entfernt # Kommentare, aber nicht innerhalb von "Strings"."""
    out, in_str = [], False
    for ch in line:
        if ch == '"':
            in_str = not in_str
        elif ch == "#" and not in_str:
            break
        out.append(ch)
    return "".join(out)


def read_text(path: Path, root: Path) -> str | None:
    raw = path.read_bytes()
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        line = raw[: exc.start].count(b"\n") + 1
        report("error", path.relative_to(root), line,
               "Datei ist kein gültiges UTF-8 (in UTF-8 speichern)")
        return None


# ---- Script-Dateien -----------------------------------------------------------
def check_braces(rel: Path, text: str) -> None:
    stack: list[int] = []
    for no, line in enumerate(text.splitlines(), 1):
        in_str = False
        for ch in strip_comment(line):
            if ch == '"':
                in_str = not in_str
            elif in_str:
                continue
            elif ch == "{":
                stack.append(no)
            elif ch == "}":
                if not stack:
                    report("error", rel, no, "Schließende '}' ohne öffnende Klammer")
                else:
                    stack.pop()
    for no in stack:
        report("error", rel, no, "Öffnende '{' wird nie geschlossen")


NAMESPACE_RE = re.compile(r"^\s*add_namespace\s*=\s*([\w.]+)")
EVENT_START_RE = re.compile(
    r"^\s*(country_event|news_event|state_event|unit_leader_event|operative_leader_event)\s*=\s*\{")
ID_RE = re.compile(r"^\s*id\s*=\s*([\w.]+)")
LOC_REF_RE = re.compile(r"^\s*(title|desc|name)\s*=\s*([A-Za-z_][\w.]*)\s*$")
FOCUS_START_RE = re.compile(r"^\s*(focus|shared_focus)\s*=\s*\{")


def scan_events(rel: Path, text: str, ctx: dict) -> None:
    namespaces = set()
    depth = 0
    current_event = None
    for no, raw in enumerate(text.splitlines(), 1):
        line = strip_comment(raw)
        m = NAMESPACE_RE.match(line)
        if m:
            ns = m.group(1)
            namespaces.add(ns)
            if not ns.startswith(MOD_PREFIX):
                report("error", rel, no, f"Namespace '{ns}' ohne Mod-Präfix '{MOD_PREFIX}'")
        if depth == 0 and EVENT_START_RE.match(line):
            current_event = True
        if current_event and depth == 1:
            m = ID_RE.match(line)
            if m:
                eid = m.group(1)
                ns = eid.rsplit(".", 1)[0]
                if ns not in namespaces:
                    report("error", rel, no, f"Event '{eid}': Namespace '{ns}' nicht per add_namespace deklariert")
                if eid in ctx["event_ids"]:
                    report("error", rel, no, f"Event-ID '{eid}' doppelt (auch in {ctx['event_ids'][eid]})")
                else:
                    ctx["event_ids"][eid] = f"{rel.as_posix()}:{no}"
            m = LOC_REF_RE.match(line)
            if m:
                ctx["loc_refs"].append((rel, no, m.group(2)))
        if current_event and depth == 2:
            # option = { name = ... }
            m = LOC_REF_RE.match(line)
            if m and m.group(1) == "name":
                ctx["loc_refs"].append((rel, no, m.group(2)))
        depth += line.count("{") - line.count("}")
        if depth <= 0:
            depth = 0
            current_event = None


def scan_focus(rel: Path, text: str, ctx: dict) -> None:
    pending_focus = False
    for no, raw in enumerate(text.splitlines(), 1):
        line = strip_comment(raw)
        if FOCUS_START_RE.match(line):
            pending_focus = True
            continue
        if pending_focus:
            m = ID_RE.match(line)
            if m:
                fid = m.group(1)
                pending_focus = False
                if not fid.startswith(MOD_PREFIX + "_"):
                    report("error", rel, no, f"Fokus-ID '{fid}' ohne Präfix '{MOD_PREFIX}_'")
                if fid in ctx["focus_ids"]:
                    report("error", rel, no, f"Fokus-ID '{fid}' doppelt (auch in {ctx['focus_ids'][fid]})")
                else:
                    ctx["focus_ids"][fid] = f"{rel.as_posix()}:{no}"
                ctx["loc_refs"].append((rel, no, fid))


# ---- Lokalisierung ------------------------------------------------------------
LOC_NAME_RE = re.compile(r"_l_(\w+)\.yml$")
LOC_KEY_RE = re.compile(r'^ ([\w.\-]+):\d*\s+"(.*)"\s*(#.*)?$')


def check_loc(path: Path, root: Path, loc: dict) -> None:
    rel = path.relative_to(root)
    m = LOC_NAME_RE.search(path.name)
    if not m:
        report("error", rel, 1, "Dateiname muss auf _l_<sprache>.yml enden, sonst lädt HoI4 sie nicht")
        return
    lang = m.group(1)
    raw = path.read_bytes()
    if not raw.startswith(b"\xef\xbb\xbf"):
        report("error", rel, 1, "Lokalisierung braucht UTF-8 MIT BOM, sonst ignoriert HoI4 die Datei")
    text = read_text(path, root)
    if text is None:
        return
    header_seen = False
    for no, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if not header_seen:
            if stripped != f"l_{lang}:":
                report("error", rel, no, f"Erste Zeile muss 'l_{lang}:' sein (gefunden: '{stripped}')")
            header_seen = True
            continue
        km = LOC_KEY_RE.match(line)
        if not km:
            report("error", rel, no, 'Ungültige Zeile, erwartet: \' key:0 "Text"\' (ein Leerzeichen Einrückung)')
            continue
        key = km.group(1)
        if key in loc[lang]:
            report("error", rel, no, f"Loc-Key '{key}' doppelt (auch in {loc[lang][key]})")
        else:
            loc[lang][key] = f"{rel.as_posix()}:{no}"


# ---- Main ---------------------------------------------------------------------
def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    ctx = {"event_ids": {}, "focus_ids": {}, "loc_refs": []}
    loc: dict[str, dict[str, str]] = defaultdict(dict)
    scripts = {}

    for d in SCRIPT_DIRS:
        for path in sorted((root / d).rglob("*")):
            if path.suffix not in SCRIPT_EXT or not path.is_file():
                continue
            rel = path.relative_to(root)
            text = read_text(path, root)
            if text is None:
                continue
            check_braces(rel, text)
            parts = rel.parts
            if parts[0] == "events":
                scan_events(rel, text, ctx)
            elif parts[:2] == ("common", "national_focus"):
                scan_focus(rel, text, ctx)
            if path.suffix == ".txt":
                scripts[rel] = parse(text)

    # Erst alle eigenen Definitionen sammeln, dann prüfen
    reference = Reference(MOD_PREFIX)
    for rel, tree in scripts.items():
        reference.add_mod_file(rel, tree)
    for rel, tree in scripts.items():
        ScriptCheck(reference, partial(report, "error", rel)).check_file(rel, tree)

    for path in sorted((root / "localisation").rglob("*.yml")):
        check_loc(path, root, loc)

    for rel, no, key in ctx["loc_refs"]:
        if key not in loc.get(PRIMARY_LANG, {}):
            report("error", rel, no, f"Loc-Key '{key}' fehlt in {PRIMARY_LANG}")
        for lang in SECONDARY_LANGS:
            if lang in loc and key not in loc[lang]:
                report("warning", rel, no, f"Loc-Key '{key}' fehlt in {lang}")

    print(f"\n{errors} Fehler, {warnings} Warnungen "
          f"({len(ctx['event_ids'])} Events, {len(ctx['focus_ids'])} Fokusse, "
          f"{sum(len(v) for v in loc.values())} Loc-Keys)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
