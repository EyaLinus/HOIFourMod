#!/usr/bin/env python3
"""Paradis-Kartengenerator, Teil A: Geometrie und Vorschau.

Vergrößert Madagaskar nach layout.toml und teilt die Insel in Provinzen auf. Liest aus dem
Spielordner nur map/provinces.bmp und map/definition.csv und schreibt keine Kartendateien.

Aufruf: python tools/paradis_map/generate.py HOI4_ORDNER [--preview DATEI.png]
Braucht: pip install -r tools/paradis_map/requirements.txt
"""
import argparse
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout  # noqa: E402

FOUR = ndi.generate_binary_structure(2, 1)
EIGHT = np.ones((3, 3), bool)
STEPS = ((0, 1), (1, 0), (0, -1), (-1, 0))
SEA = -1                    # alles, was nicht zur Insel gehört; Seeprovinzen verteilt Teil B


class MapError(Exception):
    """Das Layout ergibt keine gültige Karte."""


@dataclass
class Province:
    """Eine Landprovinz der Insel oder der See.

    kind: "zone", "town" (Stadt innen), "gate" (Außentor), "wall" oder "lake"
    zone: sina, rose, maria oder outside; bei town, gate und wall der Key der Mauer
    """
    kind: str
    zone: str
    key: str = ""
    name: str = ""
    id: int = 0


# ---------------------------------------------------------------- Vanilla lesen
def read_vanilla(game):
    """Provinz-IDs der ganzen Karte und je ID der Typ (land, sea, lake)."""
    folder = Path(game) / "map"
    colours, kinds = {}, {}
    for line in (folder / "definition.csv").read_text("latin-1").splitlines():
        f = line.strip().split(";")
        if len(f) >= 8:
            colours[int(f[1]) << 16 | int(f[2]) << 8 | int(f[3])] = int(f[0])
            kinds[int(f[0])] = f[4]
    raw = (folder / "provinces.bmp").read_bytes()
    start, width, height = (int.from_bytes(raw[o:o + 4], "little", signed=True) for o in (10, 18, 22))
    if raw[:2] != b"BM" or raw[28] != 24 or height <= 0:
        raise MapError("provinces.bmp ist kein 24-Bit-BMP")
    stride = (width * 3 + 3) // 4 * 4
    px = np.frombuffer(raw, np.uint8, stride * height, start).reshape(height, stride)[::-1, :width * 3]
    px = px.reshape(height, width, 3).astype(np.int32)
    codes, inverse = np.unique(px[..., 2] << 16 | px[..., 1] << 8 | px[..., 0], return_inverse=True)
    missing = [c for c in codes.tolist() if c not in colours]
    if missing:
        raise MapError(f"{len(missing)} Farben aus provinces.bmp fehlen in definition.csv")
    return np.array([colours[c] for c in codes.tolist()])[inverse].reshape(height, width), kinds


# ---------------------------------------------------------------- Helfer
def smooth_noise(shape, rng, sigma, amp):
    n = ndi.gaussian_filter(rng.standard_normal(shape), sigma)
    return n / n.std() * amp


def signed_distance(mask):
    """Abstand zum Rand von mask, negativ = innerhalb, leicht geglättet."""
    d = ndi.distance_transform_edt(~mask) - ndi.distance_transform_edt(mask)
    return ndi.gaussian_filter(d, 2)


def crossings(ids):
    """Ecken (Zeile, Spalte links oben), an denen vier verschiedene Provinzen zusammentreffen."""
    a, b, c, d = ids[:-1, :-1], ids[:-1, 1:], ids[1:, :-1], ids[1:, 1:]
    return np.argwhere((a != b) & (a != c) & (a != d) & (b != c) & (b != d) & (c != d))


def contacts(ids):
    """Alle Paare (kleiner, größer) von Provinzen mit gemeinsamer Kante."""
    pairs = [np.stack([a[a != b], b[a != b]], 1) for a, b in ((ids[:, :-1], ids[:, 1:]), (ids[:-1], ids[1:]))]
    return {tuple(sorted(p)) for p in np.unique(np.concatenate(pairs), axis=0).tolist()}


