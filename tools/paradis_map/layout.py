#!/usr/bin/env python3
"""Liest und prüft layout.toml. Braucht nur die Standardbibliothek.

Aufruf: python tools/paradis_map/layout.py [DATEI]      Exit 1 bei Fehlern.
"""
import math
import sys
import tomllib
from pathlib import Path

LAYOUT = Path(__file__).resolve().parent / "layout.toml"
RINGS = ["sina", "rose", "maria"]                       # von innen nach außen
ZONES = RINGS + ["outside"]
NUM = (int, float)
TERRAINS = {"plains", "forest", "hills", "mountain", "marsh", "urban"}
RESOURCES = {"oil", "aluminium", "rubber", "tungsten", "steel", "chromium", "coal"}
# Bauplätze je State-Kategorie, vanilla common/state_category
SLOTS = {"wasteland": 0, "rural": 2, "town": 4, "large_town": 5, "city": 6, "large_city": 8}
MAX_FORT = 5                                            # mehr lässt das Spiel in der Ebene nicht zu

REQUIRED = {
    "island": {"vanilla_provinces": list, "vanilla_state": int, "strategic_region": int, "continent": int,
               "scale": list, "src_origin": list, "dst_origin": list, "window": list, "keep_sea_gap": int,
               "coast_noise": NUM, "coast_gap": NUM, "seed": int, "coast_skip": int},
    "reference": {"land_pixels": int, "maria_bbox": list, "maria_inside_share": float},
    "walls": {"centre": list, "thickness": NUM, "height_boost": NUM, "rings": list},
    "districts": {"radius": NUM, "offset": NUM, "provinces_each": int, "fort_level": int,
                  "infrastructure": int, "list": list},
    "provinces": {"min_pixels": int, "total": int, "zones": dict},
    "lake": {"key": str, "name": str, "centre": list, "radius": list},
    "supply": {"nodes": list, "railway_level": int, "railways": list},
}
ITEMS = {
    "walls.rings": {"key": str, "name": str, "radius": list, "segments": int, "shape": list, "state": int,
                    "state_follows": str, "district_category": str, "district_manpower": int},
    "districts.list": {"key": str, "name": str, "wall": str, "angle": NUM, "vp": int, "state": int},
    "landmarks": {"key": str, "name": str, "zone": str, "pos": list, "vp": int},
    "states": {"key": str, "id": int, "name": str, "zone": str, "owner": str, "category": str, "manpower": int,
               "infrastructure": int, "terrain": dict},
    "rivers": {"key": str, "from": str, "to": str, "points": list},
}


def load(path=LAYOUT) -> dict:
    return tomllib.loads(Path(path).read_text(encoding="utf-8"))


def items(cfg: dict, path: str) -> list:
    for part in path.split("."):
        cfg = cfg[part]
    return cfg


def wall_radius(cfg: dict, ring: dict, x: float, y: float) -> float:
    """Abstand der Mauerlinie vom Mittelpunkt in Richtung (x, y), in Pixeln."""
    cx, cy = cfg["walls"]["centre"]
    dx, dy = x - cx, y - cy
    dist = math.hypot(dx, dy)
    ex, ey = dx / ring["radius"][0], dy / ring["radius"][1]
    t = math.atan2(ey, ex)
    edge = 1 + sum(a * math.cos(n * t + p) for n, a, p in ring["shape"])
    return edge * dist / math.hypot(ex, ey)


def wall_distance(cfg: dict, ring: dict, x: float, y: float) -> float:
    """Abstand zur Mauerlinie entlang des Radius, negativ = innerhalb."""
    cx, cy = cfg["walls"]["centre"]
    if (x, y) == (cx, cy):
        return -math.inf
    return math.hypot(x - cx, y - cy) - wall_radius(cfg, ring, x, y)


def zone_of(cfg: dict, x: float, y: float) -> str:
    """sina, rose, maria, outside, oder "wall", wenn der Punkt auf einer Mauer liegt."""
    zone = "outside"
    for ring in reversed(cfg["walls"]["rings"]):
        d = wall_distance(cfg, ring, x, y)
        if abs(d) <= cfg["walls"]["thickness"] / 2:
            return "wall"
        if d < 0:
            zone = ring["key"]
    return zone


def check_fields(cfg: dict) -> list[str]:
    errors = []

    def fields(where, table, spec):
        for key, kind in spec.items():
            if key not in table:
                errors.append(f"{where}: Pflichtfeld {key} fehlt")
            elif not isinstance(table[key], kind) or isinstance(table[key], bool):
                errors.append(f"{where}: {key} hat den falschen Typ")

    for name, spec in REQUIRED.items():
        fields(name, cfg.get(name, {}), spec)
    for path, spec in ITEMS.items():
        try:
            entries = items(cfg, path)
        except KeyError:
            entries = []
        if not entries:
            errors.append(f"{path}: keine Einträge")
        for i, entry in enumerate(entries):
            fields(f"{path}[{entry.get('key', i)}]", entry, spec)
    return errors


