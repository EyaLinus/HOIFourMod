"""Prüft die Zahlen der Kette zum Fall von Shiganshina (#23): Flüchtlinge, Manpower, Stabilität."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from pdx_script import parse  # noqa: E402

CONSCRIPTION = 0.025  # limited_conscription
MARIA_REFUGEES = 400_000


def load(rel):
    return parse((ROOT / rel).read_text(encoding="utf-8-sig"))


def find(nodes, key):
    for node in nodes:
        if node.key == key:
            yield node
        if node.is_block:
            yield from find(node.value, key)


def total(nodes, key):
    return sum(float(n.value) for n in find(nodes, key))


class ShiganshinaTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.options = {}
        for event in load("events/aot_shiganshina_events.txt"):
            if event.key == "country_event":
                name = next(n.value for n in event.value if n.key == "id")
                cls.options[name] = [n.value for n in event.value if n.key == "option"]
        effects = {n.key: n.value for n in load("common/scripted_effects/aot_shiganshina_effects.txt")}
        cls.refugees = {}
        cls.counter = {}
        for block in effects["aot_fall_of_maria"]:
            if block.key in ("if", "else_if"):
                flag = next(find(block.value, "has_country_flag")).value
                cls.refugees[flag] = total(block.value, "add_manpower")
                change = next(find(block.value, "aot_refugees"))
                sign = -1 if any(find(block.value, "subtract_from_variable")) else 1
                cls.counter[flag] = sign * float(change.value) * 1000

    def test_refugees_match_the_counter(self):
        self.assertEqual(len(self.refugees), 2)
        self.assertEqual(self.refugees, self.counter)

    def test_every_path_leaves_manpower_and_stability(self):
        states = [f.read_text(encoding="utf-8") for f in (ROOT / "history/states").glob("*-aot_*.txt")]
        people = sum(int(re.search(r"manpower = (\d+)", s)[1]) for s in states if "owner = PDS" in s)
        units = next(n for n in load("history/units/aot_paradis_1936.txt") if n.key == "units")
        deployed = sum(8000 if "ODM" in next(find(d.value, "division_template")).value else 9000
                       for d in units.value)
        for first in self.options["aot_shiganshina.1"]:
            flag = next(find(first, "set_country_flag")).value
            saved = MARIA_REFUGEES + self.refugees.get(flag, 0)
            recruits = (people - 800_000 + saved) * CONSCRIPTION - deployed
            for second in self.options["aot_shiganshina.2"]:
                for third in self.options["aot_shiganshina.3"]:
                    path = (first, second, third)
                    self.assertGreater(recruits + sum(total(o, "add_manpower") for o in path), 4000)
                    self.assertGreater(0.5 + sum(total(o, "add_stability") for o in path), 0.3)


if __name__ == "__main__":
    unittest.main()
