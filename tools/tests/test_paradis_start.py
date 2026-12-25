"""Prüft, dass Startarmee und Sperren von Paradis zu Karte und Wellen passen (#20)."""
import re
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from lock_techs import (FOLDERS, LOCKED_FOLDERS, LOCKED_TECHS, OPEN, TECHS,  # noqa: E402
                        add_condition, block_span)
from pdx_script import parse  # noqa: E402

GATES = ("utopia", "karanes", "trost", "krolva")


def load(rel):
    return parse((ROOT / rel).read_text(encoding="utf-8-sig"))


def children(node):
    return {n.key: n for n in node.value}


class ParadisStartTest(unittest.TestCase):
    def test_two_garrisons_per_rose_gate_and_two_odm(self):
        gate_of = dict(re.findall(r"^\| `(\w+)` \| rose \| \d+ \| \d+ \| (\d+) \|",
                                  (ROOT / "docs/PARADIS_MAP.md").read_text(encoding="utf-8"), re.M))
        self.assertEqual(set(gate_of), set(GATES))
        units = next(n for n in load("history/units/aot_paradis_1936.txt") if n.key == "units")
        where = Counter()
        for division in units.value:
            fields = children(division)
            where[fields["division_template"].value, fields["location"].value] += 1
        garrisons = {place: n for (name, place), n in where.items() if name == "Garrison"}
        self.assertEqual(garrisons, {gate_of[g]: 2 for g in GATES})
        self.assertEqual(sum(n for (name, _), n in where.items() if name == "ODM Division"), 2)
        self.assertEqual(sum(where.values()), 10)

    def test_every_stage_exists(self):
        ideas = set(children(load("common/ideas/aot_paradis_ideas.txt")[0].value[0]))
        script = (ROOT / "common/scripted_effects/aot_paradis_effects.txt").read_text(encoding="utf-8")
        self.assertEqual(ideas, set(re.findall(r"\baot_\w+_idea(?:_\d)?\b", script)))


class LockTest(unittest.TestCase):
    def test_locks_are_in_the_mod_files(self):
        for rel, names, needle in ((FOLDERS, LOCKED_FOLDERS, OPEN),
                                   (TECHS, LOCKED_TECHS, "allow_branch = {")):
            text = (ROOT / rel).read_text(encoding="utf-8")
            for name in names:
                start, end = block_span(text, name)
                self.assertIn(needle, text[start:end], name)
                self.assertIn("# AoT", text[start:end], name)

    def test_adds_to_existing_condition_or_creates_it(self):
        text = "a = {\n\tx = {\n\t\tallow = { b = 1 } # }\n\t}\n\ty = {\n\t}\n}\n"
        text = add_condition(add_condition(text, "x", "allow", "c = 2"), "y", "allow", "c = 2")
        x, y = (children(n)["allow"].value for n in parse(text)[0].value)
        self.assertEqual([n.key for n in x], ["c", "b"])
        self.assertEqual([n.key for n in y], ["c"])

    def test_unknown_name_stops(self):
        with self.assertRaises(SystemExit):
            block_span("a = {\n}\n", "gone")


if __name__ == "__main__":
    unittest.main()