def check_points(cfg: dict) -> list[str]:
    """Jeder Punkt und jedes Wertepaar hat die richtige Länge und besteht aus Zahlen."""
    errors = []

    def numbers(where, value, count):
        if not isinstance(value, list) or len(value) != count or not all(type(v) in NUM for v in value):
            errors.append(f"{where}: erwartet {count} Zahlen")

    for key, count in (("scale", 2), ("src_origin", 2), ("dst_origin", 2), ("window", 4)):
        numbers(f"island.{key}", cfg["island"][key], count)
    numbers("reference.maria_bbox", cfg["reference"]["maria_bbox"], 4)
    numbers("walls.centre", cfg["walls"]["centre"], 2)
    for ring in cfg["walls"]["rings"]:
        numbers(f"{ring['key']}.radius", ring["radius"], 2)
        for wave in ring["shape"]:
            numbers(f"{ring['key']}.shape", wave, 3)
    for mark in cfg["landmarks"]:
        numbers(f"{mark['key']}.pos", mark["pos"], 2)
    for river in cfg["rivers"]:
        if len(river["points"]) < 2:
            errors.append(f"{river['key']}: braucht mindestens zwei Punkte")
        for point in river["points"]:
            numbers(f"{river['key']}.points", point, 2)
    numbers("lake.centre", cfg["lake"]["centre"], 2)
    numbers("lake.radius", cfg["lake"]["radius"], 2)
    return errors


def check_geometry(cfg: dict) -> list[str]:
    errors = []
    walls, towns, prov = cfg["walls"], cfg["districts"], cfg["provinces"]
    rings, half = walls["rings"], walls["thickness"] / 2
    x0, y0, x1, y1 = cfg["island"]["window"]

    # Keys und Aufbau
    if [r["key"] for r in rings] != RINGS:
        return [f"walls.rings: erwartet {RINGS} in dieser Reihenfolge"]
    keys = [e["key"] for e in towns["list"] + cfg["landmarks"] + cfg["rivers"] + [cfg["lake"]]]
    for key in sorted({k for k in keys if keys.count(k) > 1}):
        errors.append(f"Key {key} ist doppelt")
    slots = sorted((d["wall"], d["angle"]) for d in towns["list"])
    if slots != sorted((r, a) for r in RINGS for a in (0, 90, 180, 270)):
        errors.append("districts: jede Mauer braucht genau vier Districts bei 0, 90, 180 und 270 Grad")

    # Summen
    zones = prov["zones"]
    if set(zones) != {*ZONES, "districts", "walls", "lake"}:
        errors.append(f"provinces.zones: unerwartete oder fehlende Zonen: {sorted(zones)}")
    else:
        for zone, want in (("districts", len(towns["list"]) * towns["provinces_each"]),
                           ("walls", sum(r["segments"] for r in rings)), ("lake", 1)):
            if zones[zone] != want:
                errors.append(f"provinces.zones: {zone} = {zones[zone]}, erwartet {want}")
    if sum(zones.values()) != prov["total"]:
        errors.append(f"provinces.zones: Summe {sum(zones.values())}, erwartet {prov['total']}")
    for ring in rings:
        if ring["segments"] < 4 or ring["segments"] % 4:
            errors.append(f"{ring['key']}: segments muss ein Vielfaches von 4 sein")
    if math.pi * towns["radius"] ** 2 < prov["min_pixels"] * towns["provinces_each"]:
        errors.append("districts: zu klein für provinces_each Provinzen mit min_pixels")

    # Neben jedem District muss Land im Ring frei bleiben, sonst ist der Ring dort gesperrt
    cx, cy = walls["centre"]
    need = 2 * half + towns["offset"] + towns["radius"] + 5
    for inner, outer in zip(rings, rings[1:]):
        gap = min(wall_radius(cfg, outer, cx + math.cos(t), cy + math.sin(t))
                  - wall_radius(cfg, inner, cx + math.cos(t), cy + math.sin(t))
                  for t in (math.radians(a) for a in range(360)))
        if gap < need:
            errors.append(f"{inner['key']} und {outer['key']}: Abstand {gap:.1f} px, mindestens {need:.1f}")

    # Lage der Punkte
    for mark in cfg["landmarks"]:
        zone = zone_of(cfg, *mark["pos"])
        if zone != mark["zone"]:
            errors.append(f"{mark['key']}: liegt in {zone}, eingetragen ist {mark['zone']}")
    points = [(m["key"], m["pos"]) for m in cfg["landmarks"]]
    points += [(r["key"], p) for r in cfg["rivers"] for p in r["points"]]
    for key, (x, y) in points:
        if not (x0 <= x < x1 and y0 <= y < y1):
            errors.append(f"{key}: Punkt {x}, {y} liegt außerhalb von island.window")
    marks = cfg["landmarks"]
    for i, a in enumerate(marks):
        for b in marks[i + 1:]:
            if math.dist(a["pos"], b["pos"]) < math.sqrt(prov["min_pixels"]):
                errors.append(f"{a['key']} und {b['key']} liegen zu dicht für zwei Provinzen")
    (lx, ly), (rx, ry) = cfg["lake"]["centre"], cfg["lake"]["radius"]
    shore = [(lx + rx * math.cos(t), ly + ry * math.sin(t)) for t in (math.radians(a) for a in range(0, 360, 10))]
    if any(zone_of(cfg, *p) != "rose" for p in shore):
        errors.append("lake: ragt über den Rose-Ring hinaus")
    if math.pi * rx * ry < prov["min_pixels"]:
        errors.append("lake: kleiner als min_pixels")

    fixed = [m["province"] for m in marks if "province" in m]
    if len(fixed) != len(set(fixed)) or not set(fixed) <= set(cfg["island"]["vanilla_provinces"]):
        errors.append("landmarks: province muss eine eigene ID aus vanilla_provinces sein")

    # Flüsse
    rivers = {r["key"]: r for r in cfg["rivers"]}
    if sum(r.get("main", False) for r in rivers.values()) != 1:
        errors.append("rivers: genau ein Fluss braucht main = true")
    for key, river in rivers.items():
        for field, point, special in (("from", river["points"][0], {"source", "lake"}),
                                      ("to", river["points"][-1], {"sea"})):
            target = river[field]
            if target in special:
                continue
            if target == key or target not in rivers:
                errors.append(f"{key}: {field} = {target} ist unbekannt")
            elif point not in rivers[target]["points"]:
                errors.append(f"{key}: {field} liegt nicht auf einem Stützpunkt von {target}")
    return errors


