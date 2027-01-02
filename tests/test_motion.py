"""Exercise transitions with an isolated settings file and no visible panels."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
QS = shutil.which("qs") or shutil.which("quickshell")


@unittest.skipUnless(QS, "requires Quickshell")
class MotionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.shell = self.root / "shell"
        shutil.copytree(ROOT / "shell", self.shell)

    def check_shell(self, qml, wayland=False):
        (self.shell / "shell.qml").write_text(qml)
        env = dict(os.environ, XDG_CONFIG_HOME=str(self.root), XDG_CACHE_HOME=str(self.root),
                   XDG_STATE_HOME=str(self.root), FLAMENCO_BIN="/usr/bin/true")
        if not wayland:
            env["QT_QPA_PLATFORM"] = "offscreen"
        result = subprocess.run([QS, "-p", str(self.shell)], env=env, timeout=10,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        self.assertIn("MOTION_OK", result.stdout)
        self.assertNotRegex(result.stdout, r"TypeError|ReferenceError|Binding loop|Unable to assign")

    def test_reversal_and_disabled_motion(self):
        self.check_shell("""
import QtQuick
import Quickshell
import qs.Commons
import qs.Widgets
ShellRoot {
    RevealProgress { id: reveal; area: "control"; shown: false }
    PageEntrance { id: page; area: "calendar" }
    Timer {
        running: Settings.ready
        interval: 100
        repeat: true
        property int step: 0
        onTriggered: {
            const a = Settings.data.appearance;
            const before = reveal.v;
            switch (step++) {
            case 0:
                a.motionDurations = {enter: 1000, exit: 1000, move: 1000};
                reveal.shown = true;
                page.play();
                return;
            case 1:
                reveal.shown = false;
                if (before <= 0 || before >= 1 || reveal.v !== before || !(page.contentOpacity > 0 && page.contentOpacity < 1))
                    break;
                reveal.shown = true;
                if (reveal.v !== before) break;
                a.animSpeed = 0;
                return;
            case 2:
                if (before !== 1) break;
                reveal.shown = false;
                page.play();
                if (reveal.v !== 0 || page.progress !== 1) break;
                a.animSpeed = 1;
                a.motionStyle = "minimal";
                if (Theme.revealScale(0, 0.1) !== 1) break;
                a.motionAreas = {control: 0};
                reveal.shown = true;
                if (reveal.v !== 1) break;
                console.log("MOTION_OK");
                break;
            }
            Qt.quit();
        }
    }
}
""")

    @unittest.skipUnless(os.getenv("WAYLAND_DISPLAY"), "requires Wayland")
    def test_detail_survives_back_transition(self):
        path = self.shell / "Modules/ControlCenter/ControlCenter.qml"
        source = path.read_text().replace("height: pager.height", "id: detailLoader\n                    height: pager.height")
        path.write_text(source.replace("        id: panel", """
        id: panel
        Timer {
            running: Settings.ready
            interval: 450
            repeat: true
            property int step: 0
            onTriggered: {
                if (step++ === 0) {
                    Panels.controlDetail = "dnd";
                } else if (step === 2) {
                    const outgoing = detailLoader.item;
                    Panels.controlDetail = "";
                    if (!outgoing || pager.slide !== 1 || detailLoader.item !== outgoing)
                        Qt.quit();
                } else {
                    if (pager.slide === 0 && !detailLoader.item)
                        console.log("MOTION_OK");
                    Qt.quit();
                }
            }
        }""", 1))
        self.check_shell("""
import QtQuick
import Quickshell
import qs.Services
import qs.Modules.ControlCenter
ShellRoot {
    ControlCenter {}
    Component.onCompleted: Panels.build("control", Quickshell.screens[0].name)
}
""", wayland=True)

    def test_carousel_wrap_and_retarget(self):
        self.check_shell("""
import QtQuick
import Quickshell
import qs.Commons
import qs.Services
import qs.Modules.Switcher as UI
ShellRoot {
    Item {
        id: host
        property bool shown: true
        property real p: 1
        property bool previews: false
        function wsOf(w) { return null; }
        function appName(w) { return w.title; }
        function itemBorderW(sel) { return 1; }
        function itemBorder(sel) { return "grey"; }
        function itemBg(sel) { return "black"; }
        UI.WindowCarousel {
            id: carousel
            sw: host
            width: 1128
            height: 350
            cardCount: 5
            deckWidth: 1128
        }
    }
    Timer {
        running: Settings.ready
        interval: 100
        repeat: true
        property int step: 0
        onTriggered: {
            switch (step++) {
            case 0:
                Settings.data.appearance.motionDurations = {shape: 500};
                Switcher.list = Array.from({length: 7}, (_, i) => ({title: "Test " + i, id: i}));
                Switcher.index = 6;
                return;
            case 1:
                const at = carousel.position;
                if (!(at < 0 && at > -1)) break;
                Switcher.index = 0;
                if (carousel.position !== at) break;
                interval = 700;
                return;
            case 2:
                if (carousel.position !== 0) break;
                Settings.data.appearance.motionStyle = "minimal";
                Switcher.index = 1;
                if (carousel.position !== 1) break;
                console.log("MOTION_OK");
                break;
            }
            Qt.quit();
        }
    }
}
""")
