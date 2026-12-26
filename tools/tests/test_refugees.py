"""Prüft Hunger, Hungersnot und Zufallsevents (#27)."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from pdx_script import parse  # noqa: E402

RANDOM_EVENTS = 10
EFFECTS = "common/scripted_effects/"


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


def options(rel):
    return {child(e.value, "id"): [n.value for n in e.value if n.key == "option"]
            for e in load(rel) if e.key == "country_event"}


def hunger(nodes):
    return total(nodes, "aot_hunger_change")


class HungerModel:
    """Rechnet den Hunger Monat für Monat nach. Monat 0 ist der Februar 1936."""

    def __init__(self, effects, stories, decision, refugees):
        growth = effects["aot_update_hunger_growth"]
        self.cap = float(child(child(growth, "clamp_variable"), "max"))
        self.share = float(child(growth, "multiply_variable")[0].value)
        self.stories = stories
        self.aid = hunger(decision)
        self.pause = (int(child(decision, "days_remove")) + int(child(decision, "days_re_enable"))) // 30
        self.refugees = refugees

    def run(self, choice, aid, focuses, months=23):
        value = 15.0 + hunger(self.stories["aot_refugees.1"][1])
        refugees, course = self.refugees, []
        for month in range(1, months):
            value += min(refugees * self.share, self.cap) - (sum(month >= m for m in focuses))
            if aid and month % self.pause == 0:
                value += self.aid
            if month in (7, 19):  # September
                value += hunger(self.stories["aot_refugees.3"][0])
            if month == 12:  # 20. Februar 1937
                value = 50 if value < 25 else max(value, 75)
            if month == 14:  # Rückeroberung gescheitert
                value -= 25 * choice[0]
                refugees -= choice[1]
            value = max(0, min(99, value))
            course.append(value)
        return course


class RefugeesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = {n.key: n.value for n in load(EFFECTS + "aot_refugee_effects.txt")}
        cls.stories = options("events/aot_refugees_events.txt")
        cls.random = options("events/aot_random_events.txt")
        category = child(load("common/decisions/aot_refugee_decisions.txt"), "aot_refugees_category")
        cls.decision = child(category, "aot_aid_refugees")

    def model(self, refugees):
        return HungerModel(self.effects, self.stories, self.decision, refugees)

    def test_the_famine_can_end(self):
        """Fokusse fertig nach 7 und 13 Monaten, dazu Hilfe und Ernte."""
        for name, choice in {"jeder": (2, 200), "freiwillige": (1, 100), "wenige": (0, 32)}.items():
            for refugees in (300, 400, 460):
                with self.subTest(wahl=name, refugees=refugees):
                    course = self.model(refugees).run(choice, aid=True, focuses=(7, 13))
                    self.assertGreaterEqual(max(course), 50)
                    self.assertLess(course[-1], 25 if choice[0] else 50)

    def test_empty_granaries_match_the_model(self):
        """Wer die Hungersnot bis dahin verhindert hat, startet eine Stufe milder."""
        chain = self.effects["aot_empty_granaries"]
        steps = [(float(next(find(n.value, "aot_hunger")).value), float(list(find(n.value, "aot_hunger"))[-1].value))
                 for n in chain]
        self.assertEqual(steps, [(25, 50), (75, 75)])

    def test_doing_nothing_keeps_the_famine(self):
        course = self.model(400).run((0, 32), aid=False, focuses=())
        self.assertGreaterEqual(course[-1], 75)
        self.assertGreaterEqual(course[5], 25)

    def test_stages_follow_the_hunger(self):
        limits = [float(n.value) for n in find(self.effects["aot_fit_famine_to_hunger"], "aot_hunger")]
        self.assertEqual(limits, [25, 50, 75])
        self.assertEqual(hunger(self.effects["aot_lower_famine"]), -25)
        self.assertEqual(hunger(self.effects["aot_raise_famine"]), 25)
        top = float(child(child(self.effects["aot_change_hunger"], "clamp_variable"), "max"))
        self.assertLess(top - 2 * 25, 50)

    def test_fever_matches_the_counter(self):
        fever = self.effects["aot_lose_refugees_to_fever"]
        lost = child(child(fever, "subtract_from_variable"), "aot_refugees")
        self.assertEqual(total(fever, "add_manpower"), -float(lost) * 1000)

    def test_tooltips_tell_the_real_hunger(self):
        for name, opts in {**self.stories, **self.random}.items():
            for option in opts:
                with self.subTest(child(option, "name")):
                    shown = 0
                    for tip in find(option, "custom_effect_tooltip"):
                        match = re.fullmatch(r"aot_hunger_(plus|minus)_(\d+)_tt", tip.value)
                        if match:
                            shown += int(match[2]) * (1 if match[1] == "plus" else -1)
                    self.assertEqual(shown, hunger(option))

    def test_every_random_event_blocks_itself_for_a_year(self):
        self.assertEqual(len(self.random), RANDOM_EVENTS)
        triggers = {n.key: n.value for n in load("common/scripted_triggers/aot_random_triggers.txt")}
        effects = {n.key: n.value for n in load(EFFECTS + "aot_random_effects.txt")}
        entries = child(effects["aot_fire_random_event"], "random_list")
        self.assertEqual(len(entries), RANDOM_EVENTS)
        for number, entry in enumerate(entries, 1):
            with self.subTest(number):
                flag = child(entry.value, "set_country_flag")
                self.assertEqual(child(flag, "flag"), f"aot_random_{number}_recent")
                self.assertGreaterEqual(int(child(flag, "days")), 365)
                self.assertEqual(child(child(entry.value, "country_event"), "id"), f"aot_random.{number}")
                guard = child(entry.value, "modifier")
                self.assertEqual(child(guard, f"aot_random_{number}_possible"), "no")
                blocked = [n.value for n in find(triggers[f"aot_random_{number}_possible"], "has_country_flag")]
                self.assertEqual(blocked, [f"aot_random_{number}_recent"])

    def test_every_random_event_is_a_real_choice(self):
        for name, opts in self.random.items():
            with self.subTest(name):
                self.assertGreaterEqual(len(opts), 2)
                for option in opts:
                    self.assertLessEqual(abs(total(option, "add_stability")), 0.05)


if __name__ == "__main__":
    unittest.main()
