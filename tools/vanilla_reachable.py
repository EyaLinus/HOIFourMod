#!/usr/bin/env python3
"""Zeigt, welche vanilla-Inhalte die Länder des Mods noch erreichen können.

Aufruf (nach jedem HoI4-Patch, Ordner in Anführungszeichen):
    python tools/vanilla_reachable.py "<HoI4-Ordner>" decisions    # sichtbare Entscheidungen
    python tools/vanilla_reachable.py "<HoI4-Ordner>" events       # Events ohne Auslöser
    python tools/vanilla_reachable.py "<HoI4-Ordner>" on_actions   # Effekte ohne Länderbindung

Die vanilla-Länder gibt es im Mod nicht. Alles, was an sie gebunden ist, kann also
bleiben, ohne zu stören. Das Werkzeug wertet Bedingungen dreiwertig aus: sicher falsch,
sicher wahr oder unbekannt. Gemeldet wird, was nicht sicher falsch ist. Namen mit dem
Kürzel eines vanilla-Landes (`GER_...`) gelten bei Flags, Ideen und Fokussen als nie
gesetzt. Das ist eine Annahme: Ein generischer Effekt könnte so ein Flag trotzdem setzen.
Gemeldet heißt also „ansehen“, nicht „Fehler“. Liest nur und schreibt nichts.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Iterator, Optional

from pdx_script import Node, parse, unquote

ROOT = Path(__file__).resolve().parents[1]
MOD_TAGS = ("PDS", "MRL", "TTN")
TAG_RE = re.compile(r"[A-Z][A-Z0-9]{2}$")
COUNTRY_NAME_RE = re.compile(r"([A-Z][A-Z0-9]{2})_")
EVENT_TYPES = {"country_event", "news_event", "state_event", "unit_leader_event",
               "operative_leader_event"}
WRAPPERS = {"and", "hidden_trigger", "custom_trigger_tooltip", "custom_override_tooltip"}
NAMED = {"has_completed_focus", "has_idea", "has_country_flag", "has_cosmetic_tag",
         "has_global_flag"}
WITH_COUNTRY = {"country_exists", "has_war_with", "is_in_faction_with", "is_subject_of",
                "is_puppet_of", "has_defensive_war_with", "has_offensive_war_with"}
Truth = Optional[bool]


def all_of(values: list[Truth]) -> Truth:
    if False in values:
        return False
    return None if None in values else True


def any_of(values: list[Truth]) -> Truth:
    if True in values:
        return True
    return None if None in values else False


def negate(value: Truth) -> Truth:
    return None if value is None else not value


def vanilla_tag(name: str) -> bool:
    return bool(TAG_RE.match(name)) and name not in MOD_TAGS and name not in ("NOT", "AND")


def check_all(nodes: list[Node], tag: str | None) -> Truth:
    """UND über alle Zeilen. `tag` ist das Land im Scope, None = irgendein Land des Mods."""
    values: list[Truth] = []
    chain: list[Truth] = []  # Bedingungen der laufenden if/else_if-Kette
    for node in nodes:
        key = node.key.lower()
        if key in ("if", "else_if", "else") and node.is_block:
            if key == "if":
                chain = []
            limit = next((n.value for n in node.value if n.key == "limit" and n.is_block), [])
            taken = all_of([negate(any_of(chain)), check_all(limit, tag)])
            chain.append(check_all(limit, tag))
            body = check_all([n for n in node.value if n.key != "limit"], tag)
            values.append(any_of([negate(taken), body]))
        else:
            values.append(check(node, tag))
    return all_of(values)


def check(node: Node, tag: str | None) -> Truth:
    key = node.key.lower()
    if node.is_block:
        if key == "root":  # im verschachtelten Scope ein anderes Land als `tag`
            return False if check_all(node.value, None) is False else None
        if key in WRAPPERS or key == "this":
            return check_all([n for n in node.value if n.key != "tooltip"], tag)
        if key == "or":
            return any_of([check(n, tag) for n in node.value]) if node.value else True
        if key == "not":
            return negate(any_of([check(n, tag) for n in node.value]))
        if key.startswith("all_") or key in ("count_triggers", "tooltip"):
            return None
        inner = node.key if TAG_RE.match(node.key) else None
        return False if check_all(node.value, inner) is False else None
    value = unquote(node.value)
    if key == "always":
        return value == "yes"
    if key == "is_debug":
        return value == "no"
    if key in ("tag", "original_tag") and TAG_RE.match(value):
        if vanilla_tag(value):
            return tag == value
        return None if tag is None else tag == value
    if key in WITH_COUNTRY and vanilla_tag(value):
        return False
    if key in NAMED:
        m = COUNTRY_NAME_RE.match(value)
        if m and vanilla_tag(m[1]):
            return False
    return None


def block(node: Node, key: str) -> list[Node]:
    return [c for n in node.value if n.key == key and n.is_block for c in n.value]


def value_of(node: Node, key: str) -> str:
    return next((unquote(n.value) for n in node.value if n.key == key and not n.is_block), "")


def load(game: Path, folder: str) -> Iterator[tuple[str, list[Node]]]:
    """Dateien eines Ordners, wie HoI4 sie lädt: Bei gleichem Pfad gewinnt der Mod."""
    descriptor = (ROOT / "descriptor.mod").read_text(encoding="utf-8-sig")
    files = {}
    for base in (game, ROOT):
        if base == game and f'replace_path="{folder}"' in descriptor:
            continue
        files.update({p.name: p for p in (base / folder).glob("*.txt")})
    for name, path in sorted(files.items()):
        yield name, parse(path.read_text(encoding="utf-8-sig", errors="replace"))


def possible(node: Node, tag: str, keys: tuple[str, ...]) -> bool:
    return all(check_all(block(node, key), tag) is not False for key in keys)


def decisions(game: Path) -> Iterator[str]:
    categories = {n.key: n for _, tree in load(game, "common/decisions/categories")
                  for n in tree if n.is_block}
    for name, tree in load(game, "common/decisions"):
        for group in (n for n in tree if n.is_block):
            category = categories.get(group.key)
            if category is None:
                yield f"{name}:{group.line}: Kategorie {group.key} ist nirgends definiert"
                continue
            for item in (n for n in group.value if n.is_block):
                keys = {n.key for n in item.value}
                if "days_mission_timeout" in keys and "activation" not in keys:
                    continue  # Mission, die nur ein Effekt starten kann
                tags = [t for t in MOD_TAGS if possible(category, t, ("allowed", "visible"))
                        and possible(item, t, ("allowed", "visible", "target_root_trigger",
                                               "activation"))]
                if tags:
                    yield f"{name}:{item.line}: {group.key} / {item.key} [{' '.join(tags)}]"


def events(game: Path) -> Iterator[str]:
    for name, tree in load(game, "events"):
        for event in (n for n in tree if n.is_block and n.key in EVENT_TYPES):
            if value_of(event, "is_triggered_only") == "yes":
                continue
            tags = [t for t in MOD_TAGS if possible(event, t, ("trigger",))]
            if tags:
                hidden = " versteckt" if value_of(event, "hidden") == "yes" else ""
                yield f"{name}:{event.line}: {value_of(event, 'id')}{hidden} [{' '.join(tags)}]"


def open_effects(nodes: list[Node]) -> Iterator[Node]:
    for node in nodes:
        if node.key.lower() in ("effect", "hidden_effect", "if", "else_if", "else") and node.is_block:
            if check_all(block(node, "limit"), None) is not False:
                yield from open_effects([n for n in node.value if n.key != "limit"])
        elif not vanilla_tag(node.key):
            yield node


def on_actions(game: Path) -> Iterator[str]:
    for name, tree in load(game, "common/on_actions"):
        for action in (n for top in tree if top.is_block for n in top.value if n.is_block):
            if vanilla_tag(action.key[-3:]) and action.key[-4:-3] == "_":
                continue  # on_monthly_GER und ähnliche
            for node in open_effects(action.value):
                shown = "{...}" if node.is_block else node.value
                yield f"{name}:{node.line}: {action.key}: {node.key} = {shown}"


MODES = {"decisions": decisions, "events": events, "on_actions": on_actions}


def main() -> int:
    if len(sys.argv) != 3 or sys.argv[2] not in MODES:
        print(__doc__)
        return 2
    lines = list(MODES[sys.argv[2]](Path(sys.argv[1])))
    print("\n".join(lines))
    print(f"{len(lines)} Treffer")
    return 0


if __name__ == "__main__":
    sys.exit(main())
