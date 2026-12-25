"""Prüft das Tuning der ODM-Ausrüstung (#19): Ideen, Effekte und Fenster müssen zusammenpassen."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from pdx_script import parse  # noqa: E402

SLIDERS = {
    "blades": {"soft_attack"},
    "nape": {"hard_attack", "ap_attack"},
    "gas": {"breakthrough"},
    "formation": {"defense"},
}
BONUS = {1: -0.25, 3: 0.1, 4: 0.2, 5: 0.3}


def load(path):
    return parse((ROOT / path).read_text(encoding="utf-8-sig"))


def children(node):
    return {n.key: n for n in node.value}


def walk(nodes):
    for node in nodes:
        yield node
        if node.is_block:
            yield from walk(node.value)


class TuningTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ideas = children(children(load("common/ideas/aot_tuning_ideas.txt")[0])["hidden_ideas"])
        cls.effects = {n.key: n for n in load("common/scripted_effects/aot_tuning_effects.txt")}

    def test_ideas_have_the_right_bonus(self):
        self.assertEqual(len(self.ideas), 16)
        for slider, stats in SLIDERS.items():
            for step, bonus in BONUS.items():
                with self.subTest(slider=slider, step=step):
                    idea = children(self.ideas[f"aot_tune_{slider}_{step}_idea"])
                    values = children(children(idea["equipment_bonus"])["aot_odm_equipment"])
                    self.assertEqual(values.pop("instant").value, "yes")
                    self.assertEqual({k: float(v.value) for k, v in values.items()},
                                     dict.fromkeys(stats, bonus))

    def test_apply_sets_the_idea_of_the_step(self):
        for slider in SLIDERS:
            with self.subTest(slider=slider):
                added = {}
                for node in self.effects[f"aot_apply_tune_{slider}"].value:
                    if node.key in ("if", "else_if"):
                        branch = children(node)
                        check = children(branch["limit"])["check_variable"].value[0]
                        self.assertEqual(check.key, f"aot_tune_{slider}")
                        added[int(check.value)] = branch["add_ideas"].value
                self.assertEqual(added, {s: f"aot_tune_{slider}_{s}_idea" for s in BONUS})

    def test_window_has_every_element_of_the_script(self):
        names = {n.value.strip('"') for n in walk(load("interface/aot_tuning.gui")) if n.key == "name"}
        for gui in load("common/scripted_guis/aot_tuning_scripted_gui.txt")[0].value:
            fields = children(gui)
            self.assertIn(fields["window_name"].value.strip('"'), names)
            for node in fields["effects"].value:
                self.assertIn(node.key.removesuffix("_click"), names)
            for key, suffix in (("triggers", "_click_enabled"), ("properties", "")):
                for node in fields[key].value if key in fields else ():
                    self.assertIn(node.key.removesuffix(suffix), names)


if __name__ == "__main__":
    unittest.main()
