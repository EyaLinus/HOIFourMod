"""Prüft Script gegen die vanilla-Referenzlisten in tools/vanilla/.

Findet erfundene Effekte, Trigger, Modifier und DLC-Namen sowie `if`-Blöcke mit
has_dlc ohne else. Wird von check_mod.py aufgerufen.

Prinzip: Bestimmte Schlüssel (z. B. `available`, `completion_reward`) eröffnen einen
Trigger-, Effekt- oder Modifier-Block, nur darin wird geprüft. NICHT geprüft werden
Parameter bekannter Befehle (`days = 5`), ihre Werte, ob ein Befehl im jeweiligen
Scope erlaubt ist, und die Struktur drumherum (z. B. Tippfehler in `available`).
"""
from __future__ import annotations

import difflib
import re
from collections import defaultdict
from pathlib import Path
from typing import Callable, Iterable

from pdx_script import Node, parse

LIST_DIR = Path(__file__).resolve().parent / "vanilla"
Report = Callable[[int, str], None]

# Schlüssel, die unabhängig vom Dateityp einen Trigger- bzw. Effekt-Block eröffnen.
TRIGGER_KEYS = set("""
    trigger limit available allowed visible bypass cancel cancel_trigger allow allow_branch
    historical_ai allowed_civil_war allowed_to_remove remove_trigger enable abort activation
    custom_cost_trigger target_trigger target_root_trigger states_filter
    keep_unit_leaders_trigger keep_scientists_trigger on_research_complete_limit
    selection_target_state show_major unit_trigger country_trigger gain_xp gain_xp_leader
""".split())
EFFECT_KEYS = set("""
    immediate after completion_reward select_effect complete_tooltip bypass_effect cancel_effect
    complete_effect remove_effect timeout_effect on_add on_remove on_activate on_deactivate
    on_research_complete effect division_effects actor_effects victim_effects
    outcome_execute outcome_extra_execute outcome_potential
""".split())
# `modifier` ist doppeldeutig: Modifier-Block oder Gewichtung (`factor` plus Trigger).
MODIFIER_KEYS = {"modifier", "modifiers", "hidden_modifier", "targeted_modifier",
                 "state_modifier", "state_modifiers"}
WEIGHT_PARAMS = {"factor", "add", "base"}
MODIFIER_PARAMS = {"tag", "custom_modifier_tooltip"}

FLOW = {"if", "else_if", "else"}
LOGIC = {"and", "or", "not"}
SCOPES = set("""
    this root prev from owner controller occupied capital capital_scope overlord faction_leader
    opponent
""".split())
SCOPE_PREFIXES = {"event_target", "var", "mio", "sp", "constant", "global"}
# Parameter, die neben den eigentlichen Befehlen in Schleifen und Hüllen stehen dürfen.
WRAPPER_PARAMS = set("""
    limit tooltip count amount array value index break target random_select_amount
    display_individual_scopes include_invisible collection original_tag_to_check prioritize
    strategic_region
""".split())
EFFECT_WRAPPERS = {"hidden_effect", "effect_tooltip", "while_loop_effect", "for_loop_effect",
                   "for_each_loop", "for_each_scope_loop"}
# Sehen aus wie Schleifen, haben aber nur feste Parameter.
FLAT_TRIGGERS = {"any_province_building_level", "any_claim", "any_war_score"}
TRIGGER_WRAPPERS = {"hidden_trigger", "count_triggers", "custom_trigger_tooltip",
                    "custom_override_tooltip"}
