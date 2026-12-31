"""Umbriel, Sway, Scroll, Mango and labwc: generated configs, and the adapters against stand-in sockets."""
import importlib.machinery
import importlib.util
import json
import os
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader("flamenco_wm", str(ROOT / "bin/flamenco"))
spec = importlib.util.spec_from_loader(loader.name, loader)
flamenco = importlib.util.module_from_spec(spec)
loader.exec_module(flamenco)

SOCKETS = {"umbriel": "UMBRIEL_SOCKET", "sway": "SWAYSOCK", "mango": "MANGO_INSTANCE_SIGNATURE",
           "scroll": "SCROLLSOCK", "labwc": "WAYLAND_DISPLAY"}
CLEAN = {k: v for k, v in os.environ.items() if k not in (*flamenco.COMPOSITOR_ENV.values(), "XDG_CURRENT_DESKTOP")}
MODE = {"w": 2560, "h": 1440, "r": 143998, "preferred": True}
OUTPUT = {"name": "DP-1", "enabled": True, "mode": MODE, "scale": 1.25, "transform": "90", "x": 0, "y": 0, "vrr": True}


class Server:
    """Listens on a Unix socket and answers every connection with `serve(connection)`."""

    def __init__(self, path, serve):
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.bind(str(path))
        self.sock.listen()
        threading.Thread(target=self.run, args=(serve,), daemon=True).start()

    def run(self, serve):
        while True:
            try:
                conn, _ = self.sock.accept()
            except OSError:
                return
            threading.Thread(target=self.one, args=(serve, conn), daemon=True).start()

    @staticmethod
    def one(serve, conn):
        with conn:
            try:
                serve(conn)
            except OSError:
                pass


class Case(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name)
        self.enterContext(patch.object(flamenco, "XDG_CONFIG", self.tmp))
        self.enterContext(patch.object(flamenco, "CONFIG_DIR", self.tmp / "flamenco"))
        for name in ("NIRI_CONFIG", "HYPR_CONFIG", "HYPR_LUA"):     # never the ones in use
            self.enterContext(patch.object(flamenco, name, self.tmp / name))
        self.enterContext(patch.object(flamenco, "pick_terminal", return_value="foot"))

    def session(self, name, serve=None):
        env = {**CLEAN, SOCKETS[name]: str(self.tmp / "s"), "XDG_CONFIG_HOME": str(self.tmp)}
        self.enterContext(patch.dict(os.environ, env, clear=True))
        if serve:
            self.addCleanup(Server(self.tmp / "s", serve).sock.close)
        return flamenco.WMS[name]()

    def configured(self, name):
        wm = self.session(name)
        self.enterContext(patch.object(flamenco.WMS[name], "check", return_value=""))
        self.enterContext(patch.object(flamenco.WMS[name], "validate", return_value=""))
        self.enterContext(patch.object(flamenco.WMS[name], "reload"))
        with patch("builtins.print"):
            flamenco.cmd_wm_config(name, [])
        return wm


class DetectionTests(unittest.TestCase):
    def detect(self, **env):
        with patch.dict(os.environ, {**CLEAN, **env}, clear=True):
            return flamenco.compositor()

    def test_detection(self):
        self.assertEqual(self.detect(), "niri")
        for name, var in flamenco.COMPOSITOR_ENV.items():
            self.assertEqual(self.detect(**{var: "x"}), name)
            self.assertEqual(self.detect(XDG_CURRENT_DESKTOP=name), name)
        # nested: the outer session's variable is still there
        self.assertEqual(self.detect(NIRI_SOCKET="x", UMBRIEL_SOCKET="x", XDG_CURRENT_DESKTOP="umbriel"), "umbriel")
        self.assertEqual(self.detect(SWAYSOCK="x", NIRI_SOCKET="x", XDG_CURRENT_DESKTOP="niri"), "niri")
        self.assertEqual(self.detect(SWAYSOCK="x", SCROLLSOCK="x"), "scroll")      # it sets both
        self.assertEqual(self.detect(LABWC_PID="9", NIRI_SOCKET="x", XDG_CURRENT_DESKTOP="labwc:wlroots"), "labwc")

    def test_shell_uses_the_same_variables(self):
        qml = (ROOT / "shell/Services/Niri.qml").read_text()
        for name, var in flamenco.COMPOSITOR_ENV.items():
            self.assertIn(f'{name}: "{var}"', qml)


