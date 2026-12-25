"""Schema-Test für tools/paradis_map/layout.toml."""
import copy
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "paradis_map"))
import layout  # noqa: E402


class ParadisLayoutTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = layout.load()

    def broken(self, change) -> str:
        cfg = copy.deepcopy(self.cfg)
        change(cfg)
        return "\n".join(layout.validate(cfg))

    def district(self, key):
        return next(d for d in self.cfg["districts"]["list"] if d["key"] == key)

    def test_layout_is_valid(self):
        self.assertEqual(layout.validate(self.cfg), [])

    def test_fixed_decisions(self):
        for key, wall, angle in (("quinta", "maria", 180), ("holst", "maria", 0), ("nedlay", "maria", 90),
                                 ("shiganshina", "maria", 270), ("krolva", "rose", 180), ("trost", "rose", 270)):
            d = self.district(key)
            self.assertEqual((d["wall"], d["angle"]), (wall, angle), key)
        harbor = next(m for m in self.cfg["landmarks"] if m["key"] == "southern_harbor")
        self.assertGreater(harbor["pos"][1], self.cfg["reference"]["maria_bbox"][3])

    def test_wall_maria_matches_prototype(self):
        ring = self.cfg["walls"]["rings"][2]
        x0, y0, x1, y1 = self.cfg["reference"]["maria_bbox"]
        inside = [(x, y) for x in range(x0 - 5, x1 + 6) for y in range(y0 - 5, y1 + 6)
                  if layout.wall_distance(self.cfg, ring, x, y) < 0]
        half = self.cfg["walls"]["thickness"] / 2
        xs, ys = [p[0] for p in inside], [p[1] for p in inside]
        for got, want in ((min(xs) - half, x0), (min(ys) - half, y0), (max(xs) + half, x1), (max(ys) + half, y1)):
            self.assertAlmostEqual(got, want, delta=1.5)

    def test_names_come_from_lore_bible(self):
        lore = (ROOT / "docs" / "lore.md").read_text(encoding="utf-8")
        for d in self.cfg["districts"]["list"]:
            self.assertIn(f"| {d['name']} | `{d['key']}` |", lore)
        for entry in self.cfg["walls"]["rings"] + self.cfg["landmarks"] + [self.cfg["lake"]]:
            self.assertIn(f"| {entry['name']}", lore)
        for state in self.cfg["states"]:
            for word in (state["name"], state.get("name_de", state["name"])):
                self.assertIn(word, lore, state["key"])

    def test_losing_wall_maria_hurts(self):
        """Ziele aus #17: Verlust spürbar, danach Eisenmangel, aber genug Fabriken und Wolfram für die Pak."""
        rings = {r["key"]: r["district_manpower"] for r in self.cfg["walls"]["rings"]}
        lost, kept = Counter(), Counter()
        for e in self.cfg["states"] + self.cfg["districts"]["list"]:
            ring = e.get("wall") or e["zone"]
            total = lost if ring == "maria" else kept
            if ring == "outside":
                continue
            total.update({"civ": e.get("civ", 0), "mil": e.get("mil", 0),
                          "people": e.get("manpower", rings.get(ring)), **e.get("resources", {})})
        for key, share in (("civ", 0.2), ("mil", 0.2), ("people", 0.2), ("steel", 0.4)):
            self.assertGreaterEqual(lost[key] / (lost[key] + kept[key]), share, key)
        self.assertGreaterEqual(kept["mil"], 12)
        # Eine Militärfabrik braucht je 2 Eisen, an der Pak auch 2 Wolfram. Zuschläge: 30 bis 50 %
        self.assertLess(kept["steel"] * 1.5, kept["mil"] * 2)
        self.assertGreaterEqual(kept["steel"] * 1.3, 6 * 2)
        self.assertGreaterEqual(kept["tungsten"] * 1.3, 6 * 2 - 1)

    def test_broken_layouts_are_rejected(self):
        cases = {
            "Pflichtfeld seed fehlt": lambda c: c["island"].pop("seed"),
            "Pflichtfeld vp fehlt": lambda c: c["districts"]["list"][0].pop("vp"),
            "rivers: keine Einträge": lambda c: c.pop("rivers"),
            "falschen Typ": lambda c: c["provinces"].update(total="365"),
            "erwartet 2 Zahlen": lambda c: c["landmarks"][0].update(pos=[3535]),
            "Summe 366": lambda c: c["provinces"]["zones"].update(rose=71),
            "districts = 24, erwartet 36": lambda c: c["districts"].update(provinces_each=3),
            "genau vier Districts": lambda c: c["districts"]["list"].pop(),
            "ist doppelt": lambda c: c["landmarks"][1].update(key="mitras"),
            "rose und maria: Abstand": lambda c: c["walls"]["rings"][1].update(radius=[78, 95]),
            "liegt in maria": lambda c: c["landmarks"][0].update(pos=[3602, 1815]),
            "lake: ragt": lambda c: c["lake"].update(centre=[3535, 1775]),
            "nicht auf einem Stützpunkt": lambda c: c["rivers"][1]["points"].pop(),
            "genau ein Fluss": lambda c: c["rivers"][0].pop("main"),
            "State 1085 ist doppelt": lambda c: c["states"][1].update(id=1085),
            "alte State-ID": lambda c: c["states"][0].update(id=2000),
            "unbekannte Zone": lambda c: c["states"][0].update(zone="sea"),
            "Unbekanntes Gelände: ['jungle']": lambda c: c["states"][0].update(terrain={"jungle": 1}),
            "ist kein State": lambda c: c["walls"]["rings"][0].update(state_follows="trost"),
            "fort_level muss": lambda c: c["districts"].update(fort_level=6),
            "mehr Fabriken als die 8": lambda c: c["states"][0].update(mil=5),
            "unbekannter Rohstoff ['iron']": lambda c: c["states"][0].update(resources={"iron": 1}),
            "positive ganze Zahlen": lambda c: c["districts"]["list"][0].update(civ=0),
            "unbekannte Kategorie village": lambda c: c["states"][0].update(category="village"),
            "supply: harbor": lambda c: c["supply"]["nodes"].append("harbor"),
        }
        for message, change in cases.items():
            with self.subTest(message):
                self.assertIn(message, self.broken(change))


if __name__ == "__main__":
    unittest.main()
