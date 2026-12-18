import importlib.machinery
import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader("flamenco_cli", str(ROOT / "bin/flamenco"))
spec = importlib.util.spec_from_loader(loader.name, loader)
flamenco = importlib.util.module_from_spec(spec)
loader.exec_module(flamenco)


class NiriWindowTests(unittest.TestCase):
    @patch.object(flamenco, "niri_25_11_or_newer", return_value=True)
    def test_startup_gaps_and_edges(self, version):
        text = flamenco.build_niri_config("")
        self.assertNotIn("prefer-no-csd", text)
        override = 'window-rule { match app-id="game"; open-maximized-to-edges true; }'
        text += "\nprefer-no-csd\n" + override + "\n"
        for _ in range(2):
            text = flamenco.niri_windows_apply(text, {})
        self.assertNotIn("prefer-no-csd", text)
        self.assertEqual(text.count("open-maximized-to-edges false"), 1)
        self.assertLess(text.index("open-maximized-to-edges false"), text.index(override))
        self.assertNotIn("open-fullscreen false", text)

    @patch.object(flamenco, "niri_25_11_or_newer", return_value=False)
    def test_older_niri_and_explicit_decoration_preference(self, version):
        text = flamenco.niri_windows_apply("", {"preferNoCsd": True})
        self.assertIn("prefer-no-csd", text)
        self.assertNotIn("open-maximized-to-edges", text)
