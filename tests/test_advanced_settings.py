"""The "Show advanced options" switch: what it hides, and that search still gets there."""
import json
import os
from pathlib import Path
import re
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
import qs.Modules.Settings.Pages

ShellRoot {
    FloatingWindow {
        id: win
        implicitWidth: 900
        implicitHeight: 720
        visible: true
        Loader { id: page; anchors.fill: parent }
        function all(item, test) {
            const out = [];
            function walk(o) {
                if (test(o))
                    out.push(o);
                const kids = o.children;
                for (let i = 0; i < (kids?.length ?? 0); i++)
                    walk(kids[i]);
            }
            walk(item);
            return out;
        }
        function row(title) { return all(page.item, o => o.title === title && o.settingsHost !== undefined)[0]; }
        function groups() { return all(page.item, o => o.eligible !== undefined && o.rows !== undefined); }
        function rowsOf(g) { return all(g, o => o.isSettingRow === true); }
        property var seen: ({})
        property int step: 0
        property var names: PAGE_NAMES
        property int at: 0
        Timer {
            interval: 60
            running: Settings.ready
            repeat: true
            onTriggered: {
                switch (win.step++) {
                case 0:
                    page.source = "Modules/Settings/Pages/DockPage.qml";
                    Settings.data.dock.enabled = true;
                    break;
                case 1:
                    for (let g = win.row("Corner roundness"); g; g = g.parent)
                        if (g.pane)
                            page.item.requestedPane = g.pane;
                    console.log("OFF", win.row("Corner roundness").visible, page.item.hasAdvanced);
                    Panels.setAdvanced(true);
                    break;
                case 2:
                    console.log("ON", win.row("Corner roundness").visible);
                    Panels.setAdvanced(false);
                    page.item.requestedPane = "";
                    break;
                case 3:
                    console.log("AGAIN", win.row("Corner roundness").visible);
                    Panels.findSetting("dock", "Corner roundness");
                    break;
                case 4:
                    console.log("FOUND", win.row("Corner roundness").visible, Settings.data.general.advancedSettings);
                    Panels.setAdvanced(false);
                    // a style only the advanced list offers stays listed while it's picked
                    Settings.data.control.style = "classic";
                    page.source = "Modules/Settings/Pages/QuickSettingsPage.qml";
                    break;
                case 5:
                    console.log("STYLES", win.row("Style").shownOptions.map(o => o.value).join(","));
                    break;
                default:
                    // every tab of every page: a group with nothing left in it goes too
                    if (win.at > 0) {
                        for (const g of win.groups()) {
                            const rows = win.rowsOf(g);
                            if (g.visible && !g.advanced && rows.length && rows.every(r => !r.visible) && rows.some(r => r.advanced))
                                console.log("EMPTY_GROUP", win.names[win.at - 1], page.item.activePane, g.title);
                        }
                        const panes = (page.item.availablePanes || []).map(p => p.value);
                        const next = panes[panes.indexOf(page.item.activePane) + 1];
                        if (next) {
                            page.item.requestedPane = next;
                            return;
                        }
                    }
                    if (win.at === win.names.length) {
                        console.log("DONE");
                        Qt.quit();
                        return;
                    }
                    page.source = "Modules/Settings/Pages/" + win.names[win.at++];
                }
            }
        }
    }
}
"""


@unittest.skipUnless(QS, "Quickshell is needed for the advanced settings test")
class AdvancedSettingsTests(unittest.TestCase):
    def test_hidden_until_asked_for_or_searched(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shell = root / "shell"
            shutil.copytree(ROOT / "shell", shell)
            pages = sorted(p.name for p in (shell / "Modules/Settings/Pages").glob("*Page.qml")
                           if re.search(r"\badvanced: true", p.read_text()))
            self.assertGreater(len(pages), 8)
            (shell / "shell.qml").write_text(SHELL.replace("PAGE_NAMES", json.dumps(pages)))
            env = dict(os.environ, QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software",
                       FLAMENCO_BIN="/usr/bin/true", XDG_CONFIG_HOME=str(root / "config"),
                       XDG_CACHE_HOME=str(root / "cache"), XDG_STATE_HOME=str(root / "state"))
            out = subprocess.run([QS, "-p", str(shell / "shell.qml")], env=env, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, text=True, timeout=30, check=True).stdout
        for marker in ("OFF false true", "ON true", "AGAIN false", "FOUND true false",
                       "STYLES pills,grid,classic", "DONE"):
            self.assertIn(marker, out)
        self.assertNotIn("EMPTY_GROUP", out)
        self.assertNotIn("TypeError", out)


if __name__ == "__main__":
    unittest.main()
