"""Measure privacy glyphs against the actual bar chip at fractional scale."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
QS = shutil.which("qs") or shutil.which("quickshell")


@unittest.skipUnless(QS, "Quickshell is needed to measure the privacy indicator")
class PrivacyChipTests(unittest.TestCase):
    def test_center_visible_icons(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shell = root / "shell"
            shutil.copytree(ROOT / "shell", shell)
            (shell / "Services/Privacy.qml").write_text("""pragma Singleton
import Quickshell
Singleton {
    property bool mic: true
    property bool camera: false
    property bool screen: false
    property string micUsers: ""
    property string cameraUsers: ""
    property string screenLabel: "Sharing"
}
""")
            (shell / "shell.qml").write_text("""
import QtQuick
import Quickshell
import qs.Commons
import qs.Services
import qs.Modules.Bar.Widgets

ShellRoot {
    FloatingWindow {
        id: win
        visible: true
        implicitWidth: 300
        implicitHeight: 200
        PrivacyIndicator { id: chip; window: win; anchors.centerIn: parent }
        Timer {
            running: Settings.ready
            interval: 450
            repeat: true
            property int step: 0
            function icons(item) {
                if (!item.visible) return [];
                if (["mic", "mic_off", "videocam"].includes(item.icon)) return [item];
                let found = [];
                for (const child of item.children) found = found.concat(icons(child));
                return found;
            }
            onTriggered: {
                const group = icons(chip);
                const centers = group.map(i => i.mapToItem(chip, i.width / 2, i.height / 2));
                const a = centers[0], b = centers[centers.length - 1];
                console.log("CENTER", step, centers.length,
                    Math.abs(a.x + b.x - chip.width) < 2 && Math.abs(a.y + b.y - chip.height) < 2);
                if (step === 0) Privacy.camera = true;
                else if (step === 1) Privacy.mic = false;
                else if (step === 2) Settings.data.bar.position = "left";
                else Qt.quit();
                step++;
            }
        }
    }
}
""")
            env = dict(os.environ, QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software",
                       QT_SCALE_FACTOR="1.25", FLAMENCO_BIN="/usr/bin/true",
                       XDG_CONFIG_HOME=str(root / "config"), XDG_CACHE_HOME=str(root / "cache"),
                       XDG_STATE_HOME=str(root / "state"))
            result = subprocess.run([QS, "-p", str(shell)], env=env, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, text=True, timeout=10, check=True)
            for step, count in enumerate([1, 2, 1, 1]):
                self.assertIn(f"CENTER {step} {count} true", result.stdout)
