"""Selbsttest für check_mod.py: `python -m unittest discover tools/tests`."""
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHECK = ROOT / "tools" / "check_mod.py"


def run(path: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(CHECK), str(path)],
                          capture_output=True, text=True,
                          env={k: v for k, v in os.environ.items() if k != "GITHUB_ACTIONS"})


class CheckModTest(unittest.TestCase):
    def test_broken_fixture_fails(self):
        res = run(ROOT / "tools" / "tests" / "broken")
        self.assertEqual(res.returncode, 1)
        for needle in ["ohne Präfix", "doppelt", "BOM", "nie geschlossen",
                       "_l_<sprache>.yml", "fehlt in english"]:
            self.assertIn(needle, res.stdout)


if __name__ == "__main__":
    unittest.main()
