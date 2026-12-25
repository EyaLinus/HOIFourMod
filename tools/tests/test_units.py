"""Prüft die Werte der Einheiten, auf die sich Tuning (#19) und Wellen (#24) verlassen."""
import re
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from pdx_script import parse  # noqa: E402

UNITS = ROOT / "common/units"
TITANS = ("small_titan", "large_titan", "abnormal")


def load(path):
    return parse(path.read_text(encoding="utf-8-sig"))


def children(node):
    return {n.key: n for n in node.value}


def number(node, key):
    return float(children(node)[key].value)


def templates(path):
    """Name -> Regimenter als (Einheit, x, y)"""
    result = {}
    for node in load(path):
        fields = children(node)
        result[fields["name"].value] = [
            (r.key, children(r)["x"].value, children(r)["y"].value)
            for r in fields["regiments"].value]
    return result


class UnitsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.equipment = {}
        for name in ("aot_odm_equipment", "aot_titan_equipment"):
            cls.equipment |= children(load(UNITS / f"equipment/{name}.txt")[0])
        cls.titan_templates = templates(ROOT / "history/units/aot_titans_1936.txt")

    def test_tuning_has_values_to_multiply(self):
        odm = self.equipment["aot_odm_equipment"]
        for stat in ("soft_attack", "hard_attack", "ap_attack", "breakthrough", "defense"):
            self.assertGreater(number(odm, stat), 0, stat)

    def test_first_point_in_nape_strike_pierces_large_titans(self):
        piercing = number(self.equipment["aot_odm_equipment"], "ap_attack")
        armor = number(self.equipment["aot_large_titan_equipment"], "armor_value")
        self.assertLess(piercing, armor)
        self.assertGreaterEqual(piercing * 1.1, armor)

    def test_titans_have_hardness_and_no_source(self):
        for name in TITANS:
            archetype = self.equipment[f"aot_{name}_equipment"]
            self.assertGreater(number(archetype, "hardness"), 0, name)
            for node in (archetype, self.equipment[f"aot_{name}_equipment_1"]):
                self.assertEqual(children(node)["is_buildable"].value, "no", name)
            for key in ("can_be_produced", "can_be_lend_leased"):
                self.assertEqual(children(children(archetype)[key])["always"].value, "no", name)

    def test_one_equipment_is_one_titan(self):
        for unit in load(UNITS / "aot_titans.txt")[0].value:
            need = children(unit)["need"].value
            self.assertEqual([number(unit, "manpower")], [float(n.value) for n in need], unit.key)

    def test_spawn_effects_use_existing_templates(self):
        text = (ROOT / "common/scripted_effects/aot_titan_effects.txt").read_text(encoding="utf-8-sig")
        used = set(re.findall(r'division_template = \\?"([^"\\]+)', text))
        self.assertEqual(used, set(self.titan_templates))

    def test_wave_templates_differ_from_the_standing_one(self):
        layouts = Counter(tuple(sorted(t)) for t in self.titan_templates.values())
        self.assertEqual(max(layouts.values()), 1)


if __name__ == "__main__":
    unittest.main()
