import importlib.machinery
import importlib.util
import json
import tempfile
import zipfile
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

    def test_theme_script_permission_is_strict_and_scoped(self):
        folder = Path(self.temp.name)
        script = folder / "install.sh"
        script.write_text("#!/usr/bin/env bash\nexit 0\n")
        script.chmod(0o755)
        config = folder / "settings.json"
        with patch.object(flamenco, "CONFIG_DIR", folder):
            for value in (None, False, "true", 1):
                config.write_text(json.dumps({"security": {"allowThemeScripts": value}}))
                with self.assertRaises(SystemExit):
                    flamenco.check_theme_scripts(folder, "gtk")
            config.write_text('{"security":{"allowThemeScripts":true}}')
            for kind in ("icons", "cursors", "gtk"):
                self.assertIn("install.sh", flamenco.check_theme_scripts(folder, kind))
                self.assertEqual(script.stat().st_mode & 0o111, 0)
            for kind in ("wallpapers", "colors", "fonts", "plymouth"):
                with self.assertRaises(SystemExit):
                    flamenco.check_theme_scripts(folder, kind)
            for payload in (b"#!/usr/bin/python\n", b"binary\0data"):
                script.write_bytes(payload)
                with self.assertRaises(SystemExit):
                    flamenco.check_theme_scripts(folder, "icons")

    def test_theme_commit_rechecks_scripts_and_permission(self):
        root = Path(self.temp.name)
        config = root / "settings.json"
        enabled = '{"security":{"allowThemeScripts":true}}'
        config.write_text(enabled)
        original = "#!/bin/sh\nexit 0\n"

        def download(url, path):
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("Sample/index.theme", "[Icon Theme]\nDirectories=icons\n")
                archive.writestr("Sample/install.sh", original)
            return "theme.zip"

        with patch.multiple(flamenco, CONFIG_DIR=root, XDG_CACHE=root,
                            PENDING_DOWNLOADS=root / "pending", GET_MANIFEST=root / "manifest.json"), \
                patch.object(flamenco, "get_dirs", return_value={"icons": root / "installed"}), \
                patch.object(flamenco, "live_fetch_json", return_value={"data": [{"name": "Sample"}]}), \
                patch.object(flamenco, "get_files", return_value=[{"n": 1, "url": "", "md5": "", "name": "theme.zip"}]), \
                patch.object(flamenco, "get_download", side_effect=download), \
                patch.object(flamenco, "antivirus_scan") as scan:
            result = flamenco.get_prepare("icons", "123", 1)
            self.assertEqual(result["scriptCount"], 1)
            token = result["token"]
            stage, _ = flamenco.pending_download_get(token)
            script = stage / "Sample/install.sh"
            config.write_text("{}")
            with self.assertRaises(SystemExit):
                flamenco.get_commit(token)
            config.write_text(enabled)
            script.write_text(original + "# changed")
            with self.assertRaises(SystemExit):
                flamenco.get_commit(token)
            self.assertFalse((root / "installed").exists())
            script.write_text(original)
            self.assertTrue(flamenco.get_commit(token)["installed"])
            self.assertEqual(scan.call_count, 3)
            self.assertEqual((root / "installed/Sample/install.sh").stat().st_mode & 0o111, 0)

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
