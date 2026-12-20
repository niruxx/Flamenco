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
            const unity = presets.find(p => p.id === "unity");
            console.log("UNITY", JSON.stringify(unity.appearance));
            console.log("UNITY_LAUNCHER", unity.launcher.placement, unity.launcher.view);
            const classic = presets.find(p => p.id === "classic");
            console.log("CLASSIC_FRAME", classic.appearance.screenFrame);
            console.log("CLASSIC_LAUNCHER", classic.launcher.placement, classic.launcher.view);
            console.log("BASE", JSON.stringify(LayoutPresets.flamenco));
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
        self.assertIn('LAYOUTS ["flamenco","unity","classic"]', result.stdout)
        self.assertIn("UNITY_LAUNCHER top-left grid", result.stdout)
        self.assertIn("CLASSIC_FRAME true", result.stdout)
        self.assertIn("CLASSIC_LAUNCHER bottom-left grid", result.stdout)
        self.base = json.JSONDecoder().raw_decode(result.stdout.split("BASE ", 1)[1])[0]
        unity = json.JSONDecoder().raw_decode(result.stdout.split("UNITY ", 1)[1])[0]
        for key in ("palette", "mode", "accentOverride"):
            self.assertEqual(unity[key], self.base["appearance"][key])
        return json.loads(self.settings.read_text())

    def test_first_login_matches_flamenco(self):
        settings = self.launch()
        self.assertEqual(settings["appearance"]["layoutPreset"], "flamenco")
        self.assertFalse(settings["general"]["use24h"])
        self.assertEqual(settings["bar"]["clockLayout"], "time")
        self.assertEqual(settings["bar"]["batteryStyle"], "outline")
        self.assertFalse(settings["bar"]["batteryPercent"])
        self.assertEqual(settings["bar"]["right"][-2:], ["clock", "quicksettings"])
        self.assertEqual(settings["bar"]["startIcon"], "distro")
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
        for preset in ("flamenco-1.0", "nocturne"):
            with self.subTest(preset=preset):
                self.settings.write_text(json.dumps({
                    "configVersion": 22, "appearance": {"layoutPreset": preset, "palette": "nocturne"},
                    "bar": {"height": 39}, "launcher": {"width": 680}
                }))
                updated = self.launch()
                self.assertEqual(updated["appearance"]["layoutPreset"], "")
                self.assertEqual(updated["appearance"]["palette"], "nocturne")
                self.assertEqual(updated["bar"]["height"], 39)
                self.assertEqual(updated["launcher"]["width"], 680)

    def test_upgrade_keeps_layout_and_customizations(self):
        self.settings.parent.mkdir(parents=True)
        for selected in ("retired", "custom-demo", "classic"):
            with self.subTest(selected=selected):
                saved = [{"id": "custom-demo", "name": "Mine", "bar": {"height": 53}}]
                data = {"configVersion": 11, "appearance": {"layoutPreset": selected, "customLayouts": saved},
                        "bar": {"height": 51, "style": "framed"}, "control": {"style": "grid"}}
                self.settings.write_text(json.dumps(data))
                updated = self.launch()
                self.assertGreater(updated["configVersion"], 11)
                self.assertEqual(updated["appearance"]["layoutPreset"], "" if selected == "retired" else selected)
                self.assertEqual(updated["appearance"]["customLayouts"], saved)
                self.assertEqual(updated["bar"]["height"], 51)
                self.assertEqual(updated["bar"]["style"], "framed")
                self.assertEqual(updated["control"]["style"], "grid")
