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
import qs.Services
ShellRoot {
    Launcher {}
    // panels are built when first opened
    Component.onCompleted: Panels.build("launcher", Quickshell.screens[0].name)
}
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
                    panel.switchTab("all");
                    panel.query = ">ls";
                    check(panel.mode === "run", "tool");
                    check(!panel.tabs.some(t => t.value === "plugins"), "no plugins tab");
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

    def test_right_click_menu(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "flamenco").mkdir()
            apps = root / "applications"
            apps.mkdir()
            for name in ["First", "Second"]:
                (apps / f"{name}.desktop").write_text(
                    f"[Desktop Entry]\nType=Application\nName={name}\nExec=/usr/bin/true\n"
                    "Actions=extra;\n[Desktop Action extra]\nName=Extra\nExec=/usr/bin/true\n")
            shell = root / "shell"
            shutil.copytree(ROOT / "shell", shell)
            (shell / "shell.qml").write_text("""
import QtQuick
import Quickshell
import qs.Modules.Launcher
import qs.Services
ShellRoot {
    Launcher {}
    // panels are built when first opened
    Component.onCompleted: Panels.build("launcher", Quickshell.screens[0].name)
}
""")
            path = shell / "Modules/Launcher/Launcher.qml"
            text = path.read_text().replace("import QtQuick\n", "import QtQuick\nimport QtTest\n", 1)
            path.write_text(text.replace('        id: panel', """
        id: panel
        TestEvent { id: input }
        Timer {
            interval: 500
            repeat: true
            running: panel.modelData === Quickshell.screens[0]
            property int turn: 0
            function check(value, label) {
                if (!value) { Qt.quit(); throw Error("Check failed " + label); }
            }
            function rightClick(item) {
                input.mouseClick(item, item.width / 3, item.height / 2, Qt.RightButton, Qt.NoModifier, 1);
            }
            onTriggered: {
                const grid = turn >= 2, view = grid ? appGrid : list;
                if (turn === 0) {
                    panel.lc.view = "list";
                    Panels.open("launcher", panel.modelData.name);
                } else if (turn === 1 || turn === 3) {
                    const pinned = panel.pinned.length;
                    rightClick(view.itemAtIndex(0));
                    check(appMenu.visible && panel.pinned.length === pinned, "menu opens, nothing pinned");
                    check(appMenu.items.some(i => i.label === "Extra"), "the app's own action");
                    appMenu.pick(appMenu.items.findIndex(i => (i.icon || '').startsWith("keep")));
                    check(panel.pinned.length === (grid ? 0 : 1), "pin and unpin");
                    check(panel.shouldShow, "launcher stays open");
                    panel.lc.view = "grid";
                } else if (turn === 4) {
                    appMenu.show(Apps.all[0], Qt.point(99999, 99999));
                    check(appMenu.x + appMenu.width <= panel.width && appMenu.y >= 0, "kept on screen");
                    appMenu.pick(0);
                    check(!panel.shouldShow, "open launches and closes");
                    console.log("MENU_OK");
                    Qt.quit();
                }
                turn++;
            }
        }""", 1))
            env = dict(os.environ, XDG_CONFIG_HOME=tmp, XDG_CACHE_HOME=tmp, XDG_STATE_HOME=tmp, XDG_DATA_HOME=tmp, XDG_DATA_DIRS=tmp)
            # Detached helpers can keep a pipe open after Quickshell exits.
            log = Path(tmp) / "qs.log"
            with log.open("w") as stream:
                result = subprocess.run([QS, "-p", str(shell)],
                                        env=env, timeout=10, stdout=stream, stderr=subprocess.STDOUT)
            output = log.read_text()
            self.assertEqual(result.returncode, 0, output)
            self.assertNotRegex(output, r"ReferenceError|TypeError")
            self.assertIn("MENU_OK", output)
