"""Exercise the switcher without connecting to the user's compositor."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
QS = shutil.which("qs") or shutil.which("quickshell")


@unittest.skipUnless(QS, "Quickshell required")
class SwitcherTests(unittest.TestCase):
    def test_focus_and_late_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            shell = Path(tmp) / "shell"
            shutil.copytree(ROOT / "shell", shell)
            (shell / "shell.qml").write_text("""
import QtQuick
import Quickshell
import qs.Services
ShellRoot {
    Timer {
        running: true
        interval: 100
        onTriggered: {
            Niri.windows = [{id: 1}, {id: 2}];
            Niri.focusedWindowId = 1;
            Niri.workspaces = [{is_focused: true, output: "A"}];
            Switcher.step(1);
            Niri.focusedWindowId = null;
            console.log("HELD", Switcher.open, Switcher.index);
            Switcher.step(-1);
            console.log("BACK", Switcher.open, Switcher.index);
            Niri.workspaces = [{is_focused: true, output: "B"}];
            console.log("OUTPUT", Switcher.open);
            Switcher.step(1);
            Niri.focusedWindowId = 2;
            console.log("APP", Switcher.open);
            Switcher.step(1);
            Niri.overviewOpen = true;
            console.log("OVERVIEW", Switcher.open);
            Panels.current = "control";
            Switcher.activate();
            Switcher.cancel();
            console.log("LATE", Panels.current);
            Qt.quit();
        }
    }
}
""")
            env = dict(os.environ, QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software",
                       FLAMENCO_BIN="/usr/bin/true", NIRI_SOCKET=tmp + "/unused",
                       HYPRLAND_INSTANCE_SIGNATURE="", XDG_CONFIG_HOME=tmp + "/config",
                       XDG_CACHE_HOME=tmp + "/cache", XDG_STATE_HOME=tmp + "/state")
            result = subprocess.run([QS, "-p", str(shell / "shell.qml")], env=env,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    text=True, timeout=10, check=True)
            for marker in ("HELD true 1", "BACK true 0", "OUTPUT false", "APP false",
                           "OVERVIEW false", "LATE control"):
                self.assertIn(marker, result.stdout)