OPTION_PARAMS = {"name", "trigger", "ai_chance", "original_recipient_only"}
HISTORY_PARAMS = {"capital", "oob", "owner", "controller", "victory_points", "buildings"}
TRAIT_PARAMS = {"random", "sprite", "command_cap_increase", "command_power"}
DATE_RE = re.compile(r"\d+\.\d+\.\d+(\.\d+)?$")
TAG_RE = re.compile(r"[A-Z][A-Z0-9]{2}$")
CHARACTER_RE = re.compile(r"[A-Z][A-Z0-9]{1,2}_[\w-]+$")
# Diese Ordner enthalten keine Trigger/Effekte oder benutzen dieselben Schlüssel anders.
SKIP_DIRS = {("common", "names"), ("history", "units")}
# Kopien von vanilla aus tools/lock_techs.py. Paradox lässt dort `else` weg, wo ohne DLC nichts passiert.
VANILLA_COPIES = {("common", "technologies", "infantry.txt")}


def load_list(name: str) -> list[str]:
    lines = (LIST_DIR / f"{name}.txt").read_text(encoding="utf-8").splitlines()
    return [line.strip() for line in lines if line.strip() and not line.startswith("#")]


class Reference:
    """Gültige Namen aus vanilla plus die im Mod selbst definierten."""

    def __init__(self, mod_prefix: str) -> None:
        self.effects = {n.lower() for n in load_list("effects") + load_list("scripted_effects")}
        self.triggers = {n.lower() for n in load_list("triggers") + load_list("scripted_triggers")}
        self.dlcs = set(load_list("dlcs"))
        self.modifiers: set[str] = set()
        self.scopes: set[str] = set()  # Charaktere und Tag-Aliase des Mods
        patterns = []  # (Präfix, Platzhalter, Suffix), z. B. ("unit_", "Unit", "_design_cost_factor")
        types: dict[str, set[str]] = defaultdict(set)
        for entry in load_list("modifiers"):
            name, _, values = entry.partition(":")
            m = re.match(r"(\w*)<(\w+)>(\w*)$", name)
            if m:
                patterns.append(m.groups())
                types[m[2]].update(values.lower().split())
            else:
                self.modifiers.add(name.lower())
        for before, kind, after in patterns:
            self.modifiers.update(f"{before}{t}{after}".lower() for t in types[kind])
        # Eigene Einheiten, Gebäude usw. des Mods, z. B. unit_aot_titan_design_cost_factor
        self.mod_modifier_re = re.compile(
            "|".join(f"{before}{re.escape(mod_prefix)}_\\w+{after}" for before, _, after in patterns), re.I)
        # `infrastructure > 5`, `steel > 10` und `fascism > 0.5` sind ebenfalls Trigger
        self.triggers |= types["Building"] | types["Resource"] | types["Ideology"]
        for entry in load_list("extra"):
            kind, name = entry.split()
            getattr(self, kind).add(name.lower())

    def add_mod_file(self, rel: Path, tree: list[Node]) -> None:
        folder = rel.parts[1] if len(rel.parts) > 2 and rel.parts[0] == "common" else ""
        names = {n.key.lower() for n in tree if n.is_block and n.key}
        if folder == "scripted_effects":
            self.effects |= names
        elif folder == "scripted_triggers":
            self.triggers |= names
        elif folder == "modifier_definitions":
            self.modifiers |= names
        elif folder == "country_tag_aliases":
            self.scopes |= names
        elif folder in ("buildings", "ideologies", "resources"):
            self.triggers |= {c.key.lower() for n in tree if n.is_block for c in n.value if c.key}
        elif folder == "characters":
            self.scopes |= {c.key.lower() for n in tree if n.is_block for c in n.value if c.key}

    def is_modifier(self, key: str) -> bool:
        return key.lower() in self.modifiers or bool(self.mod_modifier_re.fullmatch(key))


