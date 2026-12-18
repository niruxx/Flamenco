import importlib.machinery
import importlib.util
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader("flamenco_cli", str(ROOT / "bin/flamenco"))
spec = importlib.util.spec_from_loader(loader.name, loader)
flamenco = importlib.util.module_from_spec(spec)
loader.exec_module(flamenco)


class ThemeIOTests(unittest.TestCase):
    def test_reapply_preserves_files_and_first_backup(self):
        with tempfile.TemporaryDirectory() as tmp, \
                patch.object(flamenco, "BACKUP_DIR", Path(tmp) / "backups"), \
                patch.object(flamenco, "MANIFEST", Path(tmp) / "manifest.json"):
            path = Path(tmp) / "theme.conf"
            path.write_text("original")
            manifest = flamenco.load_manifest()
            flamenco.write(path, "violet", manifest)
            flamenco.save_manifest(manifest)
            for file in (path, flamenco.MANIFEST):
                os.utime(file, (1000, 1000))

            flamenco.write(path, "violet", manifest)
            flamenco.save_manifest(manifest)
            self.assertEqual(path.stat().st_mtime, 1000)
            self.assertEqual(flamenco.MANIFEST.stat().st_mtime, 1000)
            self.assertEqual(manifest["files"], [str(path)])

            flamenco.write(path, "indigo", manifest)
            self.assertEqual(path.read_text(), "indigo")
            self.assertEqual(Path(manifest["backups"][str(path)]).read_text(), "original")

    def test_existing_matching_file_still_gets_tracked(self):
        with tempfile.TemporaryDirectory() as tmp, \
                patch.object(flamenco, "BACKUP_DIR", Path(tmp) / "backups"):
            path = Path(tmp) / "palette"
            path.write_text("rosé")
            manifest = {"files": [], "backups": {}}
            flamenco.write(path, "rosé", manifest)
            self.assertIn(str(path), manifest["files"])
            self.assertTrue(Path(manifest["backups"][str(path)]).exists())
