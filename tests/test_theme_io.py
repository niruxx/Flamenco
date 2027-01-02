import importlib.machinery
import importlib.util
import json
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


class ColorModeTests(unittest.TestCase):
    COLORS = {k: "#202020" for k in ("bg", "surface", "surfaceHigh", "surfaceHighest", "border", "text", "textDim",
                                     "accent", "onAccent")}

    def test_theme_variants(self):
        installed = ["breeze", "breeze-dark", "Papirus", "Papirus-Dark", "Papirus-Light", "KvArc", "KvArcDark",
                     "WhiteSur-dark-solid", "WhiteSur-solid", "Arc", "Arc-Darker", "Adwaita"]
        for name, dark, light in (("breeze", "breeze-dark", "breeze"), ("breeze-dark", "breeze-dark", "breeze"),
                                  ("Papirus", "Papirus-Dark", "Papirus"), ("Papirus-Dark", "Papirus-Dark", "Papirus-Light"),
                                  ("KvArc", "KvArcDark", "KvArc"), ("WhiteSur-solid", "WhiteSur-dark-solid", "WhiteSur-solid"),
                                  ("Arc", "Arc", "Arc"), ("Adwaita", "Adwaita", "Adwaita"), ("Gone-dark", "Gone-dark", "Gone-dark")):
            with self.subTest(name):
                self.assertEqual(flamenco.theme_for_mode(name, True, installed), dark)
                self.assertEqual(flamenco.theme_for_mode(name, False, installed), light)

    def test_bundled_icons_work_alone_and_keep_the_saved_choice(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.enterContext(patch.object(flamenco, "HOME", Path(tmp)))
            self.enterContext(patch.object(flamenco, "data_dirs", return_value=[ROOT / "data"]))
            material = "Flamenco-Material"
            self.assertEqual([t["value"] for t in flamenco.icon_and_cursor_themes()[0]], [material])
            self.assertEqual(flamenco.icon_theme_chain(material), [ROOT / "data/icons" / material])
            for options, expected in [({}, material), ({"iconTheme": ""}, ""),
                                      ({"iconTheme": "Adwaita"}, material), ({"iconTheme": "Custom"}, material)]:
                saved = options.copy()
                spec = flamenco.Spec({"colors": self.COLORS, "options": options})
                flamenco.match_mode(spec)
                self.assertEqual(spec.o["iconTheme"], expected)
                self.assertEqual(options, saved)

            # User-installed packs remain selectable without becoming implicit parents.
            for name in ("Adwaita", "Custom"):
                theme = Path(tmp) / ".icons" / name
                theme.mkdir(parents=True)
                (theme / "index.theme").write_text("[Icon Theme]\nDirectories=scalable/apps\n")
                spec = flamenco.Spec({"colors": self.COLORS, "options": {"iconTheme": name}})
                flamenco.match_mode(spec)
                self.assertEqual(spec.o["iconTheme"], name)
            self.assertEqual(flamenco.icon_theme_chain(material), [ROOT / "data/icons" / material])

    def test_switching_mode_reaches_gtk_and_open_qt_apps(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            self.enterContext(patch.object(flamenco, "flatpak_theme_apps", return_value={}))
            keys = {}
            for name, value in (("XDG_CONFIG", tmp), ("XDG_DATA", tmp / "data"), ("BACKUP_DIR", tmp / "backups"),
                                ("MANIFEST", tmp / "manifest.json")):
                self.enterContext(patch.object(flamenco, name, value))
            self.enterContext(patch.object(flamenco, "gsettings", lambda schema, key, value: keys.update({key: value})))
            self.enterContext(patch.object(flamenco, "icon_and_cursor_themes",
                                           return_value=([{"value": "breeze"}, {"value": "breeze-dark"}], [])))
            self.enterContext(patch.object(flamenco, "gtk_themes", return_value=["Breeze", "Breeze-Dark"]))
            for name in ("apply_cursor", "apply_cursor_tint", "apply_sound", "apply_extra_apps"):
                self.enterContext(patch.object(flamenco, name, return_value=[]))
            reload = self.enterContext(patch.object(flamenco, "notify_qtct"))
            kde = self.enterContext(patch.object(flamenco, "notify_kde"))

            def switch(dark):
                spec = {"dark": dark, "colors": {**self.COLORS, "bg": "#101010" if dark else "#fafafa"},
                        "options": {"iconTheme": "breeze", "gtkTheme": "Breeze"}}
                with patch("builtins.print"):
                    flamenco.cmd_apps_theme(["--json", json.dumps(spec)])
                ini = flamenco.ini_read(tmp / "gtk-3.0/settings.ini")["Settings"]
                qt = flamenco.ini_read(tmp / "qt6ct/qt6ct.conf")["Appearance"]
                return (keys["color-scheme"], keys["gtk-theme"], ini["gtk-application-prefer-dark-theme"],
                        ini["gtk-icon-theme-name"], qt["icon_theme"])

            self.assertEqual(switch(True), ("prefer-dark", "Breeze-Dark", "true", "breeze-dark", "breeze-dark"))
            self.assertEqual(switch(False), ("prefer-light", "Breeze", "false", "breeze", "breeze"))
            self.assertEqual((reload.call_count, kde.call_count), (4, 2))      # qt5ct and qt6ct, both times
            switch(False)
            self.assertEqual(reload.call_count, 4)                             # nothing changed

    def test_reload_changes_only_the_watched_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.utime(tmp, (1000, 1000))
            flamenco.notify_qtct(Path(tmp))
            self.assertGreater(os.stat(tmp).st_mtime, 1000)
            self.assertEqual(os.listdir(tmp), [])
