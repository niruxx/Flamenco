import importlib.machinery
import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader("flamenco_cli", str(ROOT / "bin/flamenco"))
spec = importlib.util.spec_from_loader(loader.name, loader)
flamenco = importlib.util.module_from_spec(spec)
loader.exec_module(flamenco)


class SuperKeyTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "config.kdl"
        self.original = 'binds {\n    Mod+F { maximize-column; }\n}\n'
        self.path.write_text(self.original)
        self.enterContext(patch.object(flamenco, "NIRI_CONFIG", self.path))
        self.enterContext(patch.object(flamenco, "BACKUP_DIR", Path(temp.name)))
        self.enterContext(patch.object(flamenco, "compositor", return_value="niri"))
        self.enterContext(patch.object(flamenco, "niri_reload"))
        self.enterContext(patch.object(flamenco.shutil, "which", return_value="niri"))

    @patch.object(flamenco, "niri_validate", return_value=True)
    def test_native_binding_round_trip(self, validate):
        for _ in range(2):
            self.assertEqual(flamenco.cmd_super_watch(["--configure"]), 0)
        text = self.path.read_text()
        self.assertEqual(text.count(flamenco.SUPER_BIND), 1)
        self.assertIn(flamenco.SUPER_BIND, flamenco.apply_shortcuts(text, flamenco.DEFAULT_SHORTCUTS))
        self.assertEqual(flamenco.cmd_super_watch(["--disable"]), 0)
        self.assertEqual(self.path.read_text(), self.original)

    @patch.object(flamenco, "niri_validate", return_value=False)
    def test_no_release_support(self, validate):
        self.assertEqual(flamenco.cmd_super_watch(["--configure"]), 2)
        self.assertEqual(self.path.read_text(), self.original)

    def test_tap_and_chords(self):
        for meta in (125, 126):
            for other in (None, 33, 57, flamenco.BTN_LEFT):
                tap = flamenco.SuperTap()
                self.assertFalse(tap.feed(0, flamenco.EV_KEY, meta, 1))
                if other:
                    tap.feed(0.1, flamenco.EV_KEY, other, 1)
                    tap.feed(0.2, flamenco.EV_KEY, other, 0)
                self.assertEqual(tap.feed(0.3, flamenco.EV_KEY, meta, 0), other is None)


class WorkspaceScrollTests(unittest.TestCase):
    def test_upgrade_managed_layout_once(self):
        for lua in (True, False):
            with self.subTest(lua=lua), tempfile.TemporaryDirectory() as tmp, \
                    patch.object(flamenco, "hypr_lua", return_value=lua), \
                    patch.object(flamenco, "HYPR_LUA_DIR", Path(tmp)), \
                    patch.object(flamenco, "HYPR_LAYOUT", Path(tmp) / "layout.conf"), \
                    patch.object(flamenco, "CONFIG_DIR", Path(tmp)), \
                    patch.object(flamenco, "hypr_ensure_layout_loaded"), \
                    patch.object(flamenco, "hypr_reload") as reload:
                path = Path(tmp) / ("layout.lua" if lua else "layout.conf")
                prefix = "--" if lua else "#"
                path.write_text(f"{prefix} {flamenco.MARKER}: managed\n"
                                f'{prefix} flamenco-json: {{"windows": {{"gaps": 12}}}}\n'
                                f"{prefix} existing workspace rules\n")
                (Path(tmp) / "settings.json").write_text('{"workspaces":{"modScrollInvert":true}}')
                flamenco.repair_workspace_scroll()
                flamenco.repair_workspace_scroll()
                text = path.read_text()
                self.assertIn("existing workspace rules", text)
                self.assertIn('"gaps": 12', text)
                self.assertRegex(text, "mouse_down.*e-1")
                self.assertRegex(text, "mouse_up.*e[+]1")
                reload.assert_called_once()

    def test_disabled_preference(self):
        for generate in (flamenco.lua_workspace_scroll_lines, flamenco.hypr_workspace_scroll_lines):
            self.assertFalse(any("e+1" in line for line in generate({"modScrollSwitch": False})))


class LockIndicatorTests(unittest.TestCase):
    def test_cached_paths_follow_changes_and_removed_keyboards(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = Path(tmp) / "first"
            second = Path(tmp) / "second"
            leds = {"caps": [first, second], "num": []}
            first.write_text("0")
            second.write_text("1")
            self.assertEqual(flamenco.lock_keys(leds), {"caps": True, "num": False})
            second.unlink()
            self.assertFalse(flamenco.lock_keys(leds)["caps"])
            first.write_text("1")
            self.assertTrue(flamenco.lock_keys(leds)["caps"])
