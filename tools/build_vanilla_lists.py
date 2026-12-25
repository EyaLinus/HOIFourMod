#!/usr/bin/env python3
"""Erzeugt die Referenzlisten in tools/vanilla/ aus einer HoI4-Installation.

Aufruf (nach jedem HoI4-Patch):
    python tools/build_vanilla_lists.py "<HoI4-Installationsordner>"

Liest nur. Übernommen werden ausschließlich Namen, keine Beschreibungen und
keine vanilla-Dateien. `extra.txt` ist handgepflegt und bleibt unberührt.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from pdx_script import parse

OUT = Path(__file__).resolve().parent / "vanilla"
MODIFIER_PATTERN_RE = re.compile(r"(?:<span[^>]*></span>)?(\w*)<(\w+)>(\w*)$")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig", errors="replace")


def doc_sections(path: Path) -> dict[str, list[str]]:
    """Überschriften der Ebene 2 außerhalb von Codeblöcken, ohne Kapitelköpfe."""
    sections: dict[str, list[str]] = {}
    fence, current = False, None
    for line in read(path).splitlines():
        if line.startswith("```"):
            fence = not fence
        elif not fence and line.startswith("## "):
            title = line[3:].strip()
            is_chapter = title == "Table of Content" or " for scope " in title
            current = None if is_chapter else sections.setdefault(title, [])
        elif current is not None:
            current.append(line)
    return sections


def modifier_lines(path: Path) -> list[str]:
    """`name` oder, für Modifier mit Platzhalter, `unit_<Unit>_x: typ1 typ2 ...`."""
    lines = []
    for title, body in doc_sections(path).items():
        m = MODIFIER_PATTERN_RE.match(title)
        if not m:
            lines.append(title)
            continue
        types: list[str] = []
        for line in body:
            if "**Modified types**" in line:
                types = [t.strip() for t in line.split(":", 1)[1].split(",") if t.strip()]
        lines.append(f"{m[1]}<{m[2]}>{m[3]}: {' '.join(sorted(types))}".rstrip())
    return lines


def top_level_names(folder: Path) -> list[str]:
    return [node.key for path in sorted(folder.glob("*.txt"))
            for node in parse(read(path)) if node.is_block and node.key]


def dlc_names(game: Path) -> list[str]:
    names = []
    for folder in ("dlc", "integrated_dlc"):
        for path in (game / folder).glob("*/*.dlc"):
            names += [n.value for n in parse(read(path)) if n.key == "name"]
    return names


def write(name: str, version: str, what: str, lines: list[str]) -> None:
    unique = sorted(set(lines), key=lambda s: (s.lower(), s))
    if not unique:
        sys.exit(f"Abbruch: keine Einträge für {name}. Hat sich das Format geändert?")
    header = [f"# {what}", f"# Quelle: Hearts of Iron IV {version}",
              "# Automatisch erzeugt von tools/build_vanilla_lists.py, nicht von Hand ändern."]
    (OUT / name).write_text("\n".join(header + unique) + "\n", encoding="utf-8")
    print(f"{name}: {len(unique)}")


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    game = Path(sys.argv[1])
    settings = game / "launcher-settings.json"
    if not settings.is_file():
        print(f"Kein HoI4-Installationsordner (launcher-settings.json fehlt): {game}")
        return 2
    version = json.loads(read(settings))["rawVersion"]
    docs, common = game / "documentation", game / "common"
    OUT.mkdir(exist_ok=True)
    print(f"HoI4 {version}")
    write("effects.txt", version, "Effekte", list(doc_sections(docs / "effects_documentation.md")))
    write("triggers.txt", version, "Trigger", list(doc_sections(docs / "triggers_documentation.md")))
    write("modifiers.txt", version, "Modifier",
          modifier_lines(docs / "modifiers_documentation.md")
          + top_level_names(common / "modifier_definitions"))
    write("scripted_effects.txt", version, "Scripted Effects",
          top_level_names(common / "scripted_effects"))
    write("scripted_triggers.txt", version, "Scripted Triggers",
          top_level_names(common / "scripted_triggers"))
    write("dlcs.txt", version, "Exakte DLC-Namen für has_dlc", dlc_names(game))
    return 0


if __name__ == "__main__":
    sys.exit(main())
