"""Test des Kartengenerators auf einer erfundenen Weltkarte, ohne Dateien aus dem Spiel."""
import copy
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "paradis_map"))
import generate  # noqa: E402
import layout  # noqa: E402
import preview  # noqa: E402

# Grober Umriss an der Stelle der Vanilla-Insel, dazu ein Nachbar wie Provinz 13017
ISLAND = [(3580, 1589), (3593, 1640), (3575, 1730), (3555, 1800), (3520, 1813), (3495, 1808), (3481, 1760),
          (3490, 1690), (3495, 1660), (3550, 1630)]
NEIGHBOUR, NEIGHBOUR_BOX = 13017, (3665, 1731, 3674, 1739)
OCEAN = 1


def fake_world(cfg, neighbour=NEIGHBOUR_BOX):
    img = Image.new("I", (3900, 2048), OCEAN)
    pen = ImageDraw.Draw(img)
    pen.polygon(ISLAND, fill=cfg["island"]["vanilla_provinces"][0])
    pen.rectangle(neighbour, fill=NEIGHBOUR)
    kinds = {i: "land" for i in [*cfg["island"]["vanilla_provinces"], NEIGHBOUR]}
    return np.array(img), {**kinds, OCEAN: "sea"}


class ParadisGenerateTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = layout.load()
        cls.world = fake_world(cls.cfg)
        cls.gen = generate.Generator(cls.cfg, *cls.world).run()

    def test_provinces(self):
        """Unabhängig vom eingebauten check(): Anzahl, Größe, Zusammenhang, Kreuzungen."""
        lab, prov = self.gen.labels, self.cfg["provinces"]
        self.assertEqual(len(np.unique(lab[lab >= 0])), prov["total"])
        self.assertGreaterEqual(np.bincount(lab[lab >= 0]).min(), prov["min_pixels"])
        for y in range(lab.shape[0] - 1):
            for x in np.nonzero(lab[y, :-1] != lab[y + 1, 1:])[0]:
                self.assertLess(len(set(lab[y:y + 2, x:x + 2].flat)), 4, (x, y))
        kinds = [p.zone if p.kind == "zone" else p.kind for p in self.gen.provinces]
        for zone in layout.ZONES:
            self.assertEqual(kinds.count(zone), prov["zones"][zone])

    def reachable(self, closed):
        """Zonen, die man von Mitras aus erreicht, wenn die Provinzen in closed gesperrt sind."""
        start = next(i for i, p in enumerate(self.gen.provinces) if p.key == "mitras")
        links, seen, todo = generate.contacts(self.gen.labels), {start}, [start]
        while todo:
            i = todo.pop()
            for a, b in links:
                n = b if a == i else a if b == i else generate.SEA
                if n != generate.SEA and n not in seen and n not in closed:
                    seen.add(n)
                    todo.append(n)
        return {self.gen.provinces[i].zone for i in seen if self.gen.provinces[i].kind == "zone"}

    def test_walls_only_open_at_districts(self):
        prov = self.gen.provinces
        walls = {i for i, p in enumerate(prov) if p.kind == "wall"}
        self.assertEqual(self.reachable(walls), set(layout.ZONES))
        for kind in ("town", "gate"):       # beide Hälften liegen hintereinander, keine lässt sich umgehen
            for n, ring in enumerate(layout.RINGS):
                shut = {i for i, p in enumerate(prov) if p.kind == kind and p.zone == ring}
                self.assertEqual(self.reachable(walls | shut), set(layout.ZONES[:n + 1]), (kind, ring))

    def test_ids(self):
        ids = {p.key: p.id for p in self.gen.provinces if p.key}
        self.assertEqual((ids["mitras"], ids["southern_harbor"]), (5128, 5222))
        every = sorted(p.id for p in self.gen.provinces)
        self.assertEqual(len(set(every)), len(every))
        self.assertLessEqual(set(self.cfg["island"]["vanilla_provinces"]), set(every))
        new = [i for i in every if i not in self.cfg["island"]["vanilla_provinces"]]
        self.assertEqual(new, list(range(NEIGHBOUR + 1, NEIGHBOUR + 1 + len(new))))

    def test_neighbour_island_is_untouched(self):
        self.assertFalse(self.gen.land[self.world[0][self.gen.window] == NEIGHBOUR].any())
        with self.assertRaisesRegex(generate.MapError, "fremdem Land"):
            generate.Generator(self.cfg, *fake_world(self.cfg, (3625, 1731, 3634, 1739))).run()

    def test_same_seed_same_result(self):
        again = generate.Generator(copy.deepcopy(self.cfg), *self.world).run()
        np.testing.assert_array_equal(again.labels, self.gen.labels)
        self.assertEqual(again.provinces, self.gen.provinces)
        self.assertEqual(preview.draw(again).tobytes(), preview.draw(self.gen).tobytes())

    def test_check_finds_damage(self):
        def damaged(change):
            gen = copy.deepcopy(self.gen)
            change(gen)
            return "\n".join(gen.check())

        def breach(gen):                    # ein Loch in Wall Maria
            i = next(i for i, p in enumerate(gen.provinces) if p.kind == "wall" and p.zone == "maria")
            near = next(a + b - i for a, b in generate.contacts(gen.labels)
                        if i in (a, b) and gen.provinces[a + b - i].zone == "outside")
            gen.labels[gen.labels == i] = near

        def crossing(gen):
            r, q = gen.at((3535, 1775))
            gen.labels[r, q], gen.labels[r, q + 1], gen.labels[r + 1, q] = 0, 1, 2

        self.assertIn("Mauer offen", damaged(breach))
        self.assertIn("X-Kreuzung", damaged(crossing))
        self.assertIn("zerrissen", damaged(crossing))

    def test_read_vanilla(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "map").mkdir()
            img = Image.new("RGB", (5, 3), (10, 20, 30))
            img.putpixel((4, 0), (200, 0, 7))
            img.save(Path(tmp) / "map" / "provinces.bmp")
            rows = "0;0;0;0;land;false;unknown;0\n1;10;20;30;sea;false;ocean;0\n7;200;0;7;land;true;plains;5\n"
            (Path(tmp) / "map" / "definition.csv").write_text(rows)
            ids, kinds = generate.read_vanilla(tmp)
        self.assertEqual(ids.tolist(), [[1, 1, 1, 1, 7], [1] * 5, [1] * 5])
        self.assertEqual(kinds, {0: "land", 1: "sea", 7: "land"})


if __name__ == "__main__":
    unittest.main()
