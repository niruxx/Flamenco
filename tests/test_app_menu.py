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


class AppMenuTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        user, system = root / "user", root / "system"
        for mock in (patch.object(flamenco, "XDG_DATA", user),
                     patch.object(flamenco, "data_dirs", return_value=[user, system])):
            mock.start()
            self.addCleanup(mock.stop)
        self.local = user / "applications"
        self.original = system / "applications/demo.desktop"
        self.original.parent.mkdir(parents=True)
        self.contents = ("[Desktop Entry]\nType=Application\nName=Demo\nName[fr]=Démo\n"
                         "Exec=demo %U\nTryExec=demo\nDBusActivatable=true\nMimeType=text/plain;\n"
                         "Actions=More;\n\n[Desktop Action More]\nName=More\nExec=demo --more\n")
        self.original.write_text(self.contents)
        self.draft = flamenco.menu_entries(flamenco.menu_sources())[0]

    def test_override_and_restore(self):
        self.draft.update(command="other --open %U", hidden=True, terminal=True)
        fid = flamenco.menu_save(flamenco.menu_sources(), self.draft)
        e = flamenco.read_desktop(self.local / fid)
        self.assertEqual(e["Exec"], "other --open %U")
        self.assertEqual(e["DBusActivatable"], "false")
        self.assertNotIn("TryExec", e)
        self.assertIn("Name[fr]", e)
        self.assertEqual(e["Terminal"], "true")
        self.assertEqual(e["NoDisplay"], "true")
        self.assertIn("Exec=demo --more", (self.local / fid).read_text())
        with patch("builtins.print"):
            self.assertEqual(flamenco.cmd_app_menu(["remove", fid]), 0)
            self.assertEqual(flamenco.cmd_app_menu(["remove", fid]), 1)
        self.assertFalse((self.local / fid).exists())
        self.assertEqual(self.original.read_text(), self.contents)

    def test_duplicate_and_new(self):
        self.draft.update(name="Second", duplicate=True)
        for expected in ("flamenco-second.desktop", "flamenco-second-2.desktop"):
            fid = flamenco.menu_save(flamenco.menu_sources(), self.draft)
            self.assertEqual(fid, expected)
            e = flamenco.read_desktop(self.local / fid)
            self.assertNotIn("Name[fr]", e)
            self.assertNotIn("MimeType", e)
        self.draft.update(id="", duplicate=False, command="echo hello")
        fid = flamenco.menu_save(flamenco.menu_sources(), self.draft)
        self.assertEqual(flamenco.read_desktop(self.local / fid)["Exec"], "echo hello")
        self.assertEqual(self.original.read_text(), self.contents)

    def test_reject_invalid_edits(self):
        with self.assertRaises(KeyError):
            flamenco.menu_save({}, dict(self.draft, id="../demo.desktop"))
        with self.assertRaises(ValueError):
            flamenco.menu_save(flamenco.menu_sources(), dict(self.draft, name="Demo\nHidden=true"))
