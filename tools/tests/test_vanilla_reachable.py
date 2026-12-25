import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import vanilla_reachable  # noqa: E402
from pdx_script import parse  # noqa: E402
from vanilla_reachable import check_all, decisions, events, on_actions  # noqa: E402


class CheckTest(unittest.TestCase):
    def truth(self, text, tag="PDS"):
        return check_all(parse(text), tag)

    def test_tags_and_logic(self):
        self.assertFalse(self.truth("original_tag = GER"))
        self.assertTrue(self.truth("NOT = { tag = GER }"))
        self.assertTrue(self.truth("OR = { tag = GER tag = PDS }"))
        self.assertIs(self.truth("OR = { tag = GER has_war = yes }"), None)
        self.assertIs(self.truth("AND = { tag = GER has_war = yes }"), False)

    def test_vanilla_countries_do_not_exist(self):
        self.assertIs(self.truth("country_exists = GER"), False)
        self.assertIs(self.truth("any_other_country = { original_tag = FRA }"), False)
        self.assertIs(self.truth("has_completed_focus = GER_anschluss"), False)
        self.assertIs(self.truth("GER = { has_war = yes }"), None)

    def test_if_chain(self):
        text = "if = { limit = { tag = %s } has_war = yes } else = { always = no }"
        self.assertIs(self.truth(text % "PDS"), None)
        self.assertIs(self.truth(text % "GER"), False)


class ReportTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.game, mod = Path(tmp.name, "game"), Path(tmp.name, "mod")
        self.add(mod, "descriptor.mod", "")
        self.add(mod, "common/decisions/categories/00.txt",
                 "open = { } locked = { allowed = { always = no } }")
        self.addCleanup(setattr, vanilla_reachable, "ROOT", vanilla_reachable.ROOT)
        vanilla_reachable.ROOT = mod

    def add(self, base, rel, text):
        path = base / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def test_decisions(self):
        self.add(self.game, "common/decisions/categories/00.txt", "locked = { }")
        self.add(self.game, "common/decisions/a.txt", """
            locked = { a = { } }
            open = { b = { } c = { allowed = { tag = GER } } d = { days_mission_timeout = 5 } }
            unknown = { e = { } }""")
        lines = list(decisions(self.game))
        self.assertEqual(len(lines), 2)
        self.assertIn("open / b [PDS MRL TTN]", lines[0])
        self.assertIn("unknown", lines[1])

    def test_events(self):
        self.add(self.game, "events/a.txt", """
            country_event = { id = a.1 is_triggered_only = yes }
            country_event = { id = a.2 trigger = { tag = GER } }
            country_event = { id = a.3 trigger = { tag = MRL } }""")
        self.assertEqual([line.split(": ")[1] for line in events(self.game)], ["a.3 [MRL]"])

    def test_on_actions(self):
        self.add(self.game, "common/on_actions/a.txt", """on_actions = {
            on_startup = { effect = { GER = { add_stability = 1 } if = { limit = { tag = FRA }
                log = "x" } set_global_flag = y } }
            on_monthly_GER = { effect = { log = "z" } } }""")
        lines = list(on_actions(self.game))
        self.assertEqual(len(lines), 1)
        self.assertIn("on_startup: set_global_flag = y", lines[0])


if __name__ == "__main__":
    unittest.main()
