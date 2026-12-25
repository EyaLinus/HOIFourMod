#!/usr/bin/env python3
"""Karten-Validator: findet Kartenfehler, die im Spiel oft ohne klare Meldung abstürzen.

Prüft die fertigen Dateien des Mods, nicht den Generator:
  * definition.csv und provinces.bmp: IDs, Farben, Mindestgröße, X-Kreuzungen, Küste
  * jede Provinz in genau einem State, jeder State in genau einer Strategic Region
  * Mauerringe: nur die Districts aus layout.toml lassen durch
  * supply_nodes, railways und adjacencies zeigen auf existierende Provinzen

Aufruf: python tools/paradis_map/validate.py [MOD_ORDNER] [--game HOI4_ORDNER]
Mit --game füllen die Vanilla-Dateien auf, was der Mod nicht überschreibt. Ohne --game (CI)
kennt der Validator Vanilla nicht und prüft fehlende Zuordnungen nur auf der Insel.
Exit 1 bei Fehlern. Braucht: pip install -r tools/paradis_map/requirements.txt
"""
import argparse
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
import layout  # noqa: E402
from generate import FOUR, contacts, crossings  # noqa: E402
from pdx_script import parse  # noqa: E402

ENGINE_MIN = 8                  # kleinere Provinzen beanstandet das Spiel; Vanilla hat mindestens 10 px
STATES, REGIONS = "history/states", "map/strategicregions"


def some(items, limit=8):
    """Kurze Aufzählung für Meldungen."""
    items = [str(i) for i in items]
    return ", ".join(items[:limit]) + (f" und {len(items) - limit} weitere" if len(items) > limit else "")


def numbers(nodes):
    """Die nackten Zahlen eines Blocks wie { 12 34 }."""
    return [int(n.value) for n in nodes if n.key == "" and not n.is_block and n.value.isdigit()]


