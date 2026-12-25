"""Prüft den Fokusbaum von Paradis (#25) gegen Zeitplan, Start-Mali und Layout."""
import re
import sys
import unittest
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from pdx_script import parse  # noqa: E402

ODM = "aot_pds_third_odm_division"
START = date(1937, 1, 1) - timedelta(days=365)  # HoI4 kennt keine Schaltjahre
WAVE_5 = date(1937, 8, 1)


def find(nodes, key):
    for node in nodes:
        if node.key == key:
            yield node
        if node.is_block:
            yield from find(node.value, key)


class Focus:
    def __init__(self, node):
        fields = {n.key: n.value for n in node.value}
        self.keys = set(fields)
        self.id = fields["id"]
        self.days = int(fields["cost"]) * 7
        self.x, self.y = int(fields["x"]), int(fields["y"])
        self.relative = fields.get("relative_position_id")
        # Jeder Block ist UND, mehrere Fokusse in einem Block wären ODER
        self.needs = [[n.value for n in block.value] for block in node.value if block.key == "prerequisite"]
        self.reward = fields["completion_reward"]


class FocusTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = ROOT / "common/national_focus/aot_paradis_focus.txt"
        tree = parse(path.read_text(encoding="utf-8-sig"))
        cls.focuses = {f.id: f for f in (Focus(n) for n in find(tree, "focus") if n.is_block)}

    def ancestors(self, fid):
        found = set()
        for block in self.focuses[fid].needs:
            for need in block:
                found |= {need} | self.ancestors(need)
        return found

    def test_prerequisites_exist_and_are_all_required(self):
        for focus in self.focuses.values():
            for block in focus.needs:
                self.assertEqual(len(block), 1, focus.id)
                self.assertIn(block[0], self.focuses)

    def test_branch_fills_two_years(self):
        end = START + timedelta(days=sum(f.days for f in self.focuses.values()))
        self.assertTrue(date(1937, 11, 1) <= end <= date(1937, 12, 31), end)

    def test_odm_division_arrives_before_wave_5_in_any_order(self):
        needs_odm = {f for f in self.focuses if ODM in self.ancestors(f)}
        latest = START + timedelta(days=sum(f.days for i, f in self.focuses.items() if i not in needs_odm))
        self.assertLess(latest + timedelta(days=30), WAVE_5)

    def test_exactly_one_odm_division_on_either_path(self):
        units = [f.id for f in self.focuses.values() for _ in find(f.reward, "create_unit")]
        self.assertEqual(units, [ODM, ODM])  # if und else

    def test_every_focus_eases_one_penalty_and_together_all(self):
        eased = Counter()
        for focus in self.focuses.values():
            calls = [n.key for n in focus.reward if n.key.startswith("aot_ease_")]
            self.assertEqual(len(calls), 1, focus.id)
            eased[calls[0]] += 1
        effects = (ROOT / "common/scripted_effects/aot_paradis_effects.txt").read_text(encoding="utf-8")
        self.assertEqual(eased, {name: 3 for name in re.findall(r"^(aot_ease_\w+) =", effects, re.M)})

    def test_lost_ground_never_blocks_a_focus(self):
        for focus in self.focuses.values():
            self.assertNotIn("available", focus.keys, focus.id)
            for node in focus.reward:
                self.assertFalse(node.key.isdigit(), f"{focus.id}: State ohne Prüfung, ob er Paradis gehört")

    def test_positions_do_not_overlap_and_stay_in_the_branch(self):
        root = self.focuses["aot_pds_hold_wall_rose"]
        places = set()
        for focus in self.focuses.values():
            x, y = focus.x, focus.y
            if focus.relative:
                self.assertEqual(focus.relative, root.id)
                x, y = x + root.x, y + root.y
            self.assertTrue(10 <= x <= 18 and 0 <= y <= 4, focus.id)
            self.assertFalse({(x - 1, y), (x, y), (x + 1, y)} & places, focus.id)
            places.add((x, y))


if __name__ == "__main__":
    unittest.main()
