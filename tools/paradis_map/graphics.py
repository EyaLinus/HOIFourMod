#!/usr/bin/env python3
"""Paradis-Kartengenerator, Teil C: Höhen, Texturen, Flüsse, Bäume, Normalen und Farbkarte.

Wird von export.py aufgerufen. Alles leitet sich aus dem Gelände ab, das export.py den Provinzen
gibt: Wo im Spiel Gebirge gilt, steht auch Gebirge. Geändert wird nur die Insel samt Strandstreifen,
check_untouched bricht sonst ab. cities.bmp bleibt vanilla: Es legt nur den Häuserstil fest, und der
ist rund um die Insel schon der westliche. Wo Häuser stehen, bestimmt Textur 13 in terrain.bmp.
"""
import heapq
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

from generate import EIGHT, FOUR, STEPS, MapError, smooth_noise

COLORMAP = "terrain/colormap_rgb_cityemissivemask_a.dds"
SHORE = 6                       # so weit vor alter und neuer Küste dürfen sich Pixel ändern
WATER = 95                      # Heightmap-Stufe des Wasserspiegels
SEABED = 89
LAKEBED = 87
WESTERN_HOUSES = 15             # Index in cities.bmp

# Farbindizes aus common/terrain/00_terrain.txt
PLAINS, FOREST, SAND, FOREST_EDGE, MEADOW, MARSH, ROCK = 0, 1, 3, 4, 5, 9, 11
URBAN, OCEAN, SNOW, HILLS, STEEP_HILLS, ALPINE = 13, 15, 16, 17, 2, 20
# rivers.bmp: Quelle, Mündung in einen anderen Fluss, Abzweig, dann Breiten; ab 254 kein Fluss
SOURCE, JOIN, SPLIT, NARROW, MEDIUM, WIDE, NO_RIVER_SEA, NO_RIVER_LAND = 0, 1, 2, 3, 4, 6, 254, 255
LIGHT_TREES, DENSE_TREES = 5, 6

# Gelände: mittlere Höhe, Unruhe. Orientiert an den Vanilla-Werten in Mitteleuropa
RELIEF = {"plains": (99, .8), "marsh": (97, .3), "urban": (99, .5), "forest": (103, 1.5), "hills": (114, 5),
          "mountain": (134, 10)}
# Textur: mittlere Farbe (Blau, Grün, Rot) der Farbkarte, gemessen in Mitteleuropa
COLOURS = {PLAINS: (42, 76, 65), MEADOW: (35, 71, 63), FOREST: (23, 62, 49), FOREST_EDGE: (25, 63, 52),
           HILLS: (28, 65, 56), STEEP_HILLS: (25, 64, 52), ALPINE: (28, 60, 56), ROCK: (27, 55, 53),
           SNOW: (60, 72, 74), URBAN: (32, 68, 59), MARSH: (44, 74, 67)}
WALL_COLOUR = (92, 102, 106)


# ---------------------------------------------------------------- Dateien
class Bmp:
    """Unkomprimiertes BMP mit 8 oder 24 Bit. px zeigt auf die Rohdaten, Zeile 0 ist oben, Farben sind BGR."""

    def __init__(self, path):
        self.raw = bytearray(Path(path).read_bytes())
        start, width, height, packed = (int.from_bytes(self.raw[o:o + 4], "little", signed=True)
                                        for o in (10, 18, 22, 30))
        channels = self.raw[28] // 8
        if self.raw[:2] != b"BM" or channels not in (1, 3) or height <= 0 or packed:
            raise MapError(f"{Path(path).name} hat ein unerwartetes Format")
        stride = (width * channels + 3) // 4 * 4
        rows = np.frombuffer(self.raw, np.uint8, stride * height, start).reshape(height, stride)
        rows = rows[::-1, :width * channels]
        self.px = rows if channels == 1 else rows.reshape(height, width, 3)


