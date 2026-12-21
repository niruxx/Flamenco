import shutil
import os
import runpy
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


CLI = Path(__file__).resolve().parents[1] / "bin/flamenco"
ACTIONS = "toggle-window-sticky overview-zoom-cycle toggle-workspace-visibility"


class BiriTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.vanilla = self.root / "niri/config.kdl"
        self.vanilla.parent.mkdir()
        self.vanilla.write_text("// user's original file")
        env = patch.dict(os.environ, {"XDG_CONFIG_HOME": tmp.name, "FLAMENCO_BIRI_PROFILE": "", "NIRI_CONFIG": ""})
        env.start()
        self.addCleanup(env.stop)
        self.cli = runpy.run_path(str(CLI))
        self.run = self.cli["cmd_biri"]
        self.path = self.cli["BIRI_CONFIG"]

    def tearDown(self):
        self.assertEqual(self.vanilla.read_text(), "// user's original file")

    def test_hdr_profile(self):
        render = self.cli["biri_render"]
        base = 'output "DP-1" {\n    scale 2\n}\n'
        spec = {"hdr": "auto"}
        profile = {"outputs": {"DP-1": spec}}
        text = render(base, profile, None)
        self.assertIn('hdr mode="auto" { reference-luminance 203; }', text)
        spec.update(hdr="on", referenceLuminance=160)
        text = render(text, profile, None)
        self.assertEqual(text.count("hdr mode="), 1)
        self.assertIn('hdr mode="on" { reference-luminance 160; }', text)
        text = self.cli["output_icc_text"](text, "DP-1", "/panel.icc", "hdr-icc")
        text = render(text, profile, None)
        self.assertIn('icc-profile "/panel.icc"', text)
        spec["hdr"] = "off"
        text = render(text, profile, None)
        self.assertNotIn("hdr mode=", text)
        self.assertIn("scale 2", text)
        for mode, white in [("invalid", 203), ("auto", 0), ("on", True), ("on", "203;")]:
            spec.update(hdr=mode, referenceLuminance=white)
            with self.assertRaises(ValueError):
                render(text, profile, None)
        outputs = self.cli["display_list"]('[{"name":"DP-1","hdr_supported":true},{"name":"DP-2"}]')
        self.assertEqual([o["hdrSupported"] for o in outputs], [True, False])

    def test_vanilla(self):
        self.assertEqual(self.cli["NIRI_CONFIG"], self.vanilla)
        self.assertNotIn("BIRI", self.cli["build_niri_config"](""))
        with patch.dict(self.run.__globals__, biri_run=lambda *args: "toggle-window-floating"):
            with self.assertRaises(SystemExit):
                self.run(["init"])
        self.assertFalse(self.path.exists())

    def test_profile_guard_and_validation(self):
        def probe(*args):
            if "--help" in args:
                return ACTIONS
            if "workspaces-with-hidden" in args:
                return "[]"
            if args[0] == "validate" and "global-shader" in Path(args[-1]).read_text():
                raise subprocess.CalledProcessError(1, args, stderr="invalid")
            return ""

        with patch.dict(self.run.__globals__, biri_run=probe):
            self.run(["init"])
            old = self.path.read_bytes()
            with self.assertRaises(SystemExit):
                self.run(["init"])
            with self.assertRaises(SystemExit):
                self.run(["set", '{"ring":"pulse"}'])
            os.environ["FLAMENCO_BIRI_PROFILE"] = "1"
            self.assertEqual(runpy.run_path(str(CLI))["NIRI_CONFIG"], self.path)
            with self.assertRaises(SystemExit):
                self.run(["set", '{"filter":"gray"}'])
            self.assertEqual(old, self.path.read_bytes())

    def test_render_and_ordinary_settings(self):
        spec = dict(carousel=True, pads=["Scratch"], wheel=True, ring="pulse",
                    outputs={"DP-1": dict(axis="auto", portrait=True, isolated=True)},
                    keyboards={"External": dict(layout="de")}, apps={"com.test": dict(pad="Scratch", above=True)})
        render = self.cli["biri_render"]
        shader = self.root / "pulse.frag"
        base = self.cli["build_niri_config"]("")
        text = render(base, spec, shader)
        self.assertEqual(text, render(text, spec, shader))
        edited = self.cli["niri_windows_apply"](text, {})
        self.assertEqual(edited.count('workspace "Scratch" { hidden true; }'), 1)
        self.assertIn('main-axis "vertical"', edited)
        self.assertIn('keyboard "External"', edited)
        self.assertIn('open-on-workspace "Scratch"', edited)
        self.assertIn('com\\\\.test', edited)
        self.assertNotIn("main-axis", render(edited, {}, shader))
        self.assertNotIn("hidden true", render(edited, {}, shader))
        for bad in [dict(pads=['x"\nspawn-at-startup']), dict(zoom="0.2 0.5"), dict(filter="unknown")]:
            with self.assertRaises(ValueError):
                render(base, bad, shader)


@unittest.skipUnless(shutil.which("qs"), "Quickshell is needed for the Biri UI")
class BiriSettingsTests(unittest.TestCase):
    def test_biri_panes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shell = root / "shell"
            shutil.copytree(CLI.parents[1] / "shell", shell)
            (shell / "shell.qml").write_text("""
import QtQuick
import Quickshell
import qs.Commons
import qs.Services
import qs.Modules.Settings.Pages
ShellRoot {
    FloatingWindow {
        visible: true
        implicitWidth: 800
        implicitHeight: 700
        BiriPage { id: page; anchors.fill: parent }
        Timer {
            interval: 150
            repeat: true
            running: Settings.ready
            property int step: 0
            onTriggered: {
                if (step === 0) {
                    Biri.info = {version:"Biri", profile:true, spaces:[], settings:{pads:["Scratch"], apps:{"example":{}}, keyboards:{"External":{layout:"de"}}, ring:"pulse", accent:String(Theme.accent)}};
                    Biri.selectedApp = "example";
                }
                console.log("PANE", page.activePane);
                if (++step >= 5) Qt.quit();
                else page.requestedPane = page.availablePanes[step].value;
            }
        }
    }
}
""")
            env = dict(os.environ, NIRI_SOCKET="", QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software",
                       FLAMENCO_BIN="/usr/bin/true", XDG_CONFIG_HOME=str(root / "config"),
                       XDG_CACHE_HOME=str(root / "cache"), XDG_STATE_HOME=str(root / "state"))
            result = subprocess.run(["qs", "-p", str(shell / "shell.qml")], env=env, text=True,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=15)
            self.assertEqual(result.returncode, 0, result.stdout)
            for pane in ("overview", "pads", "effects", "apps", "devices"):
                self.assertIn("PANE " + pane, result.stdout)
            self.assertNotRegex(result.stdout, r"(Biri(Page)?\.qml:|ReferenceError|TypeError)")
