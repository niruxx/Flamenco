"""The helpers the shell keeps running stop with it, even when it's killed."""
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]


def running(pid):
    try:
        return Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0] != "Z"
    except OSError:
        return False


@unittest.skipUnless(sys.platform == "linux", "Linux only")
class HelperExitTests(unittest.TestCase):
    def test_watchers_end_with_their_parent(self):
        parents = []
        for args in (["lockkeys", "watch"], ["privacy", "watch"]):
            # a stand-in for the shell: starts the helper, says its pid once it's reporting, waits
            code = ("import subprocess, sys, time\n"
                    f"p = subprocess.Popen({[sys.executable, str(ROOT / 'bin/flamenco'), *args]!r}, stdout=subprocess.PIPE)\n"
                    "p.stdout.readline(); print(p.pid, flush=True); time.sleep(60)")
            parents.append(subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE, text=True))
        for parent in parents:
            with self.subTest(parent=parent.args[-1][:80]):
                helper = int(parent.stdout.readline())
                self.addCleanup(lambda pid=helper: running(pid) and os.kill(pid, signal.SIGKILL))
                self.assertTrue(running(helper))
                parent.kill()
                parent.wait()
                parent.stdout.close()
                until = time.monotonic() + 3
                while running(helper) and time.monotonic() < until:
                    time.sleep(0.02)
                self.assertFalse(running(helper))


if __name__ == "__main__":
    unittest.main()
