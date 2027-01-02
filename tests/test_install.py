"""Regression coverage for staged installs, without touching the user's prefix."""
import configparser
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


class InstallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.env = {"HOME": tmp.name, "PATH": os.environ["PATH"]}
        self.prefix = self.home / "stage"
        self.make("install")

    def make(self, target):
        subprocess.run(["make", target, f"PREFIX={self.prefix}"], check=True,
                       cwd=ROOT, env=self.env, stdout=subprocess.DEVNULL)

    def test_relocated_cli_uses_bundled_template_without_writing(self):
        prefix = self.prefix.rename(self.home / "relocated")
        template = prefix / "share/flamenco-shell/niri/config.kdl"
        with template.open("a") as stream:
            stream.write("\n// staged template marker\n")
        result = subprocess.run([prefix / "bin/flamenco", "niri-config", "--print"],
                                cwd=self.home, env=self.env, check=True,
                                text=True, stdout=subprocess.PIPE)
        self.assertIn("staged template marker", result.stdout)
        self.assertFalse((self.home / ".config/niri/config.kdl").exists())

    def test_cli_runs_from_its_compiled_copy(self):
        share = self.prefix / "share/flamenco-shell"
        self.assertTrue(list((share / "__pycache__").glob("flamenco_cli.*.pyc")))
        code = ("import sys, runpy; sys.argv = ['flamenco', '--version']\n"
                "try: runpy.run_path(%r, run_name='__main__')\n"
                "except SystemExit as e: assert not e.code\n"
                "cli = sys.modules['flamenco_cli']\n"
                "print(cli.self_path(), cli.__cached__)") % str(self.prefix / "bin/flamenco")
        out = subprocess.run([sys.executable, "-c", code], cwd=self.home, env=self.env, check=True,
                             text=True, stdout=subprocess.PIPE).stdout
        self.assertIn(f"{share.resolve()}/flamenco {share.resolve()}/__pycache__", out)

    def test_material_theme_is_discoverable_and_has_valid_icons(self):
        share = self.prefix / "share"
        theme = share / "icons/Flamenco-Material"
        index = configparser.ConfigParser()
        index.read(theme / "index.theme")
        self.assertEqual(index["Icon Theme"]["Inherits"], "hicolor")
        icons = set()
        for directory in index["Icon Theme"]["Directories"].split(","):
            self.assertEqual(index[directory]["Type"], "Scalable")
            for path in (theme / directory).glob("*.svg"):
                svg = ET.parse(path).getroot()
                self.assertTrue(svg.find("{http://www.w3.org/2000/svg}path").get("d"), path)
                icons.add(path.stem)
        for name in ("folder-download", "audio-volume-high", "system-search", "preferences-system",
                     "text-x-generic", "audio-input-microphone", "image-missing"):
            self.assertIn(name, icons)
            self.assertIn(name + "-symbolic", icons)
        result = subprocess.run([self.prefix / "bin/flamenco", "list-themes", "--json"],
                                env=dict(self.env, XDG_DATA_DIRS=str(share)), check=True,
                                text=True, stdout=subprocess.PIPE)
        self.assertIn({"value": theme.name, "label": index["Icon Theme"]["Name"]},
                      json.loads(result.stdout)["icons"])

    def test_reinstall_and_uninstall_preserve_unrelated_files(self):
        other = self.prefix / "share/applications/other.desktop"
        other.write_text("keep")
        self.make("install")
        self.assertFalse((self.prefix / "share/flamenco-shell/shell/shell").exists())
        self.make("uninstall")
        for path in ("bin/flamenco", "share/flamenco-shell", "share/sounds/flamenco",
                     "share/icons/Flamenco-Material", "share/applications/flamenco-settings.desktop",
                     "share/icons/hicolor/scalable/apps/flamenco-settings.svg"):
            self.assertFalse(os.path.lexists(self.prefix / path), path)
        self.assertEqual(other.read_text(), "keep")
