import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("qs") and shutil.which("niri") and os.getenv("NIRI_SOCKET"),
                     "requires Quickshell on Niri")
class ClipboardShortcutTest(unittest.TestCase):
    def test_shortcut_and_bar(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shell = root / "shell"
            shutil.copytree(ROOT / "shell", shell)
            bar = shell / "Modules/Bar/Bar.qml"
            bar.write_text(bar.read_text().replace("screen: modelData", "screen: modelData\n        visible: false", 1))
            config = root / "config.kdl"
            config.write_text("binds {\n    Mod+V { toggle-window-floating; }\n}\n")
            wrapper = root / "cli"
            wrapper.write_text('#!/bin/sh\nunset NIRI_SOCKET\nexec "$TEST_CLI" "$@"\n')
            wrapper.chmod(0o700)
            (root / "flamenco").mkdir()
            (root / "flamenco/settings.json").write_text(json.dumps({
                "configVersion": 25, "keyboard": {"imported": True, "lockKeyAdded": True,
                    "switcherKeysAdded": True, "shortcuts": [
                        {"key": "Mod+L", "type": "flamenco", "value": "lock", "title": "Lock"}]},
                "bar": {"left": [], "center": [], "right": ["clock"]},
                "clipboard": {"watch": False}}))
            (shell / "shell.qml").write_text("""
import QtQuick
import Quickshell
import qs.Commons
import qs.Services
import qs.Modules.Bar
import qs.Modules.Settings.Pages
ShellRoot {
    Bar { id: bars }
    Component { LauncherPage {} }
    Component.onCompleted: Keyboard.cfg
    Timer {
        interval: 450
        running: true
        onTriggered: {
            const bar = bars.instances[0], clip = Settings.data.clipboard;
            clip.watch = true;
            if (!bar.rightWidgets.includes("clipboard")) return Qt.quit();
            clip.showBarIcon = false;
            if (bar.rightWidgets.includes("clipboard") || !clip.watch) return Qt.quit();
            clip.showBarIcon = true;
            Settings.data.bar.left = ["clipboard"];
            if (bar.rightWidgets.includes("clipboard")) return Qt.quit();
            console.log("ICON_OK");
            Keyboard.load();
        }
    }
    Timer {
        interval: 2200
        running: true
        onTriggered: {
            Keyboard.addClipboardKey();
            if (Keyboard.cfg.shortcuts.filter(s => s.value === "clipboard").length === 1)
                console.log("SHORTCUT_OK");
            if (!Keyboard.setClipboardKey("Super+L") || !Keyboard.setClipboardKey("Mod+V")) return Qt.quit();
            if (Keyboard.clipboardShortcut.key !== "Mod+Ctrl+V") return Qt.quit();
            Keyboard.setClipboardKey("");
            Keyboard.addClipboardKey();
            if (Keyboard.clipboardShortcut || Keyboard.setClipboardKey("Mod+Alt+C")) return Qt.quit();
            if (Keyboard.setClipboardKey("Mod+Shift+C")) return Qt.quit();
            console.log("REBIND_OK");

        }
    }
    Timer { interval: 4200; running: true; onTriggered: Qt.quit() }
}
""")
            env = dict(os.environ, XDG_CONFIG_HOME=tmp, XDG_CACHE_HOME=tmp, XDG_STATE_HOME=tmp,
                       FLAMENCO_BIN=str(wrapper), TEST_CLI=str(ROOT / "bin/flamenco"), NIRI_CONFIG=str(config))
            result = subprocess.run(["qs", "-p", str(shell)], env=env, text=True, timeout=12,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            self.assertIn("ICON_OK", result.stdout)
            self.assertIn("SHORTCUT_OK", result.stdout)
            self.assertIn("Mod+V { toggle-window-floating; }", config.read_text())
            self.assertIn("REBIND_OK", result.stdout)
            self.assertNotIn("Mod+Ctrl+V", config.read_text())
            self.assertNotIn("Mod+Alt+C", config.read_text())
            self.assertIn("Mod+Shift+C", config.read_text())
            self.assertIn('spawn "flamenco" "clipboard"', config.read_text())
