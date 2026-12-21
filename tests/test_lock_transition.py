"""Run the lock animation state machine without locking the user's session."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("qs") and os.getenv("WAYLAND_DISPLAY"), "requires Quickshell on Wayland")
class LockTransitionTest(unittest.TestCase):
    def test_exit_and_relock(self):
        with tempfile.TemporaryDirectory() as tmp:
            shell = Path(tmp) / "shell"
            shutil.copytree(ROOT / "shell", shell)
            layout = shell / "Services/LoginLayout.qml"
            layout.write_text(layout.read_text().replace("/usr/lib/flamenco-greeter/widgets.py", str(shell / "no-helper")))
            lock = shell / "Modules/Lock/Lock.qml"
            # Never request a session lock or map the overlay in this test.
            source = lock.read_text().split("    DisplayPower {")[0] + "}\n"
            self.assertEqual(source.count("locked: root.locked"), 1)
            source = source.replace("locked: root.locked", "locked: false")
            source = source.replace("visible: root.cover > 0", "visible: false")
            source = source.replace("Fingerprint.refresh();", "")
            lock.write_text(source)
            (shell / "shell.qml").write_text("""
import QtQuick
import Quickshell
import qs.Commons
import qs.Modules.Lock
ShellRoot {
    Lock { id: state }
    LockSurface { id: surface; ctx: state; width: 1000; height: 800; output: Quickshell.screens[0] }
    Timer {
        running: true
        interval: 500
        onTriggered: {
            Settings.data.lock.fingerprint = false;
            state.lock();
            state.buffer = "test";
            state.editWidgets();
            if (!surface.editing || state.buffer || !state.locked)
                return Qt.quit();
            state.editingWidgets = false;
            if (surface.editing || !state.locked)
                return Qt.quit();
            state.editWidgets();
            state.granted();
            if (surface.editing || !state.locked || !state.unlocking || state.buffer || state.cover !== 1)
                return Qt.quit();
            state.lock();
            if (!state.locked || state.unlocking || state.cover !== 0)
                return Qt.quit();
            retry.start();
        }
    }
    Timer {
        id: retry
        interval: 400
        onTriggered: {
            if (!state.locked || surface.p !== 1)
                return Qt.quit();
            state.granted();
        }
    }
    Connections {
        target: state
        function onLockedChanged() {
            if (!state.locked && state.cover > 0 && state.exitProgress === 1)
                console.log("SECURE_EXIT");
        }
        function onCoverChanged() {
            if (!state.locked && state.cover === 0)
                instant.start();
        }
    }
    Timer {
        id: instant
        interval: 10
        onTriggered: {
            Settings.data.appearance.animSpeed = 0;
            state.lock();
            state.granted();
            check.start();
        }
    }
    Timer {
        id: check
        interval: 60
        onTriggered: {
            if (!state.locked && !state.unlocking && state.cover === 0)
                console.log("NO_MOTION_OK");
            Qt.quit();
        }
    }
    Timer { running: true; interval: 3500; onTriggered: Qt.quit() }
}
""")
            env = dict(os.environ, XDG_CONFIG_HOME=tmp, XDG_CACHE_HOME=tmp, XDG_STATE_HOME=tmp,
                       FLAMENCO_BIN="/usr/bin/false")
            result = subprocess.run(["qs", "-p", str(shell)], env=env, text=True, timeout=10,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            self.assertIn("SECURE_EXIT", result.stdout)
            self.assertIn("NO_MOTION_OK", result.stdout)
            self.assertNotIn("TypeError", result.stdout)
