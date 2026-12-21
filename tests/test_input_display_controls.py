"""Exercise Niri settings without changing a running session."""
from pathlib import Path
import runpy
import shutil
import subprocess
import unittest
from unittest.mock import patch

cli = runpy.run_path(str(Path(__file__).resolve().parents[1] / "bin/flamenco"))


class InputDisplayControls(unittest.TestCase):
    def test_tablet_and_pinch(self):
        original = 'input {\n    tablet { map-to-output "DP-2"; }\n}\n'
        write = cli["apply_pointer_input"]
        read = cli["pointer_settings"]
        text = write(original, dict(read(original), tabletFocusedWindow=True, touchPinch=1.65))
        self.assertTrue(read(text)["tabletFocusedWindow"])
        self.assertEqual(read(text)["touchPinch"], 1.65)
        self.assertEqual(write(text, read(text)), text)
        text = write(text, dict(read(text), tabletFocusedWindow=False, touchPinch=1))
        self.assertNotIn("pinch-sensitivity", text)
        self.assertNotIn("map-to-focused-window", text)
        self.assertIn('map-to-output "DP-2"', text)

    def test_inline_pinch_preserves_other_gestures(self):
        text = 'input {\n touchpad { tap; pinch-sensitivity 1.2; natural-scroll; }\n}\n'
        settings = cli["pointer_settings"](text)
        self.assertTrue(settings["touchNatural"])
        text = cli["apply_pointer_input"](text, dict(settings, touchPinch=1))
        self.assertNotIn("pinch-sensitivity", text)
        self.assertIn("tap;", text)
        self.assertIn("natural-scroll;", text)

    def test_monitor_focus(self):
        write = cli["niri_windows_apply"]
        read = cli["niri_windows_get"]
        text = write("", dict(focusFollowsMouse=True, focusOutputsOnly=True))
        self.assertTrue(read(text)["focusOutputsOnly"])
        text = write(text, dict(focusFollowsMouse=True))
        self.assertFalse(read(text)["focusOutputsOnly"])
        self.assertTrue(read(text)["focusFollowsMouse"])
        self.assertNotIn("focus-follows-mouse", write(text, {}))

    def test_last_display_cannot_be_leased(self):
        command = cli["cmd_display"]
        mock = {"compositor": lambda: "niri", "niri_accepts": lambda _: True,
                "NIRI_CONFIG": Path(__file__), "leased_outputs": lambda _: set(),
                "display_list": lambda: [dict(name="DP-1", enabled=True, physical=[300, 200])],
                "display_save": lambda *args, **kwargs: self.fail("saved unsafe lease")}
        with patch.dict(command.__globals__, mock), self.assertRaises(SystemExit):
            command(["drm-lease", "DP-1", "on"])

    def test_lease_and_depth(self):
        lease = cli["lease_config_text"]
        display = cli["display_config_text"]
        text = lease('output "VR" { scale 2; }\n', "VR", True)
        self.assertEqual(cli["leased_outputs"](text), {"VR"})
        spec = [{"name": "VR", "enabled": False, "drmLease": True}]
        self.assertEqual(cli["display_commands"](spec), [])
        self.assertEqual(display(text, spec), text)
        text = display(text, [{"name": "DP-1", "maxBpc": 10}])
        self.assertIn("max-bpc 10", text)
        text = display(text, [{"name": "DP-1", "maxBpc": 0}])
        self.assertNotIn("max-bpc", text)
        self.assertIn("scale 2;", text)
        self.assertNotIn("drm-lease", lease(text, "VR", False))

    @unittest.skipUnless(shutil.which("niri"), "requires niri")
    def test_validate(self):
        if not cli["niri_accepts"]('input { touchpad { pinch-sensitivity 1.5; }; tablet { map-to-focused-window; }; focus-follows-mouse outputs-only=true; }\noutput "DP-2" { drm-lease; max-bpc 10; }'):
            self.skipTest("requires a Niri build supporting all five options")
        text = cli["apply_pointer_input"]("", dict(tabletFocusedWindow=True, touchPinch=2))
        text = cli["niri_windows_apply"](text, dict(focusFollowsMouse=True, focusOutputsOnly=True))
        text = cli["display_config_text"](text, [{"name": "DP-1", "maxBpc": 10}])
        text = cli["lease_config_text"](text, "DP-2", True)
        check = subprocess.run(["niri", "validate", "-c", "/dev/stdin"], input=text,
                               text=True, capture_output=True)
        self.assertEqual(check.returncode, 0, check.stderr)
