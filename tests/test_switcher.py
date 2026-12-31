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

    @unittest.skipUnless(os.getenv("WAYLAND_DISPLAY"), "requires Wayland")
    def test_outlined_layouts(self):
        with tempfile.TemporaryDirectory() as tmp:
            shell = Path(tmp) / "shell"
            shutil.copytree(ROOT / "shell", shell)
            (shell / "shell.qml").write_text("""
import QtQuick
import Quickshell
import qs.Modules.Switcher as UI
UI.Switcher {}
""")
            path = shell / "Modules/Switcher/Switcher.qml"
            source = path.read_text().replace("item: hitArea", "").replace(
                "shown ? WlrKeyboardFocus.Exclusive : WlrKeyboardFocus.None", "WlrKeyboardFocus.None")
            path.write_text(source.replace("        id: win", """
        id: win
        Component.onCompleted: contentItem.opacity = 0
        Timer {
            running: Settings.ready && win.modelData === Quickshell.screens[0]
            interval: 150
            repeat: true
            property int step: 0
            onTriggered: {
                const layouts = ["cardpaper", "cards", "compact", "list"];
                if (!step) {
                    win.cfg.previews = false;
                    Switcher.list = [{id: 1, app_id: "one", title: "One"}, {id: 2, app_id: "two", title: "Two"}];
                    Panels.open("switcher", win.modelData.name);
                } else if (!win.shown || win.layout !== layouts[step - 1] || !body.item
                           || win.itemBorder(true) !== Theme.accent || win.itemBorderW(false) !== 1) {
                    console.error("FAILED", step);
                    return Qt.quit();
                }
                if (step > 0 && tools.visible !== (step <= 2)) {
                    console.error("Wrong toolbar visibility", win.layout);
                    return Qt.quit();
                }
                if (step === 1 || step === 2) {
                    if (summary.width <= 0 || navigation.width <= 0
                            || summary.y + summary.height >= sheet.y
                            || navigation.y <= sheet.y + sheet.height) {
                        console.error("Toolbar placement", win.layout);
                        return Qt.quit();
                    }
                    Switcher.index = 0;
                    win.search({key: Qt.Key_T, text: "t"});
                    if (Switcher.index !== 1) {
                        console.error("Search failed", win.layout);
                        return Qt.quit();
                    }
                    win.search({key: Qt.Key_Backspace});
                }
                if (step === layouts.length) {
                    console.log("LAYOUTS_OK");
                    return Qt.quit();
                }
                win.cfg.layout = layouts[step++];
            }
        }""", 1))
            env = dict(os.environ, XDG_CONFIG_HOME=tmp, XDG_CACHE_HOME=tmp, XDG_STATE_HOME=tmp,
                       FLAMENCO_BIN="/usr/bin/true")
            result = subprocess.run([QS, "-p", str(shell)], env=env, text=True, timeout=10,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            self.assertIn("LAYOUTS_OK", result.stdout)
            self.assertNotRegex(result.stdout, r"TypeError|ReferenceError|Binding loop|Unable to assign")
