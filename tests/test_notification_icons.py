"""Check libnotify icon handling on a private D-Bus session."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(os.getenv("WAYLAND_DISPLAY") and all(shutil.which(t) for t in
                     ("qs", "dbus-run-session", "notify-send")), "requires Quickshell and libnotify")
class NotificationIcons(unittest.TestCase):
    def test_named_icons(self):
        with tempfile.TemporaryDirectory() as tmp:
            shell = Path(tmp) / "shell"
            shutil.copytree(ROOT / "shell", shell)
            (shell / "shell.qml").write_text("""
import QtQuick
import Quickshell
import qs.Commons
import qs.Services
import qs.Widgets
import qs.Modules.Notifications
import qs.Modules.Extras
ShellRoot {
    Component { NotificationCard {} }
    Component { IslandPill {} }
    NotificationIcon { id: icon }
    AppIcon { id: unknown; name: "image://icon/missing-flamenco-test-icon"; fallback: "" }
    Timer {
        running: true
        interval: 500
        onTriggered: {
            Settings.data.notifications.popups = false;
            if (!Notifs.own || !unknown.missing)
                return Qt.quit();
            Quickshell.execDetached(["notify-send", "-a", "Battery", "-i", "battery-caution", "Battery low"]);
        }
    }
    Timer {
        running: true
        interval: 100
        repeat: true
        onTriggered: {
            if (!Notifs.history.count)
                return;
            const e = Notifs.history.get(0);
            icon.name = e.appIcon;
            if (e.image || icon.symbol !== "battery_alert") return Qt.quit();
            console.log("BATTERY_OK");
            for (const test of [["battery-empty", "battery_0_bar"], ["battery-good-charging", "battery_charging_full"],
                                ["battery-level-10-symbolic", "battery_0_bar"], ["alarm-symbolic", "alarm"], ["dialog-warning", "warning"], ["self-care", "self_improvement"]]) {
                const item = Notifs.entryFor({image: "image://icon/" + test[0]});
                icon.name = item.appIcon;
                if (item.image || icon.symbol !== test[1]) return Qt.quit();
            }
            const photo = Notifs.entryFor({image: "file:///tmp/photo.png", appIcon: "camera"});
            if (photo.image === "file:///tmp/photo.png" && photo.appIcon === "camera"
                    && !Paths.themeIconName("image://icon/%2Ftmp%2Ficon")
                    && Paths.themeIconName("image://icon/battery%2Dlow?size=24") === "battery-low")
                console.log("ICONS_OK");
            Qt.quit();
        }
    }
    Timer { running: true; interval: 4000; onTriggered: Qt.quit() }
}
""")
            env = dict(os.environ, XDG_CONFIG_HOME=tmp, XDG_CACHE_HOME=tmp, XDG_STATE_HOME=tmp,
                       FLAMENCO_BIN="/usr/bin/false")
            # Detached helpers can keep a pipe open after Quickshell exits.
            log = Path(tmp) / "qs.log"
            with log.open("w") as stream:
                result = subprocess.run(["dbus-run-session", "--", "qs", "-p", str(shell)],
                                        env=env, timeout=12, stdout=stream, stderr=subprocess.STDOUT)
            output = log.read_text()
            self.assertEqual(result.returncode, 0, output)
            self.assertIn("BATTERY_OK", output)
            self.assertIn("ICONS_OK", output)
