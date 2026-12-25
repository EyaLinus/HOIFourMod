"""Tests für die Prüfung gegen die vanilla-Listen: je ein Treffer und ein Nicht-Treffer."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from test_check_mod import ROOT, run

sys.path.insert(0, str(ROOT / "tools"))
import build_vanilla_lists  # noqa: E402


class ScriptCheckTest(unittest.TestCase):
    def check(self, files: dict[str, str]) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            for name, text in files.items():
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            return run(Path(tmp))

    def assert_clean(self, files: dict[str, str]) -> None:
        res = self.check(files)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def assert_error(self, files: dict[str, str], *needles: str) -> None:
        res = self.check(files)
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        for needle in needles:
            self.assertIn(needle, res.stdout)

    EFFECTS = "common/scripted_effects/aot_x.txt"
    TRIGGERS = "common/scripted_triggers/aot_x.txt"
    IDEAS = "common/ideas/aot_x.txt"

    def test_effect(self):
        self.assert_error({self.EFFECTS: "aot_a = {\n\tadd_politicl_power = 5\n}\n"},
                          f"{self.EFFECTS}:2: Unbekannter Effekt 'add_politicl_power'",
                          "meintest du 'add_political_power'")
        self.assert_clean({self.EFFECTS: """
aot_a = {
	add_political_power = 5
	GER = { country_event = { id = aot_x.1 days = 3 } }
	every_owned_state = { limit = { is_core_of = ROOT } add_manpower = 100 }
	random_list = { 50 = { modifier = { factor = 2 has_war = yes } aot_b = yes } 50 = { } }
	event_target:aot_target = { add_stability = 0.05 }
}
aot_b = { set_country_flag = aot_flag }
"""})

    def test_trigger(self):
        self.assert_error({self.TRIGGERS: "aot_a = {\n\tOR = {\n\t\thas_titans = yes\n\t}\n}\n"},
                          f"{self.TRIGGERS}:3: Unbekannter Trigger 'has_titans'")
        self.assert_clean({self.TRIGGERS: """
aot_a = {
	NOT = { has_war = yes }
	any_owned_state = { infrastructure > 2 is_coastal = yes }
	fascism > 0.3
	check_variable = { aot_var > 2 }
	aot_b = yes
}
aot_b = { tag = GER }
"""})

    def test_effect_in_trigger_block(self):
        self.assert_error({self.TRIGGERS: "aot_a = { add_political_power = 5 }\n"},
                          "ist ein Effekt, hier wird ein Trigger erwartet")

    def test_modifier(self):
        idea = "ideas = {\n\tcountry = {\n\t\taot_x_idea = {\n\t\t\tmodifier = { %s = 0.1 }\n\t\t}\n\t}\n}\n"
        self.assert_error({self.IDEAS: idea % "titan_attack_factor"},
                          f"{self.IDEAS}:4: Unbekannter Modifier 'titan_attack_factor'")
        self.assert_clean({self.IDEAS: idea % "political_power_factor"})
        # Modifier mit Platzhalter, einmal für eine eigene Einheit, einmal für vanilla
        self.assert_clean({self.IDEAS: idea % "experience_gain_aot_scout_combat_factor"})
        self.assert_clean({self.IDEAS: idea % "production_speed_bunker_factor"})

    def test_dlc_name(self):
        trigger = 'aot_a = { has_dlc = "%s" }\n'
        self.assert_error({self.TRIGGERS: trigger % "La Résistance"},
                          "Unbekannter DLC-Name 'La Résistance' (meintest du 'La Resistance'?)")
        self.assert_clean({self.TRIGGERS: trigger % "La Resistance"})

    def test_dlc_fallback(self):
        block = 'aot_a = {\n\tif = {\n\t\tlimit = { %s }\n\t\tadd_stability = 0.1\n\t}\n%s}\n'
        dlc = 'has_dlc = "No Step Back"'
        self.assert_error({self.EFFECTS: block % (dlc, "")},
                          f"{self.EFFECTS}:2: has_dlc-Block ohne else-Fallback")
        self.assert_error({self.EFFECTS: block % (dlc, "\telse_if = { limit = { has_war = yes } }\n")},
                          "ohne else-Fallback")
        self.assert_clean({self.EFFECTS: block % (dlc, "\telse = { add_stability = 0.1 }\n")})
        self.assert_clean({self.EFFECTS: block % ("NOT = { %s }" % dlc, "")})

    def test_copy_of_vanilla_needs_no_fallback(self):
        text = """
technologies = {
	marines = {
		on_research_complete = {
			if = {
				limit = { has_dlc = "La Resistance" }
				add_political_power = 5
			}
		}
	}
}
"""
        self.assert_clean({"common/technologies/infantry.txt": text})
        self.assert_error({"common/technologies/aot_x.txt": text}, "ohne else-Fallback")


class VanillaListTest(unittest.TestCase):
    def test_lists_name_their_version(self):
        for name in ("effects", "triggers", "modifiers", "scripted_effects", "scripted_triggers", "dlcs"):
            text = (ROOT / "tools" / "vanilla" / f"{name}.txt").read_text(encoding="utf-8")
            self.assertRegex(text, r"# Quelle: Hearts of Iron IV 1\.\d+")

    def test_generator(self):
        with tempfile.TemporaryDirectory() as tmp:
            game, out = Path(tmp) / "game", Path(tmp) / "out"
            files = {
                "launcher-settings.json": json.dumps({"rawVersion": "9.9.9"}),
                "documentation/effects_documentation.md":
                    "## Table of Content\n## Effects for scope any\n## do_it\n```\n## kein_effekt\n```\n",
                "documentation/triggers_documentation.md": "## is_it\n",
                "documentation/modifiers_documentation.md":
                    '## <span id="x"></span>unit_<Unit>_cost\n* **Modified types**: b, a\n## plain\n',
                "common/modifier_definitions/a.txt": "own = { value_type = number }\n",
                "common/scripted_effects/a.txt": "eff = { do_it = yes }\n",
                "common/scripted_triggers/a.txt": "trig = { is_it = yes }\n",
                "dlc/dlc001/dlc001.dlc": 'name = "Some DLC"\n',
            }
            for name, text in files.items():
                (game / name).parent.mkdir(parents=True, exist_ok=True)
                (game / name).write_text(text, encoding="utf-8")
            with mock.patch.object(build_vanilla_lists, "OUT", out), \
                    mock.patch.object(sys, "argv", ["x", str(game)]), mock.patch("builtins.print"):
                self.assertEqual(build_vanilla_lists.main(), 0)

            def entries(name: str) -> list[str]:
                lines = (out / f"{name}.txt").read_text(encoding="utf-8").splitlines()
                self.assertIn("# Quelle: Hearts of Iron IV 9.9.9", lines)
                return [line for line in lines if not line.startswith("#")]

            self.assertEqual(entries("effects"), ["do_it"])
            self.assertEqual(entries("modifiers"), ["own", "plain", "unit_<Unit>_cost: a b"])
            self.assertEqual(entries("scripted_effects"), ["eff"])
            self.assertEqual(entries("dlcs"), ["Some DLC"])


if __name__ == "__main__":
    unittest.main()
