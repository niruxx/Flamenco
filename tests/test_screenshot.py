"""Check the settings countdown with a recording stub instead of taking screenshots."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

QS = shutil.which("qs") or shutil.which("quickshell")


@unittest.skipUnless(QS, "Quickshell required")
class ScreenshotTests(unittest.TestCase):
    def test_countdown_cancel_and_immediate_capture(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shell = root / "shell"
            shutil.copytree(Path(__file__).resolve().parents[1] / "shell", shell)
            stub = root / "capture"
            stub.write_text('#!/bin/sh\nif [ "$1" = screenshot ]; then echo "$@" >> "$LOG"; fi\n')
            stub.chmod(0o755)
            (shell / "shell.qml").write_text("""
import QtQuick
import Quickshell
import qs.Commons
import qs.Services
ShellRoot {
    Timer {
        running: Settings.ready
        repeat: true
        interval: 100
        property int step: 0
        onTriggered: {
            if (Screenshot.busy)
                return;
            switch (step++) {
            case 0:
                Panels.settingsOpen = true;
                Settings.data.screenshot.delay = 2;
                Screenshot.fromSettings("window");
                Screenshot.cancel();
                console.log("CANCEL", Screenshot.remaining, Panels.settingsOpen);
                Screenshot.fromSettings("screen");
                break;
            case 1:
                console.log("RESTORED", Panels.settingsOpen);
                Settings.data.screenshot.delay = 0;
                Screenshot.fromSettings("region");
                break;
            default:
                Qt.quit();
            }
        }
    }
    Connections {
        target: Screenshot
        function onRemainingChanged() { console.log("TICK", Screenshot.remaining); }
    }
}
""")
            env = dict(os.environ, QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software",
                       LOG=str(root / "log"), FLAMENCO_BIN=str(stub), XDG_CONFIG_HOME=str(root / "config"),
                       XDG_CACHE_HOME=str(root / "cache"), XDG_STATE_HOME=str(root / "state"))
            result = subprocess.run([QS, "-p", str(shell / "shell.qml")], env=env,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    text=True, timeout=12, check=True)
            for marker in ["CANCEL 0 true", "TICK 2", "TICK 1", "RESTORED true"]:
                self.assertIn(marker, result.stdout)
            self.assertEqual((root / "log").read_text().splitlines(),
                             ["screenshot screen --delay 0", "screenshot region --delay 0"])
