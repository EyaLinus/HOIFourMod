"""Prüft die Durchbruch-Effekte (#22) gegen die Karte, damit eine Kartenänderung sie nicht still bricht."""
import re
import sys
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from pdx_script import parse  # noqa: E402

SOUTH_GATES = {"maria": "shiganshina", "rose": "trost", "sina": "ehrmich"}


def find(nodes, key):
    """Alle Knoten mit diesem Schlüssel, in jeder Tiefe"""
    for node in nodes:
        if node.key == key:
            yield node
        if node.is_block:
            yield from find(node.value, key)


def state_blocks(nodes):
    for node in nodes:
        if node.is_block:
            if node.key.isdigit():
                yield int(node.key), node.value
            else:
                yield from state_blocks(node.value)


class WallsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = ROOT / "common/scripted_effects/aot_wall_effects.txt"
        cls.effects = {n.key: n.value for n in parse(path.read_text(encoding="utf-8-sig"))}
        cls.layout = tomllib.loads((ROOT / "tools/paradis_map/layout.toml").read_text(encoding="utf-8"))

    def breach(self, wall):
        return list(state_blocks(self.effects[f"aot_breach_wall_{wall}"]))

    def ring(self, wall):
        states = {s["id"] for s in self.layout["states"] if s["zone"] == wall and s["key"] != "mitras"}
        return states | {d["state"] for d in self.layout["districts"]["list"] if d["wall"] == wall}

    def lost(self, wall):
        return [s for s, body in self.breach(wall) if any(find(body, "aot_give_state_to_titans"))]

    def test_breach_hands_over_exactly_the_ring(self):
        for wall in SOUTH_GATES:
            with self.subTest(wall=wall):
                self.assertCountEqual(self.lost(wall), self.ring(wall))

    def test_divisions_and_people_stay_out_of_the_lost_ring(self):
        for wall in SOUTH_GATES:
            with self.subTest(wall=wall):
                lost = set(self.lost(wall))
                targets = {int(n.value) for _, body in self.breach(wall) for n in find(body, "to_state")}
                receivers = {s for s, body in self.breach(wall)
                             for n in find(body, "add_manpower") if int(n.value) > 0}
                self.assertEqual(targets, receivers)
                self.assertFalse(targets & lost)

    def test_refugees_add_up(self):
        for wall in SOUTH_GATES:
            with self.subTest(wall=wall):
                people = [int(n.value) for _, body in self.breach(wall) for n in find(body, "add_manpower")]
                self.assertEqual(sum(people), 0)
                counter = next(n for n in find(self.effects[f"aot_breach_wall_{wall}"], "aot_refugees"))
                self.assertEqual(int(counter.value) * 1000, sum(p for p in people if p > 0))

    def test_breach_opens_the_southern_gate(self):
        text = (ROOT / "docs/PARADIS_MAP.md").read_text(encoding="utf-8")
        for wall, key in SOUTH_GATES.items():
            with self.subTest(wall=wall):
                state, gate = re.search(rf"\| `{key}` \| {wall} \| (\d+) \| \d+ \| (\d+) \|", text).groups()
                opened = [(s, n.value) for s, body in self.breach(wall)
                          for block in find(body, "set_building_level") for n in find(block.value, "id")]
                self.assertEqual(opened, [(int(state), gate)])


if __name__ == "__main__":
    unittest.main()