class Validator:
    def __init__(self, mod, game=None, cfg=None):
        self.mod, self.game = Path(mod), Path(game) if game else None
        self.cfg = cfg or layout.load()
        self.errors, self.notes = [], []
        self.own_map = False            # True, wenn der Mod eine eigene Provinzkarte hat
        self.ids = None                 # Provinz-ID je Pixel, -1 = Farbe nicht definiert
        self.kinds = {}                 # ID -> land, sea oder lake
        self.coastal, self.continent = {}, {}
        self.links = defaultdict(set)   # Nachbarn mit gemeinsamer Kante
        self.straits, self.blocked = set(), set()   # Übergänge und Sperren aus adjacencies.csv
        self.island = set()
        self.impassable = set()
        descriptor = self.mod / "descriptor.mod"
        nodes = parse(descriptor.read_text("utf-8-sig")) if descriptor.exists() else []
        self.replaced = {n.value.strip("/") for n in nodes if n.key == "replace_path"}

    def error(self, text):
        self.errors.append(text)

    def run(self):
        has = [(self.mod / "map" / n).exists() for n in ("definition.csv", "provinces.bmp")]
        self.own_map = any(has)
        if self.own_map and not all(has):
            self.error("definition.csv und provinces.bmp gehören zusammen, im Mod liegt nur eine davon")
            return self
        if self.own_map or self.game:
            self.read_definition()
            self.read_image()
            if self.ids is None:
                return self
            self.read_adjacencies()
            self.check_provinces()
        else:
            self.notes.append("Keine Karte im Mod, Prüfungen an Provinzen und Mauern entfallen")
        self.check_states_and_regions()
        if self.ids is not None:
            self.check_supply()
            if self.own_map:
                self.check_walls()
        return self

    # ---------------------------------------------------------------- Dateien
    def file(self, rel):
        """Datei so, wie das Spiel sie sieht: Mod vor Vanilla. None, wenn unbekannt."""
        for root in (self.mod, self.game):
            if root and (root / rel).exists():
                return root / rel
        self.notes.append(f"{rel} liegt nicht im Mod, nicht geprüft")
        return None

    def folder(self, rel):
        """Dateien eines Ordners, gleichnamige aus dem Mod ersetzen Vanilla."""
        roots = [self.mod] if rel in self.replaced or not self.game else [self.game, self.mod]
        found = {p.name.lower(): p for root in roots for p in sorted((root / rel).glob("*.txt"))}
        return [found[name] for name in sorted(found)]

    def complete(self, rel):
        """True, wenn alle Dateien dieses Ordners bekannt sind."""
        return bool(self.game) or rel in self.replaced

    def rows(self, rel):
        path = self.file(rel)
        if path is None:
            return []
        lines = enumerate(path.read_text("latin-1").splitlines(), 1)
        return [(no, text) for no, text in ((no, t.split("#")[0].strip()) for no, t in lines) if text]

    # ---------------------------------------------------------------- Provinzen
    def read_definition(self):
        self.colours, order, name = {}, [], "definition.csv"
        for no, text in self.rows("map/definition.csv"):
            f = text.split(";")
            try:
                pid, r, g, b, continent = (int(f[i]) for i in (0, 1, 2, 3, 7))
                if not all(0 <= v < 256 for v in (r, g, b)) or f[4] not in ("land", "sea", "lake"):
                    raise ValueError
            except (ValueError, IndexError):
                self.error(f"{name}:{no}: ungültige Zeile „{text}“")
                continue
            code = r << 16 | g << 8 | b
            if code in self.colours:
                self.error(f"{name}:{no}: Farbe {r} {g} {b} von Provinz {pid} hat schon Provinz {self.colours[code]}")
            self.colours.setdefault(code, pid)
            order.append(pid)
            self.kinds[pid], self.coastal[pid], self.continent[pid] = f[4], f[5] == "true", continent
        gap = next(((i, pid) for i, pid in enumerate(order) if i != pid), None)
        if gap:
            self.error(f"{name}: IDs nicht lückenlos ab 0, an Stelle {gap[0]} steht Provinz {gap[1]}")

    def read_image(self):
        raw = self.file("map/provinces.bmp").read_bytes()
        start, width, height = (int.from_bytes(raw[o:o + 4], "little", signed=True) for o in (10, 18, 22))
        stride = (width * 3 + 3) // 4 * 4
        if raw[:2] != b"BM" or raw[28] != 24 or height <= 0 or len(raw) < start + stride * height:
            return self.error("provinces.bmp ist kein vollständiges 24-Bit-BMP")
        if width % 256 or height % 256:
            self.error(f"provinces.bmp: {width}x{height}, beide Seiten müssen durch 256 teilbar sein")
        x1, y1 = self.cfg["island"]["window"][2:]
        if self.own_map and (width < x1 or height < y1):
            return self.error(f"provinces.bmp: {width}x{height} ist zu klein für das Fenster der Insel")
        px = np.frombuffer(raw, np.uint8, stride * height, start).reshape(height, stride)[::-1, :width * 3]
        px = px.reshape(height, width, 3).astype(np.int32)
        table = np.full(1 << 24, -1, np.int32)
        table[list(self.colours)] = list(self.colours.values())
        codes = px[..., 2] << 16 | px[..., 1] << 8 | px[..., 0]
        self.ids = table[codes]
        unknown = self.ids < 0
        if unknown.any():
            r, q = np.argwhere(unknown)[0]
            self.error(f"provinces.bmp: {len(np.unique(codes[unknown]))} Farben fehlen in definition.csv, "
                       f"erste bei {q}, {r}")

    def read_adjacencies(self):
        for no, text in self.rows("map/adjacencies.csv"):
            f = text.split(";")
            if no == 1 or f[0].strip() == "-1":         # Kopfzeile und Endmarke
                continue
            try:
                a, b, through = int(f[0]), int(f[1]), int(f[3])
            except (ValueError, IndexError):
                self.error(f"adjacencies.csv:{no}: ungültige Zeile „{text}“")
                continue
            missing = [p for p in (a, b, through) if p != -1 and p not in self.kinds]
            if missing:
                self.error(f"adjacencies.csv:{no}: Provinz {some(missing)} gibt es nicht")
            elif f[2] == "impassable":
                self.blocked.add((min(a, b), max(a, b)))
            else:
                self.straits.add((min(a, b), max(a, b)))

    def check_provinces(self):
        ids, cfg = self.ids, self.cfg
        size = np.bincount(ids[ids >= 0], minlength=max(self.kinds) + 1)
        self.size = size
        gone = [p for p in self.kinds if p and not size[p]]
        if gone:
            self.error(f"Provinzen ohne Pixel in provinces.bmp: {some(gone)}")
        tiny = [f"{p} ({size[p]} px)" for p in self.kinds if 0 < size[p] < ENGINE_MIN]
        if tiny:
            self.error(f"Provinzen unter {ENGINE_MIN} px: {some(tiny)}")
        lost = [p for p, kind in self.kinds.items() if p and kind == "land" and not self.continent[p]]
        if lost:
            self.error(f"Landprovinzen ohne Kontinent: {some(lost)}")
        for r, q in crossings(ids).tolist():
            self.error(f"X-Kreuzung bei {q}, {r}: Provinzen {some(sorted(set(ids[r:r + 2, q:q + 2].flat)))}")

        wrap = ids[:, 0] != ids[:, -1]                  # die Karte hängt links und rechts zusammen
        for a, b in contacts(ids) | set(zip(ids[wrap, 0].tolist(), ids[wrap, -1].tolist())):
            self.links[a].add(b)
            self.links[b].add(a)
        if not self.own_map:
            return

        # Die Insel ist alles, was über Land oder Binnensee mit der Hauptstadt zusammenhängt
        start = self.at(cfg["walls"]["centre"])
        dry = {p for p, kind in self.kinds.items() if kind != "sea"}
        if start not in dry:
            return self.error(f"In der Mitte der Mauern liegt kein Land, sondern Provinz {start}")
        self.island = self.flood(start, dry)
        own, smallest = set(self.island), cfg["provinces"]["min_pixels"]
        if self.game:
            own |= self.compare_with_vanilla()
        small = [f"{p} ({size[p]} px)" for p in sorted(own) if 0 < size[p] < smallest]
        if small:
            self.error(f"Geänderte Provinzen unter {smallest} px: {some(small)}")
        x0, y0, x1, y1 = cfg["island"]["window"]
        window = ids[y0:y1, x0:x1]
        boxes = ndi.find_objects(np.maximum(window, 0), max(self.kinds))
        torn = [p for p in sorted(self.island)
                if boxes[p - 1] and ndi.label(window[boxes[p - 1]] == p, FOUR)[1] != 1]
        if torn:
            self.error(f"Zerrissene Provinzen: {some(torn)}")
        wrong = [p for p in sorted(self.island) if self.kinds[p] == "land"
                 and self.coastal[p] != any(self.kinds.get(n) == "sea" for n in self.links[p])]
        if wrong:
            self.error(f"definition.csv: Spalte coastal passt nicht zur Küste: {some(wrong)}")
        for m in cfg["landmarks"]:
            here = self.at(m["pos"])
            if here not in self.island or self.kinds[here] != "land":
                self.error(f"{m['key']}: liegt nicht auf der Insel, sondern in Provinz {here}")
            elif here != m.get("province", here):
                self.error(f"{m['key']}: liegt in Provinz {here} statt {m['province']}")

    def compare_with_vanilla(self):
        """Provinzen, die sich gegenüber Vanilla geändert haben. Außerhalb des Fensters: Fehler."""
        vanilla = Validator(self.game, cfg=self.cfg)
        vanilla.read_definition()
        vanilla.read_image()
        if vanilla.ids is None or vanilla.ids.shape != self.ids.shape:
            self.error("provinces.bmp hat eine andere Größe als in Vanilla")
            return set()
        changed = self.ids != vanilla.ids
        touched = set(self.ids[changed].tolist()) - {-1}
        touched |= set(vanilla.ids[changed].tolist()) & set(self.kinds)
        x0, y0, x1, y1 = self.cfg["island"]["window"]
        changed[y0:y1, x0:x1] = False
        if changed.any():
            r, q = np.argwhere(changed)[0]
            self.error(f"provinces.bmp: {changed.sum()} px außerhalb des Fensters geändert, erster bei {q}, {r}")
        return touched

    def at(self, point):
        """Provinz an einer Kartenposition (x, y)."""
        return int(self.ids[int(round(point[1])), int(round(point[0]))])

    def flood(self, start, allowed, bridges=False):
        """Alle Provinzen aus allowed, die man von start aus erreicht."""
        extra = defaultdict(set)
        for a, b in self.straits if bridges else ():
            extra[a].add(b)
            extra[b].add(a)
        seen, todo = {start}, [start]
        while todo:
            a = todo.pop()
            for b in (self.links[a] | extra[a]) & allowed - seen:
                if not bridges or (min(a, b), max(a, b)) not in self.blocked:
                    seen.add(b)
                    todo.append(b)
        return seen

    # ---------------------------------------------------------------- States und Regionen
    def read_groups(self, rel, key, label):
        """Zuordnung Provinz -> State oder Region aus allen Dateien eines Ordners."""
        owner, blocks = {}, {}
        for path in self.folder(rel):
            nodes = [n for n in parse(path.read_text("utf-8-sig", "replace")) if n.key == key and n.is_block]
            if not nodes:
                self.error(f"{path.name}: kein Block „{key}“")
            for node in nodes:
                gid = next((n.value for n in node.value if n.key == "id" and not n.is_block), "")
                if not gid.isdigit():
                    self.error(f"{path.name}: {label} ohne gültige id")
                    continue
                gid = int(gid)
                if gid in blocks:
                    self.error(f"{path.name}: {label} {gid} gibt es doppelt")
                blocks[gid] = node.value
                members = [p for n in node.value if n.key == "provinces" and n.is_block for p in numbers(n.value)]
                # vanilla hat selbst drei leere Regionen (15, 189, 253), im Mod wäre es ein Fehler
                if not members and self.mod in path.parents:
                    self.error(f"{path.name}: {label} {gid} hat keine Provinzen")
                for p in members:
                    if p in owner:
                        self.error(f"Provinz {p} steht in {label} {owner[p]} und in {label} {gid}")
                    elif self.kinds and p not in self.kinds:
                        self.error(f"{path.name}: Provinz {p} gibt es nicht")
                    owner.setdefault(p, gid)
        return owner, blocks

    def check_states_and_regions(self):
        self.state_of, states = self.read_groups(STATES, "state", "State")
        region_of, _ = self.read_groups(REGIONS, "strategic_region", "Region")
        for p, sid in self.state_of.items():
            if self.kinds.get(p) == "sea":
                self.error(f"State {sid}: Provinz {p} ist Meer")
        for owner, rel, kinds, label in ((self.state_of, STATES, ("land",), "State"),
                                         (region_of, REGIONS, ("land", "sea"), "Strategic Region")):
            if self.complete(rel):
                want = {p for p, kind in self.kinds.items() if p and kind in kinds} | self.island
            else:
                want = self.island
                self.notes.append(f"{rel}: Vanilla-Dateien fehlen, Vollständigkeit nur für die Insel geprüft")
            missing = sorted(want - owner.keys())
            if missing:
                self.error(f"Provinzen ohne {label}: {some(missing)}")

        regions = defaultdict(set)
        for p, sid in self.state_of.items():
            if p in region_of:
                regions[sid].add(region_of[p])
        for sid, found in sorted(regions.items()):
            if len(found) > 1:
                self.error(f"State {sid} liegt in mehreren Strategic Regions: {some(sorted(found))}")

        for sid, block in states.items():
            if any(n.key == "impassable" and n.value == "yes" for n in block):
                self.impassable |= {p for p, s in self.state_of.items() if s == sid}
            for history in (n.value for n in block if n.key == "history" and n.is_block):
                used = [p for n in history if n.key == "victory_points" and n.is_block for p in numbers(n.value)[:1]]
                used += [int(n.key) for b in history if b.key == "buildings" and b.is_block
                         for n in b.value if n.key.isdigit()]
                for p in sorted(set(used)):
                    if self.state_of.get(p) != sid:
                        self.error(f"State {sid}: Siegpunkt oder Gebäude in Provinz {p}, die nicht dazugehört")

    # ---------------------------------------------------------------- Nachschub
    def check_supply(self):
        def usable(where, provinces):
            bad = [p for p in provinces if self.kinds.get(p) != "land"]
            wall = [p for p in provinces if p in self.island & self.impassable]
            if bad:
                self.error(f"{where}: keine Landprovinz: {some(bad)}")
            if wall:
                self.error(f"{where}: Provinz {some(wall)} ist unpassierbar")
            return not bad

        # Ohne adjacencies.csv sind Bahnlinien über Meerengen nicht von Lücken zu unterscheiden
        known = self.links.keys() if self.straits else self.island
        for name, fixed in (("supply_nodes.txt", 1), ("railways.txt", 2)):
            for no, text in self.rows(f"map/{name}"):
                where = f"{name}:{no}"
                try:
                    values = [int(v) for v in text.split()]
                except ValueError:
                    values = []
                path = values[fixed:]
                if fixed == 1 and len(path) != 1 or fixed == 2 and (len(path) < 2 or values[1] != len(path)):
                    self.error(f"{where}: ungültige Zeile „{text}“")
                elif usable(where, path):
                    for a, b in zip(path, path[1:]):
                        if {a, b} & known and b not in self.links[a] and (min(a, b), max(a, b)) not in self.straits:
                            self.error(f"{where}: Provinzen {a} und {b} sind keine Nachbarn")

    # ---------------------------------------------------------------- Mauern
    def inside(self, ring, x, y):
        """Formel aus layout.toml, absichtlich nicht aus dem Generator übernommen."""
        cx, cy = self.cfg["walls"]["centre"]
        ex, ey = (x - cx) / ring["radius"][0], (y - cy) / ring["radius"][1]
        t = np.arctan2(ey, ex)
        return np.hypot(ex, ey) < 1 + sum(a * np.cos(n * t + p) for n, a, p in ring["shape"])

    def district(self, ring, d):
        """Provinzen von Stadt und Außentor: auf der Mauerlinie und davor."""
        a, (cx, cy) = math.radians(d["angle"]), self.cfg["walls"]["centre"]
        k = np.arange(0, 400, .5)
        line = k[int(np.argmin(self.inside(ring, cx + np.cos(a) * k, cy - np.sin(a) * k)))]
        step = self.cfg["districts"]["offset"] + self.cfg["districts"]["radius"] / 2
        return [self.at((cx + math.cos(a) * r, cy - math.sin(a) * r)) for r in (line, line + step)]

    def check_walls(self):
        if not self.island:
            return
        walk = {p for p, kind in self.kinds.items() if kind == "land"} - self.impassable
        start = self.at(self.cfg["walls"]["centre"])
        if start not in walk:
            return self.error(f"Hauptstadtprovinz {start} ist unpassierbar")
        x0, y0, x1, y1 = self.cfg["island"]["window"]
        yy, xx = np.mgrid[y0:y1, x0:x1]
        window = self.ids[y0:y1, x0:x1]
        for ring in self.cfg["walls"]["rings"]:
            within = window[self.inside(ring, xx, yy) & (window >= 0)]
            outside = np.bincount(within, minlength=len(self.size)) * 2 < self.size
            towns, gates = {}, {}
            districts = [d for d in self.cfg["districts"]["list"] if d["wall"] == ring["key"]]
            for d in districts:
                town, gate = self.district(ring, d)
                if town == gate or not {town, gate} <= walk:
                    self.error(f"{ring['name']}: {d['name']} hat keine zwei begehbaren Provinzen "
                               f"für Stadt und Tor (gefunden: {town}, {gate})")
                else:
                    towns[d["name"]], gates[d["name"]] = town, gate

            if len(towns) < len(districts):
                continue                # ohne alle Districts wäre jede weitere Meldung nur eine Folge davon
            # Beide Hälften müssen dicht halten: weder an der Stadt noch am Tor vorbei
            for closed, part in ((towns, "Städte"), (gates, "Tore")):
                reached = self.flood(start, walk - set(closed.values()), bridges=True)
                leaks = [p for p in sorted(reached) if outside[p]]
                if leaks:
                    self.error(f"{ring['name']} ist offen: trotz gesperrter {part} erreichbar: {some(leaks)}")
                elif closed is towns:
                    shore = [p for p in sorted(reached) if any(self.kinds.get(n) == "sea" for n in self.links[p])]
                    if shore:
                        self.error(f"{ring['name']} ist offen: innen liegt Küste in {some(shore)}")
            for name, town in towns.items():
                others = set(towns.values()) - {town}
                reached = self.flood(start, walk - others, bridges=True)
                if not any(outside[p] and p not in gates.values() for p in reached):
                    self.error(f"{ring['name']}: {name} lässt niemanden durch")
        cut_off = sorted((self.island & walk) - self.flood(start, walk, bridges=True))
        if cut_off:
            self.error(f"Von der Hauptstadt aus nicht erreichbar: {some(cut_off)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("mod", nargs="?", default=".", help="Mod-Ordner, Standard: aktueller Ordner")
    ap.add_argument("--game", help="Installationsordner von Hearts of Iron IV, wird nur gelesen")
    args = ap.parse_args()
    if args.game and not (Path(args.game) / "map/definition.csv").exists():
        sys.exit(f"Kein HoI4-Ordner: {args.game}")
    result = Validator(args.mod, args.game).run()
    prefix = "::error::" if os.environ.get("GITHUB_ACTIONS") == "true" else "FEHLER "
    for text in result.notes:
        print(f"Hinweis {text}")
    for text in result.errors:
        print(prefix + text)
    print(f"\nKarte: {len(result.errors)} Fehler, {len(result.kinds)} Provinzen, davon {len(result.island)} auf der Insel")
    return 1 if result.errors else 0


if __name__ == "__main__":
    sys.exit(main())
