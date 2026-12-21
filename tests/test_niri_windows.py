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

    def test_recent_colors_preserve_custom_switcher(self):
        old = ('recent-windows {\n    debounce-ms 500\n'
               '    highlight { active-color "#000000"; padding 14; }\n'
               '    previews { max-height 420; }\n'
               '    binds { Mod+Tab { next-window; } }\n}\n')
        updated = flamenco.niri_recent_colors(old, "#112233", "#ff5533")
        self.assertIn('active-color "#112233"; padding 14;', updated)
        self.assertIn('urgent-color "#ff5533"', updated)
        self.assertIn('previews { max-height 420; }', updated)
        self.assertIn('Mod+Tab { next-window; }', updated)
        self.assertEqual(flamenco.niri_recent_colors(updated, "#112233", "#ff5533"), updated)

    def test_recent_colors_created_and_recolored(self):
        text = flamenco.niri_recent_colors("layout { gaps 8; }\n", "#112233", "#ff5533")
        updated = flamenco.niri_recent_colors(text, "#abcdef", "#aaaaaa")
        self.assertEqual(updated.count("recent-windows"), 1)
        self.assertIn('active-color "#abcdef"', updated)
        self.assertIn('urgent-color "#aaaaaa"', updated)
        self.assertNotIn("#112233", updated)
