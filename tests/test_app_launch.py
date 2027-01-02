import importlib.machinery
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch


ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader("flamenco_cli", str(ROOT / "bin/flamenco"))
spec = importlib.util.spec_from_loader(loader.name, loader)
flamenco = importlib.util.module_from_spec(spec)
loader.exec_module(flamenco)



class AppLaunchTests(unittest.TestCase):
    def test_shared_gamescope_avoids_double_wrapping(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(flamenco, "CONFIG_DIR", Path(folder)), \
                patch.object(flamenco, "REMOTE_STATE", Path(folder) / "state.json"), \
                patch.object(flamenco, "game_output_size", return_value=(1920, 1080)), \
                patch.object(flamenco.shutil, "which", return_value="gamescope"), \
                patch.dict(os.environ, {"WAYLAND_DISPLAY": "wayland-0"}, clear=True):
            (Path(folder) / "settings.json").write_text('{"gaming":{"nativeResolution":true}}')
            nested = {"WAYLAND_DISPLAY": "gamescope-1", "DISPLAY": ":4"}
            flamenco.remote_write(flamenco.REMOTE_STATE, {"active": True, "env": nested})
            self.assertEqual(flamenco.controller_environment()["WAYLAND_DISPLAY"], "gamescope-1")
            self.assertEqual(flamenco.game_command(["game"]), ["game"])
            flamenco.remote_write(flamenco.REMOTE_STATE, {})
            self.assertEqual(flamenco.controller_environment()["WAYLAND_DISPLAY"], "wayland-0")
            self.assertEqual(flamenco.game_command(["game"])[0], "gamescope")

    def test_remote_niri_preserves_other_edits(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(flamenco, "NIRI_CONFIG", Path(folder) / "config.kdl"), \
                patch.object(flamenco, "niri_validate", return_value=True), patch.object(flamenco, "niri_reload"):
            config = flamenco.NIRI_CONFIG
            config.write_text("// original\n")
            include = Path(folder) / "session.kdl"
            flamenco.remote_niri(include, {"SDL_GAMECONTROLLERCONFIG": "a\nb"})
            self.assertIn(r'a\nb', include.read_text())
            self.assertIn(str(include), config.read_text())
            config.write_text(config.read_text() + "// edit\n")
            flamenco.remote_niri(include, {})
            self.assertEqual(config.read_text(), "// original\n// edit\n")
            self.assertFalse(include.exists())

    def test_remote_gamescope_refresh(self):
        output = {"name": "HEADLESS-FLAMENCO-Sunshine", "current_mode": 0,
                  "logical": {"transform": "normal"}}
        cases = [(1920, 1080, 60000, 60), (1920, 1080, 120000, 120),
                 (3840, 2160, 120000, 120), (2560, 1440, 143910, 144),
                 (1920, 1080, 59940, 60), (2560, 1440, 164500, 165)]
        cases.extend((2560, 1440, hz * 1000, hz) for hz in (120, 144, 165, 240))
        with patch.object(flamenco, "compositor", return_value="niri"), \
                patch.object(flamenco, "niri_game_output", return_value=output):
            for w, h, mhz, expected in cases:
                with self.subTest(mode=(w, h, mhz)):
                    output["modes"] = [dict(width=w, height=h, refresh_rate=mhz)]
                    size, hz = flamenco.game_output_mode(remote=True)
                    argv = flamenco.gamescope_command(["child"], size, refresh_hz=hz)
                    self.assertEqual(argv[:argv.index("--") + 1],
                                     ["gamescope", "-f", "--expose-wayland",
                                      "-w", str(w), "-h", str(h), "-W", str(w), "-H", str(h),
                                      "-r", str(expected), "--"])
            for value in (None, True, "144000", 144, 0, -1, 1000001, float("nan")):
                mode = dict(width=2560, height=1440)
                if value is not None:
                    mode["refresh_rate"] = value
                output["modes"] = [mode]
                with self.subTest(value=value), self.assertRaisesRegex(RuntimeError, "refresh rate"):
                    flamenco.game_output_mode(remote=True)

    def test_physical_game_resolution(self):
        monitors = [{"focused": False}, {"focused": True, "width": 3840, "height": 2160, "scale": 1.67}]
        with patch.object(flamenco, "compositor", return_value="hyprland"), \
                patch.object(flamenco, "run_out", side_effect=lambda _: json.dumps(monitors)):
            self.assertEqual(flamenco.game_output_size(), (3840, 2160))
            monitors[1]["transform"] = 1
            self.assertEqual(flamenco.game_output_size(), (2160, 3840))
        niri = {"current_mode": 0, "modes": [{"width": 2560, "height": 1440}],
                "logical": {"transform": "Flipped90", "scale": 1.6}}
        with patch.object(flamenco, "compositor", return_value="niri"), \
                patch.object(flamenco, "run_out", return_value=json.dumps(niri)):
            self.assertEqual(flamenco.game_output_size(), (1440, 2560))

    def test_niri_game_uses_new_app_display_when_enabled(self):
        focused = {"current_mode": 0, "modes": [{"width": 1920, "height": 1080}],
                   "logical": {"transform": "normal"}}
        virtual = dict(focused, name="HEADLESS-1", modes=[{"width": 2560, "height": 1440}])

        def query(cmd):
            return json.dumps({"HEADLESS-1": virtual} if cmd[-1] == "outputs" else focused)

        with tempfile.TemporaryDirectory() as tmp, patch.object(flamenco, "CONFIG_DIR", Path(tmp)), \
                patch.object(flamenco, "compositor", return_value="niri"), \
                patch.object(flamenco, "run_out", side_effect=query):
            (Path(tmp) / "settings.json").write_text('{"displays":{"appOutput":"HEADLESS-1"}}')
            self.assertEqual(flamenco.game_output_size(), (2560, 1440))
            virtual["current_mode"] = None
            self.assertEqual(flamenco.game_output_size(), (1920, 1080))

    def test_optional_game_tools(self):
        argv = ["/games/My Game", "--flag", "two words"]
        with tempfile.TemporaryDirectory() as tmp, patch.object(flamenco, "CONFIG_DIR", Path(tmp)), \
                patch.object(flamenco, "remote_state", return_value={}) as remote, \
                patch.object(flamenco, "find_desktop_entry", return_value=None) as entry, \
                patch.object(flamenco, "game_output_size", return_value=(1920, 1080)), \
                patch.object(flamenco.shutil, "which", side_effect=lambda name: name) as which, \
                patch.dict(os.environ, {}, clear=True):
            settings = Path(tmp) / "settings.json"
            cfg = {"feralGameMode": True, "mangoHud": True}
            settings.write_text(json.dumps({"gaming": cfg}))
            wrapped = ["gamemoderun", "mangohud", *argv]
            self.assertEqual(flamenco.game_command(argv), wrapped)
            self.assertEqual(flamenco.game_command(wrapped), wrapped)
            for skip in (["steam", "steam://run/730"], ["/usr/bin/flatpak", "run", "org.app.Game"],
                         ["gamescope", "--", *argv]):
                self.assertEqual(flamenco.game_command(skip), skip)
            utility = Path(tmp) / "tool.desktop"
            utility.write_text("[Desktop Entry]\nCategories=Game;Utility;\n")
            entry.return_value = utility
            self.assertEqual(flamenco.game_command(argv, "tool"), argv)
            entry.return_value = None
            remote.return_value = {"active": True}
            self.assertEqual(flamenco.game_command(argv), argv)
            remote.return_value = {}
            cfg.update(nativeResolution=True, overrides={"skip": "off"})
            settings.write_text(json.dumps({"gaming": cfg}))
            self.assertEqual(flamenco.game_command(argv, "skip"), wrapped)
            nested = flamenco.game_command(argv)
            self.assertEqual(nested[0], "gamescope")
            self.assertEqual(nested[nested.index("--") + 1:], wrapped)
            which.side_effect = lambda name: name if name == "gamemoderun" else None
            self.assertEqual(flamenco.game_command(argv), ["gamemoderun", *argv])
            which.side_effect = None
            which.return_value = None
            self.assertEqual(flamenco.game_command(argv), argv)

    def test_gamescope_overrides_and_bypass(self):
        argv = ["/games/My Game", "--flag", "two words"]
        with tempfile.TemporaryDirectory() as tmp, patch.object(flamenco, "CONFIG_DIR", Path(tmp)), \
                patch.object(flamenco, "game_output_size", return_value=(3840, 2160)) as size, \
                patch.object(flamenco.shutil, "which", return_value="/usr/bin/gamescope") as which, \
                patch.dict(os.environ, {"SteamAppId": "123"}, clear=True):
            settings = Path(tmp) / "settings.json"
            settings.write_text('{"gaming":{"nativeResolution":false}}')
            self.assertEqual(flamenco.game_command(argv), argv)
            settings.write_text('{"gaming":{"nativeResolution":true,"overrides":{"123":"1920x1080","skip":"off"}}}')
            self.assertEqual(flamenco.game_command(argv, "skip.desktop"), argv)
            self.assertEqual(flamenco.game_command(["steam", "steam://run/730"])[0], "steam")
            size.assert_not_called()
            wrapped = flamenco.game_command(argv)
            self.assertEqual(wrapped[3:], ["-w", "1920", "-h", "1080", "-W", "3840", "-H", "2160", "--", *argv])
            self.assertEqual(flamenco.game_command(argv, "other")[3:7], ["-w", "3840", "-h", "2160"])
            with patch.dict(os.environ, flamenco.SDL_WAYLAND_ENV):
                wrapped = flamenco.game_command(argv)
                self.assertEqual(wrapped[wrapped.index("--") + 1:],
                                 ["env", "SDL_VIDEO_DRIVER=wayland", "SDL_VIDEODRIVER=wayland", *argv])
                self.assertEqual(flamenco.game_command(argv, "skip"), argv)
                os.environ["SDL_VIDEO_DRIVER"] = "x11"
                self.assertIn("SDL_VIDEO_DRIVER=x11", flamenco.game_command(argv))
            size.return_value = None
            self.assertEqual(flamenco.game_command(argv), argv)
            size.return_value = (3840, 2160)
            which.return_value = None
            self.assertEqual(flamenco.game_command(argv), argv)

    def test_game_utilities_keep_desktop_frames_unless_overridden(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(flamenco, "CONFIG_DIR", Path(tmp)), \
                patch.object(flamenco, "data_dirs", return_value=[Path(tmp)]), \
                patch.object(flamenco, "remote_state", return_value={}), \
                patch.object(flamenco, "game_output_size", return_value=(1920, 1080)), \
                patch.object(flamenco.shutil, "which", return_value="gamescope"), \
                patch.dict(os.environ, {}, clear=True):
            app = "net.davidotek.pupgui2"
            argv = ["flatpak", "run", app]
            entry = Path(tmp) / "applications" / (app + ".desktop")
            entry.parent.mkdir()
            entry.write_text("[Desktop Entry]\nCategories=Game;Utility;\nExec=flatpak run " + app + "\n")
            settings = Path(tmp) / "settings.json"
            settings.write_text('{"gaming":{"nativeResolution":true}}')
            self.assertEqual(flamenco.game_command(argv, app), argv)
            with patch.object(flamenco.subprocess, "Popen") as launch, \
                    patch.object(flamenco, "controller_environment", return_value={}):
                flamenco.cmd_launch([app])
                self.assertEqual(launch.call_args.args[0], argv)
            settings.write_text(json.dumps({"gaming": {"nativeResolution": True,
                                                       "overrides": {app: "1280x720"}}}))
            self.assertEqual(flamenco.game_command(argv, entry.name)[0], "gamescope")
            settings.write_text('{"gaming":{"nativeResolution":true}}')
            entry.write_text("[Desktop Entry]\nCategories=Game;ActionGame;\n")
            self.assertEqual(flamenco.game_command(argv, app)[0], "gamescope")

    def test_cs2_uses_nested_x11_and_relative_capture(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(flamenco, "CONFIG_DIR", Path(tmp)), \
                patch.object(flamenco, "game_output_size", return_value=(3840, 2160)), \
                patch.object(flamenco.shutil, "which", return_value="/usr/bin/gamescope"), \
                patch.dict(os.environ, dict(flamenco.SDL_WAYLAND_ENV, SteamAppId="730"), clear=True):
            settings = Path(tmp) / "settings.json"
            settings.write_text('{"gaming":{"nativeResolution":true,"overrides":{"730":"1920x1080"}}}')
            argv = ["steam-launch-wrapper", "--", "/game/cs2"]
            wrapped = flamenco.game_command(argv)
            self.assertEqual(wrapped, ["gamescope", "-f", "--force-grab-cursor",
                                       "-w", "1920", "-h", "1080", "-W", "3840", "-H", "2160",
                                       "--", "env", "SDL_VIDEO_DRIVER=x11", "SDL_VIDEODRIVER=x11", *argv])
            settings.write_text('{"gaming":{"nativeResolution":true,"overrides":{"730":"off"}}}')
            self.assertEqual(flamenco.game_command(argv), argv)

    def test_controller_profile_preserves_physical_bindings(self):
        profile = {"mapping": "guid,Pad,a:b3,b:b7,x:b1,lefty:a2~,righty:a5,platform:Linux,",
                   "a": True, "lefty": True, "righty": True}
        self.assertEqual(flamenco.controller_mapping(profile),
                         "guid,Pad,a:b7,b:b3,x:b1,lefty:a2,righty:a5~,platform:Linux,")

    def test_controller_environment_preserves_other_gamepads(self):
        key = "SDL_GAMECONTROLLERCONFIG"
        with tempfile.TemporaryDirectory() as tmp, patch.object(flamenco, "CONFIG_DIR", Path(tmp)), \
                patch.dict(os.environ, {key: "existing"}):
            self.assertEqual(flamenco.controller_environment()[key], "existing")
            profile = {"mapping": "guid,Pad,x:b4,y:b5,", "x": True}
            (Path(tmp) / "settings.json").write_text(json.dumps({"controllerProfiles": {"guid": profile}}))
            self.assertEqual(flamenco.controller_environment()[key], "existing\nguid,Pad,x:b5,y:b4,")
            self.assertEqual(os.environ[key], "existing")

    def test_flatpak_exports_without_profile_script(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(flamenco, "XDG_DATA", Path(tmp)), \
                patch.dict(os.environ, {"XDG_DATA_DIRS": "/custom/share"}):
            export = Path(tmp) / "flatpak/exports/share"
            entry = export / "applications/org.example.Editor.desktop"
            entry.parent.mkdir(parents=True)
            entry.write_text("[Desktop Entry]\nName=Editor\nMimeType=text/plain;\n")
            self.assertEqual(flamenco.find_desktop_entry("org.example.Editor"), entry)
            self.assertEqual(flamenco.launch_data_dirs()[0], "/custom/share")
            os.environ["XDG_DATA_DIRS"] = str(export)
            self.assertEqual(flamenco.launch_data_dirs().count(str(export)), 1)

    @patch.dict(os.environ, {"WAYLAND_DISPLAY": "wayland-2", "PRIVATE_KEY": "secret"}, clear=True)
    @patch.object(flamenco.subprocess, "run")
    def test_activation_fallback(self, run):
        run.side_effect = [FileNotFoundError(), Mock(returncode=0)]
        self.assertTrue(flamenco.sync_launch_environment())
        self.assertEqual(run.call_args.args[0], ["systemctl", "--user", "import-environment",
                                                "WAYLAND_DISPLAY", "XDG_DATA_DIRS"])

    @patch.object(flamenco, "sync_launch_environment", return_value=True)
    @patch.object(flamenco.subprocess, "run")
    def test_recovery_checks_open_uri_and_skips_inactive_helpers(self, run, sync):
        run.return_value.returncode = 3
        self.assertEqual(flamenco.cmd_portals(["restart"]), 0)
        commands = [c.args[0] for c in run.call_args_list]
        self.assertFalse(any("try-restart" in cmd for cmd in commands))
        self.assertIn(["systemctl", "--user", "restart", "xdg-desktop-portal.service"], commands)
        self.assertIn("org.freedesktop.portal.OpenURI", commands[-1])
