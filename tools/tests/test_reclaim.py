"""Prüft die Zahlen der gescheiterten Rückeroberung (#26): Tote, Hungersnot, Manpower, Stabilität."""
import datetime
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from pdx_script import parse  # noqa: E402

CONSCRIPTION = 0.035  # limited_conscription und der erste Fokus
FEWEST_REFUGEES = 300  # Tausend, wenn Wall Rose sofort geschlossen wurde
WORST_STABILITY_AFTER_SHIGANSHINA = 0.31
CHOICES = ("aot_reclaim_everyone", "aot_reclaim_volunteers", "aot_reclaim_few")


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


class ReclaimTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = {n.key: n.value for n in load("common/scripted_effects/aot_reclaim_effects.txt")}
        cls.options = {}
        for event in load("events/aot_reclaim_events.txt"):
            if event.key == "country_event":
                cls.options[child(event.value, "id")] = [n.value for n in event.value if n.key == "option"]
        country = child(child(load("common/ideas/aot_famine_ideas.txt"), "ideas"), "country")
        cls.famine = [float(next(find(idea.value, "stability_factor")).value) for idea in country]
        # Wahl -> Tote ohne Gewehre, Tote mit Gewehren, Stufen weniger Hungersnot
        cls.results = {}
        for branch in cls.effects["aot_fail_reclaim"]:
            if branch.key not in ("if", "else_if"):
                continue
            flag = child(child(branch.value, "limit"), "has_country_flag")
            armed = child(branch.value, "if")
            dead = float(next(find(branch.value, "set_variable")).value[0].value)
            saved = float(next(find(armed, "subtract_from_variable")).value[0].value)
            states = [n for n in branch.value if n.key.isdigit()]
            back = [n for n in armed if n.key.isdigit()]
            cls.results[flag] = {
                "dead": dead,
                "saved": saved,
                "states": {n.key: total(n.value, "add_manpower") for n in states},
                "back": {n.key: total(n.value, "add_manpower") for n in back},
                "eased": sum(1 for _ in find(branch.value, "aot_lower_famine")),
            }

    def test_states_match_the_counter(self):
        self.assertEqual(set(self.results), set(CHOICES))
        for flag, r in self.results.items():
            with self.subTest(flag):
                self.assertEqual(set(r["states"]), {"1099", "1100", "1101", "1102"})
                self.assertEqual(set(r["back"]), set(r["states"]))
                self.assertEqual(sum(r["states"].values()), -r["dead"] * 1000)
                self.assertEqual(sum(r["back"].values()), r["saved"] * 1000)

    def test_more_dead_mean_less_famine(self):
        """Der Tausch aus dem Issue. Die Operation scheitert immer, und niemand stirbt doppelt."""
        ordered = [self.results[c] for c in CHOICES]
        self.assertEqual([r["eased"] for r in ordered], [2, 1, 0])
        for more, fewer in zip(ordered, ordered[1:]):
            self.assertGreater(more["dead"] - more["saved"], fewer["dead"])
        self.assertLessEqual(ordered[0]["dead"], FEWEST_REFUGEES)
        self.assertGreater(ordered[-1]["dead"] - ordered[-1]["saved"], 0)

    def test_the_worst_path_stays_playable(self):
        self.assertLess(self.results[CHOICES[0]]["dead"] * 1000 * CONSCRIPTION, 9000)
        self.assertEqual(self.famine, sorted(self.famine))
        for first in self.options["aot_reclaim.1"]:
            flag = child(first, "set_country_flag")
            for last in self.options["aot_reclaim.3"]:
                left = (WORST_STABILITY_AFTER_SHIGANSHINA + total(first, "add_stability")
                        + total(last, "add_stability") + self.famine[self.results[flag]["eased"]])
                self.assertGreaterEqual(round(left, 4), 0.2)

    def test_dates_end_before_trost(self):
        days = int(next(find(self.effects["aot_schedule_reclaim"], "days")).value)
        # HoI4 kennt keine Schaltjahre, 1937 beginnt nach 365 Tagen
        start = datetime.date(1937, 1, 1) + datetime.timedelta(days=days - 365)
        self.assertEqual(start, datetime.date(1937, 2, 20))
        events = (ROOT / "events/aot_reclaim_events.txt").read_text(encoding="utf-8")
        year, month, day = map(int, re.search(r"date < (\d+)\.(\d+)\.(\d+)", events).groups())
        # Letzte Prüfung bis zu 7 Tage nach der Frist, dann 21 Tage Marsch
        end = datetime.date(year, month, day) + datetime.timedelta(days=7 + 21)
        self.assertLess(end, datetime.date(1937, 11, 1))

    def test_famine_effects_are_opposites(self):
        def steps(name):
            return {(child(n.value, "remove_idea"), child(n.value, "add_idea"))
                    for n in find(self.effects[name], "swap_ideas")}
        self.assertEqual(steps("aot_lower_famine"), {(b, a) for a, b in steps("aot_raise_famine")})
        self.assertEqual(len(steps("aot_lower_famine")), 2)

    def test_debug_restart_clears_every_flag(self):
        used = set(re.findall(r"set_country_flag = (aot_reclaim_\w+)",
                              (ROOT / "events/aot_reclaim_events.txt").read_text(encoding="utf-8")))
        debug = (ROOT / "events/aot_debug_events.txt").read_text(encoding="utf-8")
        self.assertEqual(used, set(re.findall(r"clr_country_flag = (aot_reclaim_\w+)", debug)))


if __name__ == "__main__":
    unittest.main()
