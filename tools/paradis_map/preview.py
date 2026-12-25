"""Vorschaubild des Kartengenerators: Provinzgrenzen, Mauern, Districts, Flüsse und Namen."""
import colorsys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SCALE = 6
MARGIN = 14                 # Wasser um die Insel, in Kartenpixeln
SEA = (62, 98, 138)
FOREIGN = (120, 120, 120)
RIVER = (44, 108, 196)
WALL = (62, 58, 58)
TOWN = (214, 92, 62)
GATE = (160, 48, 44)
ZONES = {"sina": (233, 214, 165), "rose": (210, 194, 132), "maria": (188, 170, 108), "outside": (126, 148, 96)}
LEGEND = [("Wall Sina, inside", ZONES["sina"]), ("Wall Rose, inside", ZONES["rose"]),
          ("Wall Maria, inside", ZONES["maria"]), ("Outside", ZONES["outside"]), ("Wall (impassable)", WALL),
          ("District: town", TOWN), ("District: outer gate", GATE), ("River, lake", RIVER)]


def shade(rgb, step):
    """Helligkeit leicht variieren, damit benachbarte Provinzen auseinanderzuhalten sind."""
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in rgb))
    return [round(v * 255) for v in colorsys.hls_to_rgb(h, min(1, l + (step % 5 - 2) * .022), s)]


def colours(gen):
    fixed = {"wall": WALL, "town": TOWN, "gate": GATE, "lake": RIVER}
    return np.array([fixed.get(p.kind) or shade(ZONES[p.zone], i * 3) for i, p in enumerate(gen.provinces)], np.uint8)


def draw(gen):
    """Bild (PIL) des Generator-Ergebnisses."""
    ys, xs = np.nonzero(gen.land)
    top, left = max(ys.min() - MARGIN, 0), max(xs.min() - MARGIN, 0)
    cut = np.s_[top:ys.max() + MARGIN + 1, left:xs.max() + MARGIN + 1]
    lab = gen.labels[cut]
    foreign = np.isin(gen.old[gen.window][cut], [i for i, k in gen.kinds.items() if k != "sea"])
    foreign &= ~np.isin(gen.old[gen.window][cut], gen.cfg["island"]["vanilla_provinces"])

    img = np.where(foreign[..., None], np.uint8(FOREIGN), np.uint8(SEA))
    img[lab >= 0] = colours(gen)[lab[lab >= 0]]
    big = img.repeat(SCALE, 0).repeat(SCALE, 1)
    ids = lab.repeat(SCALE, 0).repeat(SCALE, 1)
    edge = np.zeros(ids.shape, bool)
    edge[:-1] |= ids[:-1] != ids[1:]
    edge[:, :-1] |= ids[:, :-1] != ids[:, 1:]
    big[edge] = (big[edge] * .45).astype(np.uint8)

    pic = Image.fromarray(big)
    pen = ImageDraw.Draw(pic)
    spot = lambda p: ((p[0] - gen.x0 - left + .5) * SCALE, (p[1] - gen.y0 - top + .5) * SCALE)
    for river in gen.cfg["rivers"]:
        pen.line([spot(p) for p in river["points"]], RIVER, 4, "curve")

    font = ImageFont.load_default(17)
    names = []
    for i, p in enumerate(gen.provinces):
        if p.kind in ("town", "lake"):
            r, q = np.argwhere(gen.labels == i).mean(0)
            names.append((p.name, spot((q + gen.x0, r + gen.y0)), False))
    names += [(m["name"], spot(m["pos"]), True) for m in gen.cfg["landmarks"]]
    taken = []
    for name, (x, y), dot in sorted(names, key=lambda n: n[1][1]):
        if dot:
            pen.ellipse((x - 5, y - 5, x + 5, y + 5), (255, 226, 60), (0, 0, 0))
        width = pen.textlength(name, font)
        # erste freie Stelle: rechts, links, darunter, darüber, sonst rechts
        spots = [(x + 9, y - 11), (x - 9 - width, y - 11), (x - width / 2, y + 8), (x - width / 2, y - 30)]
        boxes = [(a, b, a + width, b + 20) for a, b in spots]
        free = [b for b in boxes if all(b[2] < t[0] or b[0] > t[2] or b[3] < t[1] or b[1] > t[3] for t in taken)]
        box = (free or boxes)[0]
        taken.append(box)
        pen.text(box[:2], name, (255, 255, 255), font, stroke_width=3, stroke_fill=(20, 20, 20))

    sizes = gen.sizes()
    pen.text((14, 12), f"Paradis: {len(sizes)} provinces, {sizes.min()} to {sizes.max()} px",
             (255, 255, 255), ImageFont.load_default(24))
    for k, (text, rgb) in enumerate(LEGEND):
        y = 52 + k * 26
        pen.rectangle((14, y, 34, y + 18), rgb, (0, 0, 0))
        pen.text((44, y), text, (255, 255, 255), font)
    return pic
