import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from vanilla_refs import dangling  # noqa: E402


class VanillaRefsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.game, self.mod = Path(tmp.name, "game"), Path(tmp.name, "mod")
        self.add(self.mod, "descriptor.mod", 'replace_path="common/gone"\n')
        self.add(self.game, "common/national_focus/a.txt",
                 "focus_tree = { id = a_tree focus = { id = a_focus } }")
        self.add(self.game, "common/decisions/a.txt", "cat = { a_decision = { cost = 5 } }")
        self.add(self.game, "events/a.txt",
                 "country_event = { id = a.1 option = { name = x country_event = { id = a.2 } } }")

    def add(self, base, rel, text):
        path = base / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def refs(self):
        return {rel: [(k, n) for k, n, _ in refs]
                for rel, refs in dangling(self.game, self.mod).items()}

    def test_reports_only_missing_ids(self):
        self.add(self.game, "common/ideas/a.txt",
                 "x = { has_completed_focus = a_focus has_decision = a_decision"
                 " load_focus_tree = a_tree activate_targeted_decision = { target = B decision = b }"
                 " random_events = { 100 = 0 50 = b.1 } country_event = a.1 }")
        self.assertEqual(self.refs(), {
            "common/ideas/a.txt": [("decision", "b"), ("event", "b.1")],
            "events/a.txt": [("event", "a.2")]})

    def test_mod_file_and_replace_path_remove_vanilla(self):
        self.add(self.mod, "events/a.txt", "# off")
        self.add(self.mod, "common/national_focus/a.txt", "# off")
        self.add(self.game, "common/gone/a.txt", "x = { country_event = z.9 }")
        self.add(self.game, "common/ideas/a.txt", "x = { has_completed_focus = a_focus }")
        self.assertEqual(self.refs(), {"common/ideas/a.txt": [("focus", "a_focus")]})


if __name__ == "__main__":
    unittest.main()
