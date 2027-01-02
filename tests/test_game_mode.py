"""Game Mode follows the focused game without changing saved desktop preferences."""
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
import qs.Modules.Settings.Pages
import qs.Modules.ControlCenter

ShellRoot {
    FloatingWindow {
        visible: true
        implicitWidth: 640
        implicitHeight: 720
        GamingPage { id: page; anchors.fill: parent }
        TileGrid { id: grid; width: 420 }
        Timer {
            function tile(item) {
                if (item.title === "Game Mode") return item;
                for (const child of item.children) {
                    const hit = tile(child);
                    if (hit) return hit;
                }
                return null;
            }
            interval: 400
            running: Settings.ready
            function focus(id) {
                Niri.windows = [{ id: 42, app_id: id, workspace_id: 1 }];
                Niri.focusedWindowId = 42;
            }
            onTriggered: {
                const cfg = Settings.data.gaming;
                focus("steam_app_730");
                console.log("DEFAULT", page.activePane, GameMode.active, cfg.keepAwake);
                cfg.autoGameMode = true;
                console.log("AUTO", GameMode.active, GameMode.pauseWallpaper, GameMode.keepAwake, Mako.quiet);
                console.log("POPUPS", Notifs.shouldPopup(null, 1), Notifs.shouldPopup(null, 2),
                    Notifs.shouldPopup({popup:"always"}, 1), Notifs.shouldPopup({popup:"never"}, 2));
                cfg.keepAwake = true;
                cfg.hideOsd = true;
                Niri.workspaces = [{ id: 1, is_focused: true }];
                Niri.focusedWindowId = null;
                console.log("PANEL", GameMode.keepAwake, GameMode.hideOsd, Toggles.caffeine, Notifs.dnd);
                GameMode.toggle();
                console.log("DISMISS", GameMode.active, GameMode.keepAwake, Mako.quiet, Notifs.shouldPopup(null, 1));
                focus("Steam");
                console.log("CLIENT", GameMode.active);
                focus("steam_app_730");
                console.log("RETURN", GameMode.active);
                focus("org.test.flamenco-game");
                console.log("DESKTOP", GameMode.active);
                focus("org.test.flamenco-utility");
                console.log("UTILITY", GameMode.active);
                focus("Game.exe");
                cfg.extraGameIds = "another, game.EXE";
                console.log("CUSTOM", GameMode.active);
                cfg.autoGameMode = false;
                console.log("END", GameMode.active, GameMode.pauseWallpaper, GameMode.hideOsd);
                Toggles.caffeine = true;
                Notifs.setDnd(true);
                const button = tile(grid);
                if (!button) {
                    Qt.quit();
                    return;
                }
                button.clicked();
                focus("editor");
                console.log("MANUAL", GameMode.active, button.on);
                button.clicked();
                console.log("PRESERVE", GameMode.active, Toggles.caffeine, Notifs.dnd, Mako.quiet);
                Qt.quit();
            }
        }
    }
}
"""


@unittest.skipUnless(QS, "Quickshell is needed to exercise Game Mode")
class GameModeTests(unittest.TestCase):
    def test_activation_and_restoration(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shell = root / "shell"
            shutil.copytree(ROOT / "shell", shell)
            (shell / "shell.qml").write_text(SHELL)
            config = root / "config/flamenco/settings.json"
            config.parent.mkdir(parents=True)
            config.write_text('{"control":{"grid":[{"id":"gameMode","w":1}]}}')
            apps = root / "share/applications"
            apps.mkdir(parents=True)
            for name, categories in (("game", "Game;"), ("utility", "Game;Utility;")):
                (apps / f"org.test.flamenco-{name}.desktop").write_text(
                    f"[Desktop Entry]\nType=Application\nName={name}\nExec=/usr/bin/true\nCategories={categories}\n")
            env = dict(os.environ, XDG_DATA_HOME=str(root / "share"), QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software",
                       FLAMENCO_BIN="/usr/bin/true", XDG_CONFIG_HOME=str(root / "config"),
                       XDG_CACHE_HOME=str(root / "cache"), XDG_STATE_HOME=str(root / "state"),
                       DBUS_SESSION_BUS_ADDRESS="unix:path=/nonexistent", XDG_CURRENT_DESKTOP="Umbriel",
                       UMBRIEL_SOCKET=str(root / "socket"))
            out = subprocess.run([QS, "-p", str(shell / "shell.qml")], env=env, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, text=True, timeout=15)
            self.assertEqual(out.returncode, 0, out.stdout)
            self.assertNotRegex(out.stdout, r"TypeError|ReferenceError|Binding loop|Unable to assign")
            for marker in ("DEFAULT mode false false", "AUTO true true false true",
                           "POPUPS false true true false", "PANEL true true false false",
                           "DISMISS false false false true", "CLIENT false", "RETURN true",
                           "DESKTOP true", "UTILITY false", "CUSTOM true", "END false false false", "MANUAL true true",
                           "PRESERVE false true true true"):
                self.assertIn(marker, out.stdout)