# ---------------------------------------------------------------- Generator
class Generator:
    """Alle Raster liegen im Fenster island.window. Ergebnis: labels (Index in provinces, SEA = -1)."""

    def __init__(self, cfg, old, kinds):
        self.cfg, self.old, self.kinds = cfg, old, kinds
        self.x0, self.y0, x1, y1 = cfg["island"]["window"]
        self.window = np.s_[self.y0:y1, self.x0:x1]
        yy, xx = np.mgrid[self.y0:y1, self.x0:x1]
        self.xx, self.yy = xx.astype(float), yy.astype(float)
        self.rng = np.random.default_rng(cfg["island"]["seed"])
        self.provinces = []
        self.locked = np.zeros(xx.shape, bool)      # Pixel, die ihre Provinz behalten müssen

    def run(self):
        self.build_island()
        self.labels = np.full(self.land.shape, SEA)
        self.build_walls()
        self.build_lake()
        self.build_zones()
        self.repair()
        self.assign_ids()
        errors = self.check()
        if errors:
            raise MapError("\n".join(errors))
        return self

    def at(self, point):
        """Spielkoordinaten (x, y) als Index (Zeile, Spalte) im Fenster."""
        return int(round(point[1])) - self.y0, int(round(point[0])) - self.x0

    def add(self, mask, **fields):
        self.labels[mask] = len(self.provinces)
        self.provinces.append(Province(**fields))

    # -------- 1. Inselform
    def ring_mask(self, ring):
        cx, cy = self.cfg["walls"]["centre"]
        ex, ey = (self.xx - cx) / ring["radius"][0], (self.yy - cy) / ring["radius"][1]
        t = np.arctan2(ey, ex)
        return np.hypot(ex, ey) < 1 + sum(a * np.cos(n * t + p) for n, a, p in ring["shape"])

    def build_island(self):
        """Madagaskar vergrößern und so verbreitern, dass Wall Maria überall hineinpasst.

        Rechenweg und Reihenfolge der Zufallszahlen stammen aus dem freigegebenen Prototyp v2.
        Wer hier etwas umstellt, verändert die Küste.
        """
        c, rings = self.cfg["island"], self.cfg["walls"]["rings"]
        xx, yy = self.xx, self.yy
        old_island = np.isin(self.old, c["vanilla_provinces"])
        sx = (xx - c["dst_origin"][0] + .5) / c["scale"][0] + c["src_origin"][0] - .5
        sy = (yy - c["dst_origin"][1] + .5) / c["scale"][1] + c["src_origin"][1] - .5
        shape = ndi.map_coordinates(ndi.gaussian_filter(old_island.astype(float), .8), [sy, sx], order=1) > .5

        self.rng.random(c["coast_skip"])
        maria = self.ring_mask(rings[-1])
        coast = smooth_noise(shape.shape, self.rng, 9, 1) + smooth_noise(shape.shape, self.rng, 3, .4)
        to_wall = ndi.distance_transform_edt(~maria)
        need = to_wall < c["coast_gap"] + np.abs(coast) * c["coast_noise"]
        land = ndi.gaussian_filter((shape | need).astype(float), 3) + ndi.gaussian_filter(coast, 1) * .04 > .5
        # Die Nordspitze behält ihre Details
        land |= shape & (yy < self.cfg["walls"]["centre"][1] - rings[-1]["radius"][1])
        land |= to_wall < 12
        comp, _ = ndi.label(land, FOUR)
        land = ndi.binary_fill_holes(comp == np.bincount(comp.ravel())[1:].argmax() + 1)

        foreign = np.isin(self.old, [i for i, k in self.kinds.items() if k != "sea"]) & ~old_island
        near = ndi.binary_dilation(foreign[self.window], FOUR, c["keep_sea_gap"])
        if (land & near).any():
            raise MapError(f"Insel kommt fremdem Land zu nahe: {(land & near).sum()} px")
        self.land = land

    # -------- 2. Mauern und Districts
    def build_walls(self):
        towns, half = self.cfg["districts"], self.cfg["walls"]["thickness"] / 2
        rings = self.cfg["walls"]["rings"]
        self.dist = {r["key"]: signed_distance(self.ring_mask(r)) for r in rings}
        cx, cy = self.cfg["walls"]["centre"]
        for ring in rings:
            sd = self.dist[ring["key"]]
            gy, gx = np.gradient(sd)
            for d in (d for d in towns["list"] if d["wall"] == ring["key"]):
                a = math.radians(d["angle"])
                k = np.arange(0, 400, .5)
                rx, ry = cx + np.cos(a) * k, cy - np.sin(a) * k
                line = ndi.map_coordinates(sd, [ry - self.y0, rx - self.x0], order=1, mode="nearest")
                hit = int(np.argmax(line > 0))
                wx, wy = rx[hit], ry[hit]
                n = np.array([gx[self.at((wx, wy))], gy[self.at((wx, wy))]])
                n /= np.hypot(*n)
                out = (self.xx - wx) * n[0] + (self.yy - wy) * n[1]         # Weg durch die Mauer nach außen
                side = np.abs((self.xx - wx) * n[1] - (self.yy - wy) * n[0])
                area = np.hypot(out - towns["offset"], side) <= towns["radius"]
                # Die Stadt füllt die Mauer aus und ragt nach innen, das Tor liegt davor
                area |= (side <= towns["radius"] - 1) & (out > -half - 3) & (out <= half)
                area &= self.land & (self.labels == SEA)
                self.add(area & (sd <= half), kind="town", zone=ring["key"], key=d["key"], name=d["name"])
                self.add(area & (sd > half), kind="gate", zone=ring["key"], key=d["key"], name=d["name"])

            wall = (np.abs(sd) <= half) & (self.labels == SEA)
            arcs, count = ndi.label(wall, EIGHT)
            if count != 4:
                raise MapError(f"{ring['name']}: {count} Bögen zwischen vier Districts")
            angle = np.arctan2(self.yy - cy, self.xx - cx)
            for arc in range(1, count + 1):
                m = arcs == arc
                mid = math.atan2(*(f(angle[m]).mean() for f in (np.sin, np.cos)))
                turn = np.angle(np.exp(1j * (angle - mid)))                 # ohne Sprung bei 180 Grad
                parts = ring["segments"] // 4
                cuts = np.quantile(turn[m], np.linspace(0, 1, parts + 1)[1:-1])
                index = np.searchsorted(cuts, turn)
                for i in range(parts):
                    self.add(m & (index == i), kind="wall", zone=ring["key"], name=ring["name"])

    def build_lake(self):
        lake = self.cfg["lake"]
        (x, y), (rx, ry) = lake["centre"], lake["radius"]
        m = np.hypot((self.xx - x) / rx, (self.yy - y) / ry) < 1
        self.add(m, kind="lake", zone="rose", key=lake["key"], name=lake["name"])

    # -------- 3. Landprovinzen
    def build_zones(self):
        half = self.cfg["walls"]["thickness"] / 2
        free = self.land & (self.labels == SEA)
        warp = [smooth_noise(self.land.shape, self.rng, 5, 1.5) for _ in range(2)]
        inner = np.full(self.land.shape, True)
        for zone in layout.ZONES:
            area = free & inner
            if zone in self.dist:
                area &= self.dist[zone] < -half
                inner = self.dist[zone] > half
            self.split_zone(zone, area, self.cfg["provinces"]["zones"][zone], warp)

    def split_zone(self, zone, area, count, warp):
        """count etwa gleich große Provinzen: Lloyd-Relaxation, Gewichte gleichen die Größen an."""
        if ndi.label(area, FOUR)[1] != 1:
            raise MapError(f"Zone {zone} ist nicht zusammenhängend")
        marks = [m for m in self.cfg["landmarks"] if m["zone"] == zone]
        for m in marks:
            if not area[self.at(m["pos"])]:
                raise MapError(f"{m['key']}: liegt nicht auf freiem Land der Zone {zone}")
        ys, xs = np.nonzero(area)
        target = len(xs) / count
        pick = self.rng.choice(len(xs), count - len(marks), replace=False)
        fixed = np.array([self.at(m["pos"])[::-1] for m in marks], float).reshape(-1, 2)
        seeds = np.vstack([fixed, np.stack([xs[pick], ys[pick]], 1)])
        weight = np.zeros(count)
        # Bei den Landmarks bleiben die Grenzen gerade, sonst rutscht ihr Punkt in die Nachbarprovinz
        calm = np.ones(len(xs))
        for x, y in fixed:
            calm *= 1 - np.exp(-((xs - x) ** 2 + (ys - y) ** 2) / 32)
        bend = [w[area] * calm for w in warp]

        def assign(px, py):
            d = (px[:, None] - seeds[:, 0]) ** 2 + (py[:, None] - seeds[:, 1]) ** 2 - weight
            return d.argmin(1)

        # Erst Saatpunkte verteilen, dann Größen ausgleichen, zuletzt mit den verbogenen Grenzen nachziehen
        for step in range(160):
            bent = step >= 100
            lab = assign(xs + bend[0] * bent, ys + bend[1] * bent)
            n = np.bincount(lab, minlength=count)
            sums = np.stack([np.bincount(lab, xs, count), np.bincount(lab, ys, count)], 1)
            move = (n > 0) & (np.arange(count) >= len(marks)) & (not bent)
            seeds[move] = sums[move] / n[move, None]
            if not bent and not n.all():            # verdrängte Provinz neu in die größte setzen
                empty, big = int(n.argmin()), int(n.argmax())
                k = self.rng.choice(np.nonzero(lab == big)[0])
                seeds[empty], weight[empty] = (xs[k], ys[k]), weight[big]
            if step >= 20:
                weight += np.clip((target - n) / math.pi, -8, 8) * .5
                # Landmarks bleiben so stark, dass kein Nachbar ihren Punkt schluckt
                for i in range(len(marks)):
                    weight[i] = (weight - .7 * ((seeds - seeds[i]) ** 2).sum(1)).max()
                weight -= weight.mean()
        lab = assign(xs + bend[0], ys + bend[1])

        first = len(self.provinces)
        self.labels[area] = first + lab
        self.provinces += [Province("zone", zone, m["key"], m["name"]) for m in marks]
        self.provinces += [Province("zone", zone) for _ in range(count - len(marks))]
        for i, m in enumerate(marks):
            r, q = self.at(m["pos"])
            self.labels[r, q] = first + i
            self.locked[r, q] = True

    # -------- 4. Reparatur
    def forbidden(self, a, b):
        """Diese zwei Provinzen dürfen sich nicht berühren, sonst wäre die Mauer dort offen."""
        if a == SEA or b == SEA:
            return False
        p, q = self.provinces[a], self.provinces[b]
        order = layout.ZONES
        if p.kind == q.kind == "zone":
            return p.zone != q.zone
        for d, z in ((p, q), (q, p)):
            if d.kind in ("town", "gate") and z.kind == "zone":
                side = order.index(d.zone) + (d.kind == "gate")
                return z.zone != order[side]
        return False

    def may_recolour(self, r, q, new):
        """Pixel darf zu new wechseln, ohne seine Provinz zu zerreißen oder die Mauer zu öffnen."""
        lab, old = self.labels, self.labels[r, q]
        if self.locked[r, q] or old == SEA or new in (SEA, old):
            return False
        near = [int(lab[r + dy, q + dx]) for dy, dx in STEPS]
        if new not in near or any(self.forbidden(new, n) for n in near):
            return False
        ring = lab[r - 1:r + 2, q - 1:q + 2] == old
        ring[1, 1] = False
        comp, _ = ndi.label(ring, FOUR)
        return len({comp[1 + dy, 1 + dx] for dy, dx in STEPS} - {0}) == 1

    def join_fragments(self):
        """Abgetrennte Stücke gehen an den erlaubten Nachbarn mit der längsten Grenze."""
        lab, changed = self.labels, False
        for i, box in enumerate(ndi.find_objects(lab + 1, len(self.provinces))):
            if box is None:
                raise MapError(f"Provinz {i} ({self.provinces[i]}) hat keine Pixel")
            sub, n = ndi.label(lab[box] == i, FOUR)
            if n < 2:
                continue
            keep = np.bincount(sub.ravel())[1:].argmax() + 1
            for c in (c for c in range(1, n + 1) if c != keep):
                piece = np.zeros(lab.shape, bool)
                piece[box] = sub == c
                near = lab[ndi.binary_dilation(piece, FOUR) & ~piece]
                around, length = np.unique(near[near != SEA], return_counts=True)
                same = [self.provinces[v].kind == self.provinces[i].kind for v in around]
                for k in np.lexsort((-length, ~np.array(same, bool))):
                    if not any(self.forbidden(int(around[k]), int(v)) for v in around):
                        lab[piece] = around[k]
                        changed = True
                        break
                else:
                    raise MapError(f"Splitter von Provinz {i} lässt sich nicht zuordnen")
        return changed

    def close_leaks(self):
        """Einzelne Pixel an den Ecken der Districts so umfärben, dass Stadt und Tor getrennt bleiben."""
        lab, changed = self.labels, False
        partner = {}
        for i, p in enumerate(self.provinces):
            if p.kind == "town":
                partner[i], partner[i + 1] = i + 1, i
        for a, b in contacts(lab):
            if not self.forbidden(a, b):
                continue
            if a not in partner and b not in partner:
                raise MapError(f"Provinzen {a} und {b} berühren sich über eine Mauer hinweg")
            town = a if a in partner else b
            other = b if town == a else a
            hit = (lab == town) & ndi.binary_dilation(lab == other, FOUR)
            lab[hit] = partner[town]
            changed = True
        return changed

    def fix_crossings(self):
        lab, changed = self.labels, False
        for r, q in crossings(lab).tolist():
            pixels = [(r, q), (r, q + 1), (r + 1, q), (r + 1, q + 1)]
            options = [(p, int(lab[o])) for p in pixels for o in pixels if abs(p[0] - o[0]) + abs(p[1] - o[1]) == 1]
            for p, new in options:
                if len({int(lab[o]) for o in pixels}) == 4 and self.may_recolour(*p, new):
                    lab[p] = new
                    changed = True
        return changed

    def repair(self):
        for _ in range(50):
            steps = [self.join_fragments(), self.close_leaks(), self.fix_crossings()]
            if not any(steps):
                return
        raise MapError("Reparatur findet kein Ende")

    # -------- 5. IDs und Prüfung
    def assign_ids(self):
        """Feste Anker, dann die übrigen alten Madagaskar-IDs von innen nach außen, dann neue."""
        anchors = {m["key"]: m["province"] for m in self.cfg["landmarks"] if "province" in m}
        spare = [i for i in self.cfg["island"]["vanilla_provinces"] if i not in anchors.values()]
        new = max(self.kinds) + 1
        for p in sorted(self.provinces, key=lambda p: p.kind != "zone"):
            if p.key in anchors:
                p.id = anchors[p.key]
            elif spare and p.kind == "zone":
                p.id = spare.pop(0)
            else:
                p.id, new = new, new + 1

    def sizes(self):
        return np.bincount(self.labels[self.labels >= 0], minlength=len(self.provinces))

    def check(self):
        """Liste der Fehler, leer = in Ordnung."""
        errors, prov, lab = [], self.cfg["provinces"], self.labels
        sizes = self.sizes()
        if len(self.provinces) != prov["total"]:
            errors.append(f"{len(self.provinces)} Provinzen, erwartet {prov['total']}")
        for i, p in enumerate(self.provinces):
            if sizes[i] < prov["min_pixels"]:
                errors.append(f"Provinz {i} ({p.kind} {p.zone} {p.key}) hat nur {sizes[i]} px")
            if ndi.label(lab == i, FOUR)[1] != 1:
                errors.append(f"Provinz {i} ({p.kind} {p.zone} {p.key}) ist zerrissen")
        if (lab >= 0).sum() != self.land.sum() or (lab[~self.land] != SEA).any():
            errors.append("Provinzen und Inselfläche stimmen nicht überein")
        for r, q in crossings(lab).tolist():
            errors.append(f"X-Kreuzung bei {q + self.x0}, {r + self.y0}")

        touching = contacts(lab)
        errors += [f"Mauer offen zwischen Provinz {a} und {b}" for a, b in touching if self.forbidden(a, b)]
        around = {i: set() for i in range(SEA, len(self.provinces))}
        for a, b in touching:
            around[a].add(b)
            around[b].add(a)
        for i, p in enumerate(self.provinces):
            if p.kind in ("town", "gate"):
                want = layout.ZONES[layout.ZONES.index(p.zone) + (p.kind == "gate")]
                other = i + 1 if p.kind == "town" else i - 1
                if other not in around[i] or not any(
                        n != SEA and self.provinces[n].kind == "zone" and self.provinces[n].zone == want
                        for n in around[i]):
                    errors.append(f"{p.name}: {p.kind} ist kein Durchgang nach {want}")
        for m in self.cfg["landmarks"]:
            i = int(lab[self.at(m["pos"])])
            if i == SEA or self.provinces[i].key != m["key"]:
                errors.append(f"{m['key']}: Punkt liegt nicht in der eigenen Provinz")
            elif m.get("coastal") and SEA not in around[i]:
                errors.append(f"{m['key']}: liegt nicht an der Küste")
        return errors

    def report(self):
        ref = self.cfg["reference"]["land_pixels"]
        sizes, lines = self.sizes(), [f"Insel: {self.land.sum()} px (Prototyp v2: {ref}), "
                                      f"{len(self.provinces)} Provinzen"]
        groups = {}
        for p, n in zip(self.provinces, sizes.tolist()):
            groups.setdefault(p.zone if p.kind == "zone" else p.kind, []).append(n)
        for name, n in groups.items():
            lines.append(f"  {name:8} {len(n):4} Provinzen, {min(n)} bis {max(n)} px, Mittel {sum(n) / len(n):.0f}")
        return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("game", help="Installationsordner von Hearts of Iron IV, wird nur gelesen")
    ap.add_argument("--preview", help="Vorschau als PNG schreiben")
    args = ap.parse_args()
    cfg = layout.load()
    errors = layout.validate(cfg)
    if errors:
        sys.exit("\n".join(errors))
    try:
        gen = Generator(cfg, *read_vanilla(args.game)).run()
    except MapError as e:
        sys.exit(f"FEHLER {e}")
    print(gen.report())
    if args.preview:
        import preview
        preview.draw(gen).save(args.preview)
        print(f"Vorschau: {args.preview}")


if __name__ == "__main__":
    main()
