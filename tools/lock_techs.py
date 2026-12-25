#!/usr/bin/env python3
"""Sperrt Techs, die Paradis in den Mauern nicht erforschen darf (#20).

Kopiert zwei vanilla-Dateien in den Mod und setzt darin nur die Bedingungen unten ein:
  * LOCKED_FOLDERS: Marine, Luftwaffe und Panzer, bis sich die Außenwelt öffnet
  * LOCKED_TECHS: die vanilla-Special-Forces, dauerhaft. Paradis hat dafür ODM-Infanterie

Aufruf (nach jedem HoI4-Patch):
    python tools/lock_techs.py "<HoI4-Installationsordner>"           # schreiben
    python tools/lock_techs.py "<HoI4-Installationsordner>" --check   # nur melden

Bricht ab, wenn vanilla einen der Namen nicht mehr kennt. Exit 1, wenn --check Abweichungen findet.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADER = "# Copy of vanilla, changed only by tools/lock_techs.py. Every change is marked with AoT.\n"
FOLDERS = "common/technology_tags/00_technology.txt"
TECHS = "common/technologies/infantry.txt"

# common/scripted_effects/aot_country_effects.txt setzt das Flag
OPEN = "has_global_flag = aot_basement_reached"
LOCKED_FOLDERS = (
    "armour_folder", "nsb_armour_folder",
    "naval_folder", "mtgnavalfolder", "mtgnavalsupportfolder", "naval_doctrine_folder",
    "air_techs_folder", "bba_air_techs_folder", "air_doctrine_folder",
)
LOCKED_TECHS = ("paratroopers", "marines", "tech_mountaineers", "rangers_tech")


def block_span(text: str, name: str) -> tuple[int, int]:
    """Anfang und Ende des Inhalts von `<ein Tab>name = { ... }`."""
    found = list(re.finditer(rf"^\t{re.escape(name)}\s*=\s*\{{", text, re.M))
    if len(found) != 1:
        raise SystemExit(f"{name}: {len(found)} Treffer in vanilla, erwartet 1")
    start = pos = found[0].end()
    depth = 1
    while depth:
        brace = re.compile(r"#[^\n]*|[{}]").search(text, pos)
        if not brace:
            raise SystemExit(f"{name}: Klammer nicht geschlossen")
        pos = brace.end()
        depth += {"{": 1, "}": -1}.get(brace[0], 0)
    return start, pos - 1


def add_condition(text: str, name: str, key: str, condition: str) -> str:
    """Ergänzt `condition` in `key = { ... }`. Fehlt der Block, wird er angelegt."""
    start, end = block_span(text, name)
    body = text[start:end]
    block = re.search(rf"^\t\t{key}\s*=\s*\{{", body, re.M)
    if block:
        new = f"{body[:block.end()]}\n\t\t\t{condition} # AoT\n\t\t\t{body[block.end():].lstrip()}"
    else:
        new = f"\n\t\t{key} = {{ {condition} }} # AoT{body}"
    return text[:start] + new + text[end:]


def build(game: Path) -> dict[str, str]:
    folders = (game / FOLDERS).read_text(encoding="utf-8-sig")
    for name in LOCKED_FOLDERS:
        folders = add_condition(folders, name, "available", OPEN)
    techs = (game / TECHS).read_text(encoding="utf-8-sig")
    for name in LOCKED_TECHS:
        techs = add_condition(techs, name, "allow_branch", "always = no")
    return {FOLDERS: HEADER + folders, TECHS: HEADER + techs}


def main(argv: list[str]) -> int:
    args = [a for a in argv if a != "--check"]
    if len(args) != 1:
        print(__doc__)
        return 2
    outdated = 0
    for rel, text in build(Path(args[0])).items():
        path = ROOT / rel
        if path.exists() and path.read_text(encoding="utf-8") == text:
            continue
        outdated += 1
        print(f"veraltet: {rel}")
        if "--check" not in argv:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\r\n")
    return 1 if outdated and "--check" in argv else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
