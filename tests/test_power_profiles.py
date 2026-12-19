"""Power provider selection without modifying the host power profile."""
import importlib.machinery
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

loader = importlib.machinery.SourceFileLoader("flamenco_cli", str(Path(__file__).resolve().parents[1] / "bin/flamenco"))
cli = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
loader.exec_module(cli)

try:
    from gi.repository import Gio
except ImportError:
    Gio = None


class PowerProfileTests(unittest.TestCase):
    def test_provider_detection(self):
        with patch.object(Path, "exists", return_value=False):
            for binary, name in (("tuned-adm", "tuned"), ("tuned-ppd", "tuned-ppd"),
                                 ("powerprofilesctl", "power-profiles-daemon"), ("", "")):
                with patch.object(cli.shutil, "which", side_effect=lambda cmd: cmd == binary):
                    self.assertEqual(cli.installed_power_provider(), name)
        with patch.object(cli.shutil, "which", return_value=None), patch.object(
                Path, "exists", lambda path: path.name == "tuned-ppd.service"):
            self.assertEqual(cli.installed_power_provider(), "tuned-ppd")

    def test_bridge_takes_precedence(self):
        for name in cli.PPD_NAMES:
            self.assertEqual(cli.power_backend([name, "com.redhat.tuned"]), "ppd")
            self.assertEqual(cli.power_backend([name]), "ppd")
        self.assertEqual(cli.power_backend([]), "")

    @unittest.skipUnless(Gio, "Requires python-gobject")
    def test_native_switch(self):
        with patch.object(Gio, "bus_get_sync") as connect:
            calls = connect.return_value.call_sync
            calls.return_value.unpack.side_effect = [
                (["com.redhat.tuned"],), (["balanced", "powersave"],),
                ((True, ""),), ("powersave",)]
            result = cli.power_profiles("power-saver")
            self.assertEqual(result["current"], "power-saver")
            self.assertEqual(result["choices"], ["power-saver", "balanced"])
            self.assertEqual(calls.call_args_list[2].args[3], "switch_profile")
            self.assertEqual(calls.call_args_list[2].args[4].unpack(), ("powersave",))

    def test_kvantum_is_opt_in(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(cli, "CONFIG_DIR", Path(tmp)):
            self.assertFalse(cli.kvantum_selected())
            for style, enabled, expected in (("Breeze", True, False), ("kvantum", True, True),
                                             ("kvantum", False, False)):
                (Path(tmp) / "settings.json").write_text(json.dumps({"apps": {"qt": enabled, "qtStyle": style}}))
                self.assertEqual(cli.kvantum_selected(), expected)
