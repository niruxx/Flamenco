import importlib.machinery
import importlib.util
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader("flamenco_cli", str(ROOT / "bin/flamenco"))
spec = importlib.util.spec_from_loader(loader.name, loader)
flamenco = importlib.util.module_from_spec(spec)
loader.exec_module(flamenco)


class FirewallTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        for name in ("FW_CACHE", "FW_FWD_CACHE"):
            self.enterContext(patch.object(flamenco, name, Path(temp.name) / name))
        self.enterContext(patch.object(flamenco.os, "geteuid", return_value=1000))
        self.enterContext(patch.object(flamenco.shutil, "which", side_effect=lambda name: name))
        self.enterContext(patch.object(flamenco.sys.stdin, "isatty", return_value=False))
        self.run_command = self.enterContext(patch.object(flamenco.subprocess, "run"))

    def test_refresh_only_reads_cache_and_service_state(self):
        with patch.object(flamenco, "unit_state", return_value={"active": True}):
            self.assertFalse(flamenco.firewall_state()["firewalld"]["readable"])
            flamenco.FW_FWD_CACHE.write_text('{"readable":true}')
            flamenco.FW_CACHE.write_text('{"rules":[]}')
            state = flamenco.firewall_state()
            self.assertTrue(state["firewalld"]["readable"])
            self.assertEqual(state["ufw"]["rules"], [])
        self.run_command.assert_not_called()

    def test_denied_actions_stop_after_one_request(self):
        for args in (["load"], ["load-firewalld"],
                     ["apply", "--json", '{"backend":"ufw","ops":[{"op":"enable"}]}']):
            for rc in (126, 127):
                with self.subTest(args=args, rc=rc):
                    self.run_command.reset_mock()
                    self.run_command.return_value = SimpleNamespace(returncode=rc)
                    self.assertEqual(flamenco.cmd_firewall(args), rc)
                    self.run_command.assert_called_once()
                    self.assertEqual(self.run_command.call_args.args[0][0], "pkexec")

    def test_terminal_failure_stops_before_next_command(self):
        flamenco.sys.stdin.isatty.return_value = True
        for codes in ([1], [0, 1]):
            with self.subTest(codes=codes):
                self.run_command.reset_mock()
                self.run_command.side_effect = [SimpleNamespace(returncode=c) for c in codes]
                self.assertEqual(flamenco.cmd_firewall(["load"]), 1)
                self.assertEqual(self.run_command.call_count, len(codes))
                self.assertEqual(self.run_command.call_args_list[0].args[0], ["sudo", "true"])
