import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
QS = shutil.which("qs")


@unittest.skipUnless(QS and os.environ.get("WAYLAND_DISPLAY"), "requires Quickshell on Wayland")
class LauncherTest(unittest.TestCase):
    def test_organize_and_filter(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "flamenco").mkdir()
            apps = root / "applications"
            apps.mkdir()
            for name in ["First", "Second"]:
                (apps / f"{name}.desktop").write_text(
                    f"[Desktop Entry]\nType=Application\nName={name}\nExec=/usr/bin/true\n")
            shell = root / "shell"
            shutil.copytree(ROOT / "shell", shell)
            (shell / "shell.qml").write_text("""
import QtQuick
import Quickshell
import qs.Modules.Launcher
ShellRoot { Launcher {} }
""")
            path = shell / "Modules/Launcher/Launcher.qml"
            path.write_text(path.read_text().replace('        id: panel', """
        id: panel
        Timer {
            interval: 450
            running: panel.modelData === Quickshell.screens[0]
            function check(value, label) {
                if (!value) throw Error("Check failed " + label);
            }
            onTriggered: {
                try {
                    const area = {containsMouse: true, mapToItem: (_, x, y) => Qt.point(x, y)};
                    check(!panel.pointerMoved(area, Qt.point(10, 10)), "initial hover");
                    check(!panel.pointerMoved(area, Qt.point(10, 10)), "stationary pointer");
                    check(panel.pointerMoved(area, Qt.point(10, 11)), "list hover");
                    check(panel.pointerMoved(area, Qt.point(11, 11)), "grid hover");
                    const config = panel.lc;
                    config.view = "grid";
                    config.sortOrder = "asc";
                    const a = Apps.all[0], b = Apps.all[1];
                    check(panel.gridApps[0] === a, "ascending");
                    config.sortOrder = "desc";
                    check(panel.gridApps[0] === Apps.all[Apps.all.length - 1], "descending");
                    editor.dropApp(a, a);
                    check(!config.folders.length, "ignore self drop");
                    editor.dropApp(a, b);
                    check(config.folders[0].apps.length === 2, "pair apps");
                    editor.draft = "Tools";
                    editor.save();
                    editor.edit(panel.gridApps[0]);
                    editor.draft = "Utilities";
                    editor.save();
                    check(config.folders[0].name === "Utilities", "rename");
                    const id = config.folders[0].id;
                    editor.edit(b);
                    editor.move("");
                    check(config.folders[0].apps.length === 1, "remove member");
                    editor.dropApp(b, panel.gridApps[0]);
                    check(panel.gridApps[0].entries.length === 2, "group");
                    panel.activate(panel.appItem(panel.gridApps[0]));
                    check(panel.gridApps.length === 2, "open");
                    editor.edit(a);
                    editor.move("");
                    check(panel.gridApps.length === 1, "remove");
                    panel.openFolder("");
                    config.view = "list";
                    editor.edit(panel.gridApps[0]);
                    editor.draft = "  ";
                    editor.save();
                    check(config.folders[0].name === "Utilities", "reject empty name");
                    editor.close();
                    check(panel.results[0].kind === "folder", "list");
                    panel.switchTab("apps");
                    panel.query = b.name;
                    check(panel.results.some(r => r.entry === b), "search grouped app");
                    panel.switchTab("files");
                    check(panel.term === b.name && panel.mode === "files", "file query");
                    panel.query = "";
                    panel.switchTab("plugins");
                    panel.activate(panel.results.find(r => r.subtitle === ">"));
                    check(panel.mode === "run", "tool");
                    console.log("LAUNCHER_OK");
                } finally {
                    Qt.quit();
                }
            }
        }""", 1))
            env = dict(os.environ, XDG_CONFIG_HOME=tmp, XDG_CACHE_HOME=tmp, XDG_STATE_HOME=tmp, XDG_DATA_HOME=tmp)
            result = subprocess.run([QS, "-p", str(shell)], env=env, text=True, timeout=10,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            self.assertNotRegex(result.stdout, r"@Modules/Launcher/|ReferenceError|TypeError")
            self.assertIn("LAUNCHER_OK", result.stdout)
