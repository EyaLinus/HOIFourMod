"""Tests für tools/world_gen/build_world.py und die erzeugten States."""
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/world_gen"))

import build_world as world  # noqa: E402
from pdx_script import parse  # noqa: E402

VANILLA_STATES = 1081  # HoI4 1.20.2.1, lückenlos nummeriert

VANILLA = """
state = {{
	id = {id}
	name = "STATE_{id}" # Ort
	manpower = 1001
	state_category = rural
	state_category = town
	resources = {{ steel = 4 }}
	history = {{
		owner = FRA
		add_core_of = FRA
		add_claim_by = GER
		add_extra_state_shared_building_slots = 1
		victory_points = {{ 7 5 }}
		victory_points = {{ 8 1 }}
		buildings = {{
			infrastructure = 2
			industrial_complex = 3
			dam = 1
			7 = {{ naval_base = 1 coastal_bunker = 2 }}
			8 = {{ landmark_eiffel_tower = 1 }}
		}}
		if = {{ limit = {{ has_dlc = "X" }} add_core_of = COR }}
		1939.1.1 = {{ owner = GER buildings = {{ industrial_complex = 9 }} }}
	}}
	provinces = {{ 7 8 }}
}}
"""

TABLE = """# Kommentar
states,tag,cores,industry,manpower
*,MRL,MRL,1,1
2-3,HIZ,HIZ MRL,0.5,0.5
4,-,,,
"""


def state_of(path):
    return next(n for n in parse(path.read_text(encoding="utf-8-sig")) if n.key == "state").value


def get(nodes, key):
    return [n.value for n in nodes if n.key == key]


class GeneratorTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.game, self.mod = Path(tmp.name, "game"), Path(tmp.name, "mod")
        self.table = Path(tmp.name, "world.csv")
        self.table.write_text(TABLE, encoding="utf-8")
        (self.game / world.OUT).mkdir(parents=True)
        for i in range(1, 5):
            (self.game / world.OUT / f"{i}-Ort.txt").write_text(VANILLA.format(id=i), encoding="utf-8")

    def run_generator(self):
        world.generate(self.game, self.mod, self.table)
        return {p.name: p.read_bytes() for p in (self.mod / world.OUT).iterdir()}

    def test_table_decides_owner_cores_and_factors(self):
        files = self.run_generator()
        self.assertEqual(sorted(files), ["1-Ort.txt", "2-Ort.txt", "3-Ort.txt"])
        for name, owner, cores, factories, manpower in (
                ("1-Ort.txt", "MRL", ["MRL"], "3", "1001"),
                ("3-Ort.txt", "HIZ", ["HIZ", "MRL"], "2", "501")):
            state = state_of(self.mod / world.OUT / name)
            history = get(state, "history")[0]
            self.assertEqual(get(history, "owner"), [owner])
            self.assertEqual(get(history, "add_core_of"), cores)
            self.assertEqual(get(get(history, "buildings")[0], "industrial_complex"), [factories])
            self.assertEqual(get(state, "manpower"), [manpower])

    def test_only_neutral_vanilla_content_survives(self):
        text = self.run_generator()["1-Ort.txt"].decode()
        for kept in ("state_category = town", "steel = 4", "{ 7 5 }", "{ 8 1 }", "naval_base = 1",
                     "add_extra_state_shared_building_slots = 1"):
            self.assertIn(kept, text)
        for gone in ("FRA", "GER", "COR", "1939", "has_dlc", "landmark", "bunker", "dam", "rural"):
            self.assertNotIn(gone, text)

    def test_second_run_is_identical(self):
        self.assertEqual(self.run_generator(), self.run_generator())

    def test_only_own_files_are_replaced(self):
        out = self.mod / world.OUT
        out.mkdir(parents=True)
        (out / "4-Paradis.txt").write_text("state = { id = 4 }\n", encoding="utf-8")
        (out / "9-Alt.txt").write_text(world.HEADER, encoding="utf-8")
        files = self.run_generator()
        self.assertIn("4-Paradis.txt", files)
        self.assertNotIn("9-Alt.txt", files)

    def test_table_errors(self):
        header = "states,tag,cores,industry,manpower\n"
        for rows in ("99,MRL,MRL,1,1", "1,MRL,MRL,1,1", "*,MRL,,1,1"):
            with self.subTest(rows):
                self.table.write_text(header + rows + "\n", encoding="utf-8")
                with self.assertRaises(ValueError):
                    self.run_generator()


class WorldStatesTest(unittest.TestCase):
    """Prüft die eingecheckten Dateien, ohne das Spiel zu brauchen."""

    @classmethod
    def setUpClass(cls):
        cls.states = {}
        cls.ids, cls.provinces = Counter(), Counter()
        for path in (ROOT / world.OUT).glob("*.txt"):
            state = state_of(path)
            sid = int(get(state, "id")[0])
            generated = path.read_text(encoding="utf-8-sig").startswith(world.HEADER)
            cls.states[sid] = (get(state, "history")[0], generated)
            cls.ids[sid] += 1
            cls.provinces.update(n.value for n in get(state, "provinces")[0])

    def test_every_state_and_province_exists_once(self):
        self.assertEqual([i for i, n in self.ids.items() if n > 1], [])
        self.assertEqual([p for p, n in self.provinces.items() if n > 1], [])
        self.assertEqual(set(range(1, VANILLA_STATES + 1)) - self.ids.keys(), set())

    def test_one_owner_with_core_everywhere(self):
        for sid, (history, _) in self.states.items():
            with self.subTest(state=sid):
                owners = get(history, "owner")
                self.assertEqual(len(owners), 1)
                self.assertIn(owners[0], get(history, "add_core_of"))

    def test_files_match_the_table(self):
        rules = world.read_table(world.TABLE, set(range(1, VANILLA_STATES + 1)))
        for sid, rule in rules.items():
            with self.subTest(state=sid):
                history, generated = self.states[sid]
                self.assertEqual(generated, rule is not None, "falscher Generator")
                if rule:
                    self.assertEqual(get(history, "owner"), [rule.tag])
                    self.assertEqual(get(history, "add_core_of"), list(rule.cores))


if __name__ == "__main__":
    unittest.main()
