"""Exercise display recovery without touching the user's compositor or lock."""
import importlib.machinery
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
QS = shutil.which("qs") or shutil.which("quickshell")
loader = importlib.machinery.SourceFileLoader("flamenco_cli", str(ROOT / "bin/flamenco"))
spec = importlib.util.spec_from_loader(loader.name, loader)
flamenco = importlib.util.module_from_spec(spec)
loader.exec_module(flamenco)
# Without the running session's compositor, or its displays would be switched off for real.
CLEAN = {k: v for k, v in os.environ.items()
         if k not in (*flamenco.COMPOSITOR_ENV.values(), "XDG_CURRENT_DESKTOP", "WAYLAND_DISPLAY")}


class DisplayWakeTests(unittest.TestCase):
    def test_dispatch_is_explicit_for_both_config_formats(self):
        for lua in (True, False):
            for state in ("on", "off"):
                with patch.object(flamenco, "hypr_lua", return_value=lua), \
                        patch.object(flamenco.subprocess, "run") as run:
                    run.return_value = subprocess.CompletedProcess([], 0, "ok", "")
                    self.assertEqual(flamenco.cmd_hypr_dispatch([f"power-{state}-monitors"]), 0)
                    args = [f'hl.dsp.dpms({{ action = "{state}" }})'] if lua else ["dpms", state]
                    self.assertEqual(run.call_args.args[0], ["hyprctl", "dispatch", *args])

    @unittest.skipUnless(QS, "Quickshell is needed for the wake integration test")
    def test_idle_and_resume_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shell = root / "shell"
            shutil.copytree(ROOT / "shell", shell)
            # Simulate a connector returning on an empty workspace while the
            # user's original client remains mapped to workspace 2.
            commands = {
                "flamenco": """echo "$@" >> "$HOME/actions"
if [ "$2" = power-off-monitors ]; then sleep 0.2; fi""",
                "hyprctl": """case "$2" in
    monitors) echo '[{"name":"DP-1","focused":true,"activeWorkspace":{"id":1},"dpmsStatus":true}]' ;;
    workspaces) echo '[{"id":1,"monitor":"DP-1"},{"id":2,"monitor":"DP-1","windows":1}]' ;;
    clients) echo '[{"address":"0xabc","workspace":{"id":2},"mapped":true}]' ;;
    devices) echo '{"keyboards":[]}' ;;
esac""",
            }
            for name, body in commands.items():
                path = root / name
                path.write_text("#!/bin/sh\n" + body + "\n")
                path.chmod(0o700)
            (shell / "shell.qml").write_text("""
import QtQuick
import Quickshell
import qs.Services
import qs.Modules.Lock

ShellRoot {
    DisplayPower { id: displays }
    Timer {
        interval: 400
        running: true
        repeat: true
        property int step: 0
        onTriggered: {
            switch (step++) {
            case 0:
                Niri.hyprApply(JSON.stringify({
                    mon: [{name:"DP-1", focused:true, activeWorkspace:{id:2}}],
                    ws: [{id:2, monitor:"DP-1", windows:1}],
                    cl: [{address:"0xabc", workspace:{id:2}}]
                }));
                Niri.hyprApply('{"mon":[],"ws":[],"cl":[]}');
                Niri.hyprApply('{"mon":[{"name":"DP-1","activeWorkspace":{"id":1}}],"ws":[{"id":2,"monitor":"DP-1"}],"cl":[]}');
                console.log("KEPT", Niri.workspaces.length, Niri.windows.length);
                displays.idleChanged(true);
                displays.idleChanged(false);
                displays.idleChanged(true); // stale idle while settling
                break;
            case 3:
                console.log("REFRESH", Niri.workspaces.length, Niri.windows.length);
                // A user who already has a visible app must not be redirected.
                Niri.beforeBlank = Niri.workspaces.find(w => w.id === 2);
                Niri.refreshOutputs(true);
                Niri.hyprApply(JSON.stringify({
                    mon: [{name:"DP-1", focused:true, activeWorkspace:{id:1}}, {name:"DP-2", mirrorOf:"DP-1"}],
                    ws: [{id:1, monitor:"DP-1"}, {id:2, monitor:"DP-1"}],
                    cl: [{address:"0xabc", workspace:{id:2}}, {address:"0xdef", workspace:{id:1}}]
                }));
                console.log("VISIBLE", Niri.windows.length, Niri.beforeBlank === null);
                displays.beforeSleep();
                displays.idleChanged(false);
                displays.resume();
                break;
            case 5:
                Qt.quit();
                break;
            }
        }
    }
}
""")
            env = dict(CLEAN, HOME=tmp, XDG_CONFIG_HOME=str(root / "config"),
                       XDG_CACHE_HOME=str(root / "cache"), XDG_RUNTIME_DIR=tmp,
                       QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software",
                       HYPRLAND_INSTANCE_SIGNATURE="test", FLAMENCO_BIN=str(root / "flamenco"),
                       PATH=tmp + os.pathsep + os.environ["PATH"])
            result = subprocess.run([QS, "-p", str(shell / "shell.qml")], env=env,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("KEPT 1 1", result.stdout)
            self.assertIn("REFRESH 2 1", result.stdout)
            self.assertIn("VISIBLE 2 true", result.stdout)
            self.assertEqual((root / "actions").read_text().splitlines(), [
                "hypr-dispatch power-off-monitors",
                "hypr-dispatch power-on-monitors",
                "hypr-dispatch focus-workspace 2",
                "hypr-dispatch power-on-monitors",
            ], result.stdout)

    @unittest.skipUnless(QS, "Quickshell is needed for the wake integration test")
    def test_niri_reasserts_wake_after_link_training(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shell = root / "shell"
            shutil.copytree(ROOT / "shell", shell)
            fake = root / "niri"
            fake.write_text('#!/bin/sh\nif [ "$2" = action ]; then echo "$3" >> "$HOME/actions"; fi\n')
            fake.chmod(0o700)
            (shell / "shell.qml").write_text("""
import QtQuick
import Quickshell
import qs.Modules.Lock
ShellRoot {
    DisplayPower { id: displays }
    Timer {
        running: true
        interval: 150
        onTriggered: {
            displays.idleChanged(true);
            displays.idleChanged(false);
            displays.idleChanged(true);
        }
    }
    Timer { running: true; interval: 2500; onTriggered: Qt.quit() }
}
""")
            env = dict(CLEAN, HOME=tmp, XDG_CONFIG_HOME=str(root / "config"),
                       XDG_CACHE_HOME=str(root / "cache"), XDG_RUNTIME_DIR=tmp,
                       QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software",
                       PATH=tmp + os.pathsep + os.environ["PATH"])
            result = subprocess.run([QS, "-p", str(shell / "shell.qml")], env=env,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertEqual((root / "actions").read_text().splitlines(),
                             ["power-off-monitors", "power-on-monitors", "power-on-monitors"],
                             result.stdout)
