#!/usr/bin/env python3
"""Sucht Verweise auf Fokusse, Entscheidungen und Events, die der Mod abgeschaltet hat.

Aufruf:
    python tools/vanilla_refs.py "<HoI4-Installationsordner>" [--list ORDNER]

Setzt vanilla und Mod so zusammen, wie HoI4 sie lädt (gleicher Pfad: Mod gewinnt,
`replace_path`: vanilla-Ordner fällt weg), und zählt je Datei die Verweise ins Leere.
`--list common/on_actions` zeigt für diesen Ordner jeden einzelnen Verweis mit Zeile.
Liest nur und schreibt nichts. Per Variable gebildete IDs werden nicht erkannt.
"""
from __future__ import annotations

import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Iterator

from pdx_script import Node, parse, unquote

ROOT = Path(__file__).resolve().parents[1]
FOCUS_BLOCKS = {"focus", "shared_focus", "joint_focus"}
EVENT_TYPES = {"country_event", "news_event", "state_event", "unit_leader_event",
               "operative_leader_event"}
FOCUS_REFS = {"has_completed_focus", "complete_national_focus", "unlock_national_focus",
              "uncomplete_national_focus"}
DECISION_REFS = {"activate_decision", "activate_mission", "has_decision", "has_active_mission",
                 "remove_decision", "remove_mission", "unlock_decision_tooltip"}
TARGETED_REFS = {"activate_targeted_decision", "remove_targeted_decision"}
EVENT_ID_RE = re.compile(r"[A-Za-z_]\w*\.\d+$")
Ref = tuple[str, str, int]  # Art, ID, Zeile


def loaded_files(game: Path, root: Path) -> dict[str, Path]:
    descriptor = (root / "descriptor.mod").read_text(encoding="utf-8-sig")
    replaced = set(re.findall(r'replace_path\s*=\s*"([^"]+)"', descriptor))
    files = {}
    for base in (game, root):
        for top in ("common", "events"):
            for path in sorted((base / top).rglob("*.txt")):
                rel = path.relative_to(base).as_posix()
                if base == root or rel.rsplit("/", 1)[0] not in replaced:
                    files[rel] = path
    return files


def child(node: Node, key: str) -> str:
    return next((unquote(n.value) for n in node.value if n.key == key and not n.is_block), "")


def walk(nodes: list[Node]) -> Iterator[Node]:
    for node in nodes:
        yield node
        if node.is_block:
            yield from walk(node.value)


def definitions(rel: str, tree: list[Node]) -> Iterator[tuple[str, str]]:
    if rel.startswith("common/national_focus/"):
        for node in walk(tree):
            if node.is_block and node.key in FOCUS_BLOCKS:
                yield "focus", child(node, "id")
            elif node.is_block and node.key == "focus_tree":
                yield "focus_tree", child(node, "id")
    elif rel.startswith("common/decisions/") and rel.count("/") == 2:
        for category in tree:
            if category.is_block:
                yield from (("decision", n.key) for n in category.value if n.is_block)
    elif rel.startswith("events/"):
        yield from (("event", child(n, "id")) for n in tree if n.is_block and n.key in EVENT_TYPES)


def references(rel: str, tree: list[Node]) -> Iterator[Ref]:
    for node in tree if rel.startswith("events/") else ():
        if node.is_block:  # der Kopf eines Events ist kein Verweis
            yield from references("", node.value)
    if rel.startswith("events/"):
        return
    for node in walk(tree):
        key = node.key
        if key in EVENT_TYPES:
            yield "event", child(node, "id") if node.is_block else unquote(node.value), node.line
        elif key in TARGETED_REFS and node.is_block:
            yield "decision", child(node, "decision"), node.line
        elif key == "random_events" and node.is_block:
            yield from (("event", unquote(n.value), n.line) for n in node.value if not n.is_block)
        elif node.is_block:
            continue
        elif key in FOCUS_REFS:
            yield "focus", unquote(node.value), node.line
        elif key in DECISION_REFS:
            yield "decision", unquote(node.value), node.line
        elif key == "load_focus_tree":
            yield "focus_tree", unquote(node.value), node.line


def dangling(game: Path, root: Path) -> dict[str, list[Ref]]:
    trees = {rel: parse(path.read_text(encoding="utf-8-sig", errors="replace"))
             for rel, path in loaded_files(game, root).items()}
    known = {d for rel, tree in trees.items() for d in definitions(rel, tree)}
    result = defaultdict(list)
    for rel, tree in trees.items():
        for kind, name, line in references(rel, tree):
            is_id = EVENT_ID_RE.match(name) if kind == "event" else re.match(r"\w+$", name)
            if is_id and (kind, name) not in known:
                result[rel].append((kind, name, line))
    return result


def main() -> int:
    if len(sys.argv) not in (2, 4) or (len(sys.argv) == 4 and sys.argv[2] != "--list"):
        print(__doc__)
        return 2
    result = dangling(Path(sys.argv[1]), ROOT)
    if len(sys.argv) == 4:
        for rel, refs in sorted(result.items()):
            if rel.startswith(sys.argv[3]):
                for kind, name, line in refs:
                    print(f"{rel}:{line}: {kind} {name}")
        return 0
    folders = defaultdict(int)
    for rel, refs in result.items():
        folders[rel.rsplit("/", 1)[0]] += len(refs)
    for folder, count in sorted(folders.items(), key=lambda x: -x[1]):
        print(f"{count:6} {folder}")
        for rel, refs in sorted(result.items(), key=lambda x: -len(x[1])):
            if rel.rsplit("/", 1)[0] == folder:
                print(f"         {len(refs):5} {rel.rsplit('/', 1)[1]}")
    print(f"{sum(folders.values()):6} Verweise ins Leere in {len(result)} Dateien")
    return 0


if __name__ == "__main__":
    sys.exit(main())
