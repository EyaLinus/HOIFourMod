"""Prüft die Schlacht um Trost (#28): Termine, Festung, Tote, Stabilität und Debug-Neustart."""
import datetime
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from pdx_script import parse  # noqa: E402

WORST_STABILITY_BEFORE_TROST = 0.20  # siehe test_reclaim.py
LAST_WAVE_5 = 608  # letzte Warnung, siehe test_waves.py
DISTANCE = 91


def load(rel):
    return parse((ROOT / rel).read_text(encoding="utf-8-sig"))


def find(nodes, key):
    for node in nodes:
        if node.key == key:
            yield node
        if node.is_block:
            yield from find(node.value, key)


def child(nodes, key):
    return next(n.value for n in nodes if n.key == key)


def total(nodes, key):
    return sum(float(n.value) for n in find(nodes, key))


def date_of(day):
    """Tag seit dem 1. Januar 1936. HoI4 kennt keine Schaltjahre"""
    return datetime.date(1937, 1, 1) + datetime.timedelta(days=day - 365)


class TrostTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = {n.key: n.value for n in load("common/scripted_effects/aot_trost_effects.txt")}
        cls.waves = {n.key: n.value for n in load("common/scripted_effects/aot_wave_effects.txt")}
        cls.events = {child(e.value, "id"): e.value for e in load("events/aot_trost_events.txt")
                      if e.key == "country_event"}
        cadets = {n.key: n.value for n in load("common/scripted_effects/aot_cadet_effects.txt")}
        cls.graduation = next(int(child(n.value, "days")) for n in cadets["aot_schedule_graduations"]
                              if child(n.value, "id") == "aot_cadets.2")
        cls.text = (ROOT / "events/aot_trost_events.txt").read_text(encoding="utf-8")

    def options(self, event):
        return [n.value for n in self.events[event] if n.key == "option"]

    def test_gate_breaks_between_november_and_december(self):
        first = self.graduation + int(next(find(self.effects["aot_schedule_trost"], "days")).value)
        self.assertEqual(date_of(first), datetime.date(1937, 11, 2))
        force = datetime.date(*map(int, re.search(r"date > (1937)\.(12)\.(\d+)", self.text).groups()))
        check = first
        while date_of(check) <= force:
            check += 7
        self.assertLessEqual(date_of(check + 14), datetime.date(1937, 12, 31))
        # Auch die späteste Welle 5 hält ohne Durchbruch den Abstand bis zum erzwungenen Beginn
        self.assertGreaterEqual(check, LAST_WAVE_5 + DISTANCE)

    def test_the_104th_starts_the_chain(self):
        for event in load("events/aot_cadets_events.txt"):
            if event.key == "country_event":
                starts = any(find(event.value, "aot_schedule_trost"))
                self.assertEqual(starts, child(event.value, "id") == "aot_cadets.2")

    def test_fortress(self):
        state = (ROOT / "history/states/1091-aot_trost.txt").read_text(encoding="utf-8")
        gate, start = re.search(r"(\d+) = \{ bunker = (\d+) \}", state).groups()
        for effect, level in (("aot_break_trost_gate", "2"), ("aot_seal_trost_gate", start)):
            with self.subTest(effect):
                block = child(child(self.effects[effect], "1091"), "set_building_level")
                self.assertEqual(child(block, "level"), level)
                self.assertEqual(child(child(block, "province"), "id"), gate)

    def test_every_outcome_belongs_to_wave_six(self):
        for effect, event in (("aot_announce_titan_wave", "1"), ("aot_begin_titan_wave", "2"),
                              ("aot_finish_wave_repelled", "4"), ("aot_finish_wave_breach", "5")):
            with self.subTest(effect):
                branch = [n.value for n in self.waves[effect] if n.key == "if"
                          and any(c.value == f"aot_trost.{event}" for c in find(n.value, "country_event"))]
                self.assertEqual(len(branch), 1)
                check = next(find(child(branch[0], "limit"), "check_variable")).value[0]
                self.assertEqual((check.key, check.value), ("aot_wave_number", "5"))

    def test_people_match_the_counter(self):
        lose = self.effects["aot_lose_trost"]
        extra = child(lose, "if")
        for nodes, evacuated in ((lose, False), (extra, True)):
            with self.subTest(evacuated=evacuated):
                arrived = float(child(child(nodes, "1101"), "add_manpower"))
                self.assertEqual(arrived, float(child(child(nodes, "add_to_variable"), "aot_refugees")) * 1000)
        left = -float(child(child(lose, "1091"), "add_manpower"))
        self.assertGreater(left, total(lose, "add_manpower") + left)

    def test_stability_stays_above_zero(self):
        for second in self.options("aot_trost.2"):
            for third in self.options("aot_trost.3"):
                for last in self.options("aot_trost.5"):
                    left = WORST_STABILITY_BEFORE_TROST + sum(
                        total(o, "add_stability") for o in (second, third, last))
                    self.assertGreaterEqual(round(left, 4), 0.1)

    def test_mission_ends_before_the_fallback(self):
        mission = child(child(load("common/decisions/aot_trost_decisions.txt"), "aot_titan_threat_category"),
                        "aot_hold_trost")
        fallback = max(int(n.value[0].value) for n in find(self.waves["aot_watch_titan_wave"], "check_variable")
                       if n.value[0].key == "aot_wave_days")
        self.assertEqual(int(child(mission, "days_mission_timeout")), 30)
        self.assertGreater(fallback, 30)

    def test_debug_restart_clears_every_flag(self):
        used = set(re.findall(r"\bset_country_flag = (aot_trost_\w+)", self.text))
        debug = (ROOT / "events/aot_debug_events.txt").read_text(encoding="utf-8")
        self.assertEqual(used, set(re.findall(r"clr_country_flag = (aot_trost_\w+)", debug)))


if __name__ == "__main__":
    unittest.main()