class ScriptCheck:
    def __init__(self, ref: Reference, report: Report) -> None:
        self.ref = ref
        self.report = report
        self.is_event_file = False
        self.is_vanilla_copy = False

    # ---- Einstieg ------------------------------------------------------------
    def check_file(self, rel: Path, tree: list[Node]) -> None:
        parts = rel.parts
        if parts[0] not in ("common", "events", "history") or parts[:2] in SKIP_DIRS:
            return
        self.is_event_file = parts[0] == "events"
        self.is_vanilla_copy = parts in VANILLA_COPIES
        self.check_dlc(tree)
        folder = parts[1] if len(parts) > 2 else ""
        if parts[0] == "common" and folder == "scripted_effects":
            for node in self.blocks(tree):
                self.effects(node.value)
        elif parts[0] == "common" and folder == "scripted_triggers":
            for node in self.blocks(tree):
                self.triggers(node.value)
        elif parts[0] == "common" and folder == "dynamic_modifiers":
            for node in self.blocks(tree):
                self.modifiers([n for n in node.value if not n.is_block],
                               {"icon", "attacker_modifier"})
                self.structure(node.value)
        elif parts[0] == "common" and folder == "country_leader":
            for traits in self.blocks(tree):
                for trait in self.blocks(traits.value):
                    self.modifiers(trait.value, TRAIT_PARAMS)
            self.structure(tree)
        elif parts[0] == "history" and folder == "countries":
            self.effects(tree, HISTORY_PARAMS)
        elif parts[0] == "history" and folder == "states":
            for state in self.blocks(tree):
                for node in self.blocks(state.value):
                    if node.key.lower() == "history":
                        self.effects(node.value, HISTORY_PARAMS)
        else:
            self.structure(tree)

    @staticmethod
    def blocks(nodes: Iterable[Node]) -> list[Node]:
        return [n for n in nodes if n.is_block]

    # ---- Kontexte ------------------------------------------------------------
    def structure(self, nodes: list[Node]) -> None:
        """Struktur oder Parameter: selbst ungeprüft, sucht nach prüfbaren Blöcken."""
        for node in self.blocks(nodes):
            key = node.key.lower()
            if key in TRIGGER_KEYS:
                self.triggers(node.value)
            elif key in EFFECT_KEYS:
                self.effects(node.value)
            elif key == "option" and self.is_event_file:
                self.effects(node.value, OPTION_PARAMS)
            elif key in MODIFIER_KEYS:
                if self.is_weight(node, nodes):
                    self.triggers(node.value, WEIGHT_PARAMS)
                else:
                    self.modifiers(node.value)
            else:
                self.structure(node.value)

    @staticmethod
    def is_weight(node: Node, siblings: list[Node]) -> bool:
        keys = {n.key.lower() for n in node.value} | {n.key.lower() for n in siblings}
        return bool(keys & WEIGHT_PARAMS)

    def modifiers(self, nodes: list[Node], params: set[str] = frozenset()) -> None:
        for node in nodes:
            if node.is_block or not node.key:
                continue
            if node.key.lower() in params | MODIFIER_PARAMS or node.key.startswith("@"):
                continue
            if not self.ref.is_modifier(node.key):
                self.unknown("Modifier", node, self.ref.modifiers)

    def effects(self, nodes: list[Node], params: set[str] = frozenset()) -> None:
        for node in nodes:
            key = node.key.lower()
            if not key or key.startswith("@"):
                continue
            if key in params:
                if node.is_block:
                    self.structure([node])
            elif DATE_RE.match(key) and params is HISTORY_PARAMS:
                if node.is_block:
                    self.effects(node.value, params)
            elif key == "random_list":
                self.random_list(node)
            elif (key in FLOW or key in EFFECT_WRAPPERS or key.startswith("every_")
                  or key.startswith("random_") and key in self.ref.effects
                  or key not in self.ref.effects and self.is_scope(node)):
                if key not in FLOW and not self.is_scope(node) and key not in self.ref.effects:
                    self.unknown("Effekt", node, self.ref.effects)
                if node.is_block:
                    self.effects(node.value, WRAPPER_PARAMS)
            elif key in self.ref.effects:
                if node.is_block and key != "meta_effect":
                    self.structure(node.value)
            else:
                self.unknown("Effekt", node, self.ref.effects, "Trigger", self.ref.triggers)

    def random_list(self, node: Node) -> None:
        for entry in self.blocks(node.value if node.is_block else []):
            weights = [n for n in entry.value if n.key.lower() == "modifier" and n.is_block]
            for weight in weights:
                self.triggers(weight.value, WEIGHT_PARAMS)
            self.effects([n for n in entry.value if n not in weights])

    def triggers(self, nodes: list[Node], params: set[str] = frozenset()) -> None:
        for node in nodes:
            key = node.key.lower()
            if not key or key.startswith("@"):
                continue
            if key in params:
                if node.is_block:
                    self.structure([node])
            elif key in self.ref.triggers or key in FLOW | LOGIC:
                if not node.is_block or key == "meta_trigger":
                    continue
                if (key in FLOW | LOGIC | TRIGGER_WRAPPERS
                        or key.startswith(("any_", "all_")) and key not in FLAT_TRIGGERS):
                    self.triggers(node.value, WRAPPER_PARAMS)
                else:
                    self.structure(node.value)
            elif self.is_scope(node):
                if node.is_block:
                    self.triggers(node.value, WRAPPER_PARAMS)
            else:
                self.unknown("Trigger", node, self.ref.triggers, "Effekt", self.ref.effects)

    def is_scope(self, node: Node) -> bool:
        key = node.key
        if key.isdigit() or key.lower() in self.ref.scopes:
            return True
        if TAG_RE.match(key) and key.lower() not in LOGIC:
            return True
        if CHARACTER_RE.match(key):  # Charaktere aus vanilla, z. B. GER_erwin_rommel = { }
            return node.is_block
        first = re.split(r"[.:@^]", key, maxsplit=1)[0]
        if first.lower() in SCOPE_PREFIXES:
            return ":" in key or first.lower() == "global"
        return first.lower() in SCOPES or "." in key and bool(TAG_RE.match(first))

    # ---- Meldungen -----------------------------------------------------------
    def unknown(self, kind: str, node: Node, known: set[str],
                other_kind: str = "", other: set[str] = frozenset()) -> None:
        msg = f"Unbekannter {kind} '{node.key}'"
        if node.key.lower() in other:
            msg += f" (ist ein {other_kind}, hier wird ein {kind} erwartet)"
        else:
            close = difflib.get_close_matches(node.key.lower(), known, n=1, cutoff=0.75)
            if close:
                msg += f" (meintest du '{close[0]}'?)"
        self.report(node.line, msg)

    # ---- DLC -----------------------------------------------------------------
    def check_dlc(self, nodes: list[Node]) -> None:
        for i, node in enumerate(nodes):
            key = node.key.lower()
            if key == "has_dlc" and not node.is_block and node.value not in self.ref.dlcs:
                close = difflib.get_close_matches(node.value, self.ref.dlcs, n=1, cutoff=0.6)
                hint = f" (meintest du '{close[0]}'?)" if close else ""
                self.report(node.line, f"Unbekannter DLC-Name '{node.value}'{hint}")
            if not node.is_block:
                continue
            if key == "if" and not self.is_vanilla_copy:
                self.check_dlc_fallback(node, nodes[i + 1:])
            self.check_dlc(node.value)

    def check_dlc_fallback(self, node: Node, following: list[Node]) -> None:
        chain = [node]
        for sibling in following:
            key = sibling.key.lower()
            if key == "else":
                return
            if key != "else_if" or not sibling.is_block:
                break
            chain.append(sibling)
        for branch in chain:
            limits = [n for n in branch.value if n.key.lower() == "limit" and n.is_block]
            has_nested_else = any(n.key.lower() == "else" for n in branch.value)
            if not has_nested_else and any(self.requires_dlc(n.value) for n in limits):
                self.report(branch.line, "has_dlc-Block ohne else-Fallback "
                                         "(der Mod muss ohne DLC spielbar bleiben)")
                return

    def requires_dlc(self, nodes: list[Node]) -> bool:
        """has_dlc außerhalb von NOT. `NOT = { has_dlc }` ist selbst schon der Fallback."""
        return any(n.key.lower() == "has_dlc"
                   or n.is_block and n.key.lower() != "not" and self.requires_dlc(n.value)
                   for n in nodes)
