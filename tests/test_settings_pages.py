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
    def test_notification_backend_availability(self):
        for tools, selected, expected in [
            ([], "mako", "flamenco"),
            (["mako"], "mako", "flamenco"),
            (["mako", "makoctl"], "flamenco", "flamenco"),
            (["mako", "makoctl"], "mako", "mako"),
        ]:
            with self.subTest(tools=tools, selected=selected), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                shell = root / "shell"
                shutil.copytree(ROOT / "shell", shell)
                for tool in ["sh", *tools]:
                    (root / tool).symlink_to("/bin/sh" if tool == "sh" else "/usr/bin/true")
                config = root / "config/flamenco/settings.json"
                config.parent.mkdir(parents=True)
                config.write_text(json.dumps({"notifications": {"backend": selected}}))
                (shell / "shell.qml").write_text("""
import QtQuick
import Quickshell
import qs.Commons
import qs.Services
import qs.Modules.Settings.Pages

ShellRoot {
    FloatingWindow {
        visible: true
        NotificationsPage { id: page; anchors.fill: parent }
        Timer {
            running: Settings.ready && Mako.checked
            interval: 800
            function chooser(item) {
                if (item.key === "backend")
                    return item;
                for (const child of item.children) {
                    const row = chooser(child);
                    if (row) return row;
                }
                return null;
            }
            onTriggered: {
                console.log("BACKEND", chooser(page).visible, Settings.data.notifications.backend);
                Qt.quit();
            }
        }
    }
}
""")
                env = dict(os.environ, PATH=str(root), QT_QPA_PLATFORM="offscreen",
                           QT_QUICK_BACKEND="software", FLAMENCO_BIN="/usr/bin/true",
                           XDG_CONFIG_HOME=str(root / "config"), XDG_CACHE_HOME=str(root / "cache"),
                           XDG_STATE_HOME=str(root / "state"))
                result = subprocess.run([QS, "-p", str(shell / "shell.qml")], env=env,
                                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                        text=True, timeout=10, check=True)
                visible = "true" if len(tools) == 2 else "false"
                self.assertIn(f"BACKEND {visible} {expected}", result.stdout)
                self.assertEqual(json.loads(config.read_text())["notifications"]["backend"], expected)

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

    def test_security_confirmation_sidebar_and_independent_resets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shell = root / "shell"
            shutil.copytree(ROOT / "shell", shell)
            (shell / "shell.qml").write_text("""
import QtQuick
import Quickshell
import qs.Commons
import qs.Services
import qs.Modules.Settings

ShellRoot {
    SettingsWindow { id: settings }
    Timer {
        interval: 300
        running: Settings.ready
        repeat: true
        property int step: 0

        function find(item, key, value) {
            if (item[key] === value)
                return item;
            for (const child of item.children) {
                const hit = find(child, key, value);
                if (hit)
                    return hit;
            }
            return null;
        }
        onTriggered: {
            const win = settings.item;
            const d = Settings.data;
            switch (step++) {
            case 0:
                d.general.language = "en";
                Panels.openSettings("security");
                break;
            case 1: {
                const search = find(win.contentItem, "placeholder", "Search settings");
                const clear = find(win.contentItem, "accessibleName", "Clear search");
                console.log("EMPTY_SEARCH", clear.visible);
                search.input.insert(0, "clock");
                console.log("TYPING", clear.visible, win.query);
                clear.clicked();
                console.log("CLEARED", clear.visible, search.text.length, win.query.length, search.input.activeFocus);
                const row = find(win.contentItem, "key", "allowThemeScripts");
                const toggle = find(row, "accessibleName", row.title);
                toggle.toggled(true);
                console.log("WARNING", row.dialog.visible, d.security.allowThemeScripts);
                find(row.dialog.contentItem, "text", "Cancel").clicked();
                console.log("CANCEL", d.security.allowThemeScripts);
                toggle.toggled(true);
                find(row.dialog.contentItem, "text", "Enable").clicked();
                console.log("ENABLED", d.security.allowThemeScripts);
                const save = find(win.contentItem, "text", "Save");
                const reset = find(win.contentItem, "text", "Reset");
                console.log("HIDDEN_ACTIONS", save.visible, reset.visible);
                win.beginSidebarEdit();
                console.log("SIDEBAR_ACTIONS", save.visible, reset.visible, win.editingSidebar);
                win.moveSidebar("connections", 0, 1);
                find(win.contentItem, "accessibleName", "Move down").clicked();
                console.log("ORDER", win.sections[0].key, win.sections[1].ids[0]);
                win.cancelSidebarEdit();
                console.log("CANCELED", win.sections[0].key, win.sections[0].ids[0]);
                win.beginSidebarEdit();
                win.moveSidebar("connections", 0, 1);
                win.moveSidebar("groups", 0, 1);
                console.log("EDITING", win.editingSidebar, win.excluded.length);
                win.editSidebar(["network", "bluetooth"]);
                win.editSidebar(["network"]);
                console.log("DRAFT", win.excluded.join(","), d.general.hiddenSettingsPages.length);
                save.clicked();
                console.log("SAVED_ACTIONS", save.visible, reset.visible);
                break;
            }
            case 2:
                Panels.settingsOpen = false;
                break;
            case 3:
                Panels.openSettings("reset");
                break;
            case 4: {
                console.log("REOPEN", win.excluded.join(","), win.sections[0].key, win.sections[1].ids[0]);
                const row = find(win.contentItem, "area", "sidebar");
                find(row, "text", "Reset").clicked();
                find(row.dialog.contentItem, "text", "Reset").clicked();
                console.log("RESTORED", win.excluded.length, win.sections[0].key, win.sections[0].ids[0]);
                d.bar.position = "left";
                d.apps.iconTheme = "demo";
                d.appearance.uiIcons = "demo";
                d.appearance.palette = "nord";
                Settings.resetArea("layout");
                console.log("LAYOUT", d.bar.position, d.apps.iconTheme, d.appearance.palette);
                Settings.resetArea("icons");
                console.log("ICONS", d.apps.iconTheme, d.appearance.uiIcons, d.appearance.palette);
                Settings.resetArea("colors");
                console.log("COLORS", d.appearance.palette, d.security.allowThemeScripts);
                break;
            }
            case 5:
                Panels.openSettings("about");
                break;
            case 6: {
                const about = find(win.contentItem, "activePane", "about");
                const picker = find(about, "current", "about");
                console.log("RESET_TAB", picker.options.some(o => o.value === "reset"), find(about, "area", "layout").visible);
                picker.selected("reset");
                const row = find(about, "area", "layout");
                d.bar.position = "left";
                find(row, "text", "Reset").clicked();
                console.log("RESET_PROMPT", about.activePane, row.visible, row.dialog.visible);
                find(row.dialog.contentItem, "text", "Cancel").clicked();
                console.log("RESET_CANCEL", d.bar.position);
                Qt.quit();
                break;
            }
            case 7:
                Qt.quit();
                break;
            }
        }
    }
}
""")
            env = dict(os.environ, QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software",
                       FLAMENCO_BIN="/usr/bin/true", XDG_CONFIG_HOME=str(root / "config"),
                       XDG_CACHE_HOME=str(root / "cache"), XDG_STATE_HOME=str(root / "state"))
            result = subprocess.run([QS, "-p", str(shell / "shell.qml")], env=env,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    text=True, timeout=15, check=True)
            for marker in ("EMPTY_SEARCH false", "TYPING true clock", "CLEARED false 0 0 true",
                           "WARNING true false", "CANCEL false", "ENABLED true", "DRAFT bluetooth 0",
                           "HIDDEN_ACTIONS false false", "SIDEBAR_ACTIONS true true true",
                           "ORDER personalization bluetooth", "CANCELED connections network",
                           "EDITING true 0", "SAVED_ACTIONS false false",
                           "REOPEN bluetooth personalization bluetooth", "RESTORED 0 connections network", "LAYOUT top demo nord",
                           "ICONS Flamenco-Material flamenco nord", "COLORS noir true", "RESET_TAB true false",
                           "RESET_PROMPT reset true true", "RESET_CANCEL left"):
                self.assertIn(marker, result.stdout)
            saved = json.loads((root / "config/flamenco/settings.json").read_text())
            self.assertEqual(saved["general"]["hiddenSettingsPages"], [])
            self.assertTrue(saved["security"]["allowThemeScripts"])
            self.assertEqual(saved["appearance"]["palette"], "noir")

    def test_sleep_pane_remembers_independent_timeouts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shell = root / "shell"
            shutil.copytree(ROOT / "shell", shell)
            (shell / "shell.qml").write_text("""
import QtQuick
import Quickshell
import qs.Commons
import qs.Modules.Settings.Pages

ShellRoot {
    FloatingWindow {
        implicitWidth: 640
        implicitHeight: 760
        visible: true
        PowerSettingsPage { id: page; anchors.fill: parent; requestedPane: "sleep" }
        Timer {
            interval: 450
            running: Settings.ready
            function visit(item) {
                if (item.visible && item.key === "autoLock")
                    console.log("AUTO_LOCK", page.activePane);
                if (item.visible && typeof item.setEnabledTimer === "function") {
                    const key = item.key;
                    item.target[key] = ({ screenOffMinutes: 13, screenOffMinutesBattery: 8, idleSuspendAC: 35, idleSuspendBattery: 20 })[key];
                    item.setEnabledTimer(false);
                    console.log("OFF", key, item.target[key]);
                    item.setEnabledTimer(true);
                    console.log("ON", key, item.target[key]);
                }
                for (const child of item.children)
                    visit(child);
            }
            onTriggered: {
                Settings.data.power.allowSleep = true;
                visit(page);
                Settings.flushChanges();
                Qt.quit();
            }
        }
    }
}
""")
            env = dict(os.environ, QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software",
                       FLAMENCO_BIN="/usr/bin/true", XDG_CONFIG_HOME=str(root / "config"),
                       XDG_CACHE_HOME=str(root / "cache"), XDG_STATE_HOME=str(root / "state"))
            result = subprocess.run([QS, "-p", str(shell / "shell.qml")], env=env,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    text=True, timeout=10, check=True)
            self.assertIn("AUTO_LOCK sleep", result.stdout)
            saved = json.loads((root / "config/flamenco/settings.json").read_text())
            for key, minutes in {"screenOffMinutes": 13, "screenOffMinutesBattery": 8,
                                 "idleSuspendAC": 35, "idleSuspendBattery": 20}.items():
                self.assertIn(f"OFF {key} 0", result.stdout)
                self.assertIn(f"ON {key} {minutes}", result.stdout)
                self.assertEqual(saved["power"]["savedIdleMinutes"][key], minutes)
