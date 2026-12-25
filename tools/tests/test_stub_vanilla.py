import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from stub_vanilla import KEEP, MARKER, ROOT, is_stub, sync  # noqa: E402

FOLDER = "common/decisions"
KEPT = {FOLDER: {"_generic.txt"}}


class StubVanillaTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.game, self.mod = Path(tmp.name, "game"), Path(tmp.name, "mod")
        for name in ("_generic.txt", "GER.txt", "FRA.txt"):
            self.add(self.game, name, "vanilla")

    def add(self, base, name, text):
        path = base / FOLDER / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def names(self):
        return {p.name for p in (self.mod / FOLDER).glob("*.txt")}

    def test_writes_stubs_except_kept_files(self):
        sync(self.game, self.mod, True, KEPT)
        self.assertEqual(self.names(), {"GER.txt", "FRA.txt"})
        self.assertTrue(is_stub(self.mod / FOLDER / "GER.txt"))
        self.assertEqual(sync(self.game, self.mod, False, KEPT), [])

    def test_check_reports_without_writing(self):
        self.assertEqual(len(sync(self.game, self.mod, False, KEPT)), 2)
        self.assertFalse(self.mod.exists())

    def test_own_files_survive_and_stale_stubs_go(self):
        self.add(self.mod, "aot_titans.txt", "own")
        self.add(self.mod, "FRA.txt", "own override")
        self.add(self.mod, "OLD.txt", MARKER)
        sync(self.game, self.mod, True, KEPT)
        self.assertEqual(self.names(), {"aot_titans.txt", "FRA.txt", "GER.txt"})
        self.assertEqual((self.mod / FOLDER / "FRA.txt").read_text(), "own override")

    def test_reports_kept_file_missing_in_game(self):
        changes = sync(self.game, self.mod, False, {FOLDER: {"gone.txt"}})
        self.assertTrue(any("gone.txt" in c for c in changes))

    def test_repo_does_not_stub_kept_files(self):
        for folder, kept in KEEP.items():
            for name in kept:
                path = ROOT / folder / name
                self.assertFalse(path.exists() and is_stub(path), path)


if __name__ == "__main__":
    unittest.main()