def check_states(cfg: dict) -> list[str]:
    errors = []
    rings, towns, states = cfg["walls"]["rings"], cfg["districts"]["list"], cfg["states"]
    keys = [s["key"] for s in states]
    ids = [s["id"] for s in states] + [e["state"] for e in rings + towns]
    for value in sorted({i for i in ids if ids.count(i) > 1}):
        errors.append(f"State {value} ist doppelt vergeben")
    for key in sorted({k for k in keys if keys.count(k) > 1}):
        errors.append(f"states: Key {key} ist doppelt")
    if cfg["island"]["vanilla_state"] not in ids:
        errors.append("states: die alte State-ID der Insel wird nicht wiederverwendet")
    for state in states:
        if state["zone"] not in ZONES:
            errors.append(f"{state['key']}: unbekannte Zone {state['zone']}")
        if not state["terrain"] or not all(type(v) is int and v > 0 for v in state["terrain"].values()):
            errors.append(f"{state['key']}: terrain braucht positive ganze Gewichte")
    used = {t for s in states for t in s["terrain"]} | {m["terrain"] for m in cfg["landmarks"] if "terrain" in m}
    if used - TERRAINS:
        errors.append(f"Unbekanntes Gelände: {sorted(used - TERRAINS)}")
    for ring in rings:
        if ring["state_follows"] not in keys:
            errors.append(f"{ring['key']}: state_follows = {ring['state_follows']} ist kein State")
    if not 0 <= cfg["districts"]["fort_level"] <= MAX_FORT:
        errors.append(f"districts: fort_level muss zwischen 0 und {MAX_FORT} liegen")

    category = {r["key"]: r["district_category"] for r in rings}
    for entry in states + towns:
        kind = entry["category"] if "category" in entry else category.get(entry["wall"])
        found = entry.get("resources", {})
        if kind not in SLOTS:
            errors.append(f"{entry['key']}: unbekannte Kategorie {kind}")
            continue
        if set(found) - RESOURCES:
            errors.append(f"{entry['key']}: unbekannter Rohstoff {sorted(set(found) - RESOURCES)}")
        amounts = [entry.get("civ", 1), entry.get("mil", 1), *found.values()]
        if not all(type(v) is int and v > 0 for v in amounts):
            errors.append(f"{entry['key']}: civ, mil und resources brauchen positive ganze Zahlen")
        elif entry.get("civ", 0) + entry.get("mil", 0) > SLOTS[kind]:
            errors.append(f"{entry['key']}: mehr Fabriken als die {SLOTS[kind]} Bauplätze von {kind}")

    places = {e["key"] for e in towns + cfg["landmarks"]}
    supply = cfg["supply"]
    for key in {*supply["nodes"], *(k for line in supply["railways"] for k in line)} - places:
        errors.append(f"supply: {key} ist weder District noch Landmark")
    if any(len(line) < 2 for line in supply["railways"]):
        errors.append("supply: eine Bahnlinie braucht mindestens zwei Orte")
    return errors


def validate(cfg: dict) -> list[str]:
    """Liste der Fehler, leer = in Ordnung. Spätere Prüfungen setzen die früheren voraus."""
    return check_fields(cfg) or check_points(cfg) or check_geometry(cfg) + check_states(cfg)


if __name__ == "__main__":
    found = validate(load(sys.argv[1] if len(sys.argv) > 1 else LAYOUT))
    print("\n".join(f"FEHLER {e}" for e in found) or "Layout in Ordnung")
    sys.exit(bool(found))
