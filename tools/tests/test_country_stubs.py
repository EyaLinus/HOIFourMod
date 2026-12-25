"""Tests für tools/build_country_stubs.py und die erzeugten Dateien."""
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import build_country_stubs as stubs  # noqa: E402


class CountryStubsTest(unittest.TestCase):
    def test_find_capital(self):
        self.assertEqual(stubs.find_capital("oob = 1\ncapital = 64\n"), "64")
        prc = "if = {\n\tset_capital = { state = 622 }\n}\n"
        self.assertEqual(stubs.find_capital(prc), "622")
        self.assertIsNone(stubs.find_capital("set_stability = 1\n"))

    def test_dynamic_tags_are_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp, "common/country_tags")
            folder.mkdir(parents=True)
            (folder / "00.txt").write_text('GER = "countries/Germany.txt" # x\n#OLD = "x"\n')
            (folder / "zz.txt").write_text('dynamic_tags = yes\nD01 = "countries/x.txt"\n')
            self.assertEqual(stubs.vanilla_tags(Path(tmp)), ["GER"])

    def test_every_country_file_has_a_capital(self):
        files = list((ROOT / "history/countries").glob("*.txt"))
        tags = [p.name[:3] for p in files]
        self.assertEqual(len(tags), len(set(tags)), "Tag mit zwei Dateien")
        self.assertGreater(len(tags), 360)
        for path in files:
            with self.subTest(path.name):
                self.assertRegex(path.read_text(encoding="utf-8"), re.compile(r"^capital = \d+", re.M))


if __name__ == "__main__":
    unittest.main()
