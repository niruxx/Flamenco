"""Check the settings countdown with a recording stub instead of taking screenshots."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

QS = shutil.which("qs") or shutil.which("quickshell")


@unittest.skipUnless(QS, "Quickshell required")
class ScreenshotTests(unittest.TestCase):
    def test_countdown_cancel_and_immediate_capture(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shell = root / "shell"
            shutil.copytree(Path(__file__).resolve().parents[1] / "shell", shell)
            stub = root / "capture"
            stub.write_text('#!/bin/sh\nif [ "$1" = screenshot ]; then echo "$@" >> "$LOG"; fi\n')
            stub.chmod(0o755)
            (shell / "shell.qml").write_text("""
import QtQuick
import Quickshell
import qs.Commons
import qs.Services
ShellRoot {
    Timer {
        running: Settings.ready
        repeat: true
        interval: 100
        property int step: 0
        onTriggered: {
            if (Screenshot.busy)
                return;
            switch (step++) {
            case 0:
                Panels.settingsOpen = true;
                Settings.data.screenshot.delay = 2;
                Screenshot.fromSettings("window");
                Screenshot.cancel();
                console.log("CANCEL", Screenshot.remaining, Panels.settingsOpen);
                Screenshot.fromSettings("screen");
                break;
            case 1:
                console.log("RESTORED", Panels.settingsOpen);
                Settings.data.screenshot.delay = 0;
                Screenshot.fromSettings("region");
                break;
            default:
                Qt.quit();
            }
        }
    }
    Connections {
        target: Screenshot
        function onRemainingChanged() { console.log("TICK", Screenshot.remaining); }
    }
}
""")
            env = dict(os.environ, QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software",
                       LOG=str(root / "log"), FLAMENCO_BIN=str(stub), XDG_CONFIG_HOME=str(root / "config"),
                       XDG_CACHE_HOME=str(root / "cache"), XDG_STATE_HOME=str(root / "state"))
            result = subprocess.run([QS, "-p", str(shell / "shell.qml")], env=env,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    text=True, timeout=12, check=True)
            for marker in ["CANCEL 0 true", "TICK 2", "TICK 1", "RESTORED true"]:
                self.assertIn(marker, result.stdout)
            self.assertEqual((root / "log").read_text().splitlines(),
                             ["screenshot screen --delay 0", "screenshot region --delay 0"])


class CopyTextTests(unittest.TestCase):
    def run_cli(self, tools, lang="es_ES.UTF-8"):
        with tempfile.TemporaryDirectory() as tmp:
            bin_dir = Path(tmp) / "bin"
            bin_dir.mkdir()
            for name, body in tools.items():
                (bin_dir / name).write_text("#!/bin/sh\n" + body + "\n")
                (bin_dir / name).chmod(0o755)
            for name in ("sh", "cat"):
                (bin_dir / name).symlink_to(shutil.which(name))
            env = {"PATH": str(bin_dir), "HOME": tmp, "LANG": lang, "T": tmp}
            r = subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / "bin/flamenco"), "screenshot", "text"],
                               env=env, capture_output=True, text=True, timeout=20)
            clip = Path(tmp) / "clip"
            args = Path(tmp) / "args"
            return r, clip.read_text() if clip.exists() else None, args.read_text() if args.exists() else ""

    TOOLS = {"slurp": "echo '10,20 300x40'", "grim": "echo \"$@\" >> $T/args; echo picture",
             "tesseract": "if [ \"$1\" = --list-langs ]; then echo list; echo eng; echo spa; echo osd; exit; fi\n"
                          "cat > /dev/null; echo \"$@\" >> $T/args\ncase \"$*\" in *'psm 6') echo 'Hola mundo';; esac",
             "wl-copy": "cat > $T/clip"}

    def test_words_reach_the_clipboard(self):
        r, clip, args = self.run_cli(self.TOOLS)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(clip, "Hola mundo")
        self.assertIn("-g 10,20 300x40", args)
        self.assertIn("-l spa+eng", args)

    def test_cancelled_and_missing_tools(self):
        r, clip, _ = self.run_cli({**self.TOOLS, "slurp": "exit 1"})
        self.assertEqual((r.returncode, clip), (1, None))
        r, clip, _ = self.run_cli({k: v for k, v in self.TOOLS.items() if k != "tesseract"})
        self.assertIn("needs tesseract", r.stderr)
        self.assertIsNone(clip)


