"""Test des Kartenexports: ein erfundener Spielordner, geprüft vom Validator, dazu die Dateien im Mod."""
import copy
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "paradis_map"), str(ROOT / "tools" / "tests")]
import graphics  # noqa: E402
import layout  # noqa: E402
from export import HEADER, Exporter  # noqa: E402
from generate import MapError  # noqa: E402
from pdx_script import parse  # noqa: E402
from test_paradis_generate import NEIGHBOUR, OCEAN  # noqa: E402
from test_paradis_validate import colour, world, write_map, write_state  # noqa: E402
from validate import Validator  # noqa: E402

TILE = 40                       # Kantenlänge der erfundenen Seeprovinzen
PORT = (3665, 1735)             # Hafen der Nachbarinsel, Blick nach Westen
ISLAND_STATE, FAR_STATE = 1, 2


def write_images(shape, folder):
    """Einfarbige Kartenbilder in den Größen, die das Spiel benutzt."""
    rows, cols = shape
    for name, size, value in (("heightmap", shape, 89), ("terrain", shape, 15), ("rivers", shape, 254),
                              ("cities", shape, 15), ("trees", (rows * 3 // 10, cols * 3 // 10), 0),
                              ("world_normal", (rows // 2, cols // 2, 3), 128)):
        Image.fromarray(np.full(size, value, np.uint8)).save(folder / f"{name}.bmp")
    header = bytearray(128)
    header[:4] = b"DDS "
    header[12:20] = np.array([rows // 2, cols // 2], "<u4").tobytes()
    (folder / "terrain").mkdir()
    (folder / graphics.COLORMAP).write_bytes(header + bytes([140, 100, 80, 0]) * (rows * cols // 4))


def make_game(cfg, folder):
    """Spielordner mit Seeprovinzen vor der Insel, zwei Seeregionen und einem fremden Hafen."""
    ids, kinds = world(cfg)
    x0, y0, x1, y1 = cfg["island"]["window"]
    yy, xx = np.mgrid[y0 + 4:y1 - 4, x0 + 4:x1 - 4]
    row = (yy - y0) // TILE
    tiles = row * 20 + (xx - x0 + row % 2 * TILE // 2) // TILE      # versetzt wie Ziegel
    names = sorted(set(range(2, NEIGHBOUR)) - set(cfg["island"]["vanilla_provinces"]))[-400:]
    spot = np.s_[y0 + 4:y1 - 4, x0 + 4:x1 - 4]
    ids[np.isin(ids, names)] = OCEAN
    water = ids[spot] == OCEAN
    used, index = np.unique(tiles[water], return_inverse=True)
    ids[spot][water] = np.array(names)[index]
    for n, p in enumerate(names[len(used):]):                       # der Rest liegt weit weg
        ids[1900:1904, 8 + n * 4:12 + n * 4] = p
    # Die alte Insel in zehn Streifen teilen
    old = np.argwhere(ids == cfg["island"]["vanilla_provinces"][0])
    for part, p in zip(np.array_split(old, 10), cfg["island"]["vanilla_provinces"]):
        ids[tuple(part.T)] = p

    for sub in ("map/strategicregions", "history/states"):
        (folder / sub).mkdir(parents=True)
    write_map(ids, folder)
    write_images(ids.shape, folder / "map")
    (folder / "map/definition.csv").write_text("".join(
        f"{p};{';'.join(map(str, colour(p)))};{kinds[p]};{str(kinds[p] == 'land').lower()};plains;"
        f"{int(p > 0 and kinds[p] == 'land')}\n" for p in sorted(kinds)))
    port_sea = int(ids[PORT[1], PORT[0] - 1])
    (folder / "map/unitstacks.txt").write_text("".join(
        f"{p};0;1.00;9.50;1.00;0.00;1.02\n" for p in (OCEAN, port_sea, NEIGHBOUR, 5128)))
    (folder / "map/buildings.txt").write_text(
        f"543;bunker;1.00;9.50;1.00;0.00;0\n"
        f"{FAR_STATE};naval_base_spawn;{PORT[0]}.50;9.50;{2048 - PORT[1]}.50;0.00;{port_sea}\n")
    (folder / "map/supply_nodes.txt").write_text(f"1 {NEIGHBOUR}\n")
    (folder / "map/railways.txt").write_text("")
    (folder / "map/adjacencies.csv").write_text("From;To;Type;Through\n-1;-1;;-1\n")
    sea = {p for p in kinds if kinds[p] == "sea"}
    # Zwei Regionen, getrennt an einer Linie durch die Insel
    west = {p for p in np.unique(ids[y0:y1, x0:3540]).tolist() if p in sea and p != OCEAN}
    for rid, members in ((181, cfg["island"]["vanilla_provinces"]), (1, west),
                         (2, sorted(sea - west)), (3, [NEIGHBOUR])):
        (folder / f"map/strategicregions/{rid}-Test.txt").write_text(
            f"strategic_region={{\n\tid={rid}\n\tprovinces={{\n\t\t{' '.join(map(str, members))}\n\t}}\n}}\n")
    write_state(folder, 543, cfg["island"]["vanilla_provinces"])
    write_state(folder, FAR_STATE, [NEIGHBOUR])
    return ids, port_sea


def states_in(folder):
    found = {}
    for path in (folder / "history/states").glob("*-aot_*.txt"):
        block = next(n for n in parse(path.read_text("utf-8-sig")) if n.key == "state").value
        found[int(next(n.value for n in block if n.key == "id"))] = block
    return found


def get(nodes, key):
    return [n.value for n in nodes if n.key == key]


class ParadisExportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = layout.load()
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.game, cls.mod = Path(cls.tmp.name) / "game", Path(cls.tmp.name) / "mod"
        cls.before, cls.port_sea = make_game(cls.cfg, cls.game)
        (cls.mod / "history/states").mkdir(parents=True)
        (cls.mod / "history/states/9999-old.txt").write_text(HEADER)
        (cls.mod / "descriptor.mod").write_text('replace_path="history/states"\n')
        write_state(cls.mod, FAR_STATE, [NEIGHBOUR])
        cls.export = Exporter(cls.cfg, cls.game, cls.mod).run()

    def rows(self, name):
        return [t.split(";") for t in (self.mod / "map" / name).read_text().splitlines()]

    def test_validator_accepts_the_result(self):
        result = Validator(self.mod, self.game, self.cfg).run()
        self.assertEqual((result.errors, result.notes), ([], []))
        self.assertEqual(len(result.island), self.cfg["provinces"]["total"])

    def test_sea_keeps_its_ids_and_regions(self):
        x0, y0, x1, y1 = self.cfg["island"]["window"]
        sea = [p for p in self.export.movable]
        self.assertGreater(len(sea), 20)
        self.assertGreater(min(self.export.size[p] for p in sea), self.cfg["provinces"]["min_pixels"])
        # Außerhalb der Insel und der verschobenen Provinzen bleibt jedes Pixel
        same = ~np.isin(self.before, sea + self.cfg["island"]["vanilla_provinces"])
        np.testing.assert_array_equal(self.export.ids[same], self.before[same])

    def test_every_state_has_all_building_spots(self):
        spots = {}
        for f in self.rows("buildings.txt"):
            spots.setdefault(int(f[0]), Counter())[f[1]] += 1
        for sid, state in self.export.states.items():
            land = [p for p in state["provinces"] if self.export.kinds[p] == "land"]
            coast = [p for p in land if self.export.coastal(p)]
            self.assertEqual(spots[sid]["arms_factory"], 6)
            self.assertEqual(spots[sid]["bunker"], len(land))
            self.assertEqual(spots[sid]["naval_base_spawn"], len(coast))
            self.assertEqual(spots[sid]["floating_harbor"], len(coast))
        self.assertGreater(spots[1110]["naval_base_spawn"], 0)

    def test_buildings_has_no_empty_last_line(self):
        """Das Spiel liest eine leere letzte Zeile als Fehler (error.log)."""
        self.assertFalse((self.mod / "map/buildings.txt").read_text("latin-1").endswith("\n"))

    def test_harbours_face_their_sea(self):
        """Falsche Seeprovinzen in buildings.txt lassen das Spiel beim Laden abstürzen."""
        checked = 0
        for f in self.rows("buildings.txt"):
            if f[1] == "naval_base_spawn":
                x, y, sea = int(float(f[2])), int(2048 - float(f[4])), int(f[6])
                here = int(self.export.ids[y, x])
                self.assertEqual(self.export.kinds[sea], "sea")
                self.assertIn(sea, self.export.links[here])
                checked += here == NEIGHBOUR
        self.assertEqual(checked, 1)

    def test_positions_lie_in_their_province(self):
        seen = set()
        for f in self.rows("unitstacks.txt"):
            pid = int(f[0])
            seen.add(pid)
            if pid in self.export.of and f[1] != "20":      # 20 liegt im Wasser vor der Küste
                self.assertEqual(self.export.ids[int(2048 - float(f[4])), int(float(f[2]))], pid, f)
        lake = {p for p, q in self.export.of.items() if q.kind == "lake"}
        self.assertEqual(set(self.export.of) - seen, lake)

    def test_old_files_are_replaced(self):
        self.assertFalse((self.mod / "history/states/9999-old.txt").exists())
        self.assertTrue((self.mod / f"history/states/{FAR_STATE}-test.txt").exists())

    def test_adjacency_near_the_island_stops_the_export(self):
        file = self.game / "map/adjacencies.csv"
        text = file.read_text()
        self.addCleanup(file.write_text, text)
        file.write_text(f"{text}{NEIGHBOUR};{OCEAN};sea;{next(iter(self.export.movable))}\n")
        with self.assertRaisesRegex(MapError, "adjacencies.csv:3"):
            self.export.check_adjacencies()

    def test_states_that_fit_nowhere_or_fall_apart(self):
        export = copy.copy(self.export)
        export.cfg = copy.deepcopy(self.cfg)
        export.cfg["states"] = [s for s in export.cfg["states"] if s["key"] != "outside_east"]
        with self.assertRaisesRegex(MapError, "passt zu keinem State"):
            export.assign_states()
        # Nur die engen Stellen des ovalen Rings: ein Stück im Osten, eins im Westen
        export.cfg = copy.deepcopy(self.cfg)
        export.cfg["states"].insert(0, dict(export.cfg["states"][-1], key="torn", id=5000, zone="maria", angles=[0, 360],
                                            max_distance=75))
        with self.assertRaisesRegex(MapError, "nicht zusammenhängend"):
            export.assign_states()


class ParadisFilesTest(unittest.TestCase):
    """Prüft die eingecheckten Dateien, ohne das Spiel zu brauchen."""

    @classmethod
    def setUpClass(cls):
        cls.cfg, cls.states = layout.load(), states_in(ROOT)

    def test_states_match_the_layout(self):
        rings, towns = self.cfg["walls"]["rings"], self.cfg["districts"]["list"]
        want = {s["id"] for s in self.cfg["states"]} | {e["state"] for e in rings + towns}
        self.assertEqual(set(self.states), want)
        self.assertEqual({s for s, b in self.states.items() if get(b, "impassable") == ["yes"]},
                         {r["state"] for r in rings})
        for ring in rings:
            self.assertEqual(get(get(self.states[ring["state"]], "history")[0], "owner"), ["PDS"])
        for s in self.cfg["states"]:
            self.assertEqual(get(get(self.states[s["id"]], "history")[0], "owner"), [s["owner"]])

    def test_industry_matches_the_layout(self):
        for e in self.cfg["states"] + self.cfg["districts"]["list"]:
            with self.subTest(e["key"]):
                block = self.states[e.get("id", e.get("state"))]
                built = (get(get(block, "history")[0], "buildings") or [[]])[0]
                self.assertEqual(get(built, "industrial_complex"), [str(e["civ"])] if "civ" in e else [])
                self.assertEqual(get(built, "arms_factory"), [str(e["mil"])] if "mil" in e else [])
                found = {n.key: int(n.value) for n in (get(block, "resources") or [[]])[0]}
                self.assertEqual(found, e.get("resources", {}))

    def test_every_gate_has_the_fort_from_the_layout(self):
        for d in self.cfg["districts"]["list"]:
            with self.subTest(d["key"]):
                history = get(self.states[d["state"]], "history")[0]
                forts = [n for n in get(history, "buildings")[0] if n.key.isdigit()]
                self.assertEqual([get(n.value, "bunker") for n in forts], [[str(self.cfg["districts"]["fort_level"])]])
                points = [n.value for n in get(history, "victory_points")[0]]
                self.assertEqual(points[1], str(d["vp"]))
                self.assertNotEqual(points[0], forts[0].key)

    def test_every_victory_point_has_a_name(self):
        points = {vp[0].value for b in self.states.values() for vp in get(get(b, "history")[0], "victory_points")}
        self.assertEqual(len(points), len(self.cfg["landmarks"]) + len(self.cfg["districts"]["list"]))
        for lang in ("english", "german"):
            text = (ROOT / f"localisation/{lang}/replace/aot_paradis_map_l_{lang}.yml").read_text("utf-8-sig")
            for p in points:
                self.assertIn(f" VICTORY_POINTS_{p}:0 ", text)
            for block in self.states.values():
                self.assertIn(f" {get(block, 'name')[0]}:0 ", text)

    def test_titans_start_on_paradis(self):
        text = (ROOT / "history/countries/TTN - Titans.txt").read_text("utf-8-sig")
        capital = int(next(n.value for n in parse(text) if n.key == "capital"))
        self.assertEqual(get(get(self.states[capital], "history")[0], "owner"), ["TTN"])


if __name__ == "__main__":
    unittest.main()
