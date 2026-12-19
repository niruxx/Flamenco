import importlib.machinery
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch
from uuid import uuid4


ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader("flamenco_cli", str(ROOT / "bin/flamenco"))
spec = importlib.util.spec_from_loader(loader.name, loader)
flamenco = importlib.util.module_from_spec(spec)
loader.exec_module(flamenco)


class ScreenSharingTests(unittest.TestCase):
    def setUp(self):
        self.entries = {str(uuid4()): {owner: ["yes"]}
                        for owner in ("Steam", "Steam", "Other", "")}
        self.entries["unrelated"] = {"Steam": ["yes"]}
        self.enterContext(patch.object(flamenco, "screencast_store", self.store))

    def store(self, method, token=None):
        if method == "List":
            return list(self.entries)
        if method == "Lookup":
            return self.entries[token]
        self.assertEqual(method, "Delete")
        del self.entries[token]

    def test_list_groups_choices_without_exposing_tokens(self):
        with patch("builtins.print") as output:
            flamenco.cmd_portals(["shares"])
            output.assert_called_once_with('["", "Other", "Steam"]')

    def test_revoke_only_selected_app(self):
        flamenco.cmd_portals(["revoke-share", "Steam"])
        self.assertEqual(set(flamenco.saved_screencasts()), {"Other", ""})
        self.assertIn("unrelated", self.entries)

    def test_empty_id_does_not_revoke_every_app(self):
        flamenco.cmd_portals(["revoke-share", ""])
        self.assertEqual(set(flamenco.saved_screencasts()), {"Other", "Steam"})
