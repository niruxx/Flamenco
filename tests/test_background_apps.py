import importlib.machinery
import importlib.util
import json
import shutil
import signal
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader("flamenco_cli", str(ROOT / "bin/flamenco"))
spec = importlib.util.spec_from_loader(loader.name, loader)
cli = importlib.util.module_from_spec(spec)
loader.exec_module(cli)


class BackgroundAppsTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        exe = root / "sample"
        shutil.copy(shutil.which("sleep"), exe)
        (root / "applications").mkdir()
        (root / "applications/org.example.Sample.desktop").write_text(
            f"[Desktop Entry]\nType=Application\nName=Sample\nExec={exe}\nStartupWMClass=SampleClient\n")
        self.app = subprocess.Popen([exe, "30"])
        self.addCleanup(self.app.wait)
        self.addCleanup(self.app.terminate)
        self.enterContext(patch.object(cli, "data_dirs", return_value=[root]))
        self.enterContext(patch.object(cli.shutil, "which", side_effect=lambda cmd: None if cmd == "flatpak" else cmd))

    def test_window_and_stale_row_protection(self):
        row, = cli.background_apps([])
        self.assertEqual(row["pid"], self.app.pid)
        for window in ({"pid": self.app.pid}, {"app_id": "sampleclient"}, {"app_id": row["app"]}):
            self.assertEqual(cli.background_apps([window]), [])
            self.assertNotEqual(cli.cmd_background_apps([json.dumps([window]), row["token"]]), 0)
        self.assertNotEqual(cli.cmd_background_apps(["[]", row["token"] + "old"]), 0)
        self.assertIsNone(self.app.poll())
        self.assertEqual(cli.cmd_background_apps(["[]", row["token"]]), 0)
        self.assertEqual(self.app.wait(timeout=2), -signal.SIGTERM)

    def test_flatpak_targets_instance(self):
        listing = f"12345 org.example.Sandbox {self.app.pid}\n"
        with patch.object(cli.shutil, "which", return_value="flatpak"), \
                patch.object(cli.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, stdout=listing)), \
                patch.object(cli.subprocess, "call", return_value=0) as stop:
            row, = cli.background_apps([])
            self.assertEqual(cli.cmd_background_apps(["[]", row["token"]]), 0)
            stop.assert_called_once_with(["flatpak", "kill", "12345"])
