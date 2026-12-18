"""Exercise settings navigation with a fresh, isolated Quickshell instance."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
QS = shutil.which("qs") or shutil.which("quickshell")


@unittest.skipUnless(QS, "Quickshell is needed for the settings navigation test")
class SettingsPageTests(unittest.TestCase):
    def test_search_and_conditional_tabs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shell = root / "shell"
            shutil.copytree(ROOT / "shell", shell)
            pages = sorted(p.name for p in (shell / "Modules/Settings/Pages").glob("*Page.qml"))
            (shell / "shell.qml").write_text("""
import QtQuick
import Quickshell
import qs.Commons
import qs.Services
import qs.Modules.Settings.Pages

ShellRoot {
    FloatingWindow {
        implicitWidth: 425
        implicitHeight: 720
        visible: true
        QuickSettingsPage { id: page; anchors.fill: parent }
        Timer {
            interval: 300
            running: Settings.ready
            repeat: true
            property int step: 0
            onTriggered: {
                if (step++ === 0) {
                    for (const name of PAGE_NAMES) {
                        const comp = Qt.createComponent("Modules/Settings/Pages/" + name);
                        if (comp.status === Component.Error)
                            console.log("PAGE_ERROR", name, comp.errorString());
                    }
                    console.log("DEFAULT_TAB", page.activePane);
                    // The default grid has no Sections pane. Exercise the tab before switching back.
                    page.q.style = "cards";
                    Settings.data.appearance.uiScale = 1.25;
                    Settings.data.general.language = "es";
                } else if (step === 2) {
                    Panels.findSetting("quicksettings", "Sections");
                } else if (step === 3) {
                    console.log("SEARCH_TAB", page.activePane);
                    page.q.style = "grid";
                } else {
                    console.log("GRID_TAB", page.activePane, page.availablePanes.length);
                    Qt.quit();
                }
            }
        }
    }
}
""".replace("PAGE_NAMES", json.dumps(pages)))
            env = dict(os.environ, QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software",
                       FLAMENCO_BIN="/usr/bin/true", XDG_CONFIG_HOME=str(root / "config"),
                       XDG_CACHE_HOME=str(root / "cache"), XDG_STATE_HOME=str(root / "state"))
            result = subprocess.run([QS, "-p", str(shell / "shell.qml")], env=env,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    text=True, timeout=15, check=True)
            self.assertNotIn("PAGE_ERROR", result.stdout)
            for marker in ("DEFAULT_TAB layout", "SEARCH_TAB sections", "GRID_TAB layout 1"):
                self.assertIn(marker, result.stdout)
