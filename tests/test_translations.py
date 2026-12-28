"""The Spanish catalog covers every phrase the shell can translate."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "shell"
FILES = [f for f in ROOT.rglob("*.qml") if f.name != "I18n.qml"]   # its own comment shows the syntax
WRAPPED = re.compile(r'I18n\.tr\("((?:[^"\\]|\\.)*)"\)')


class TranslationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.es = json.loads((ROOT / "assets/i18n/es.json").read_text())
        cls.used = {json.loads(f'"{m.group(1)}"') for f in FILES for m in WRAPPED.finditer(f.read_text())}

    def test_spanish_is_complete(self):
        self.assertEqual(sorted(k for k in self.used if not self.es.get(k)), [])

    def test_placeholders_survive(self):
        for key in self.used:
            self.assertEqual(sorted(re.findall(r"%\d", key)), sorted(re.findall(r"%\d", self.es[key])), key)

    def test_key_names_are_not_translated(self):
        """A settings key built as `name + I18n.tr("Action")` would change with the language."""
        for f in FILES:
            self.assertIsNone(re.search(r'\bkey: [^,;{}\n]*I18n\.tr|\[[^\]\[,\n]*\+ I18n\.tr\([^)]*\)\]', f.read_text()), f)


if __name__ == "__main__":
    unittest.main()
