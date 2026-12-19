"""Display options without modifying the running compositor."""
from pathlib import Path
import runpy
import unittest

cli = runpy.run_path(str(Path(__file__).resolve().parents[1] / "bin/flamenco"))


class DisplayOptionsTests(unittest.TestCase):
    def test_primary_preserves_layout_and_comments(self):
        original = ('output "A" { focus-at-startup; scale 1.5; }\n'
                    'output "B" {\n    // focus-at-startup\n    position x=100 y=0\n}\n')
        result = cli["primary_config_text"](original, "B")
        self.assertIn('scale 1.5;', result)
        self.assertIn('// focus-at-startup', result)
        self.assertIn('position x=100 y=0', result)
        self.assertIn('output "B" {\n    focus-at-startup\n', result)
        self.assertEqual(cli["kdl_mask"](result).count("focus-at-startup"), 1)
        self.assertEqual(cli["primary_config_text"](result, "B"), result)

    def test_hdr_capability(self):
        edid = bytearray(256)
        edid[126] = 1
        edid[128:136] = bytes([2, 3, 8, 0, 0xe3, 6, 4, 1])
        self.assertTrue(cli["edid_hdr_pq"](edid))
        edid[134] = 1
        self.assertFalse(cli["edid_hdr_pq"](edid))
        self.assertIsNone(cli["edid_hdr_pq"](edid[:144]))

    def test_color_modes(self):
        output = dict(name="DP-2", scale=1, colorMode="hdredid", bitDepth=10)
        self.assertIn("cm, hdredid, bitdepth, 10", cli["hypr_monitor_line"](output))
        self.assertIn('cm = "hdredid", bitdepth = 10', cli["lua_monitor"](output))
        self.assertNotIn("hdr", str(cli["display_commands"]([output])))
        output["maxBpc"] = 10
        self.assertIn(["niri", "msg", "output", "DP-2", "max-bpc", "10"], cli["display_commands"]([output]))
        self.assertIn("max-bpc 10", cli["display_config_text"]("", [output]))

    def test_new_app_display_preserves_specific_rules_and_layout(self):
        original = ('output "A" { focus-at-startup; }\n'
                    'window-rule { match app-id="editor"; open-on-output "B"; }\n')
        apply = cli["app_output_config_text"]
        first = apply(original, "A")
        self.assertIn('window-rule { open-on-output "A"; }\n' + original, first)
        self.assertEqual(apply(first, "A"), first)
        changed = apply(first, "C")
        self.assertEqual(changed, apply(original, "C"))
        self.assertEqual(apply(changed, ""), original)
        self.assertEqual(apply(original, ""), original)