class ConfigTests(Case):
    RULE = {"app": "org.gnome.Nautilus", "title": "a, b", "floating": "yes", "width": "50%", "height": "50%", "opacity": 0.9}

    def fill(self, wm):
        wm.update(windows=flamenco.window_norm({"gaps": 7, "blur": True, "workspaces": [{"name": "web", "output": "DP-1"}],
                                                "windowRules": [self.RULE]}),
                  outputs={"DP-1": {k: v for k, v in OUTPUT.items() if k != "name"}}, primary="DP-1",
                  pointer=flamenco.pointer_norm({}), cursor={"theme": "Adwaita", "size": 32},
                  shortcuts=[{"key": "Mod+T", "type": "command", "value": 'notify-send "a, b; $HOME"'},
                             {"key": "Super+Q", "type": "none"}])
        return wm.file.read_text()

    def test_umbriel_first_import_shortcuts(self):
        saved = {s["key"]: s for s in flamenco.DEFAULT_SHORTCUTS}
        keys = ["Mod+L", "Alt+Tab", "Alt+Shift+Tab", "Mod+Ctrl+V"]
        shortcuts = [saved[k] for k in keys]
        flamenco.CONFIG_DIR.mkdir()
        (flamenco.CONFIG_DIR / "settings.json").write_text(json.dumps({"keyboard": {"shortcuts": shortcuts}}))
        wm = self.configured("umbriel")
        binds = tomllib.loads(wm.file.read_text())["keybinds"]
        self.assertEqual(binds["Mod+Comma"]["action"], "spawn flamenco settings")
        self.assertEqual(wm.state()["shortcuts"], flamenco.DEFAULT_SHORTCUTS)
        wm.update(shortcuts=shortcuts)
        with patch("builtins.print"):
            flamenco.cmd_wm_config("umbriel", [])
        self.assertEqual(wm.state()["shortcuts"], shortcuts)

    def test_umbriel(self):
        wm = self.configured("umbriel")
        self.assertEqual(tomllib.loads(wm.config.read_text())["include"]["files"], ["flamenco.toml"])
        d = tomllib.loads(self.fill(wm))
        self.assertEqual(d["layout"]["gap"], 7)
        self.assertEqual(d["output"]["DP-1"], {"enabled": True, "mode": "2560x1440@143.998", "position": [0, 0], "scale": 1.25,
                                               "transform": "90", "vrr": "always", "focus_at_startup": True})
        self.assertEqual(d["workspace"], [{"name": "web", "home_output": "DP-1"}])
        self.assertEqual(d["keybinds"]["Mod+T"]["action"], 'spawn notify-send "a, b; $HOME"')
        self.assertEqual(d["keybinds"]["Mod+Q"], "spawn true")      # Umbriel's own binding would stay
        self.assertEqual(d["keybinds"]["Mod+Escape"], "spawn true")
        self.assertIn({"width": 0.5, "height": 0.5}, [r.get("default_floating_size") for r in d["window_rule"]])
        self.assertNotIn("(?i)", wm.file.read_text())

    def test_sway(self):
        wm = self.configured("sway")
        text = self.fill(wm)
        self.assertIn('output "DP-1" enable mode 2560x1440@143.998Hz position 0 0 scale 1.25 transform 270 adaptive_sync on', text)
        self.assertIn('bindsym Mod4+1 workspace number "1: web"', text)
        self.assertNotIn("Mod4+q ", text)
        keys = [next(w for w in l.split()[1:] if not w.startswith("--")).lower() for l in text.splitlines() if l.startswith("bindsym")]
        self.assertEqual(len(keys), len(set(keys)))
        script = next(l for l in text.splitlines() if "Mod4+t " in l).split()[-1]
        self.assertEqual(Path(script).read_text(), '#!/bin/sh\nnotify-send "a, b; $HOME"\n')

    def test_scroll(self):
        text = self.fill(self.configured("scroll"))
        for line in ("bindsym Mod4+bracketleft move left nomode", "bindsym Mod4+r cycle_size h next", "bindsym Mod4+c align center",
                     "bindsym --no-repeat Mod4+o scale_workspaces toggle", "default_decoration border_radius 12 shadow true",
                     "exec scrollmsg focus output \"DP-1\""):
            self.assertIn(line, text.splitlines())
        self.assertNotIn("layout toggle", text)         # Sway's; Scroll has no such command

    def test_labwc(self):
        import xml.etree.ElementTree as ET
        wm = self.session("labwc")
        wm.dir.mkdir()
        (wm.dir / "autostart").write_text("mine\n")
        self.enterContext(patch.object(flamenco.Labwc, "reload"))
        with patch("builtins.print"):
            flamenco.cmd_wm_config("labwc", [])
        wm.config.write_text(wm.config.read_text().replace("<labwc_config>", "<labwc_config>\n<!-- my own -->", 1))
        self.fill(wm)
        self.fill(wm)
        text = wm.config.read_text()
        self.assertIn("<!-- my own -->", text)
        self.assertEqual(text.count(wm.BEGIN), 1)
        root = ET.fromstring(text)
        self.assertEqual(root.findtext("core/gap"), "7")
        self.assertEqual([n.text for n in root.findall("desktops/names/name")][:3], ["web", "2", "3"])
        binds = {k.get("key"): k.find("action").attrib for k in root.findall("keyboard/keybind")}
        self.assertEqual(binds["W-1"], {"name": "GoToDesktop", "to": "web"})
        self.assertEqual(binds["W-minus"], {"name": "ResizeRelative", "right": "-10%"})
        self.assertNotIn("W-q", binds)
        self.assertTrue(binds["W-t"]["command"].endswith(".sh"))
        autostart = (wm.dir / "autostart").read_text()
        self.assertTrue(autostart.startswith("mine\n"))
        self.assertIn("wlr-randr --output DP-1 --on --mode 2560x1440@143.998Hz --pos 0,0 --scale 1.25 --transform 90", autostart)
        self.assertEqual(autostart.count("flamenco run"), 1)
        self.assertIn("XKB_DEFAULT_LAYOUT=us\n", (wm.dir / "environment.d/flamenco.env").read_text())

    def test_mango(self):
        wm = self.configured("mango")
        lines = self.fill(wm).splitlines()
        self.assertIn("monitor_rule=name:^[Dd][Pp]-1$,width:2560,height:1440,refresh:143.998,x:0,y:0,scale:1.25,rr:1,vrr:1,primary:1", lines)
        self.assertIn("tag_rule=id:1,monitor_name:DP-1,no_hide:1,layout_name:scroller", lines)
        self.assertTrue(all(len(l) < 256 for l in lines))
        self.assertTrue(any(l.startswith("window_rule=is_floating:1,width:0.5") and l.endswith("title:[Aa]. [Bb]") for l in lines))
        self.assertTrue(next(l for l in lines if l.startswith("bind=SUPER,T,")).endswith(".sh"))

    def test_rejected_settings_change_nothing(self):
        for name in SOCKETS:
            with self.subTest(name):
                wm = self.configured(name)
                before = wm.file.read_text(), wm.state_file.read_text()
                with patch.object(type(wm), "validate", return_value="line 3"), self.assertRaisesRegex(ValueError, "line 3"):
                    wm.update(windows=flamenco.window_norm({"gaps": 33}))
                self.assertEqual((wm.file.read_text(), wm.state_file.read_text()), before)
                with self.assertRaisesRegex(ValueError, "used twice"):
                    wm.update(shortcuts=[{"key": k, "type": "command", "value": "x"} for k in ("Mod+X", "Super+x")])

    def test_own_config_is_backed_up_and_required(self):
        wm = self.session("sway")
        wm.dir.mkdir()
        wm.config.write_text("mine\n")
        with patch("sys.stderr"), self.assertRaises(SystemExit):
            wm.update(windows={})
        self.assertFalse(wm.file.exists())
        with patch("builtins.print"), patch.object(flamenco.Sway, "validate", return_value=""):
            flamenco.cmd_wm_config("sway", [])
        self.assertEqual([p.read_text() for p in wm.dir.glob("config.bak-*")], ["mine\n"])
        # an included config is the user's from here on
        wm.config.write_text("mine too\ninclude flamenco.conf\n")
        with patch("builtins.print"), patch.object(flamenco.Sway, "validate", return_value=""):
            flamenco.cmd_wm_config("sway", [])
        self.assertIn("mine too", wm.config.read_text())

    def test_terminal_change(self):
        wm = self.configured("mango")
        self.assertIn(str(wm.file), flamenco.terminal_rebind("kitty"))
        self.assertIn("bind=SUPER,T,spawn_shell,kitty", wm.file.read_text())

    def test_terminal_set_changes_keys_and_default_app(self):
        wm = self.configured("mango")
        apps = Path(self.tmp) / "data/applications"
        apps.mkdir(parents=True)
        for name in ("vesper", "other"):
            (apps / f"{name}.desktop").write_text(
                f"[Desktop Entry]\nType=Application\nName={name}\nExec={name}\nCategories=System;TerminalEmulator;\n")
        lst = Path(self.tmp) / "xdg-terminals.list"
        lst.write_text("other.desktop\n")
        with patch.object(flamenco, "data_dirs", return_value=[apps.parent]), \
                patch.object(flamenco, "XDG_CONFIG", lst.parent), \
                patch.object(flamenco.shutil, "which", return_value="/usr/bin/vesper"):
            flamenco.terminal_set("vesper --working-directory /tmp", settings_too=False)
        self.assertEqual(lst.read_text(), "vesper.desktop\nother.desktop\n")
        self.assertIn("bind=SUPER,T,spawn_shell,vesper --working-directory /tmp", wm.file.read_text())


