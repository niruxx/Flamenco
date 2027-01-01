import runpy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


class KeyringTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.service = root / "org.freedesktop.secrets.service"
        self.wallet = root / "kwalletrc"
        self.wallet.write_text("original")
        self.cmd = runpy.run_path(str(Path(__file__).resolve().parents[1] / "bin/flamenco"))["cmd_keyring"]
        self.cmd.__globals__.update(CONFIG_DIR=root / "flamenco", XDG_CONFIG=root,
                                    KEYRING_PREF=root / "flamenco/keyring-provider",
                                    SECRETS_OVERRIDE=self.service, keyring_bin=lambda k: "/bin/" + k)
        self.old = "# flamenco-keyring: kde\n[D-BUS Service]\nName=org.freedesktop.secrets\nExec=/usr/bin/kwalletd6\n"

    @patch("subprocess.Popen")
    def test_switch_and_reset(self, launch):
        self.service.write_text("custom")
        for kind in ("gnome", "kde"):
            self.cmd.__globals__["run_out"] = lambda cmd: "b true"
            self.cmd(["use", kind])
            self.cmd(["start"])
            self.cmd.__globals__["run_out"] = lambda cmd: ""
            self.cmd(["start"])
            launch.assert_not_called()
            self.cmd.__globals__["run_out"] = lambda cmd: "b false"
            self.cmd(["start"])
            self.assertEqual(launch.call_args.args[0][0], "/bin/" + kind)
            launch.reset_mock()
            self.cmd(["use", "default"])
            self.cmd(["start"])
            launch.assert_not_called()
            self.assertEqual(self.service.read_text(), "custom")
            self.assertEqual(self.wallet.read_text(), "original")

    def test_cleanup(self):
        self.service.write_text(self.old + "# edited\n")
        with self.assertRaises(SystemExit):
            self.cmd(["cleanup"])
        self.assertEqual(self.service.read_text(), self.old + "# edited\n")
        self.service.write_text(self.old)
        self.cmd(["cleanup"])
        backup = Path(str(self.service) + ".flamenco-backup")
        self.assertFalse(self.service.exists())
        self.assertEqual(backup.read_text(), self.old)
        self.service.symlink_to(backup)
        self.assertFalse(self.cmd.__globals__["legacy_keyring_override"]())
        self.service.unlink()
        self.service.write_text(self.old)
        with self.assertRaises(SystemExit):
            self.cmd(["cleanup"])
        self.assertEqual(self.service.read_text(), self.old)
