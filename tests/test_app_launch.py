import importlib.machinery
import importlib.util
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch


ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader("flamenco_cli", str(ROOT / "bin/flamenco"))
spec = importlib.util.spec_from_loader(loader.name, loader)
flamenco = importlib.util.module_from_spec(spec)
loader.exec_module(flamenco)



class AppLaunchTests(unittest.TestCase):
    def test_flatpak_exports_without_profile_script(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(flamenco, "XDG_DATA", Path(tmp)), \
                patch.dict(os.environ, {"XDG_DATA_DIRS": "/custom/share"}):
            export = Path(tmp) / "flatpak/exports/share"
            entry = export / "applications/org.example.Editor.desktop"
            entry.parent.mkdir(parents=True)
            entry.write_text("[Desktop Entry]\nName=Editor\nMimeType=text/plain;\n")
            self.assertEqual(flamenco.find_desktop_entry("org.example.Editor"), entry)
            self.assertEqual(flamenco.launch_data_dirs()[0], "/custom/share")
            os.environ["XDG_DATA_DIRS"] = str(export)
            self.assertEqual(flamenco.launch_data_dirs().count(str(export)), 1)

    @patch.dict(os.environ, {"WAYLAND_DISPLAY": "wayland-2", "PRIVATE_KEY": "secret"}, clear=True)
    @patch.object(flamenco.subprocess, "run")
    def test_activation_fallback(self, run):
        run.side_effect = [FileNotFoundError(), Mock(returncode=0)]
        self.assertTrue(flamenco.sync_launch_environment())
        self.assertEqual(run.call_args.args[0], ["systemctl", "--user", "import-environment",
                                                "WAYLAND_DISPLAY", "XDG_DATA_DIRS"])

    @patch.object(flamenco, "sync_launch_environment", return_value=True)
    @patch.object(flamenco.subprocess, "run")
    def test_recovery_checks_open_uri_and_skips_inactive_helpers(self, run, sync):
        run.return_value.returncode = 3
        self.assertEqual(flamenco.cmd_portals(["restart"]), 0)
        commands = [c.args[0] for c in run.call_args_list]
        self.assertFalse(any("try-restart" in cmd for cmd in commands))
        self.assertIn(["systemctl", "--user", "restart", "xdg-desktop-portal.service"], commands)
        self.assertIn("org.freedesktop.portal.OpenURI", commands[-1])
