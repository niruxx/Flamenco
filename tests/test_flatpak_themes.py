"""Exercise sandbox theme sync without touching installed apps or user overrides."""
import importlib.machinery
import importlib.util
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader("flamenco_cli", str(ROOT / "bin/flamenco"))
cli = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
loader.exec_module(cli)


class FlatpakThemeTests(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.system = self.home / "system"
        self.overrides = self.home / "data/flatpak/overrides"
        self.overrides.mkdir(parents=True)
        self.app = "org.example.App"
        self.config = self.home / ".var/app" / self.app / "config"
        self.override = self.overrides / self.app
        self.metadata = self.system / "app" / self.app / "x86_64/stable/active/metadata"
        self.metadata.parent.mkdir(parents=True)
        self.metadata.write_text("[Application]\nname=Example\n")
        self.runtime = "org.kde.Platform/x86_64/6.12"
        self.plugin_dir = self.system / "runtime" / self.runtime / "active/files/lib/plugins/platformthemes"
        self.plugin_dir.mkdir(parents=True)
        self.enterContext(patch.multiple(cli, HOME=self.home, XDG_DATA=self.home / "data",
                                         FLATPAK_SYSTEM=self.system, FLATPAK_OVERRIDES=self.overrides,
                                         MANIFEST=self.home / "manifest.json"))
        self.enterContext(patch.object(cli.shutil, "which", side_effect=lambda x: x if x == "flatpak" else None))
        self.listing = self.enterContext(patch.object(cli.subprocess, "run", return_value=subprocess.CompletedProcess(
            [], 0, stdout=f"{self.app}\t{self.runtime}\tsystem\tx86_64\tstable\n")))
        self.manifest = {}
        self.colors = dict.fromkeys(("bg", "surface", "surfaceHigh", "surfaceHighest", "border", "text",
                                     "textDim", "accent", "onAccent"), "#353642")

    def apply(self, **options):
        spec = cli.Spec({"colors": self.colors, "options": options})
        cli.sync_flatpak_themes(spec, self.manifest)
        return spec

    def test_gtk_updates_and_opt_out(self):
        self.apply()
        css = self.config / "gtk-4.0/gtk.css"
        os.utime(css, (1000, 1000))
        self.apply()
        self.assertEqual(css.stat().st_mtime, 1000)
        self.colors["accent"] = "#fb5032"
        spec = self.apply(gtk3=False)
        self.assertFalse((self.config / "gtk-3.0/gtk.css").exists())
        self.assertEqual(css.read_text(), cli.gtk_css(spec, True))
        self.assertIn("#fb5032", css.read_text())
        self.assertIn("Flamenco-Material", (css.parent / "settings.ini").read_text())
        self.assertFalse(self.override.exists())
        self.apply(flatpak=False)
        self.assertFalse(css.exists())
        self.assertFalse(self.manifest)

    def test_kde_and_restore_keep_other_permissions(self):
        (self.plugin_dir / "KDEPlasmaPlatformTheme6.so").touch()
        self.override.write_text("[Context]\nfilesystems=!home;\n[Environment]\nKEEP=value\n")
        self.apply(gtk=False)
        self.assertFalse((self.config / "gtk-4.0").exists())
        self.assertIn("ColorScheme=Flamenco", (self.config / "kdeglobals").read_text())
        self.assertEqual(cli.ini_read(self.override)["Environment"][cli.QT_PLATFORM], "kde")
        cli.save_manifest(self.manifest)
        with patch.object(cli, "restore_niri_cursor"), patch("builtins.print"):
            cli.restore()
        self.assertFalse((self.config / "kdeglobals").exists())
        cp = cli.ini_read(self.override)
        self.assertEqual(dict(cp["Environment"]), {"KEEP": "value"})
        self.assertEqual(dict(cp["Context"]), {"filesystems": "!home;"})

    def test_qtct_paths_and_disable(self):
        for plugin in ("qt5ct", "qt6ct"):
            with self.subTest(plugin=plugin):
                library = self.plugin_dir / f"lib{plugin}.so"
                library.touch()
                self.apply(customQss="QLabel {color:red;}")
                base = self.config / plugin
                cp = cli.ini_read(base / f"{plugin}.conf")
                self.assertEqual(cp["Appearance"]["color_scheme_path"], str(base / "colors/flamenco.conf"))
                self.assertIn("color:red", Path(cp["Interface"]["stylesheets"]).read_text())
                self.assertEqual(cli.ini_read(self.override)["Environment"][cli.QT_PLATFORM], plugin)
                self.apply(qss=False)
                self.assertFalse((base / "qss/flamenco.qss").exists())
                self.apply(qt=False)
                self.assertFalse((base / f"{plugin}.conf").exists())
                self.assertFalse(self.override.exists())
                library.unlink()

    def test_qt_gtk_bridge_respects_switches_and_global_override(self):
        (self.plugin_dir / "libqgtk3.so").touch()
        self.apply()
        self.assertEqual(cli.ini_read(self.override)["Environment"][cli.QT_PLATFORM], "gtk3")
        self.apply(gtk3=False)
        self.assertFalse(self.override.exists())
        (self.overrides / "global").write_text("[Environment]\nQT_QPA_PLATFORMTHEME=custom\n")
        self.apply()
        self.assertFalse(self.override.exists())

    def test_no_flatpak_or_no_matching_runtime_plugin(self):
        with patch.object(cli.shutil, "which", return_value=None):
            self.apply()
        self.listing.assert_not_called()
        self.apply(gtk=False)
        self.assertFalse(self.override.exists())
        self.assertFalse(self.config.exists())

    def test_explicit_theme_and_user_changes_survive(self):
        (self.plugin_dir / "KDEPlasmaPlatformTheme5.so").touch()
        self.metadata.write_text("[Environment]\nQT_QPA_PLATFORMTHEME=custom\n")
        custom = self.config / "gtk-3.0/gtk.css"
        custom.parent.mkdir(parents=True)
        custom.write_text("/* custom */")
        self.apply()
        self.assertFalse(self.override.exists())
        self.metadata.write_text("")
        self.apply()
        self.assertTrue(self.override.exists())
        self.override.write_text("[Environment]\nQT_QPA_PLATFORMTHEME=other\n")
        edited = self.config / "gtk-4.0/gtk.css"
        edited.write_text("/* edited */")
        self.apply()
        self.apply(flatpak=False)
        self.assertEqual(custom.read_text(), "/* custom */")
        self.assertEqual(edited.read_text(), "/* edited */")
        self.assertEqual(cli.ini_read(self.override)["Environment"][cli.QT_PLATFORM], "other")

    def test_unsafe_paths_and_listing_failure(self):
        self.config.mkdir(parents=True)
        outside = self.home / "elsewhere"
        outside.mkdir()
        (self.config / "gtk-4.0").symlink_to(outside)
        with patch("builtins.print"):
            self.apply()
        self.assertEqual(list(outside.iterdir()), [])
        css = self.config / "gtk-3.0/gtk.css"
        self.listing.side_effect = subprocess.TimeoutExpired("flatpak", 10)
        with patch("builtins.print"):
            self.apply()
        self.assertTrue(css.exists())
        self.listing.side_effect = None
        self.listing.return_value.stdout = ""
        self.apply()
        self.assertFalse(css.exists())
        self.assertFalse(self.manifest)