class Dds:
    """Unkomprimiertes DDS mit 32 Bit ohne Mipmaps, wie die Farbkarte."""

    def __init__(self, path):
        self.raw = bytearray(Path(path).read_bytes())
        height, width = (int.from_bytes(self.raw[o:o + 4], "little") for o in (12, 16))
        if self.raw[:4] != b"DDS " or any(self.raw[84:88]) or len(self.raw) != 128 + height * width * 4:
            raise MapError(f"{Path(path).name} hat ein unerwartetes Format")
        self.px = np.frombuffer(self.raw, np.uint8, offset=128).reshape(height, width, 4)


# ---------------------------------------------------------------- Flüsse
def cheapest_path(cost, starts, goal):
    """Weg mit den kleinsten Kosten über gemeinsame Kanten. Er berührt sich selbst nie seitlich."""
    heap = [(cost[p], p, None) for p in sorted(starts)]
    heapq.heapify(heap)
    came = {}
    while heap:
        total, p, before = heapq.heappop(heap)
        if p in came:
            continue
        came[p] = before
        if goal[p]:
            path = []
            while p is not None:
                path.append(p)
                p = came[p]
            return path[::-1]
        for dy, dx in STEPS:
            n = p[0] + dy, p[1] + dx
            if 0 <= n[0] < cost.shape[0] and 0 <= n[1] < cost.shape[1] and n not in came and np.isfinite(cost[n]):
                heapq.heappush(heap, (total + cost[n], n, p))
    return None


def disc(shape, centre, radius):
    yy, xx = np.ogrid[:shape[0], :shape[1]]
    return (yy - centre[0]) ** 2 + (xx - centre[1]) ** 2 <= radius ** 2


def distance_to_line(shape, points):
    line = np.ones(shape, bool)
    for a, b in zip(points, points[1:]):
        for t in np.linspace(0, 1, 2 * max(abs(a[0] - b[0]), abs(a[1] - b[1])) + 1):
            line[round(a[0] + (b[0] - a[0]) * t), round(a[1] + (b[1] - a[1]) * t)] = False
    return ndi.distance_transform_edt(line)


def trace_rivers(rivers, ground, sea, lake, at):
    """key -> Pixel in Fließrichtung. Spielregel: ein Pixel breit, nur über Kanten verbunden.

    ground: Land ohne den See. at: Spielkoordinaten -> (Zeile, Spalte).
    """
    paths, taken = {}, np.zeros(ground.shape, bool)
    shore = {"sea": ndi.binary_dilation(sea, FOUR), "lake": ndi.binary_dilation(lake, FOUR)}
    # Erst der Hauptfluss, dann alles, dessen Nachbarfluss schon liegt
    todo = sorted(rivers, key=lambda r: not r.get("main", False))
    while todo:
        river = next((r for r in todo if all(r[f] in paths or r[f] in ("source", "lake", "sea")
                                             for f in ("from", "to"))), None)
        if river is None:
            raise MapError(f"Flüsse hängen im Kreis: {[r['key'] for r in todo]}")
        todo.remove(river)
        points = [at(p) for p in river["points"]]
        beside = sum(np.roll(taken, step, (0, 1)).astype(int) for step in STEPS)
        cost = 1 + distance_to_line(ground.shape, points) ** 2
        # An beiden Ufern Abstand halten, sonst entstehen ungewollte Verbindungen und Mündungen
        free = ground & ~taken & (beside == 0) & ~shore["sea"] & ~shore["lake"]
        ends = []
        for field, point in (("from", points[0]), ("to", points[-1])):
            other = river[field]
            if other == "source":
                # Auch über Eck Abstand halten, eine zweite Quelle wäre sonst Teil des fremden Flusses
                spot = free & ~ndi.binary_dilation(taken, EIGHT) & disc(ground.shape, point, 8)
                if spot.any():
                    away = np.where(spot, distance_to_line(ground.shape, [point, point]), np.inf)
                    spot = away == away.min()
            elif other in shore:
                spot = ground & ~taken & (beside == 0) & shore[other] & disc(ground.shape, point, 15)
            else:
                own = np.zeros(ground.shape, bool)
                own[tuple(np.array(paths[other][2:-2]).T)] = True
                spot = ground & ~taken & (beside == 1) & ndi.binary_dilation(own, FOUR)
                spot &= disc(ground.shape, point, 6)
            ends.append(spot)
        cost[~(free | ends[0] | ends[1])] = np.inf
        path = cheapest_path(cost, map(tuple, np.argwhere(ends[0]).tolist()), ends[1])
        if path is None:
            raise MapError(f"Fluss {river['key']}: kein Weg von {river['from']} nach {river['to']}")
        paths[river["key"]] = path
        taken[tuple(np.array(path).T)] = True
    return paths


