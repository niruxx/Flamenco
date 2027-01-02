"""Display options without modifying the running compositor."""
from pathlib import Path
import runpy
import subprocess
import unittest
from unittest.mock import patch

cli = runpy.run_path(str(Path(__file__).resolve().parents[1] / "bin/flamenco"))


class DisplayOptionsTests(unittest.TestCase):
    def test_xwayland_skips_redundant_or_unverifiable_changes(self):
        primary = "DP-2 connected 2560x1440+0+0\nHDMI-A-1 connected primary 1920x1080+0+0\n"
        for query, expected in (
            (subprocess.CompletedProcess([], 0, primary), "matched"),
            (subprocess.CompletedProcess([], 0, "HDMI-A-10 connected primary\nHDMI-A-1 disconnected\n"), "unavailable"),
            (subprocess.CompletedProcess([], 1, primary), "unavailable"),
            (FileNotFoundError(), "unavailable"),
            (subprocess.TimeoutExpired("xrandr", 3), "unavailable"),
        ):
            with self.subTest(query=query), patch("subprocess.run", side_effect=[query]) as run:
                self.assertEqual(cli["sync_xwayland_primary"]("HDMI-A-1"), expected)
                self.assertEqual(run.call_args.args[0], ["xrandr", "--query"])

    def test_xwayland_verifies_primary_independently_of_setter_status(self):
        other = "DP-2 connected primary 2560x1440+0+0\nHDMI-A-1 connected 1920x1080+0+0\n"
        desired = "HDMI-A-1 connected primary 1920x1080+0+0\n"
        for code, after, expected in ((1, desired, "matched"), (0, other, "mismatch"),
                                      (1, other, "mismatch"), (1, "", "unavailable")):
            responses = [subprocess.CompletedProcess([], 0, other), subprocess.CompletedProcess([], code),
                         subprocess.CompletedProcess([], 0, after)]
            with self.subTest(code=code, after=after), patch("time.sleep"), \
                    patch("subprocess.run", side_effect=responses) as run:
                self.assertEqual(cli["sync_xwayland_primary"]("HDMI-A-1"), expected)
                self.assertEqual([c.args[0] for c in run.call_args_list], [
                    ["xrandr", "--query"], ["xrandr", "--output", "HDMI-A-1", "--primary"], ["xrandr", "--query"]])

    def test_xwayland_refresh_only_reads(self):
        query = subprocess.CompletedProcess([], 0, "HDMI-A-1 connected 1920x1080+0+0\n")
        with patch("subprocess.run", side_effect=[query]) as run:
            self.assertEqual(cli["sync_xwayland_primary"]("HDMI-A-1", check_only=True), "mismatch")
            self.assertEqual(run.call_args.args[0], ["xrandr", "--query"])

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

    def test_icc_per_display(self):
        write = cli["output_icc_text"]
        original = ('output "DP-1" { icc-profile "auto"; scale 2; }\n'
                    'output "DP-2" {\n    // icc-profile "unused"\n    hdr mode="on"\n}\n')
        path = '/home/user/Displays/Panel "A"; RGB.icm'
        text = write(original, "DP-2", path)
        for name, expected in (("DP-1", "auto"), ("DP-2", path)):
            block = cli["kdl_block"](text, "output", name)
            self.assertEqual(cli["output_icc_profile"](text, block), expected)
        self.assertEqual(write(text, "DP-2", path), text)
        text = write(text, "DP-2", "auto")
        self.assertIn('hdr mode="on"', text)
        self.assertIn('// icc-profile "unused"', text)
        text = write(text, "DP-1", "off")
        self.assertIn('scale 2;', text)
        self.assertEqual(text.count('icc-profile "auto"'), 1)

    def test_icc_new_output_and_comments(self):
        write = cli["output_icc_text"]
        self.assertEqual(write("", "A", "off"), "")
        text = write("", "A", "auto")
        self.assertIn('icc-profile "auto"', text)
        text = text.replace('"auto"', '"auto" // measured')
        self.assertIn('// measured', write(text, "A", "off"))
        self.assertIn('icc-profile "~/Panel.icc" // measured', write(text, "A", "~/Panel.icc"))

    def test_icc_intent_and_hdr_are_independent(self):
        write = cli["output_icc_text"]
        for hdr in ('hdr mode="auto" // keep', 'hdr mode="on" { reference-luminance 160; } // keep'):
            text = 'output "A" {\n    icc-profile "auto"\n    ' + hdr + '\n}\n'
            path = '/tmp/HDR; "A".icc'
            text = write(text, "A", path, "hdr-icc")
            for intent in cli["ICC_INTENTS"]:
                text = write(text, "A", intent, "icc-intent")
                block = cli["kdl_block"](text, "output", "A")
                child = cli["hdr_child_block"](text, block)
                read = cli["output_icc_profile"]
                self.assertEqual(read(text, block), "auto")
                self.assertEqual(read(text, block, "icc-intent"), intent)
                self.assertEqual(read(text, child), path)
                self.assertEqual(write(text, "A", path, "hdr-icc"), text)
            text = write(text, "A", "off", "hdr-icc")
            self.assertEqual(text.count("icc-profile"), 1)
            self.assertIn("// keep", text)
            if "160" in hdr:
                self.assertIn("reference-luminance 160", text)

    def test_hdr_signal(self):
        from io import BytesIO
        import struct
        table = bytes(128) + struct.pack(">I4sII", 1, b"cicp", 144, 12)
        for signal, valid in [(bytes([16, 0, 1]), True), (bytes([16, 0, 0]), False),
                              (bytes([13, 0, 1]), False), (b"", False)]:
            self.assertEqual(cli["hdr_icc_signal"](BytesIO(table + b"cicp" + bytes(5) + signal)), valid)

    def test_hdr_capability(self):
        edid = bytearray(256)
        edid[126] = 1
        edid[128:136] = bytes([2, 3, 8, 0, 0xe3, 6, 4, 1])
        self.assertTrue(cli["edid_hdr_pq"](edid))
        edid[134] = 1
        self.assertFalse(cli["edid_hdr_pq"](edid))
        self.assertIsNone(cli["edid_hdr_pq"](edid[:144]))

    def test_biri_hdr_modes(self):
        text = 'output "DP-2" {\n    scale 1.5\n}\n'
        for mode in ("auto", "on", "off"):
            text = cli["output_hdr_text"](text, "DP-2", mode)
            block = cli["kdl_block"](text, "output", "DP-2")
            self.assertEqual(cli["output_hdr_mode"](text, block), mode)
            self.assertIn("scale 1.5", text)
            self.assertEqual(cli["output_hdr_text"](text, "DP-2", mode), text)
        nested = 'output "DP-2" {\n    hdr {\n        reference-luminance 160\n    }\n}\n'
        updated = cli["output_hdr_text"](nested, "DP-2", "on")
        self.assertIn('hdr mode="on"', updated)
        self.assertIn('reference-luminance 160', updated)
        self.assertNotIn('reference-luminance', cli["output_hdr_text"](updated, "DP-2", "off"))

    def test_hdr_brightness(self):
        write = cli["output_hdr_text"]
        original = 'output "A" {\n    hdr mode="auto" // keep\n    scale 2\n}\n'
        text = write(original, "A", "auto", 160)
        self.assertIn('hdr mode="auto" { reference-luminance 160; } // keep', text)
        text = write(text, "A", "on", 255)
        self.assertEqual(text.count("reference-luminance"), 1)
        self.assertIn("scale 2", text)
        self.assertEqual(cli["output_hdr_white"](text, cli["kdl_block"](text, "output", "A")), 255)
        self.assertEqual(write(text, "A", "on", 255), text)
        inline = 'output "A" { scale 2; hdr mode="on"; position x=0 y=0; }'
        self.assertEqual(write(inline, "A", "on", 203),
                         inline.replace('mode="on"', 'mode="on" { reference-luminance 203; }'))
        for invalid in (0, 10001, True, "200"):
            with self.assertRaises(ValueError):
                write(original, "A", "auto", invalid)

    def test_hypr_brightness(self):
        output = dict(name="DP-2", scale=1, colorMode="hdr", bitDepth=10, sdrBrightness=1.25)
        self.assertIn("sdrbrightness, 1.25", cli["hypr_monitor_line"](output))
        self.assertIn("sdrbrightness = 1.25", cli["lua_monitor"](output))
        output["colorMode"] = "srgb"
        for writer in ("hypr_monitor_line", "lua_monitor"):
            self.assertNotIn("sdrbrightness", cli[writer](output))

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
