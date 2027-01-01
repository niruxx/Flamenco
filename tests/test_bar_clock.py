"""Check the clock's actual content against its hover target at fractional scale."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
QS = shutil.which("qs") or shutil.which("quickshell")


@unittest.skipUnless(QS, "Quickshell is needed to measure the bar clock")
class BarClockTests(unittest.TestCase):
    def test_time_only_center(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shell = root / "shell"
            shutil.copytree(ROOT / "shell", shell)
            (shell / "shell.qml").write_text("""
import QtQuick
import Quickshell
import qs.Commons
import qs.Services
import qs.Modules.Bar
import qs.Modules.Bar.Widgets

ShellRoot {
    FloatingWindow {
        visible: true
        implicitWidth: 480
        implicitHeight: 100
        NotchShape { from: 120; to: 360; band: 6 }
        Clock { id: chip; anchors.centerIn: parent }
        Timer {
            interval: 400
            running: Settings.ready
            repeat: true
            property int step: 0
            function timeLabel(item) {
                if (item.visible && item.text === Time.time)
                    return item;
                for (const child of item.children) {
                    const label = timeLabel(child);
                    if (label) return label;
                }
                return null;
            }
            onTriggered: {
                if (step++ === 0) {
                    Settings.data.bar.style = "notch";
                    Settings.data.bar.radius = 12;
                    Settings.data.bar.clockLayout = "time";
                    return;
                }
                const label = timeLabel(chip);
                const x = label.mapToItem(chip, label.width / 2, 0).x;
                console.log("CENTERED", Math.abs(x - chip.width / 2) < 1, step);
                if (step === 2) {
                    Settings.data.appearance.uiScale = 1.5;
                    Settings.data.bar.clockLayout = "inline";
                    chip.barLevel = 1;
                } else {
                    Qt.quit();
                }
            }
        }
    }
}
""")
            env = dict(os.environ, QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software",
                       QT_SCALE_FACTOR="1.25", FLAMENCO_BIN="/usr/bin/true",
                       XDG_CONFIG_HOME=str(root / "config"), XDG_CACHE_HOME=str(root / "cache"),
                       XDG_STATE_HOME=str(root / "state"))
            result = subprocess.run([QS, "-p", str(shell / "shell.qml")], env=env,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stdout)
            for step in (2, 3):
                self.assertIn(f"CENTERED true {step}", result.stdout)