def river_errors(px):
    """Verstöße gegen die Regeln für rivers.bmp, leer = in Ordnung. px: Ausschnitt ohne fremde Flüsse."""
    wet = px < NO_RIVER_SEA
    errors, (systems, count) = [], ndi.label(wet, FOUR)
    if count != ndi.label(wet, EIGHT)[1]:
        errors.append("Flüsse berühren sich nur über eine Ecke")
    for i in range(1, count + 1):
        sources = int((px[systems == i] == SOURCE).sum())
        if sources != 1:
            errors.append(f"Flusssystem {i} hat {sources} Quellen")
    if (wet[:-1, :-1] & wet[1:, :-1] & wet[:-1, 1:] & wet[1:, 1:]).any():
        errors.append("Fluss ist breiter als ein Pixel")
    links = ndi.convolve(wet.astype(int), FOUR.astype(int), mode="constant") - wet
    for value, want, name in ((SOURCE, 1, "Quelle"), (JOIN, 2, "Mündung"), (SPLIT, 2, "Abzweig")):
        if (links[px == value] != want).any():
            errors.append(f"{name} hat nicht genau {want} Nachbarn")
    return errors


# ---------------------------------------------------------------- Bilder
class Graphics:
    """export: fertiger Exporter bis einschließlich assign_terrain. run() schreibt die Bilder in den Mod."""

    def __init__(self, export):
        self.export, self.cfg, self.source = export, export.cfg, export.map
        self.window, self.land = export.window, export.land
        self.old_island = np.isin(export.old[self.window], self.cfg["island"]["vanilla_provinces"])
        # Eigener Zufall, damit Änderungen hier weder Provinzen noch Positionen verschieben
        self.rng = np.random.default_rng(self.cfg["island"]["seed"] + 2)
        kind = {p: q.kind for p, q in export.of.items()}
        pick = lambda *kinds: np.isin(export.lab, [p for p in kind if kind[p] in kinds])
        self.wall, self.lake, self.town, self.gate = pick("wall"), pick("lake"), pick("town"), pick("gate")
        self.dry = self.land & ~self.lake
        touched = self.land | self.old_island
        self.zone = ndi.distance_transform_edt(~touched) <= SHORE
        foreign = np.isin(export.old[self.window], [p for p, k in export.kinds.items() if k != "sea"]) & ~touched
        self.zone &= ndi.distance_transform_edt(~foreign) > 2

    def run(self):
        self.images = {name: Bmp(self.source / f"{name}.bmp")
                       for name in ("heightmap", "terrain", "rivers", "trees", "world_normal")}
        self.images["colormap"] = Dds(self.source / COLORMAP)
        self.originals = {name: image.px.copy() for name, image in self.images.items()}
        rows, cols = self.export.ids.shape
        for name, size in (("heightmap", (rows, cols)), ("terrain", (rows, cols)), ("rivers", (rows, cols)),
                           ("world_normal", (rows // 2, cols // 2)), ("colormap", (rows // 2, cols // 2))):
            if self.images[name].px.shape[:2] != size:
                raise MapError(f"{name}: Größe passt nicht zu provinces.bmp")
        if (Bmp(self.source / "cities.bmp").px[self.window][self.land] != WESTERN_HOUSES).any():
            raise MapError("cities.bmp: auf der Insel gilt nicht mehr der westliche Häuserstil")

        self.build_kinds()
        self.paths = trace_rivers(self.cfg["rivers"], self.dry, ~self.land, self.lake, self.export.gen.at)
        self.draw_heights()
        self.draw_terrain()
        self.draw_rivers()
        self.draw_trees()
        self.draw_normals()
        self.draw_colours()
        self.check_untouched()
        for name, image in self.images.items():
            path = self.export.out / "map" / (COLORMAP if name == "colormap" else f"{name}.bmp")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(image.raw)
        return self

    def noise(self, sigma, amp=1.0):
        return smooth_noise(self.land.shape, self.rng, sigma, amp)

    def build_kinds(self):
        """Gelände je Pixel, mit ausgefransten Grenzen statt der geraden Provinzgrenzen."""
        special = {p for p, q in self.export.of.items() if q.kind != "zone"}
        plain = self.land & ~np.isin(self.export.lab, list(special))
        r, q = ndi.distance_transform_edt(~plain, return_distances=False, return_indices=True)
        lab = self.export.lab[r, q]
        yy, xx = np.indices(lab.shape)
        yy = np.clip(np.round(yy + self.noise(2.5, 2)).astype(int), 0, lab.shape[0] - 1)
        xx = np.clip(np.round(xx + self.noise(2.5, 2)).astype(int), 0, lab.shape[1] - 1)
        ragged = lab[yy, xx]
        self.kind = {k: np.isin(ragged, [p for p, t in self.export.terrain.items() if t == k]) for k in RELIEF}
        exact = self.town | np.isin(self.export.lab, [p for p, t in self.export.terrain.items() if t == "urban"])
        for k, mask in self.kind.items():
            mask &= ~(exact | self.gate)
        self.kind["urban"] = exact
        self.kind["plains"] |= self.gate
        # 1 an der Nordspitze, 0 ab der Nordgrenze von Wall Maria
        top = self.export.y0 + np.nonzero(self.land.any(1))[0][0]
        north = self.cfg["walls"]["centre"][1] - self.cfg["walls"]["rings"][-1]["radius"][1]
        self.north = np.clip((north - self.export.gen.yy) / (north - top), 0, 1)

    def draw_heights(self):
        level = sum(self.kind[k] * h for k, (h, _) in RELIEF.items()).astype(float)
        rough = sum(self.kind[k] * a for k, (_, a) in RELIEF.items()).astype(float)
        level += self.kind["mountain"] * 14 * np.sqrt(self.north)
        level, rough = ndi.gaussian_filter(level, 3), ndi.gaussian_filter(rough, 2.5)
        ridges = 1.2 - 1.6 * np.abs(self.noise(3.5))            # scharfe Kämme, breite Täler
        height = level + rough * (.6 * np.clip(ridges, -1.5, 1.2) + .4 * self.noise(1.6))
        to_sea = ndi.distance_transform_edt(self.land)
        height = np.minimum(height, WATER + 1 + 2.2 * (to_sea - 1))
        # Rund um den See flach auslaufen
        height = np.minimum(height, WATER + 1 + 1.5 * (ndi.distance_transform_edt(~self.lake) - 1))
        calm = ndi.gaussian_filter((self.town | self.gate).astype(float), 1.5)
        height = height * (1 - calm) + RELIEF["urban"][0] * calm
        height = np.maximum(height, WATER + np.minimum(to_sea, 2))
        height = np.where(self.wall, ndi.gaussian_filter(height, 2) + self.cfg["walls"]["height_boost"], height)
        height = self.carve_rivers(height)
        in_lake = ndi.distance_transform_edt(self.lake)
        height = np.where(self.lake, np.maximum(LAKEBED, WATER - 2 - 2 * in_lake), height)

        px = self.images["heightmap"].px[self.window]
        off_shore = ndi.distance_transform_edt(~self.land)
        seabed = np.where(off_shore <= 1, SEABED + 2, SEABED)
        px[self.zone & ~self.land] = seabed[self.zone & ~self.land]
        px[self.land] = np.clip(np.round(height[self.land]), 0, 255).astype(np.uint8)

    def carve_rivers(self, height):
        """Flussbetten fallen zur Mündung hin ab, auch dort, wo ein Fluss eine Mauer quert."""
        bed = np.full(height.shape, np.inf)
        for path in self.paths.values():
            spot = tuple(np.array(path).T)
            bed[spot] = np.maximum(np.minimum.accumulate(ndi.gaussian_filter(height, 1.5)[spot]) - 1, WATER + 2)
        away, (r, q) = ndi.distance_transform_edt(~np.isfinite(bed), return_indices=True)
        banks = bed[r, q] + 3 * np.maximum(away - 1, 0)
        return np.where((away <= 5) & self.dry, np.minimum(height, banks), height)

    def draw_terrain(self):
        height = self.images["heightmap"].px[self.window]
        patches, fine = self.noise(5), self.noise(1.5)
        tex = np.full(self.land.shape, PLAINS)
        tex[self.kind["plains"] & (patches > .6)] = MEADOW
        tex[self.kind["forest"]] = FOREST_EDGE
        tex[ndi.distance_transform_edt(self.kind["forest"]) + .5 * fine > 2] = FOREST
        tex[self.kind["marsh"]] = MARSH
        tex[self.kind["hills"]] = HILLS
        tex[self.kind["hills"] & (patches + .5 * fine > .5)] = STEEP_HILLS
        tex[self.kind["mountain"]] = ALPINE
        tex[self.kind["mountain"] & (height > 126 + 3 * fine)] = ROCK
        # Schneegrenze sinkt nach Norden, südlich von Wall Maria gibt es keinen Schnee
        line = 150 - 30 * self.north + 3 * fine
        tex[(self.north > .05) & (self.kind["mountain"] | self.kind["hills"]) & (height > line)] = SNOW
        tex[self.kind["urban"]] = URBAN
        tex[self.gate] = PLAINS
        tex[self.wall] = ROCK
        tex[self.lake] = OCEAN
        self.texture = tex

        px = self.images["terrain"].px[self.window]
        px[self.zone] = OCEAN
        px[self.zone & (ndi.distance_transform_edt(~self.land) <= 3)] = SAND    # Strand unter Wasser wie vanilla
        px[self.land] = tex[self.land]

    def draw_rivers(self):
        area = np.full(self.land.shape, NO_RIVER_SEA, np.uint8)
        area[self.dry] = NO_RIVER_LAND
        for river in self.cfg["rivers"]:
            path = self.paths[river["key"]]
            # Seitenarme bleiben schmal, Flüsse zum Meer werden zur Mündung hin breiter
            steps = (NARROW, MEDIUM, WIDE) if river["to"] == "sea" else (NARROW, NARROW, MEDIUM)
            for n, p in enumerate(path):
                area[p] = steps[min(3 * n // len(path), 2)]
            if river["from"] == "source" and river["to"] == "sea":
                area[path[0]] = SOURCE
            if river["from"] in self.paths:
                area[path[0]] = SPLIT
            if river["to"] in self.paths:
                area[path[-1]] = JOIN
        self.rivers = area < NO_RIVER_SEA
        errors = river_errors(area)
        if errors:
            raise MapError("rivers.bmp: " + ", ".join(errors))
        self.images["rivers"].px[self.window][self.zone] = area[self.zone]

    def draw_trees(self):
        """trees.bmp hat eine eigene, gröbere Auflösung."""
        px = self.images["trees"].px
        ky, kx = (a / b for a, b in zip(self.export.ids.shape, px.shape))
        # Eine Baumgruppe deckt mehrere Pixel ab, direkt an der Küste stünde sie halb im Wasser
        inland = ndi.distance_transform_edt(self.dry) > 5
        wood = ndi.uniform_filter((self.kind["forest"] & self.dry & ~self.wall & ~self.town).astype(float), 3)
        chance = self.rng.random(px.shape)
        for r in range(px.shape[0]):
            y = int((r + .5) * ky) - self.export.y0
            if not 0 <= y < self.land.shape[0]:
                continue
            for q in range(px.shape[1]):
                x = int((q + .5) * kx) - self.export.x0
                if not 0 <= x < self.land.shape[1] or not (self.land | self.old_island)[y, x]:
                    continue
                share = wood[y, x] if inland[y, x] else 0
                # Dazu einzelne Baumgruppen in Hügeln und Ebenen
                lone = {"hills": .15, "plains": .05}
                loose = any(self.kind[k][y, x] and chance[r, q] < v for k, v in lone.items())
                loose &= bool(inland[y, x] and not self.wall[y, x] and not self.gate[y, x])
                px[r, q] = DENSE_TREES if share > .7 else LIGHT_TREES if share > .3 or loose else 0

    def draw_normals(self):
        """Halbe Auflösung. Den Faktor 5,9 hat der Prototyp an vanilla ausgemessen."""
        x0, y0, x1, y1 = self.cfg["island"]["window"]
        h = self.images["heightmap"].px[y0 - 2:y1 + 2, x0 - 2:x1 + 2].astype(float)
        half = (h[::2, ::2] + h[1::2, ::2] + h[::2, 1::2] + h[1::2, 1::2]) / 4
        dx = (half[1:-1, 2:] - half[1:-1, :-2]) / 2 * 5.9 / 127
        dy = (half[2:, 1:-1] - half[:-2, 1:-1]) / 2 * 5.9 / 127
        length = np.sqrt(dx ** 2 + dy ** 2 + 1)
        # Reihenfolge in der Datei: Blau (oben), Grün, Rot
        normal = np.stack([1 / length, dy / length, -dx / length], -1) * 127 + 128
        zone = self.halved(self.zone)
        self.images["world_normal"].px[self.half_window()][zone] = np.round(normal[zone]).astype(np.uint8)

    def half_window(self):
        x0, y0, x1, y1 = self.cfg["island"]["window"]
        if any(v % 2 for v in (x0, y0, x1, y1)):
            raise MapError("island.window braucht gerade Zahlen, weil zwei Bilder halb so groß sind")
        return np.s_[y0 // 2:y1 // 2, x0 // 2:x1 // 2]

    @staticmethod
    def halved(mask):
        """Halbe Auflösung: wahr, wenn alle vier Pixel wahr sind."""
        return mask[::2, ::2] & mask[1::2, ::2] & mask[::2, 1::2] & mask[1::2, 1::2]

    def draw_colours(self):
        colour = np.zeros((*self.land.shape, 3))
        for tex, bgr in COLOURS.items():
            colour[self.texture == tex] = bgr
        colour[self.wall] = WALL_COLOUR
        # Wasser zählt beim Weichzeichnen nicht mit, sonst bekäme die Küste einen dunklen Rand
        def soften(values, weight, sigma):
            total = ndi.gaussian_filter(weight.astype(float), sigma) + 1e-6
            return np.stack([ndi.gaussian_filter(values[..., k] * weight, sigma) / total
                             for k in range(values.shape[-1])], -1)
        smooth = soften(colour, self.dry & ~self.wall, 2)
        smooth[self.wall] = colour[self.wall]
        smooth = soften(smooth, self.dry, .6)
        smooth *= (1 + self.noise(6, .07) + self.noise(1.2, .07))[..., None]

        px = self.images["colormap"].px[self.half_window()]
        zone = self.halved(self.zone)
        old = self.halved(~self.old_island & ~self.land)
        sea = np.median(px[old & ~zone][:, :3], 0)
        land = ndi.gaussian_filter(self.dry.astype(float), 1)[..., None]
        mixed = smooth * land + sea * (1 - land)
        mixed = (mixed[::2, ::2] + mixed[1::2, ::2] + mixed[::2, 1::2] + mixed[1::2, 1::2]) / 4
        px[..., :3][zone] = np.clip(np.round(mixed[zone]), 0, 255).astype(np.uint8)
        # Alpha = Lichter der Städte bei Nacht, schwächer als in vanilla
        glow = ndi.gaussian_filter(self.kind["urban"].astype(float), 1.5)[::2, ::2] * 110
        px[..., 3][zone] = np.round(glow[zone]).astype(np.uint8)

    # -------- Prüfung
    def check_untouched(self):
        """Außerhalb der Insel und ihres Strandstreifens muss jedes Pixel vanilla sein."""
        rows, cols = self.export.ids.shape
        allowed = np.zeros((rows, cols), bool)
        allowed[self.window] = self.zone
        for name, image in self.images.items():
            changed = image.px != self.originals[name]
            if changed.ndim == 3:
                changed = changed.any(-1)
            r, q = np.nonzero(changed)
            h, w = changed.shape
            y, x = ((r + .5) * rows / h).astype(int), ((q + .5) * cols / w).astype(int)
            if not allowed[y, x].all():
                raise MapError(f"{name}: {(~allowed[y, x]).sum()} Pixel außerhalb der Insel geändert")
