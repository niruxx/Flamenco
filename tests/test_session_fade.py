"""Log in and out with the real session animations and an isolated config."""
import json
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

ShellRoot {
    id: root
    function state() { return [SessionFx.mode, SessionFx.plain, SessionFx.preset, SessionFx.cover].join(" "); }
    Component.onCompleted: { SessionFx.startup(); console.log("START", state()); }
    Timer { running: true; interval: 550; onTriggered: console.log("LOGIN", root.state(), SessionFx.revealBar) }
    Timer {
        running: true
        interval: 3000
        onTriggered: {
            console.log("DESKTOP", SessionFx.mode === "", SessionFx.cover, SessionFx.revealBar);
            SessionFx.playOutro("Logging out", () => { console.log("ACTION", root.state()); Qt.quit(); }, false);
            console.log("LOGOUT", root.state());
        }
    }
}
"""


@unittest.skipUnless(QS, "Quickshell is needed for the session animation test")
class SessionFadeTests(unittest.TestCase):
    def play(self, session):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / "shell/Commons", root / "Commons")
            (root / "Services").mkdir()
            shutil.copy(ROOT / "shell/Services/SessionFx.qml", root / "Services")
            (root / "shell.qml").write_text(SHELL)
            if session is not None:
                config = root / "config/flamenco/settings.json"
                config.parent.mkdir(parents=True)
                config.write_text(json.dumps({"configVersion": 30, "session": session}))
            env = dict(os.environ, FLAMENCO_INTRO="1", QT_QPA_PLATFORM="offscreen",
                       XDG_CONFIG_HOME=str(root / "config"), XDG_CACHE_HOME=str(root / "cache"))
            return subprocess.run([QS, "-p", str(root / "shell.qml")], env=env, text=True, timeout=12,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT).stdout

    def expect(self, session, *lines):
        out = self.play(session)
        for line in lines:
            self.assertIn(line, out)

    def test_default_fades_in_and_out(self):
        self.expect(None, "START intro true fade 1", "LOGIN intro true fade", "DESKTOP true 0 1",
                    "LOGOUT outro true fade 0", "ACTION outro true fade 1")

    def test_saved_screens_still_play(self):
        self.expect({"intro": "bloom", "outro": "curtain", "welcome": True, "goodbye": True, "slideIn": True, "duration": 400},
                    "START intro true fade 1", "LOGIN intro false bloom 1 0", "DESKTOP true 0",
                    "LOGOUT outro false curtain 0", "ACTION outro false curtain 1")

    def test_none_plays_nothing(self):
        self.expect({"intro": "none", "outro": "none"}, "LOGIN  true fade 0 1", "ACTION  true fade 0")
