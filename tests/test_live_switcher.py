import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(os.getenv("FLAMENCO_TEST_LIVE") and os.getenv("NIRI_SOCKET"),
                     "opt in on Niri with FLAMENCO_TEST_LIVE=1 to open two animated test windows")
class LiveSwitcherTest(unittest.TestCase):
    def test_capture_and_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shell = root / "shell"
            shutil.copytree(ROOT / "shell", shell)
            shutil.copy(ROOT / "tests/fixtures/live_switcher.qml", shell / "shell.qml")
            (root / "flamenco").mkdir()
            (root / "flamenco/settings.json").write_text('{"configVersion":24,"switcher":{"previews":false}}')
            # Run the real palette update on a scratch config without reloading the desktop.
            config = root / "config.kdl"
            config.write_text("layout { gaps 8; }\n")
            wrapper = root / "cli"
            wrapper.write_text('#!/bin/sh\nunset NIRI_SOCKET\nexec "$TEST_CLI" "$@"\n')
            wrapper.chmod(0o700)
            env = dict(os.environ, XDG_CONFIG_HOME=tmp, XDG_CACHE_HOME=tmp, XDG_STATE_HOME=tmp,
                       FLAMENCO_BIN=str(wrapper), TEST_CLI=str(ROOT / "bin/flamenco"), NIRI_CONFIG=str(config))
            result = subprocess.run(["qs", "-p", str(shell)], env=env, text=True, timeout=12,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            report = re.search(r"CHECKLIVE true true (\d+) true (\d+) (#\w+) (#\w+)", result.stdout)
            self.assertIsNotNone(report, result.stdout)
            self.assertGreater(min(int(report[1]), int(report[2])), 2)
            self.assertIn("DROPOUTS 0 0", result.stdout)
            self.assertIn("STOPPED 0 0 0 0", result.stdout)
            self.assertIn(f'active-color "{report[3]}"', config.read_text())
            self.assertIn(f'urgent-color "{report[4]}"', config.read_text())
