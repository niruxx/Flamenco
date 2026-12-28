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
            const presets = LayoutPresets.choices();
            console.log("LAYOUTS", JSON.stringify(presets.map(p => p.id)));
            console.log("BASE", JSON.stringify(LayoutPresets.defaults));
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
        self.assertIn('LAYOUTS ["flamenco","flamenco-legacy"]', result.stdout)
        self.base = json.JSONDecoder().raw_decode(result.stdout.split("BASE ", 1)[1])[0]
        return json.loads(self.settings.read_text())

    def test_first_login_matches_flamenco(self):
        settings = self.launch()
        self.assertEqual(settings["appearance"]["layoutPreset"], "flamenco")
        self.assertFalse(settings["general"]["use24h"])
        self.assertEqual(settings["bar"]["clockLayout"], "time")
        self.assertEqual(settings["bar"]["batteryStyle"], "icon")
        self.assertTrue(settings["bar"]["batteryPercent"])
        self.assertEqual(settings["bar"]["right"][-2:], ["quicksettings", "power"])
        self.assertEqual(settings["bar"]["startIcon"], "flamenco")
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

    def test_renamed_layouts_stay_selected(self):
        self.settings.parent.mkdir(parents=True)
        for version, preset, expected in ((26, "modern-full", "flamenco"), (26, "flamenco", "flamenco-legacy"),
                                          (27, "modern", "flamenco"), (28, "flamenco", "flamenco"),
                                          (28, "flamenco-legacy", "flamenco-legacy")):
            with self.subTest(version=version, preset=preset):
                self.settings.write_text(json.dumps({"configVersion": version, "appearance": {"layoutPreset": preset}, "bar": {"height": 39}}))
                updated = self.launch()
                self.assertEqual(updated["appearance"]["layoutPreset"], expected)
                self.assertEqual(updated["bar"]["height"], 39)

    def test_upgrade_keeps_layout_and_customizations(self):
        self.settings.parent.mkdir(parents=True)
        for selected in ("retired", "custom-demo", "modern-full"):
            with self.subTest(selected=selected):
                saved = [{"id": "custom-demo", "name": "Mine", "bar": {"height": 53}}]
                data = {"configVersion": 11, "appearance": {"layoutPreset": selected, "customLayouts": saved},
                        "bar": {"height": 51, "style": "framed"}, "control": {"style": "grid"}}
                self.settings.write_text(json.dumps(data))
                updated = self.launch()
                self.assertGreater(updated["configVersion"], 11)
                self.assertEqual(updated["appearance"]["layoutPreset"], {"retired": "", "modern-full": "flamenco"}.get(selected, selected))
                self.assertEqual(updated["appearance"]["customLayouts"], saved)
                self.assertEqual(updated["bar"]["height"], 51)
                self.assertEqual(updated["bar"]["style"], "framed")
                self.assertEqual(updated["control"]["style"], "grid")

    def test_switching_between_the_layouts(self):
        shell = self.root / "shell.qml"
        shell.write_text("""
import QtQuick
import Quickshell
import qs.Commons

ShellRoot {
    Timer {
        running: Settings.ready
        interval: 100
        onTriggered: {
            const d = Settings.data;
            const [flamenco, legacy] = LayoutPresets.choices();
            const state = () => JSON.stringify([d.bar.style, d.bar.endMargin, d.launcher.width, d.visualizer.band, d.appearance.palette, Array.from(d.desktop.widgets).map(w => w.type)]);
            const note = { id: "mine", type: "note", screen: "", x: 0.1, y: 0.1, size: "m", text: "hi" };

            // a changed setup; the widget an early Flamenco placed goes, somebody's own stays
            d.appearance.palette = "nord";
            d.bar.style = "attached";
            d.bar.endMargin = 0;
            d.launcher.width = 500;
            d.visualizer.band = false;
            d.desktop.widgets = [note, Object.assign({}, note, { id: "modern-full-timer", type: "timer", layout: "modern-full" })];
            LayoutPresets.apply(d, "", flamenco);
            console.log("FLAMENCO", state());
            LayoutPresets.apply(d, "flamenco", legacy);
            console.log("LEGACY", d.bar.style, d.bar.height, d.visualizer.style, d.visualizer.band);
            // a visualizer set up under Legacy isn't touched by picking it again
            d.visualizer.band = true;
            LayoutPresets.apply(d, "flamenco-legacy", legacy);
            console.log("BAND", d.visualizer.band);
            Qt.quit();
        }
    }
}
""")
        env = dict(os.environ, XDG_CONFIG_HOME=str(self.root / "config"),
                   XDG_CACHE_HOME=str(self.root / "cache"), QT_QPA_PLATFORM="offscreen")
        result = subprocess.run([QS, "-p", str(shell)], env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, timeout=10)
        self.assertIn('FLAMENCO ["notch",180,672,true,"nord",["note"]]', result.stdout)
        self.assertIn("LEGACY attached 36 ribbon false", result.stdout)
        self.assertIn("BAND true", result.stdout)
