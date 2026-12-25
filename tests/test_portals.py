import importlib.machinery
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from uuid import uuid4


ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader("flamenco_cli", str(ROOT / "bin/flamenco"))
spec = importlib.util.spec_from_loader(loader.name, loader)
flamenco = importlib.util.module_from_spec(spec)
loader.exec_module(flamenco)


class ScreenSharingTests(unittest.TestCase):
    def setUp(self):
        self.entries = {str(uuid4()): {owner: ["yes"]}
                        for owner in ("Steam", "Steam", "Other", "")}
        self.entries["unrelated"] = {"Steam": ["yes"]}
        self.enterContext(patch.object(flamenco, "screencast_store", self.store))

    def store(self, method, token=None):
        if method == "List":
            return list(self.entries)
        if method == "Lookup":
            return self.entries[token]
        self.assertEqual(method, "Delete")
        del self.entries[token]

    def test_list_groups_choices_without_exposing_tokens(self):
        with patch("builtins.print") as output:
            flamenco.cmd_portals(["shares"])
            output.assert_called_once_with('["", "Other", "Steam"]')

    def test_revoke_only_selected_app(self):
        flamenco.cmd_portals(["revoke-share", "Steam"])
        self.assertEqual(set(flamenco.saved_screencasts()), {"Other", ""})
        self.assertIn("unrelated", self.entries)

    def test_empty_id_does_not_revoke_every_app(self):
        flamenco.cmd_portals(["revoke-share", ""])
        self.assertEqual(set(flamenco.saved_screencasts()), {"Other", "Steam"})


class PortalChoiceTests(unittest.TestCase):
    PACKAGED = "[preferred]\ndefault=umbriel;gtk\norg.freedesktop.impl.portal.FileChooser=luciole;gtk\n"

    def use(self, name, *installed):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name)
        self.conf = self.tmp / f"config/{name}-portals.conf"
        for attr, value in (("PORTAL_CONF", self.conf), ("BACKUP_DIR", self.tmp / "backup"),
                            ("NIRI_CONFIG", self.tmp / "config.kdl"), ("XDG_CONFIG", self.tmp)):
            self.enterContext(patch.object(flamenco, attr, value))
        self.enterContext(patch.object(flamenco, "compositor", return_value=name))
        self.enterContext(patch.object(flamenco, "data_dirs", return_value=[self.tmp / "share"]))
        self.enterContext(patch.object(flamenco, "installed_portals", return_value=[{"name": n} for n in installed]))
        self.restart = self.enterContext(patch.object(flamenco, "portals_restart", return_value=True))

    def apply(self, **spec):
        with patch("builtins.print"):
            return flamenco.cmd_portals(["apply", "--json", json.dumps(spec)])

    def test_umbriel_shares_screens_and_kde_picks_files(self):
        self.use("umbriel", "umbriel", "gtk", "kde")
        self.apply(default="gtk", ScreenCast="umbriel", FileChooser="kde")
        conf = flamenco.read_portal_conf(self.conf)
        self.assertEqual(conf, {"default": "gtk", "ScreenCast": "umbriel", "Screenshot": "umbriel", "FileChooser": "kde",
                                "GlobalShortcuts": "umbriel", "InputCapture": "umbriel"})
        self.restart.assert_called_once_with(conf)
        with patch("sys.stderr"), self.assertRaises(SystemExit):
            self.apply(ScreenCast="kde")

    def test_niri_has_no_kde_picker(self):
        self.use("niri", "gnome", "gtk", "kde")
        with patch("sys.stderr"), self.assertRaises(SystemExit):
            self.apply(FileChooser="kde")
        self.assertFalse(self.conf.exists())
        # chosen in an older version
        self.conf.parent.mkdir()
        self.conf.write_text("[preferred]\ndefault=gtk\norg.freedesktop.impl.portal.FileChooser=kde\n")
        self.apply(default="gtk")
        self.assertNotIn("kde", self.conf.read_text())

    def test_packaged_umbriel_config(self):
        self.use("umbriel", "umbriel", "gtk")
        packaged = self.tmp / "share/xdg-desktop-portal/umbriel-portals.conf"
        packaged.parent.mkdir(parents=True)
        packaged.write_text(self.PACKAGED)
        current = flamenco.effective_portals()
        self.assertEqual((current["ScreenCast"], current["FileChooser"]), ("umbriel", "gtk"))

    def test_gtk_apps_setting_goes_to_umbriel(self):
        self.use("umbriel", "umbriel", "gtk")
        flamenco.NIRI_CONFIG.write_text("// niri\n")
        wm = flamenco.Umbriel()
        wm.dir.mkdir()
        wm.config.write_text(wm.include)
        with patch.object(flamenco.Umbriel, "validate", return_value=""), patch.object(flamenco.Umbriel, "reload"):
            self.apply(gtkUsePortal=True)
            self.assertIn('GTK_USE_PORTAL = "1"', wm.file.read_text())
            self.apply(gtkUsePortal=False)
        self.assertNotIn("GTK_USE_PORTAL", wm.file.read_text())
        self.assertEqual(flamenco.NIRI_CONFIG.read_text(), "// niri\n")

    def test_restart_covers_umbriel(self):
        run = self.enterContext(patch.object(flamenco.subprocess, "run"))
        run.return_value.returncode = 0
        self.enterContext(patch.object(flamenco, "sync_launch_environment"))
        self.enterContext(patch.object(flamenco.shutil, "which", return_value="/bin/x"))
        self.assertTrue(flamenco.portals_restart({"ScreenCast": "umbriel", "FileChooser": "kde"}))
        calls = [c.args[0][2:] for c in run.call_args_list]
        self.assertIn(["restart", "xdg-desktop-portal-umbriel.service"], calls)
        self.assertIn(["restart", "plasma-xdg-desktop-portal-kde.service"], calls)
        self.assertIn(["stop", "xdg-desktop-portal-gnome.service"], calls)
