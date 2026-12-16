import importlib.machinery
import importlib.util
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader("flamenco_cli", str(ROOT / "bin/flamenco"))
spec = importlib.util.spec_from_loader(loader.name, loader)
flamenco = importlib.util.module_from_spec(spec)
loader.exec_module(flamenco)


class DownloadSecurityTests(unittest.TestCase):
    def setUp(self):
        self.ready = {
            "scanner": True, "sandbox": True, "databaseCount": 1, "databaseCurrent": True,
            "version": "ClamAV 1.4",
        }
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.target = Path(self.temp.name) / "asset"
        self.target.write_text("test data")

    @patch.object(flamenco, "antivirus_status")
    @patch.object(flamenco.shutil, "which", side_effect=lambda name: f"/usr/bin/{name}")
    @patch.object(flamenco.subprocess, "run")
    def test_clean_asset_is_scanned_offline_in_bubblewrap(self, run, _which, status):
        status.return_value = self.ready
        run.return_value = SimpleNamespace(returncode=0, stdout="", stderr="")

        flamenco.antivirus_scan(self.target)

        command = run.call_args.args[0]
        self.assertEqual(command[0], "/usr/bin/bwrap")
        self.assertIn("--unshare-all", command)
        self.assertIn("--ro-bind", command)
        self.assertIn("/usr/bin/clamscan", command)
        self.assertIn(str(self.target), command)

    @patch.object(flamenco, "antivirus_status")
    @patch.object(flamenco.shutil, "which", side_effect=lambda name: f"/usr/bin/{name}")
    @patch.object(flamenco.subprocess, "run")
    def test_infected_asset_is_blocked(self, run, _which, status):
        status.return_value = self.ready
        run.return_value = SimpleNamespace(returncode=1, stdout="asset: FOUND", stderr="")

        with self.assertRaises(SystemExit):
            flamenco.antivirus_scan(self.target)

    @patch.object(flamenco, "antivirus_status")
    @patch.object(flamenco.subprocess, "run")
    def test_missing_definitions_fail_closed(self, run, status):
        status.return_value = {**self.ready, "databaseCount": 0, "databaseCurrent": False}

        with self.assertRaises(SystemExit):
            flamenco.antivirus_scan(self.target)
        run.assert_not_called()

    def test_missing_prerequisites_and_stale_definitions_fail_closed(self):
        for overrides in (
            {"scanner": False},
            {"sandbox": False},
            {"databaseCurrent": False},
        ):
            with self.subTest(overrides=overrides):
                with patch.object(flamenco, "antivirus_status", return_value={**self.ready, **overrides}), \
                     patch.object(flamenco.subprocess, "run") as run:
                    with self.assertRaises(SystemExit):
                        flamenco.antivirus_scan(self.target)
                    run.assert_not_called()

    def test_shell_installer_scripts_are_rejected(self):
        script = Path(self.temp.name) / "install.sh"
        script.write_text("#!/bin/sh\necho unsafe\n")

        with self.assertRaises(SystemExit):
            flamenco.reject_install_scripts(Path(self.temp.name))

    def test_download_confirmation_is_single_use(self):
        with tempfile.TemporaryDirectory() as pending:
            with patch.object(flamenco, "PENDING_DOWNLOADS", Path(pending)):
                source = Path(self.temp.name) / "prepared"
                source.mkdir()
                (source / "asset").write_text("scanned")
                result = flamenco.pending_download_create("test", "asset", source, {})

                data, metadata = flamenco.pending_download_get(result["token"], "test")
                self.assertEqual(data.joinpath("asset").read_text(), "scanned")
                self.assertEqual(metadata["label"], "asset")
                flamenco.pending_download_discard(result["token"])
                with self.assertRaises(SystemExit):
                    flamenco.pending_download_get(result["token"], "test")

    def test_legacy_direct_install_is_disabled(self):
        with self.assertRaises(SystemExit):
            flamenco.cmd_get(["install", "fonts", "roboto"])
        with self.assertRaises(SystemExit):
            flamenco.cmd_plymouth(["get", "123"])

    def test_plugin_commands_are_disabled(self):
        with self.assertRaises(SystemExit):
            flamenco.main(["plugins", "list"])
        with self.assertRaises(SystemExit):
            flamenco.main(["compat", "catalog", "noctalia"])
        with self.assertRaises(SystemExit):
            flamenco.compat_catalog("noctalia")
        with self.assertRaises(SystemExit):
            flamenco.compat_install("https://example.com/plugin.git")


if __name__ == "__main__":
    unittest.main()