class SeedTests(Case):
    def test_displays_carry_over_from_niri(self):
        shown = {**OUTPUT, "current": MODE, "vrrSupported": True, "vrrEnabled": True}
        with patch.dict(os.environ, {**CLEAN, "NIRI_SOCKET": "x"}, clear=True), \
                patch.object(flamenco, "display_list", return_value=[shown]):
            out = flamenco.wm_seed()["outputs"]["DP-1"]
        self.assertEqual((out["mode"], out["scale"], out["transform"], out["vrr"]), (MODE, 1.25, "90", True))
        with patch.dict(os.environ, CLEAN, clear=True):
            self.assertNotIn("outputs", flamenco.wm_seed())

    def test_wheel_switched_off(self):
        wm = self.session("umbriel")
        text = "\n".join(wm.render({"workspaceScroll": {"enabled": False}}))
        self.assertIn('"Mod+WheelUp" = "spawn true"', text)
        tomllib.loads(text)


class UmbrielTests(Case):
    WS = [{"id": "a", "name": "web", "named": True, "index": 1, "output": "DP-1", "active": True, "focused": True, "urgent": False, "focused_window": "w1"},
          {"id": "b", "name": "2", "named": False, "index": 2, "output": "DP-1", "active": False, "focused": False, "urgent": False},
          {"id": "gone", "name": "x", "named": True, "index": None, "output": None, "active": False, "focused": False, "urgent": False}]
    WINDOW = {"id": "w1", "app_id": "foot", "title": "t", "workspace": "a", "pid": 5, "floating": False, "active": True, "focused": True,
              "urgent": False, "x": 1, "y": 2, "w": 300, "h": 400}

    SCREEN = {"name": "DP-1", "enabled": True, "scale": 1.5, "transform": "normal", "focused": True,
              "physical_size": {"width_mm": 600, "height_mm": 340}, "position": {"x": 0, "y": 0},
              "modes": [{"width": 2560, "height": 1440, "refresh_mhz": 143998, "preferred": True, "current": True}]}

    def setUp(self):
        super().setUp()
        self.sent = []

    def serve(self, conn):
        f = conn.makefile("rb")
        for line in f:
            msg = json.loads(line)
            if msg["cmd"] == "subscribe":
                for event, data in (("workspaces", self.WS), ("windows", [self.WINDOW]), ("overview", {"open": True}),
                                    ("keyboard_layout", {"names": ["us", "de"], "current_index": 1})):
                    conn.sendall(json.dumps({"event": event, "data": data}).encode() + b"\n")
                continue
            if msg["cmd"] not in ("windows", "workspaces", "keyboard-layouts"):
                self.sent.append(msg)
            if msg["cmd"] == "color":
                conn.sendall(json.dumps({"ok": self.color()}).encode() + b"\n")
                continue
            reply = {"windows": [self.WINDOW], "workspaces": self.WS, "outputs": [self.SCREEN],
                     "keyboard-layouts": {"names": ["us", "de", "fr"], "current_index": 1}}.get(msg["cmd"], {})
            conn.sendall(json.dumps({"ok": reply}).encode() + b"\n")

    def test_actions(self):
        wm = self.session("umbriel", self.serve)
        wm.perform(["close-window", "--id", "w1"])
        wm.perform(["focus-workspace", "--workspace-id", "b", "--output", "DP-1", "2"])
        wm.perform(["set-window-width", "--id", "w1", "+5%"])
        wm.perform(["quit", "--skip-confirmation"])
        self.assertEqual(self.sent, [
            {"cmd": "action", "action": "window-close", "window": "w1"},
            {"cmd": "action", "action": "workspace-switch", "workspace": 2, "output": "DP-1"},
            {"cmd": "action", "action": "window-modify-primary-extent", "delta": 0.05},
            {"cmd": "action", "action": "session-quit", "skip_confirmation": True}])
        self.sent.clear()
        wm.perform(["fullscreen-window", "--id", "w2"])     # focused only: there and back
        self.assertEqual([(m["action"], m.get("window")) for m in self.sent],
                         [("window-focus", "w2"), ("window-toggle-fullscreen", None), ("window-focus", "w1")])

    def test_color_profile(self):
        wm = self.session("umbriel", self.serve)
        wm.config.parent.mkdir(parents=True)
        wm.config.write_text(wm.include + "\n")
        self.enterContext(patch.object(flamenco.WMS["umbriel"], "validate", return_value=""))
        profile = str(ROOT / "shell/assets/icc/warm.icc")
        # what Umbriel would report after loading the file; it falls back to EDID for one it can't use
        def color():
            out = tomllib.loads(wm.file.read_text()).get("output", {}).get("DP-1", {}) if wm.file.is_file() else {}
            got = out.get("color_profile", "none")
            return {"outputs": [{"name": "DP-1", "color_profile": got,
                                 "color_profile_resolved": "edid" if self.reject and got != "none" else got}]}
        self.reject, self.color = False, color
        icc = lambda value: flamenco.wm_display(wm, ["icc", "DP-1", value])
        icc(profile)
        out = tomllib.loads(wm.file.read_text())["output"]["DP-1"]
        self.assertEqual((out["color_profile"], out["sdr_gamut"], out["scale"]), (profile, "srgb", 1.5))
        self.assertEqual(wm.outputs()[0]["iccProfile"], profile)
        flamenco.wm_display(wm, ["save", "--json", json.dumps([{**OUTPUT, "scale": 2}])])   # a new layout keeps it
        self.assertEqual(wm.outputs()[0]["iccProfile"], profile)
        icc("off")
        self.assertNotIn("color_profile", tomllib.loads(wm.file.read_text())["output"]["DP-1"])
        self.assertEqual(wm.outputs()[0]["iccProfile"], "off")
        self.reject = True
        with self.assertRaises(flamenco.WMError):
            icc(profile)
        self.assertEqual(wm.outputs()[0]["iccProfile"], "off")      # put back
        with self.assertRaises(SystemExit), patch("sys.stderr"):
            icc(str(ROOT / "README.md"))

    def test_focused_workspace_stays(self):
        wm = self.session("umbriel", self.serve)    # back_and_forth would leave it
        wm.perform(["focus-workspace", "--workspace-id", "a", "--output", "DP-1", "1"])
        self.assertEqual(self.sent, [])
        with self.assertRaises(flamenco.WMError):
            wm.perform(["focus-workspace", "--workspace-id", "gone", "--output", "", "1"])

    def test_previous_layout_wraps_forward(self):
        self.session("umbriel", self.serve).perform(["switch-layout", "prev"])
        self.assertEqual([m["action"] for m in self.sent], ["keyboard-layout-next"] * 2)

    def test_bridge_process(self):
        self.session("umbriel", self.serve)
        p = subprocess.Popen([sys.executable, str(ROOT / "bin/flamenco"), "wm", "events", "--stdin"], text=True,
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.addCleanup(lambda: (p.kill(), p.wait(), p.stdout.close(), p.stderr.close()))
        state = {}
        for _ in range(4):
            state.update(json.loads(p.stdout.readline()))
        self.assertEqual([(w["id"], w["idx"], w["name"]) for w in state["workspaces"]], [("a", 1, "web"), ("b", 2, "")])
        self.assertEqual(state["windows"][0]["layout"]["window_size"], [300, 400])
        self.assertTrue(state["windows"][0]["is_focused"] and state["overviewOpen"])
        self.assertEqual((state["layouts"], state["layoutIndex"]), (["us", "de"], 1))
        p.stdin.write('["no-such-action"]\n["toggle-overview"]\n')
        p.stdin.close()                         # the shell went away: so does the bridge
        self.assertEqual(p.wait(10), 0)
        self.assertEqual(self.sent, [{"cmd": "action", "action": "overview-toggle"}])


class SwayTests(Case):
    TREE = {"nodes": [
        {"name": "__i3", "nodes": [{"name": "__i3_scratch", "nodes": [], "floating_nodes": [{"id": 9, "pid": 1, "type": "floating_con", "name": "s"}]}]},
        {"name": "DP-1", "nodes": [{"name": "1: web", "nodes": [{"id": 3, "nodes": [
            {"id": 4, "pid": 7, "app_id": "foot", "name": "t", "focused": True, "type": "con", "rect": {"x": 0, "y": 0, "width": 10, "height": 20}},
            {"id": 5, "pid": 8, "app_id": None, "window_properties": {"class": "Steam"}, "name": "S", "type": "con"}]}]}]}]}
    WS = [{"name": "1: web", "num": 1, "visible": True, "focused": True, "urgent": False, "output": "DP-1"}]
    OUT = [{"name": "DP-1", "active": True, "power": True, "focused": True, "make": "M", "model": "X", "scale": 1.0, "transform": "90",
            "modes": [{"width": 1920, "height": 1080, "refresh": 60000}], "current_mode": {"width": 1920, "height": 1080, "refresh": 60000},
            "rect": {"x": 0, "y": 0, "width": 1080, "height": 1920}, "adaptive_sync_status": "disabled"}]

    def setUp(self):
        super().setUp()
        self.sent = []
        self.wm = self.session("sway", self.serve)

    def serve(self, conn):
        send = lambda kind, d: conn.sendall(b"i3-ipc" + struct.pack("=II", len(json.dumps(d)), kind) + json.dumps(d).encode())
        while len(head := conn.recv(14, socket.MSG_WAITALL)) == 14:
            size, kind = struct.unpack("=II", head[6:])
            body = conn.recv(size, socket.MSG_WAITALL).decode() if size else ""
            if kind == 0:
                self.sent.append(body)
            send(kind, {0: [{"success": "bad" not in body, "error": "no"}], 1: self.WS, 2: {"success": True}, 3: self.OUT, 4: self.TREE,
                        120: getattr(self, "OVERVIEW", {}), 100: [{"type": "keyboard", "xkb_layout_names": ["English", "German"], "xkb_active_layout_index": 1}]}[kind])
            if kind == 2:
                send(0x80000003, {"change": "title"})

    def test_state(self):
        class Stop(Exception):
            pass
        got = []

        def emit(p):
            got.append(p)
            if len(got) == 4:       # layouts, power, state, and the state after the event
                raise Stop
        with self.assertRaises(Stop):
            self.wm.watch(emit)
        self.assertEqual(got[0], {"layouts": ["English", "German"], "layoutIndex": 1})
        self.assertEqual(got[1], {"outputsAsleep": False})
        self.assertEqual(got[2], got[3])
        self.assertEqual([(w["id"], w["idx"], w["name"], w["is_focused"]) for w in got[3]["workspaces"]], [("1: web", 1, "web", True)])
        self.assertEqual([(w["id"], w["app_id"], w["workspace_id"]) for w in got[3]["windows"]],
                         [(9, "", None), (4, "foot", "1: web"), (5, "Steam", "1: web")])
        self.assertEqual(self.wm.focused_window_geometry(), "0,0 10x20")

    def test_actions(self):
        self.wm.perform(["focus-window", "--id", "4"])
        self.wm.perform(["move-window-to-workspace", "--window-id", "4", "--workspace-id", '2: a"b', "--output", "DP-1", "2"])
        self.wm.perform(["set-window-height", "--id", "4", "-40"])
        self.assertEqual(self.sent, ["[con_id=4] focus", '[con_id=4] move container to workspace "2: a\\"b"',
                                     "[con_id=4] resize shrink height 40 px"])
        with self.assertRaises(flamenco.WMError):
            self.wm.perform(["toggle-overview"])
        with self.assertRaises(flamenco.WMError):
            self.wm.send("bad")

    def test_rotation_is_counter_clockwise_in_flamenco(self):
        out = self.wm.outputs()[0]
        self.assertEqual((out["transform"], out["current"]["r"], out["focused"]), ("270", 60000, True))
        self.wm.apply_outputs([{"name": "DP-1", "enabled": True, "transform": "270"}])
        self.assertEqual(self.sent[-1], 'output "DP-1" enable transform 90')


class ScrollTests(SwayTests):
    """Scroll speaks Sway's protocol, plus its own messages and column commands."""
    OVERVIEW = {"scroller": {"overview": True}}

    def session(self, name, serve=None):
        return super().session("scroll", serve)

    def test_state(self):
        self.assertEqual(self.wm.extra_state(), {"overviewOpen": True})
        self.assertEqual(len(self.wm.snapshot()["windows"]), 3)

    def test_actions(self):
        self.wm.perform(["toggle-overview"])
        self.wm.perform(["set-window-width", "--id", "4", "50%"])
        self.wm.perform(["set-window-width", "--id", "4", "+5%"])
        self.wm.perform(["consume-or-expel-window-left"])
        self.assertEqual(self.sent, ["scale_workspaces toggle", "[con_id=4] set_size h 0.5",
                                     "[con_id=4] resize grow width 5 ppt", "move left nomode"])


class LabwcTests(Case):
    """A stand-in for the few Wayland objects labwc's adapter uses."""
    TOP, SPACES = 0xff000000, (0xff000001, 0xff000002)

    def setUp(self):
        super().setUp()
        self.got = []
        self.wm = self.session("labwc", self.serve)
        os.environ.update(WAYLAND_DISPLAY="s", XDG_RUNTIME_DIR=str(self.tmp))

    def serve(self, conn):
        u = lambda *n: struct.pack(f"={len(n)}I", *n)
        text = lambda s: u(len(s) + 1) + s.encode() + b"\0" * (4 - len(s) % 4)
        send = lambda obj, op, body=b"": conn.sendall(u(obj, (len(body) + 8) << 16 | op) + body)
        names, bound = ["wl_output", "wl_seat", "zwlr_foreign_toplevel_manager_v1", "ext_workspace_manager_v1"], {}

        def space(active):
            for i, obj in enumerate(self.SPACES):
                send(obj, 3, u(int(i == active)))
            send(bound["ext_workspace_manager_v1"], 2)
        while len(head := conn.recv(8, socket.MSG_WAITALL)) == 8:
            obj, word = struct.unpack("=II", head)
            op, size = word & 0xffff, (word >> 16) - 8
            body = conn.recv(size, socket.MSG_WAITALL) if size else b""
            if (obj, op) == (1, 1):
                registry = struct.unpack("=I", body)[0]
                for i, n in enumerate(names):
                    send(registry, 0, u(i) + text(n) + u(4))
            elif (obj, op) == (1, 0):
                send(struct.unpack("=I", body)[0], 0, u(0))
            elif bound.get("registry", 2) == obj:
                name, new = names[struct.unpack("=I", body[:4])[0]], struct.unpack("=I", body[-4:])[0]
                bound[name] = new
                if name == "wl_output":
                    send(new, 4, text("DP-1"))
                elif name.startswith("zwlr"):
                    send(new, 0, u(self.TOP))
                    send(self.TOP, 0, text("title"))
                    send(self.TOP, 1, text("foot"))
                    send(self.TOP, 2, u(bound["wl_output"]))
                    send(self.TOP, 4, u(4, 2))
                    send(self.TOP, 5)
                elif name.startswith("ext"):
                    for s, n in zip(self.SPACES, ("web", "2")):
                        send(new, 1, u(s))
                        send(s, 1, text(n))
                    space(0)
            else:
                self.got.append((obj, op))
                if obj == self.SPACES[1] and op == 1:       # shown: the window left behind loses focus
                    space(1)
                    send(self.TOP, 4, u(0))
                    send(self.TOP, 5)

    def test_state_and_actions(self):
        class Stop(Exception):
            pass
        seen = []

        def emit(p):
            seen.append(p)
            if len(seen) == 1:
                self.wm.perform(["focus-window", "--id", "1"])
                self.wm.perform(["close-window", "--id", "1"])
                self.wm.perform(["focus-workspace", "--workspace-id", "DP-1:2", "--output", "DP-1", "2"])
            else:
                raise Stop
        with self.assertRaises(Stop):
            self.wm.watch(emit)
        self.assertEqual([(w["id"], w["name"], w["is_focused"]) for w in seen[0]["workspaces"]], [("DP-1:1", "web", True), ("DP-1:2", "", False)])
        self.assertEqual([(w["id"], w["app_id"], w["title"], w["workspace_id"], w["is_focused"]) for w in seen[0]["windows"]],
                         [(1, "foot", "title", "DP-1:1", True)])
        # the window stays on the workspace it was focused on
        self.assertEqual([(w["workspace_id"], w["is_focused"]) for w in seen[1]["windows"]], [("DP-1:1", False)])
        self.assertTrue(seen[1]["workspaces"][1]["is_focused"])
        self.assertEqual(self.got[:3], [(self.TOP, 4), (self.TOP, 5), (self.SPACES[1], 1)])

    def test_what_labwc_cannot_do_says_so(self):
        for action in (["move-window-to-monitor", "--id", "1", "DP-1"], ["focus-window", "--id", "1"], ["toggle-overview"]):
            with self.subTest(action), self.assertRaisesRegex(flamenco.WMError, "labwc"):
                self.wm.perform(action)


class MangoTests(Case):
    MON = [{"name": "DP-1", "active": True, "x": 0, "y": 0, "width": 2000, "height": 1000, "scale": 1,
            "tags": [{"index": i, "is_active": i == 2, "is_urgent": False, "client_count": 0} for i in range(1, 10)]}]
    CLIENT = {"id": 11, "pid": 3, "title": "t", "appid": "foot", "monitor": "DP-1", "tags": [2], "is_focused": True, "is_floating": False,
              "x": 0, "y": 0, "width": 5, "height": 6}

    def setUp(self):
        super().setUp()
        self.sent = []
        self.wm = self.session("mango", self.serve)

    def serve(self, conn):
        line = conn.makefile("rb").readline().decode().strip()
        verb, _, what = line.partition(" ")
        data = {"all-monitors": {"monitors": self.MON}, "all-clients": {"clients": [self.CLIENT]}, "keyboardlayout": {"layout": "German"}}
        if verb == "dispatch":
            self.sent.append(what)
        conn.sendall(json.dumps(data.get(what, {"success": True})).encode() + b"\n")
        if verb == "watch":
            conn.recv(1)

    def test_state(self):
        state = {}

        class Stop(Exception):
            pass

        def emit(p):
            state.update(p)
            if state.get("windows") and "layouts" in state:
                raise Stop
        with self.assertRaises(Stop):
            self.wm.watch(emit)
        self.assertEqual([w["id"] for w in state["workspaces"] if w["is_focused"]], ["DP-1:2"])
        self.assertEqual((state["windows"][0]["workspace_id"], state["layouts"]), ("DP-1:2", ["German"]))

    def test_actions(self):
        self.wm.perform(["focus-workspace", "--workspace-id", "DP-1:4", "--output", "DP-1", "4"])
        self.wm.perform(["move-window-to-workspace", "--window-id", "11", "--workspace-id", "HDMI-A-1:3", "--output", "HDMI-A-1", "3"])
        self.wm.perform(["set-window-width", "--id", "11", "+5%"])
        self.wm.perform(["set-window-height", "--id", "11", "50%"])     # absolute: sent as the difference
        self.wm.perform(["set-window-width", "--id", "11", "50%"])
        self.wm.perform(["power-off-monitors"])
        self.assertEqual(self.sent, ["view,4", "tagcrossmon,3,HDMI-A-1 client,11", "resizewin,+100,+0 client,11",
                                     "resizewin,+0,+494 client,11", "set_proportion,0.5 client,11", "sleep_monitor,DP-1"])


if __name__ == "__main__":
    unittest.main()
