"""Do not disturb for a while and on a schedule, and airplane mode."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
QS = shutil.which("qs") or shutil.which("quickshell")

SHELL = """
import QtQuick
import Quickshell
import qs.Commons
import qs.Services

ShellRoot {
    readonly property var n: Settings.data.notifications
    function clock(minutes) {
        const d = new Date(Date.now() + minutes * 60000), two = v => String(v).padStart(2, "0");
        return two(d.getHours()) + ":" + two(d.getMinutes());
    }
    function plan(from, to) {
        n.dndSchedule = "off";
        n.dndFrom = clock(from);
        n.dndTo = clock(to);
        n.dndSchedule = "custom";
    }
    Timer {
        interval: 400
        running: Settings.ready
        onTriggered: {
            // left on by a schedule whose time passed while the shell wasn't running
            console.log("STALE", Notifs.dnd, n.dndScheduled);

            Notifs.setDnd(true, 60);
            Notifs.checkDnd();
            console.log("HOUR", Notifs.dnd, Math.round((n.dndUntil - Date.now()) / 60000));
            n.dndUntil = Date.now() - 1;
            Notifs.checkDnd();
            console.log("HOUR_OVER", Notifs.dnd, n.dndUntil);
            Notifs.setDnd(true);
            Notifs.checkDnd();
            console.log("FOREVER", Notifs.dnd, n.dndUntil);
            Notifs.setDnd(false);

            plan(-60, 60);
            console.log("INSIDE", Notifs.dnd);
            Notifs.setDnd(false);
            Notifs.checkDnd();
            console.log("BY_HAND", Notifs.dnd);
            Notifs.setDnd(true);
            plan(60, 120);
            Notifs.checkDnd();
            console.log("AFTER", Notifs.dnd, n.dndScheduled);
            const m = Notifs.untilMorning();
            console.log("MORNING", m > 0 && m <= 1440);

            Network.wifiEnabled = true;
            Airplane.set(true);
            console.log("AIR", Airplane.on, Network.wifiEnabled);
            Airplane.set(false);
            console.log("LANDED", Airplane.on, Network.wifiEnabled);
            Airplane.set(true);
            Network.setWifi(true);
            console.log("WIFI_BACK", Airplane.on);
            Qt.quit();
        }
    }
}
"""


@unittest.skipUnless(QS, "Quickshell is needed for the do not disturb test")
class DoNotDisturbTests(unittest.TestCase):
    def test_timer_schedule_and_airplane_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shell = root / "shell"
            shutil.copytree(ROOT / "shell", shell)
            tools = root / "bin"
            tools.mkdir()
            (tools / "nmcli").write_text("#!/bin/sh\n")       # never the real radios
            (tools / "nmcli").chmod(0o755)
            config = root / "config/flamenco/settings.json"
            config.parent.mkdir(parents=True)
            config.write_text(json.dumps({"configVersion": 25, "notifications": {"dnd": True, "dndScheduled": True}}))
            (shell / "shell.qml").write_text(SHELL)
            env = dict(os.environ, PATH=f"{tools}:{os.environ['PATH']}", QT_QPA_PLATFORM="offscreen",
                       QT_QUICK_BACKEND="software", FLAMENCO_BIN="/usr/bin/true",
                       DBUS_SYSTEM_BUS_ADDRESS="unix:path=/nonexistent", XDG_CONFIG_HOME=str(root / "config"),
                       XDG_CACHE_HOME=str(root / "cache"), XDG_STATE_HOME=str(root / "state"))
            out = subprocess.run([QS, "-p", str(shell / "shell.qml")], env=env, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, text=True, timeout=15, check=True).stdout
        for marker in ("STALE false false", "HOUR true 60", "HOUR_OVER false 0", "FOREVER true 0", "INSIDE true",
                       "BY_HAND false", "AFTER false false", "MORNING true", "AIR true false", "LANDED false true",
                       "WIFI_BACK false"):
            self.assertIn(marker, out)


if __name__ == "__main__":
    unittest.main()
