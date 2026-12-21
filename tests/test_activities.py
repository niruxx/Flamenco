import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
QS = shutil.which("qs")


@unittest.skipUnless(QS and os.getenv("WAYLAND_DISPLAY"), "requires Quickshell on Wayland")
class ActivityTest(unittest.TestCase):
    def test_activity_clock(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "flamenco").mkdir()
            shell = root / "shell"
            shutil.copytree(ROOT / "shell", shell)
            clock = shell / "Services/ActivityClock.qml"
            clock.write_text(clock.read_text().replace("Paths.runDir", "Paths.stateDir")
                             .replace('"notify-send"', '"/usr/bin/true"'))
            (shell / "shell.qml").write_text("""
import QtQuick
import Quickshell
import qs.Services
import qs.Modules.Extras
import qs.Modules.Bar.Widgets
ShellRoot {
    ActivityPanel {}
    Island {}
    MediaMini { id: chip }
    Timer {
        interval: 350
        running: true
        repeat: true
        property int step: 0
        function check(value, reason) {
            if (!value) {
                console.error("FAILED", reason);
                Qt.quit();
            }
        }
        onTriggered: {
            const clock = ActivityClock;
            if (step === 0) {
                check(clock.parseDuration("1:05") === 65 && !clock.parseDuration("1:60"), "duration");
                clock.start(402, "Pasta");
                check(clock.display === "6:42" && Activities.title === "Pasta" && chip.showActivity, "bar");
                clock.toggle();
                clock.extend();
                check(!clock.running && clock.seconds === 462, "paused extension");
            } else if (step === 1) {
                clock.toggle();
                check(clock.running, "resume");
                clock.cancel();
                clock.start(0, "");
                check(clock.running && !clock.countdown, "stopwatch");
                clock.cancel();
                clock.start(1, "Finish");
            } else if (step === 6) {
                check(clock.finished && clock.display === "0:00", "expiry");
                clock.extend();
                check(clock.running && clock.seconds === 60, "restart");
                clock.cancel();
                check(!clock.active, "cancel");
                Recorder.elapsed = 123;
                Recorder.recording = true;
                check(Activities.primary === "record" && Activities.time === "2:03", "recording");
                Recorder.recording = false;
                console.log("ACTIVITIES_OK");
                Qt.quit();
            }
            step++;
        }
    }
}
""")
            env = dict(os.environ, XDG_CONFIG_HOME=tmp, XDG_CACHE_HOME=tmp, XDG_STATE_HOME=tmp,
                       FLAMENCO_BIN=str(ROOT / "bin/flamenco"))
            result = subprocess.run([QS, "-p", str(shell)], env=env, text=True, timeout=10,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            self.assertIn("ACTIVITIES_OK", result.stdout)
            self.assertNotRegex(result.stdout, "FAILED|TypeError|ReferenceError|Binding loop|Cannot assign")
