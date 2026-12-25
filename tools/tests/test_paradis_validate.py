"""Test des Karten-Validators: eine vollständige erfundene Karte und je Prüfung ein kaputter Fall."""
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / "paradis_map"), str(ROOT / "tools" / "tests")]
import generate  # noqa: E402
import layout  # noqa: E402
from test_paradis_generate import ISLAND, NEIGHBOUR, NEIGHBOUR_BOX, OCEAN  # noqa: E402
from validate import Validator  # noqa: E402

WALL_STATE, TOWN_STATE, LAND_STATE, FAR_STATE = 1, 2, 3, 4


def world(cfg):
    """Karte, auf der jede ID von 1 bis NEIGHBOUR Pixel hat, wie im echten Spiel."""
    img = Image.new("I", (4096, 2048), OCEAN)
    pen = ImageDraw.Draw(img)
    pen.polygon(ISLAND, fill=cfg["island"]["vanilla_provinces"][0])
    pen.rectangle(NEIGHBOUR_BOX, fill=NEIGHBOUR)
    ids = np.array(img)
    spare = sorted(set(range(2, NEIGHBOUR)) - set(cfg["island"]["vanilla_provinces"]))
    for n, pid in enumerate(spare):             # kleine Seeprovinzen, versetzt wie Ziegel
        row, col = divmod(n, 700)
        x = col * 4 + row % 2 * 2 + 8
        ids[row * 4 + 8:row * 4 + 12, x:x + 4] = pid
    kinds = dict.fromkeys(range(NEIGHBOUR + 1), "sea")
    kinds |= dict.fromkeys([0, NEIGHBOUR, *cfg["island"]["vanilla_provinces"]], "land")
    return ids, kinds


def colour(pid):
    return pid * 7 % 256, pid >> 8, pid % 256


def write_map(ids, folder):
    rgb = np.stack([ids * 7 % 256, ids >> 8, ids % 256], -1).astype(np.uint8)
    Image.fromarray(rgb).save(folder / "map" / "provinces.bmp")


def write_state(folder, sid, provinces, extra=""):
    (folder / "history/states" / f"{sid}-test.txt").write_text(
        f"state = {{\n\tid = {sid}\n\t{extra}\n\tprovinces = {{ {' '.join(map(str, provinces))} }}\n}}\n")


class ParadisValidateTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = layout.load()
        old, kinds = world(cls.cfg)
        cls.gen = gen = generate.Generator(cls.cfg, old, kinds).run()
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.good = Path(cls.tmp.name) / "good"
        for sub in ("map/strategicregions", "history/states"):
            (cls.good / sub).mkdir(parents=True)
        (cls.good / "descriptor.mod").write_text(
            'replace_path="history/states"\nreplace_path="map/strategicregions"\n')

        number = np.array([p.id for p in gen.provinces])
        ids = np.where(np.isin(old, cls.cfg["island"]["vanilla_provinces"]), OCEAN, old)
        ids[gen.window][gen.labels >= 0] = number[gen.labels[gen.labels >= 0]]
        cls.ids = ids
        write_map(ids, cls.good)

        cls.kinds = kinds | {p.id: "lake" if p.kind == "lake" else "land" for p in gen.provinces}
        shore = {number[b] for a, b in generate.contacts(gen.labels) if a == generate.SEA} | {NEIGHBOUR}
        (cls.good / "map/definition.csv").write_text("".join(
            f"{p};{';'.join(map(str, colour(p)))};{cls.kinds[p]};{str(p in shore).lower()};plains;"
            f"{int(p > 0 and cls.kinds[p] == 'land')}\n" for p in sorted(cls.kinds)))

        cls.by = {}
        for p in gen.provinces:
            cls.by.setdefault((p.kind, p.zone), []).append(p.id)
        groups = {"wall": WALL_STATE, "town": TOWN_STATE, "gate": TOWN_STATE}
        cls.states = {}
        for p in gen.provinces:
            cls.states.setdefault(groups.get(p.kind, LAND_STATE), []).append(p.id)
        cls.states[FAR_STATE] = [NEIGHBOUR]
        for sid, members in cls.states.items():
            write_state(cls.good, sid, members, "impassable = yes" if sid == WALL_STATE else "")

        island = {p.id for p in gen.provinces}
        for rid, members in ((1, island), (2, set(cls.kinds) - island - {0})):
            (cls.good / "map/strategicregions" / f"{rid}-test.txt").write_text(
                f"strategic_region={{\n\tid={rid}\n\tprovinces={{\n\t\t{' '.join(map(str, members))}\n\t}}\n}}\n")

        key = {p.key: p.id for p in gen.provinces if p.kind == "zone" and p.key}
        cls.mitras = key["mitras"]
        links = generate.contacts(ids)
        cls.near = next(a + b - cls.mitras for a, b in sorted(links) if cls.mitras in (a, b))
        (cls.good / "map/supply_nodes.txt").write_text(f"1 {cls.mitras} \n")
        (cls.good / "map/railways.txt").write_text(f"1 2 {cls.mitras} {cls.near} \n#1 2 1 1\n")
        (cls.good / "map/adjacencies.csv").write_text(
            "From;To;Type;Through;start_x;start_y;stop_x;stop_y;adjacency_rule_name;Comment\n"
            "-1;-1;;-1;-1;-1;-1;-1;-1\n")

    def setUp(self):
        self.mod = Path(self.tmp.name) / self.id()
        shutil.copytree(self.good, self.mod, copy_function=os.link)
        self.addCleanup(shutil.rmtree, self.mod)

    # -------- Helfer
    def write(self, rel, text):
        (self.mod / rel).unlink(missing_ok=True)        # Hardlink lösen, sonst ändert sich das Original
        (self.mod / rel).write_text(text)

    def edit(self, rel, old, new):
        text = (self.mod / rel).read_text()
        self.assertIn(old, text)
        self.write(rel, text.replace(old, new, 1))

    def repaint(self, change):
        ids = self.ids.copy()
        change(ids)
        (self.mod / "map/provinces.bmp").unlink()
        write_map(ids, self.mod)

    def state(self, sid, provinces, extra=""):
        (self.mod / "history/states" / f"{sid}-test.txt").unlink(missing_ok=True)
        write_state(self.mod, sid, provinces, extra)

    def errors(self, game=None):
        return Validator(self.mod, game, self.cfg).run().errors

    def assert_found(self, *needles, game=None):
        found = "\n".join(self.errors(game))
        for needle in needles:
            self.assertIn(needle, found)

    # -------- Gültige Karten
    def test_good_map(self):
        result = Validator(self.mod, cfg=self.cfg).run()
        self.assertEqual((result.errors, result.notes), ([], []))
        self.assertEqual(len(result.island), self.cfg["provinces"]["total"])

    def test_mod_without_map(self):
        with tempfile.TemporaryDirectory() as empty:
            result = Validator(empty, cfg=self.cfg).run()
            self.assertEqual(result.errors, [])
            self.assertIn("Keine Karte im Mod", result.notes[0])
            self.assertEqual(Validator(empty, self.good, self.cfg).run().errors, [])     # nur Vanilla

    def test_partial_mod_needs_game_for_the_rest(self):
        (self.mod / "descriptor.mod").unlink()
        (self.mod / "history/states" / f"{FAR_STATE}-test.txt").unlink()
        self.assertEqual(self.errors(), [])
        self.assertEqual(self.errors(self.good), [])        # gleichnamige Dateien ersetzen Vanilla
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp) / "game"
            shutil.copytree(self.good, game)
            (game / "history/states" / f"{FAR_STATE}-test.txt").unlink()
            self.assert_found(f"Provinzen ohne State: {NEIGHBOUR}", game=game)

    # -------- Provinzen
    def test_empty_region_is_fine_in_vanilla_only(self):
        """Vanilla hat drei leere Regionen. Im Mod ist eine leere Region ein Fehler."""
        (self.mod / "descriptor.mod").unlink()      # sonst zählen die Regionen aus vanilla nicht
        empty = "strategic_region={\n\tid=900\n\tprovinces={\n\t}\n}\n"
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp) / "game"
            shutil.copytree(self.good, game)
            (game / "map/strategicregions/900-Empty.txt").write_text(empty)
            self.assertEqual(self.errors(game), [])
        (self.mod / "map/strategicregions/900-Empty.txt").write_text(empty)
        self.assert_found("Region 900 hat keine Provinzen")

    def test_ids_with_gap(self):
        self.edit("map/definition.csv", "\n50;", "\n99999;")
        self.assert_found("nicht lückenlos ab 0, an Stelle 50 steht Provinz 99999")

    def test_duplicate_colour(self):
        self.edit("map/definition.csv", ";".join(map(str, colour(50))), ";".join(map(str, colour(49))))
        self.assert_found("von Provinz 50 hat schon Provinz 49", "Farben fehlen in definition.csv")

    def test_broken_definition_line(self):
        self.edit("map/definition.csv", ";sea;", ";ocean;")
        self.assert_found("definition.csv:2: ungültige Zeile")

    def test_definition_without_image(self):
        (self.mod / "map/provinces.bmp").unlink()
        self.assert_found("gehören zusammen")

    def test_image_size_and_format(self):
        (self.mod / "map/provinces.bmp").unlink()
        Image.fromarray(np.zeros((2048, 4000, 3), np.uint8)).save(self.mod / "map/provinces.bmp")
        self.assert_found("durch 256 teilbar")
        self.write("map/provinces.bmp", "kein Bild, aber lang genug für den Kopf einer BMP-Datei " * 2)
        self.assert_found("kein vollständiges 24-Bit-BMP")

    def test_missing_and_small_provinces(self):
        def change(ids):
            ids[ids == 50] = OCEAN                      # verschwindet ganz
            ids[tuple(np.argwhere(ids == 51)[4:].T)] = OCEAN        # 4 px bleiben
            ids[tuple(np.argwhere(ids == self.mitras)[40:].T)] = self.near
        self.repaint(change)
        self.assert_found("ohne Pixel in provinces.bmp: 50", "unter 8 px: 51 (4 px)", f"unter 50 px: {self.mitras} (40 px)")

    def test_crossing_and_torn_province(self):
        def change(ids):
            y, x = np.argwhere(ids == self.by["zone", "outside"][5])[60]
            ids[y, x], ids[y, x + 1], ids[y + 1, x] = self.by["zone", "outside"][6:9]
        self.repaint(change)
        self.assert_found("X-Kreuzung bei", "Zerrissene Provinzen")

    def test_coast_and_continent(self):
        row = next(t for t in (self.mod / "map/definition.csv").read_text().splitlines()
                   if t.startswith(f"{self.mitras};"))
        self.edit("map/definition.csv", row, row.replace("false;plains;1", "true;plains;0"))
        self.assert_found(f"coastal passt nicht zur Küste: {self.mitras}", f"ohne Kontinent: {self.mitras}")

    def test_changes_outside_the_window(self):
        def change(ids):
            ids[1000, 100] = OCEAN + 1
        self.repaint(change)
        self.assert_found("1 px außerhalb des Fensters geändert, erster bei 100, 1000", game=self.good)

    # -------- States und Regionen
    def test_province_in_two_states(self):
        self.state(FAR_STATE, [NEIGHBOUR, self.mitras])
        self.assert_found(f"Provinz {self.mitras} steht in State {LAND_STATE} und in State {FAR_STATE}")

    def test_province_without_state(self):
        self.state(LAND_STATE, [p for p in self.states[LAND_STATE] if p != self.mitras])
        self.assert_found(f"Provinzen ohne State: {self.mitras}")

    def test_state_with_wrong_provinces(self):
        self.state(FAR_STATE, [NEIGHBOUR, 60, 99999], f"history = {{ victory_points = {{ {self.mitras} 5 }} "
                                                      f"buildings = {{ infrastructure = 1 {self.near} = {{ bunker = 1 }} }} }}")
        self.assert_found("Provinz 60 ist Meer", "Provinz 99999 gibt es nicht",
                          f"Gebäude in Provinz {self.mitras}", f"Gebäude in Provinz {self.near}")

    def test_duplicate_state_id(self):
        self.write("history/states/99-copy.txt", "state = { id = 4 provinces = { 1 } }")
        self.assert_found("State 4 gibt es doppelt")

    def test_state_in_two_regions(self):
        self.edit("map/strategicregions/1-test.txt", f" {self.mitras} ", " ")
        self.assert_found(f"Provinzen ohne Strategic Region: {self.mitras}")
        self.edit("map/strategicregions/2-test.txt", "provinces={", f"provinces={{ {self.mitras}")
        self.assert_found(f"State {LAND_STATE} liegt in mehreren Strategic Regions: 1, 2")

    # -------- Nachschub
    def test_supply(self):
        wall, far = self.by["wall", "maria"][0], self.by["zone", "outside"][0]
        self.write("map/supply_nodes.txt", f"1 99999\n1 60\n1 {wall}\n1\n")
        self.write("map/railways.txt", f"1 2 {self.mitras} {far}\n1 3 {self.mitras} {self.near}\n1 2 {self.mitras} 99999\n")
        self.assert_found("supply_nodes.txt:1: keine Landprovinz: 99999", "supply_nodes.txt:2: keine Landprovinz: 60",
                          f"supply_nodes.txt:3: Provinz {wall} ist unpassierbar", "supply_nodes.txt:4: ungültige Zeile",
                          "railways.txt:1: Provinzen", "railways.txt:2: ungültige Zeile",
                          "railways.txt:3: keine Landprovinz: 99999")

    def test_adjacency_to_missing_province(self):
        self.write("map/adjacencies.csv", f"From;To\n{self.mitras};99999;sea;1;-1;-1;-1;-1;;\n")
        self.assert_found("adjacencies.csv:2: Provinz 99999 gibt es nicht")

    # -------- Mauern
    def test_breach_in_each_wall(self):
        for ring in self.cfg["walls"]["rings"]:
            with self.subTest(ring["key"]):
                hole = self.by["wall", ring["key"]][3]
                self.state(WALL_STATE, [p for p in self.states[WALL_STATE] if p != hole], "impassable = yes")
                self.state(TOWN_STATE, self.states[TOWN_STATE] + [hole])
                found = [e for e in self.errors() if "ist offen" in e]
                self.assertTrue(found)
                self.assertTrue(all(e.startswith(ring["name"]) for e in found), found)

    def test_crack_of_one_pixel_row(self):
        """Ein schmaler Riss in den Pixeln, obwohl alle Provinzen und States stimmen."""
        def change(ids):
            rows, cols = np.nonzero(np.isin(ids, self.by["wall", "rose"]) & (np.arange(ids.shape[1]) > 3560))
            row = rows[len(rows) // 2]
            crack = cols[rows == row]
            ids[row, crack] = ids[row, crack.min() - 1]
        self.repaint(change)
        self.assert_found("Wall Rose ist offen")

    def test_strait_over_the_wall(self):
        far = self.by["zone", "outside"][0]
        self.write("map/adjacencies.csv", f"From;To\n{self.mitras};{far};sea;1;-1;-1;-1;-1;;\n")
        self.assert_found("Wall Sina ist offen", "Wall Maria ist offen")

    def test_closed_gate(self):
        gate = self.by["gate", "rose"][2]
        self.state(TOWN_STATE, [p for p in self.states[TOWN_STATE] if p != gate])
        self.state(WALL_STATE, self.states[WALL_STATE] + [gate], "impassable = yes")
        self.assert_found("Wall Rose: Trost hat keine zwei begehbaren Provinzen")

    def test_gate_without_way_through(self):
        gate, town = self.by["gate", "maria"][2], self.by["town", "maria"][2]
        self.write("map/adjacencies.csv", f"From;To\n{gate};{town};impassable;-1;-1;-1;-1;-1;;\n")
        self.assert_found("Wall Maria: Shiganshina lässt niemanden durch")


if __name__ == "__main__":
    unittest.main()
