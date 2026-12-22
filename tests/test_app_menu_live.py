"""Run the real editor and CLI against temporary XDG application directories."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
QS = shutil.which("qs") or shutil.which("quickshell")

HARNESS = """
import QtQuick
import Quickshell
import qs.Modules.Settings.Pages

ShellRoot {
    FloatingWindow {
        visible: true
        implicitWidth: 760
        implicitHeight: 720
        AppMenuPage { id: page; anchors.fill: parent }
        Timer {
            running: true
            repeat: true
            interval: 100
            property int step: 0
            property int ticks: 0
            function find(name, item) {
                if (item.objectName === name) return item;
                for (const child of item.children) {
                    const match = find(name, child);
                    if (match) return match;
                }
                return null;
            }
            function control(name) {
                const item = find(name, page);
                if (!item || !item.visible || !item.enabled)
                    throw Error("Unavailable control " + name);
                return item;
            }
            onTriggered: {
                if (++ticks > 80) {
                    console.error("Timeout", step, page.status);
                    Qt.quit();
                    return;
                }
                const original = "flamenco-test-original.desktop";
                const copy = "flamenco-test-copy.desktop";
                if (!page.entries.some(e => e.id === original)) return;
                if (step === 0) {
                    control("launcherPicker").selected(original);
                    if (Quickshell.env("VERIFY_SAVED") === "yes") {
                        if (control("launcherCommand").text !== "true --edited %U") throw Error("Lost edit");
                        control("launcherPicker").selected(copy);
                        if (control("launcherName").text !== "Test Copy" ||
                            control("launcherCommand").text !== "true --copy %F" ||
                            !control("launcherHidden").checked) throw Error("Lost duplicate");
                        console.log("PERSISTENCE_OK");
                        Qt.quit();
                        return;
                    }
                    control("launcherCommand").text = "true --edited %U";
                    control("saveLauncher").clicked();
                    step++;
                } else if (step === 1 && page.source?.local && page.status) {
                    control("duplicateLauncher").clicked();
                    control("launcherName").text = "Test Copy";
                    control("launcherCommand").text = "true --copy %F";
                    control("launcherHidden").toggled(true);
                    control("saveLauncher").clicked();
                    step++;
                } else if (step === 2 && page.source?.id === copy && page.status) {
                    console.log("SAVE_OK");
                    Qt.quit();
                }
            }
        }
    }
}
"""


@unittest.skipUnless(QS, "Requires Quickshell")
class LiveMenuTests(unittest.TestCase):
    def test_edit_duplicate_and_reopen(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            shell = root / "shell"
            shutil.copytree(ROOT / "shell", shell)
            config = shell / "shell.qml"
            config.write_text(HARNESS)
            original = root / "system/applications/flamenco-test-original.desktop"
            original.parent.mkdir(parents=True)
            contents = "[Desktop Entry]\nType=Application\nName=Test Original\nExec=true %U\n"
            original.write_text(contents)
            env = dict(os.environ, HOME=folder, QT_QPA_PLATFORM=os.getenv("TEST_QPA", "offscreen"),
                       QT_QUICK_BACKEND="software", FLAMENCO_BIN=str(ROOT / "bin/flamenco"),
                       XDG_DATA_HOME=str(root / "data"), XDG_DATA_DIRS=str(root / "system"),
                       XDG_CONFIG_HOME=str(root / "config"), XDG_CACHE_HOME=str(root / "cache"),
                       XDG_STATE_HOME=str(root / "state"))
            for verify, marker in [("no", "SAVE_OK"), ("yes", "PERSISTENCE_OK")]:
                result = subprocess.run([QS, "-p", str(config)], env=dict(env, VERIFY_SAVED=verify),
                                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                        text=True, timeout=15)
                self.assertEqual(result.returncode, 0, result.stdout)
                self.assertIn(marker, result.stdout)
                self.assertNotRegex(result.stdout, r"AppMenuPage\.qml:\d+|TypeError:|ReferenceError:")
                self.assertEqual(original.read_text(), contents)
