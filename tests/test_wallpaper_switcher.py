import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("qs") and os.getenv("WAYLAND_DISPLAY"), "requires Quickshell on Wayland")
class WallpaperPickerTest(unittest.TestCase):
    def test_thumbnail_clicks_and_keyboard_controls(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shell = root / "shell"
            shutil.copytree(ROOT / "shell", shell)
            (root / "flamenco").mkdir()
            folder = root / "images"
            folder.mkdir()
            from PIL import Image
            for i, color in enumerate(["red", "blue", "green", "orange", "pink"]):
                Image.new("RGB", (80, 50), color).save(folder / f"{i}.png")
            (root / "flamenco/settings.json").write_text(json.dumps({
                "configVersion": 25, "wallpaper": {"dir": str(folder), "current": str(folder / "0.png"),
                "picker": "cardpaper", "duration": 500, "perScreen": True}}))
            (shell / "shell.qml").write_text("""
import QtQuick
import Quickshell
import qs.Modules.WallpaperPicker
import qs.Services
ShellRoot {
    WallpaperCarousel {}
    WallpaperPicker {}
    // panels are built when first opened
    Component.onCompleted: Panels.build("wallpaper", Quickshell.screens[0].name)
}
""")
            grid = shell / "Modules/WallpaperPicker/WallpaperPicker.qml"
            grid.write_text("import QtTest\n" + grid.read_text().replace("        id: panel", """
        id: panel
        mask: Region {}
        Component.onCompleted: contentItem.opacity = 0
        TestEvent { id: clicker }
        Timer {
            running: panel.shouldShow
            interval: 600
            onTriggered: {
                const cell = thumbs.itemAtIndex(0);
                clicker.mouseClick(cell, cell.width / 2, cell.height / 2, Qt.LeftButton, Qt.NoModifier, 1);
                if (!panel.shouldShow && Wallpapers.forScreen(panel.modelData.name) === cell.modelData)
                    console.log("GRID_OK");
                Qt.quit();
            }
        }""", 1).replace("WallpaperGrid {", "WallpaperGrid { id: thumbs", 1))
            picker = shell / "Modules/WallpaperPicker/WallpaperCarousel.qml"
            # Keep input inside the test shell without grabbing the desktop keyboard.
            source = picker.read_text().replace("import QtQuick\n", "import QtQuick\nimport QtTest\n", 1)
            source = source.replace("shown ? WlrKeyboardFocus.Exclusive : WlrKeyboardFocus.None", "WlrKeyboardFocus.None")
            source = source.replace("        id: win", """
        id: win
        mask: Region {}
        Component.onCompleted: contentItem.opacity = 0
        TestEvent { id: input }
        Timer {
            interval: 180
            running: win.modelData === Quickshell.screens[0]
            repeat: true
            property int step: 0
            function check(ok, why) {
                if (!ok) {
                    console.error("FAILED", step, why);
                    Qt.quit();
                }
            }
            onTriggered: {
                if (step === 0) {
                    if (!Settings.ready || win.files.length < 5) return;
                    Panels.open("wallpaper", win.screenName);
                } else if (step === 3 || step === 12) {
                    check(paperStrip.visible && paperStrip.x < 0
                          && paperStrip.x + paperStrip.width > win.width
                          && paperStrip.border.width === 0, "edge-to-edge strip without side borders");
                    const i = step === 3 ? 1 : 3;
                    const card = view.itemAtIndex(i);
                    check(!!card, "neighbor");
                    input.mouseClick(card, card.width * 0.8, card.height / 2, Qt.LeftButton, Qt.NoModifier, 1);
                    check(!win.shown && win.applied === win.files[i], "click applies and closes");
                } else if (step === 4 || step === 13) {
                    Panels.open("wallpaper", win.screenName);
                } else if (step === 7 || step === 16) {
                    const i = step === 7 ? 2 : 4;
                    view.currentIndex = i;
                    check(win.applied !== win.files[i], "browse");
                    keys.handleKey({key: Qt.Key_Space, isAutoRepeat: false});
                    check(win.shown && win.applied === win.files[i], "space keeps picker open");
                } else if (step === 8) {
                    check(backdrop.item.confirmation > 0, "animation");
                    check(backdrop.item.blend > 0 && backdrop.item.blend < 1, "crossfade");
                } else if (step === 10) {
                    check(top.visible && top.opacity === 1 && bottomTools.visible && bottomTools.opacity === 1, "controls");
                    view.currentIndex = 1;
                    keys.handleKey({key: Qt.Key_Return, isAutoRepeat: true});
                    check(win.shown && win.applied === win.files[2], "ignore repeat");
                    keys.handleKey({key: Qt.Key_Return, isAutoRepeat: false});
                    check(!win.shown && win.applied === win.files[1], "enter applies and closes");
                } else if (step === 11) {
                    Settings.data.wallpaper.picker = "cards";
                    Panels.open("wallpaper", win.screenName);
                } else if (step === 17) {
                    win.apply(1);
                } else if (step === 21) {
                    check(win.applied === win.files[1], "last selection");
                    check(String(backdrop.item.current.path) === Wallpapers.stillUrl(win.applied), "final image");
                    Settings.data.wallpaper.picker = "carousel";
                } else if (step === 25) {
                    const side = view.itemAtIndex(2);
                    input.mouseClick(side, side.width * 0.85, side.height / 2, Qt.LeftButton, Qt.NoModifier, 1);
                    check(!win.shown && win.applied === win.files[2], "carousel applies and closes");
                    console.log("PICKER_OK");
                } else if (step === 27) {
                    Settings.data.wallpaper.picker = "grid";
                    Panels.open("wallpaper", win.screenName);
                }
                step++;
            }
        }""", 1)
            picker.write_text(source)
            env = dict(os.environ, XDG_CONFIG_HOME=tmp, XDG_CACHE_HOME=tmp, XDG_STATE_HOME=tmp,
                       FLAMENCO_BIN="/usr/bin/true")
            result = subprocess.run(["timeout", "8", "qs", "-p", str(shell)], env=env, text=True, timeout=10,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            self.assertIn("PICKER_OK", result.stdout)
            self.assertIn("GRID_OK", result.stdout)
            self.assertNotRegex(result.stdout, "FAILED|TypeError|ReferenceError|Binding loop")
