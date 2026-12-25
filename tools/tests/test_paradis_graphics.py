"""Test der Kartengrafik: Regeln für Flüsse und die eingecheckten Bilder, ohne das Spiel zu brauchen."""
import sys
import unittest
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / "paradis_map")]
import graphics  # noqa: E402
import layout  # noqa: E402
from generate import MapError  # noqa: E402
from graphics import JOIN, NARROW, OCEAN, SNOW, SOURCE, WATER, Bmp, Dds, river_errors  # noqa: E402

LAND = graphics.NO_RIVER_LAND


class RiverTest(unittest.TestCase):
    def setUp(self):
        self.px = np.full((12, 12), LAND, np.uint8)
        self.px[2, 1:10] = NARROW
        self.px[2, 1] = SOURCE
        self.px[3:8, 5] = NARROW
        self.px[3, 5] = JOIN

    def test_good_system(self):
        self.assertEqual(river_errors(self.px), [])

    def test_broken_systems(self):
        for name, change, text in (("ohne Quelle", ((2, 1), NARROW), "0 Quellen"),
                                   ("zwei Quellen", ((7, 5), SOURCE), "2 Quellen"),
                                   ("Mündung im Lauf", ((2, 5), JOIN), "Mündung"),
                                   ("Quelle im Lauf", ((2, 4), SOURCE), "Quelle hat nicht"),
                                   ("zu breit", ((3, 6), NARROW), "breiter"),
                                   ("nur über Eck", ((8, 6), NARROW), "Ecke")):
            with self.subTest(name):
                px = self.px.copy()
                px[change[0]] = change[1]
                self.assertIn(text, " ".join(river_errors(px)))

    def test_river_without_a_way(self):
        ground = np.ones((20, 20), bool)
        ground[:, 0] = ground[:, 19] = ground[:, 10] = False
        river = {"key": "r", "main": True, "from": "source", "to": "sea", "points": [[4, 10], [19, 10]]}
        sea = np.zeros_like(ground)
        sea[:, 19] = True
        with self.assertRaisesRegex(MapError, "kein Weg"):
            graphics.trace_rivers([river], ground, sea, np.zeros_like(ground), lambda p: (p[1], p[0]))
        ground[:, 10] = True
        path = graphics.trace_rivers([river], ground, sea, np.zeros_like(ground), lambda p: (p[1], p[0]))["r"]
        self.assertEqual((path[0], path[-1]), ((10, 4), (10, 18)))


class ParadisImagesTest(unittest.TestCase):
    """Die Bilder im Mod passen zu provinces.bmp und layout.toml."""

    @classmethod
    def setUpClass(cls):
        cls.cfg = layout.load()
        x0, y0, x1, y1 = cls.cfg["island"]["window"]
        cls.window = np.s_[y0:y1, x0:x1]
        cls.image = {n: Bmp(ROOT / f"map/{n}.bmp").px[cls.window] for n in ("heightmap", "terrain", "rivers")}
        px = Bmp(ROOT / "map/provinces.bmp").px[cls.window].astype(int)
        code = px[..., 2] << 16 | px[..., 1] << 8 | px[..., 0]
        land, lake = set(), set()
        for line in (ROOT / "map/definition.csv").read_text("latin-1").splitlines():
            f = line.split(";")
            if int(f[0]) > 13413 or int(f[0]) in cls.cfg["island"]["vanilla_provinces"]:
                (lake if f[4] == "lake" else land).add(int(f[1]) << 16 | int(f[2]) << 8 | int(f[3]))
        cls.land, cls.lake = np.isin(code, list(land)), np.isin(code, list(lake))

    def test_land_rises_out_of_the_water(self):
        self.assertEqual(int((self.land | self.lake).sum()), self.cfg["reference"]["land_pixels"])
        self.assertGreater(self.image["heightmap"][self.land].min(), WATER)
        self.assertLess(self.image["heightmap"][self.lake].max(), WATER)
        self.assertFalse((self.image["terrain"][self.land] == OCEAN).any())
        near = ndi.binary_dilation(self.land | self.lake, iterations=4) & ~self.land
        self.assertLess(self.image["heightmap"][near].max(), WATER)

    def test_snow_only_in_the_north(self):
        rows = np.nonzero(((self.image["terrain"] == SNOW) & self.land).any(1))[0] + self.cfg["island"]["window"][1]
        ring = self.cfg["walls"]["rings"][-1]
        self.assertGreater(len(rows), 0)
        self.assertLess(rows.max(), self.cfg["walls"]["centre"][1] - ring["radius"][1])

    def test_rivers_follow_the_rules(self):
        px = np.where(self.land, self.image["rivers"], LAND)
        self.assertEqual(river_errors(px), [])
        self.assertEqual(int((px == SOURCE).sum()),
                         sum((r["from"], r["to"]) == ("source", "sea") for r in self.cfg["rivers"]))
        # Alle Stützpunkte liegen nahe an einem Fluss
        away = ndi.distance_transform_edt(px >= graphics.NO_RIVER_SEA)
        x0, y0 = self.cfg["island"]["window"][:2]
        for river in self.cfg["rivers"]:
            for x, y in river["points"]:
                self.assertLess(away[y - y0, x - x0], 9, (river["key"], x, y))

    def test_smaller_images_have_the_right_size(self):
        self.assertEqual(Bmp(ROOT / "map/world_normal.bmp").px.shape, (1024, 2816, 3))
        self.assertEqual(Dds(ROOT / "map" / graphics.COLORMAP).px.shape, (1024, 2816, 4))


if __name__ == "__main__":
    unittest.main()
