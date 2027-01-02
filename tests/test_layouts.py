"""Run the real settings adapter with an isolated XDG config directory."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
QS = shutil.which("qs") or shutil.which("quickshell")


@unittest.skipUnless(QS, "Quickshell is needed for the layout integration tests")
class LayoutTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.settings = self.root / "config/flamenco/settings.json"
        shutil.copytree(ROOT / "shell/Commons", self.root / "Commons")
        (self.root / "shell.qml").write_text("""
import QtQuick
import Quickshell
import qs.Commons

ShellRoot {
    Timer {
        running: Settings.ready
        interval: 700 // allow the debounced settings write to finish
        onTriggered: {
            console.log("BASE", JSON.stringify(LayoutDefaults.defaults));
            Qt.quit();
        }
    }
}
""")

    def launch(self):
        env = dict(os.environ, XDG_CONFIG_HOME=str(self.root / "config"),
                   XDG_CACHE_HOME=str(self.root / "cache"), QT_QPA_PLATFORM="offscreen")
        result = subprocess.run([QS, "-p", str(self.root / "shell.qml")], env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.base = json.JSONDecoder().raw_decode(result.stdout.split("BASE ", 1)[1])[0]
        return json.loads(self.settings.read_text())

    def test_dark_palette_releases_only_the_old_default_accent(self):
        self.settings.parent.mkdir(parents=True, exist_ok=True)
        for palette, mode, accent, expected in [
            ("noir", "dark", "#897bff", ""),
            ("noir", "dark", "#61aaff", "#61aaff"),
            ("noir", "light", "#897bff", "#897bff"),
            ("nord", "dark", "#897bff", "#897bff"),
        ]:
            with self.subTest(palette=palette, mode=mode, accent=accent):
                self.settings.write_text(json.dumps({"configVersion": 34, "appearance": {
                    "palette": palette, "mode": mode, "accentOverride": accent,
                }}))
                self.assertEqual(self.launch()["appearance"]["accentOverride"], expected)

    def test_material_upgrade_keeps_custom_packs_and_later_choices(self):
        self.settings.parent.mkdir(parents=True, exist_ok=True)
        for version, scheme, theme, ui, expected in [
            (35, "flamenco", "Adwaita", "apps", ("Flamenco-Material", "flamenco")),
            (35, "flamenco", "Adwaita", "Breeze", ("Flamenco-Material", "Breeze")),
            (35, "flamenco", "Papirus", "apps", ("Papirus", "apps")),
            (35, "flamenco", "", "apps", ("", "apps")),
            (35, "gnome", "Adwaita", "apps", ("Adwaita", "apps")),
            (36, "flamenco", "Adwaita", "apps", ("Adwaita", "apps")),
        ]:
            with self.subTest(version=version, scheme=scheme, theme=theme, ui=ui):
                self.settings.write_text(json.dumps({
                    "configVersion": version, "apps": {"scheme": scheme, "iconTheme": theme},
                    "appearance": {"uiIcons": ui},
                }))
                settings = self.launch()
                self.assertEqual((settings["apps"]["iconTheme"], settings["appearance"]["uiIcons"]), expected)

    def test_first_login_uses_flamenco_2(self):
        settings = self.launch()
        self.assertEqual(settings["apps"]["iconTheme"], "Flamenco-Material")
        self.assertEqual(settings["appearance"]["uiIcons"], "flamenco")
        self.assertFalse(settings["general"]["use24h"])
        self.assertTrue(settings["appearance"]["screenFrame"])
        self.assertEqual(settings["bar"]["style"], "attached")
        self.assertEqual(settings["bar"]["height"], 36)
        self.assertEqual(settings["bar"]["spacing"], 0.6)
        self.assertEqual(settings["bar"]["left"], ["launcher", "wallpaper", "workspaces"])
        self.assertEqual(settings["bar"]["workspaceStyle"], "numbers")
        self.assertEqual(settings["bar"]["center"], ["clock"])
        self.assertEqual(settings["bar"]["right"], self.NOTCH["bar"]["right"])
        self.assertEqual(settings["bar"]["startIcon"], "distro")
        self.assertFalse(settings["visualizer"]["band"])
        self.assertNotIn("startAction", settings["bar"])
        self.assertEqual(settings["wallpaper"]["picker"], "grid")
        self.assertEqual(settings["wallpaper"]["transition"], "ripple")
        for section, values in self.base.items():
            for key, value in values.items():
                self.assertEqual(settings[section][key], value, f"{section}.{key}")

    def test_next_login_preserves_user_edits(self):
        settings = self.launch()
        settings["general"]["use24h"] = True
        settings["control"]["style"] = "cards"
        settings["control"]["monitorDevice"] = "gpu"
        settings["control"]["monitorMetric"] = "temperature"
        settings["bar"]["left"] = ["clock"]
        self.settings.write_text(json.dumps(settings))
        loaded = self.launch()
        self.assertTrue(loaded["general"]["use24h"])
        self.assertEqual(loaded["control"]["style"], "cards")
        self.assertEqual(loaded["control"]["monitorDevice"], "gpu")
        self.assertEqual(loaded["control"]["monitorMetric"], "temperature")
        self.assertEqual(loaded["bar"]["left"], ["clock"])

    def test_retired_layout_preserves_current_appearance(self):
        self.settings.parent.mkdir(parents=True)
        for version, preset in ((22, "flamenco-1.0"), (22, "nocturne"),
                                (26, "modern"), (26, "unity"), (26, "classic")):
            with self.subTest(version=version, preset=preset):
                self.settings.write_text(json.dumps({
                    "configVersion": version, "appearance": {"layoutPreset": preset, "palette": "nocturne"},
                    "bar": {"height": 39}, "launcher": {"width": 680}
                }))
                updated = self.launch()
                self.assertEqual(updated["appearance"]["layoutPreset"], "")
                self.assertEqual(updated["appearance"]["palette"], "nocturne")
                self.assertEqual(updated["bar"]["height"], 39)
                self.assertEqual(updated["launcher"]["width"], 680)

    # what the removed notch layout wrote
    NOTCH = {
        "appearance": {"screenFrame": False, "panelOpacity": 1, "palette": "nord"},
        "bar": {"style": "notch", "endMargin": 180, "height": 34, "radius": 12, "workspaceStyle": "numbers",
                "batteryStyle": "icon", "batteryPercent": True, "statsTemp": True, "clockAlign": "center",
                "startIcon": "flamenco", "left": ["launcher", "wallpaper", "workspaces"], "center": ["clock"],
                "right": ["recording", "privacy", "media", "tray", "notifications", "clipboard", "network",
                          "bluetooth", "audio", "brightness", "battery", "quicksettings", "power"]},
        "visualizer": {"style": "bars", "band": True, "bandPosition": "top", "bandHeight": 120, "symmetric": True},
    }

    def upgrade(self, version, preset, **bar):
        data = json.loads(json.dumps(self.NOTCH))
        data["configVersion"] = version
        data["appearance"]["layoutPreset"] = preset
        data["bar"].update(bar)
        self.settings.parent.mkdir(parents=True, exist_ok=True)
        self.settings.write_text(json.dumps(data))
        return self.launch()

    def test_notch_layout_moves_to_flamenco_2(self):
        for version, preset in ((26, "modern-full"), (27, "modern"), (27, "flamenco"), (28, "flamenco")):
            with self.subTest(version=version, preset=preset):
                updated = self.upgrade(version, preset)
                self.assertEqual(updated["appearance"]["palette"], "nord")
                self.assertEqual(updated["appearance"]["layoutPreset"], "")
                for section, values in self.NOTCH.items():
                    for key in values:
                        if key != "palette":
                            self.assertEqual(updated[section][key], self.base[section][key], f"{section}.{key}")

    def test_notch_upgrade_keeps_user_edits(self):
        updated = self.upgrade(28, "flamenco", style="floating", left=["clock"], batteryStyle="ring")
        self.assertEqual(updated["bar"]["style"], "floating")
        self.assertEqual(updated["bar"]["radius"], 12)
        self.assertEqual(updated["bar"]["batteryStyle"], "ring")
        self.assertEqual(updated["bar"]["left"], ["clock"])
        self.assertEqual(updated["bar"]["center"], ["clock"])
        self.assertEqual(updated["bar"]["workspaceStyle"], "numbers")

    def test_other_layouts_keep_their_settings(self):
        # before 27, "flamenco" was Flamenco 2.0
        for version, preset in ((26, "flamenco"), (28, "flamenco-legacy"), (28, ""), (28, "custom-demo"), (11, "retired")):
            with self.subTest(version=version, preset=preset):
                updated = self.upgrade(version, preset)
                self.assertEqual(updated["appearance"]["layoutPreset"], "")
                self.assertEqual(updated["bar"]["style"], "notch")
                self.assertEqual(updated["bar"]["height"], 34)
                self.assertTrue(updated["visualizer"]["band"])

    def test_session_defaults_to_a_plain_fade(self):
        old = {"intro": "bloom", "outro": "curtain", "duration": 1400, "greeting": True, "welcome": True,
               "goodbye": True, "slideIn": True, "slideDuration": 900, "slideStagger": 180}
        fade = {"intro": "fade", "outro": "fade", "welcome": False, "goodbye": False, "slideIn": False}
        session = self.launch()["session"]
        self.assertEqual({k: session[k] for k in fade}, fade)
        for changed, expected in (({}, fade), ({"intro": "zoom"}, {**old, "intro": "zoom"}), ({"goodbye": False}, {**old, "goodbye": False})):
            with self.subTest(changed=changed):
                self.settings.write_text(json.dumps({"configVersion": 29, "session": {**old, **changed}}))
                session = self.launch()["session"]
                self.assertEqual({k: session[k] for k in expected}, expected)

    def test_switcher_upgrade(self):
        self.settings.parent.mkdir(parents=True)
        for layout, expected in (("android", "cards"), ("cardpaper", "cardpaper"), ("compact", "compact"), ("list", "list")):
            with self.subTest(layout=layout):
                self.settings.write_text(json.dumps({"configVersion": 33, "switcher": {
                    "layout": layout, "look": "filled", "previews": False}}))
                switcher = self.launch()["switcher"]
                self.assertEqual(switcher["layout"], expected)
                self.assertFalse(switcher["previews"])

    def test_stacked_wallpapers_become_cards(self):
        self.settings.parent.mkdir(parents=True)
        self.settings.write_text(json.dumps({"configVersion": 32, "wallpaper": {"picker": "stacked"}}))
        self.assertEqual(self.launch()["wallpaper"]["picker"], "cards")

    def test_unchanged_old_widgets_become_the_new_ones(self):
        old = {"left": ["launcher", "workspaces"], "center": ["media"], "workspaceStyle": "pills",
               "right": ["recording", "privacy", "tray", "network", "bluetooth", "audio", "battery",
                         "notifications", "clock", "quicksettings"]}
        new = {k: self.NOTCH["bar"][k] for k in old}
        dots, moved = {"workspaceStyle": "dots"}, {**old, "right": ["clock"]}
        between = {**old, "left": new["left"], "workspaceStyle": "numbers"}
        self.settings.parent.mkdir(parents=True)
        for version, bar, expected in ((30, old, new), (28, old, new), (31, between, new), (32, old, old),
                                       (30, {**old, **dots}, {**new, **dots}), (30, moved, moved)):
            with self.subTest(version=version, bar=bar):
                self.settings.write_text(json.dumps({"configVersion": version, "bar": bar}))
                updated = self.launch()["bar"]
                self.assertEqual({k: updated[k] for k in expected}, expected)
