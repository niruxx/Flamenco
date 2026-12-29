#!/usr/bin/env python3
"""flamenco: launcher, IPC client and app-theming backend for Flamenco Shell.

  flamenco run                 start the shell (daemonized unless --fg)
  flamenco kill | restart
  flamenco launcher|control|notifications|calendar|wallpapers|power
  flamenco setup               the first-run setup tour
  flamenco settings [page]
  flamenco lock
  flamenco volume up|down|mute|mic-mute|set N
  flamenco brightness up|down|set N
  flamenco brightness kbd up|down|set N|toggle   keyboard backlight
  flamenco media toggle|next|previous
  flamenco wallpaper set PATH | random | next
  flamenco theme PALETTE | dark | light | toggle | list
  flamenco ipc TARGET FUNCTION [ARGS...]
  flamenco apps-theme [--json SPEC | --restore]
  flamenco remote-play on|off|status   shared Gamescope session for new applications
  flamenco game [--id APP_ID] -- COMMAND [ARGS...]   game resolution and controller profiles
  flamenco controllers list | run COMMAND [ARGS...]   SDL gamepad profiles
  flamenco power profiles       active power profile backend (JSON)
  flamenco power logind get | apply --json SPEC | reset   lid / power-button handling
  flamenco keyring get | use gnome|kde|keepassxc|oo7|none|default
  flamenco firewall status [--json] | apply --json SPEC | load | load-firewalld
  flamenco fonts [--json]      installed font families (and monospace ones)
  flamenco sound themes | play EVENT | find EVENT
  flamenco pick folder|image|file|save [START]   choose a folder or file (portal file chooser)
  flamenco greeter status | sessions | apply --json SPEC | greetd --json SPEC | enable
                               login screen: Flamenco Greeter and greetd
  flamenco fingerprint status [--json] | enroll FINGER | delete FINGER|all   fingerprints (fprintd)
  flamenco ai providers | models P | test P [MODEL] | ask TEXT… | key set|delete P   AI assistant (Settings → AI)
  flamenco assistant           open the AI assistant
  flamenco clipboard           open the clipboard history
  flamenco activities          open live activities, timer and stopwatch
  flamenco switcher next|prev  the app switcher (Alt+Tab)
  flamenco super-watch         detect a Super-only tap for the launcher
  flamenco antivirus status [--json] | update   ClamAV and isolated download scanning
  flamenco notepad              open the notepad
  flamenco updates [--json]     waiting package updates (repo, AUR, Flatpak)
  flamenco pick-color           pick a color on screen (copied as #rrggbb)
  flamenco emoji               every emoji, as JSON (the launcher's ":" search)
  flamenco keys [show | --json]  every key binding (show: the cheat sheet)
  flamenco ddc list | set BUS PERCENT   external monitor brightness (DDC/CI, ddcutil)
  flamenco record start|toggle [screen|region] [OUTPUT] | stop | status   screen recording
  flamenco widgets [edit|done|toggle]   arrange desktop widgets (same as quick settings → Desktop widgets)
  flamenco net list | get UUID | set UUID --json SPEC | up|down|delete UUID | add-ethernet | add-wifi --json SPEC
                               Wi-Fi and wired connections (NetworkManager)
  flamenco portals get | shares | revoke-share APP_ID | restart | apply --json SPEC   screen sharing / file chooser backends
  flamenco keyboard get | defaults | functions | layouts | apply --json SPEC
  flamenco launch APP_ID       start a desktop app (used by app shortcuts)
  flamenco printers [--json] | default NAME | test NAME | cancel ID|all | service ACTION | add
  flamenco display icc OUTPUT off|auto|PATH     (on Umbriel: off|edid|PATH)
  flamenco display hdr-icc OUTPUT off|PATH
  flamenco display icc-intent OUTPUT relative-colorimetric|absolute-colorimetric|perceptual|saturation
  flamenco display list | apply --json SPEC | save --json SPEC | create-virtual | virtual-create --json SPEC | virtual-remove NAME | fallback
  flamenco pointer get | apply --json SPEC   mouse / touchpad speed, acceleration, scrolling, tapping
  flamenco screenshot [region|screen|window] [--delay N] [--no-save]   niri's own screenshot tools
  flamenco screenshot text             copy the words in an area of the screen (tesseract)
  flamenco compositor get | apply --json SPEC   gaps, focus ring, corners, cursor hiding, named workspaces…
  flamenco flatpak list | info APP | set APP --json CHANGES | reset APP   per-app Flatpak permissions
  flamenco app-menu list | save JSON | remove ID
  flamenco autostart list | set ID on|off | add APP_ID | add-command NAME CMD | remove ID | run
  flamenco defaults get | set CATEGORY APP_ID   default browser, file manager, terminal…
  flamenco terminal get | set COMMAND…   the terminal (and the Mod+T / Mod+Return keys that open it)
  flamenco plymouth status [--json] | set THEME | test THEME [SECONDS] | prepare STORE_ID [N] | prepare-file ARCHIVE | commit TOKEN | remove THEME
                               the boot splash (Settings → Boot splash)
  flamenco antivirus status [--json] | update   ClamAV and isolated download scanning
  flamenco about [--json]      system information
  flamenco list-themes [--json]  installed icon/cursor/GTK/Qt-style/Kvantum themes
  flamenco doctor [--json]
  flamenco biri init|session|status  separate Biri profile and session
  flamenco niri-config [--print | --snippet]   write a complete ~/.config/niri/config.kdl (backs up the old one)
  flamenco hyprland-config [--lua|--conf] [--print]   write a complete Hyprland config (hyprland.lua or .conf; old one backed up)
  flamenco hypr-dispatch ACTION [ARGS]   run a niri-style action on Hyprland (used by the shell)
  flamenco umbriel-config | sway-config | scroll-config | mango-config | labwc-config [--print]   write a complete config for that compositor (old one backed up)
  flamenco wm events | action ACTION [ARGS]   live state and niri-style actions on Umbriel, Sway and Mango (used by the shell)
  flamenco users list | name "Full Name" | avatar PICTURE | password [USER] | add USER "Name" [--admin] | remove USER | admin USER on|off
                               your account and (as an administrator) the other accounts; root steps ask for sudo
  flamenco bar toggle|show|hide | mode never|auto|windows   hide the bar (by hand, automatically, or while windows are open)
  flamenco live search SOURCE [QUERY] [PAGE] | prepare URL | commit TOKEN | key SOURCE [--clear] | keys | poster VIDEO
                               live (video) wallpapers: find them online (wikimedia, pexels, pixabay), API keys
  flamenco open-url URL | open-with DESKTOP_ID URL | browser-picker on|off
                               ask which browser opens a link
  flamenco qr TEXT | --wifi    a QR code (SVG) of the text, or of this Wi-Fi network
  flamenco mux                 tmux and zellij sessions (JSON)
  flamenco procs [kill PID [term|kill]]  processes (JSON), or end one
  flamenco region [status] | set LANG [FORMATS] | enable LOCALE
                               the system language and formats (localectl), turning on another language
  flamenco files QUERY          files and folders in your home folder whose name has QUERY (JSON; the launcher's / search)
  flamenco lockkeys [watch]     Caps Lock / Num Lock (JSON; watch: a line on every change)
  flamenco bluetooth scan [SECONDS] | pair MAC | connect MAC | disconnect MAC | remove MAC | unblock
                               find, pair (with passkey / PIN questions as JSON lines), connect and forget devices
  flamenco devices watch | open /dev/DISK | eject /dev/DISK
                               drives and accessories plugged in or taken out (JSON lines); open or safely remove a drive
  flamenco get search KIND [QUERY] [PAGE] [SORT] | prepare KIND ID [FILE] | commit TOKEN | remove KIND ID | list
                               get new icon, cursor and GTK themes, color schemes, wallpapers (KDE Store) and fonts (Fontsource)
  flamenco logs [-f]           show the shell's log (~/.cache/flamenco/shell.log)
"""

from __future__ import annotations

import configparser
import fcntl
import json
import math
import re
import os
import shlex
import shutil
import signal
import stat
import subprocess
import sys
import time
from pathlib import Path

VERSION = "1.0.0-RC2"
MARKER = "flamenco-generated"

HOME = Path.home()
XDG_CONFIG = Path(os.environ.get("XDG_CONFIG_HOME", HOME / ".config"))
XDG_DATA = Path(os.environ.get("XDG_DATA_HOME", HOME / ".local/share"))
XDG_STATE = Path(os.environ.get("XDG_STATE_HOME", HOME / ".local/state"))
XDG_CACHE = Path(os.environ.get("XDG_CACHE_HOME", HOME / ".cache"))
CONFIG_DIR = XDG_CONFIG / "flamenco"
# runtime files (recording state, a screenshot in flight): the session's own private
# folder, or a private one of ours, never a guessable name in the shared /tmp
if os.environ.get("XDG_RUNTIME_DIR") and Path(os.environ["XDG_RUNTIME_DIR"]).is_dir():
    RUN_DIR = Path(os.environ["XDG_RUNTIME_DIR"])
else:
    RUN_DIR = XDG_CACHE / "flamenco" / "run"
    try:
        RUN_DIR.mkdir(parents=True, exist_ok=True)
        os.chmod(RUN_DIR, 0o700)
    except OSError:
        pass
STATE_DIR = XDG_STATE / "flamenco"
BACKUP_DIR = STATE_DIR / "backup"
MANIFEST = STATE_DIR / "generated.json"


# ─────────────────────────────── shell process ───────────────────────────────

LAUNCHER = ""       # installed: the small script that runs this file's compiled copy (bin/flamenco-launcher)


def self_path() -> str:
    return LAUNCHER or str(Path(__file__).resolve())


def end_with_parent() -> None:
    """For the commands the shell keeps running: stop when it goes, even if it crashed."""
    import ctypes
    parent = os.getppid()
    try:
        ctypes.CDLL(None).prctl(1, signal.SIGTERM, 0, 0, 0)     # PR_SET_PDEATHSIG
    except (OSError, AttributeError):
        return
    if os.getppid() != parent:
        sys.exit(0)                 # it went while this was starting


def shell_dir() -> Path:
    here = Path(__file__).resolve().parent
    candidates = [
        os.environ.get("FLAMENCO_SHELL_DIR"),
        here / "shell",
        here.parent / "shell",
        here.parent / "share/flamenco-shell/shell",
        XDG_DATA / "flamenco-shell/shell",
        Path("/usr/share/flamenco-shell/shell"),
    ]
    for c in candidates:
        if c and (Path(c) / "shell.qml").is_file():
            return Path(c)
    die("could not find the shell directory (set FLAMENCO_SHELL_DIR)")


def qs_bin() -> str:
    for name in ("qs", "quickshell"):
        p = shutil.which(name)
        if p:
            return p
    die("quickshell is not installed (looked for `qs` and `quickshell`)")


def die(msg: str, code: int = 1):
    print(f"flamenco: {msg}", file=sys.stderr)
    sys.exit(code)


def qs(*args: str, capture: bool = False) -> subprocess.CompletedProcess:
    cmd = [qs_bin(), "-p", str(shell_dir()), *args]
    return subprocess.run(cmd, text=True, capture_output=capture)


def ipc(target: str, fn: str, *args: str) -> int:
    r = qs("ipc", "call", target, fn, *args, capture=True)
    if r.stdout.strip():
        print(r.stdout.strip())
    if r.returncode != 0:
        err = r.stderr.strip() or "IPC call failed"
        if "No running instances" in err or "no running" in err.lower():
            err = "the shell is not running (start it with `flamenco run`)"
        die(err, r.returncode)
    return 0


LOG_FILE = XDG_CACHE / "flamenco/shell.log"
SDL_WAYLAND_ENV = {
    "SDL_VIDEO_DRIVER": "wayland",
    "SDL_VIDEODRIVER": "wayland",
}


def apply_sdl_wayland_environment() -> None:
    """Pass SDL2/SDL3's Wayland driver to Flamenco and systemd-launched apps."""
    os.environ.update(SDL_WAYLAND_ENV)
    if shutil.which("systemctl"):
        r = subprocess.run(["systemctl", "--user", "set-environment",
                            *[f"{key}={value}" for key, value in SDL_WAYLAND_ENV.items()]],
                           capture_output=True, text=True)
        if r.returncode:
            detail = r.stderr.strip() or r.stdout.strip() or f"exit {r.returncode}"
            print(f"flamenco: couldn't update the user service environment: {detail}", file=sys.stderr)


COMPOSITOR_ENV = {"hyprland": "HYPRLAND_INSTANCE_SIGNATURE", "niri": "NIRI_SOCKET", "umbriel": "UMBRIEL_SOCKET",
                  "mango": "MANGO_INSTANCE_SIGNATURE", "scroll": "SCROLLSOCK", "sway": "SWAYSOCK", "labwc": "LABWC_PID"}


def compositor() -> str:
    """The compositor this session runs on. shell/Services/Niri.qml decides the same way."""
    names = [d for d in os.environ.get("XDG_CURRENT_DESKTOP", "").lower().split(":") if d in COMPOSITOR_ENV]
    running = [c for c, var in COMPOSITOR_ENV.items() if os.environ.get(var)]
    # one started inside another inherits its variable: the desktop's name tells them apart
    return next((c for c in names if c in running), next(iter(running + names), "niri"))


def session_socket() -> str:
    return next((os.environ[v] for v in COMPOSITOR_ENV.values() if os.environ.get(v)), "")


def launch_data_dirs() -> list[str]:
    paths = (os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share").split(":")
    for root in (XDG_DATA / "flatpak", Path("/var/lib/flatpak")):
        export = root / "exports/share"
        if export.is_dir() and str(export) not in paths:
            paths.append(str(export))
    return paths


def sync_launch_environment() -> bool:
    # Only publish the graphical session variables needed by activated services.
    os.environ["XDG_DATA_DIRS"] = ":".join(launch_data_dirs())
    if not os.environ.get("WAYLAND_DISPLAY"):
        return False
    keys = [k for k in ("WAYLAND_DISPLAY", "DISPLAY", "XAUTHORITY", "XDG_CURRENT_DESKTOP",
                         "XDG_SESSION_TYPE", "XDG_DATA_DIRS", *COMPOSITOR_ENV.values())
            if os.environ.get(k)]
    for cmd in (["dbus-update-activation-environment", "--systemd"],
                ["systemctl", "--user", "import-environment"]):
        try:
            if subprocess.run(cmd + keys, capture_output=True, timeout=3).returncode == 0:
                return True
        except (OSError, subprocess.TimeoutExpired):
            continue
    return False


SHELL_MALLOC = "narenas:4"


def cmd_run(args: list[str]) -> int:
    for d in (CONFIG_DIR, STATE_DIR, XDG_CACHE / "flamenco"):
        d.mkdir(parents=True, exist_ok=True)
    remote = remote_state()
    if remote.get("active"):
        # A shell restart from inside Gamescope must stay on the host compositor.
        for key, value in remote["host"].items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
    else:
        apply_sdl_wayland_environment()
    if not remote.get("active") and session_socket():
        sync_launch_environment()
    if compositor() == "hyprland":
        if hypr_lua():
            lua_repair()
        repair_workspace_scroll()
    # the login animation plays when niri starts the shell, not on `flamenco restart`
    env = dict(os.environ, FLAMENCO_BIN=self_path(), FLAMENCO_INTRO="0" if "--no-intro" in args else "1")
    # Quickshell's allocator (jemalloc) keeps four pools of memory per CPU thread, which a
    # shell with a window or ten per monitor never fills: a few are plenty, and less than half the memory
    env.setdefault("MALLOC_CONF", SHELL_MALLOC)
    if fallback_enabled():
        try:
            display_fallback(quiet=True)
        except Exception:
            pass
    if "--no-intro" not in args and autostart_enabled():
        # XDG autostart apps, a few seconds in so spawn-at-startup ones are already up
        subprocess.Popen([sys.executable, self_path(), "autostart", "run", "--delay", "4"], start_new_session=True,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    cmd = [qs_bin(), "-p", str(shell_dir()), "--no-duplicate"]
    if "--fg" in args:
        if compositor() == "niri" and all(shutil.which(tool) for tool in ("xsettingsd", "xrandr", "xrdb")):
            subprocess.Popen([sys.executable, self_path(), "xwayland-dpi", str(os.getpid())], env=env,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             start_new_session=True)
        os.execvpe(cmd[0], cmd, env)
    # Background: detach, but keep the output. When niri starts the shell at
    # login there's no terminal, so this log is the only place errors show up.
    log = open(LOG_FILE, "w")
    log.write(f"flamenco {VERSION}: starting {' '.join(cmd)}\n"
              f"WAYLAND_DISPLAY={env.get('WAYLAND_DISPLAY', '')} NIRI_SOCKET={env.get('NIRI_SOCKET', '')} "
              f"QT_QPA_PLATFORMTHEME={env.get('QT_QPA_PLATFORMTHEME', '')}\n")
    log.flush()
    shell = subprocess.Popen(cmd, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    if compositor() == "niri" and all(shutil.which(tool) for tool in ("xsettingsd", "xrandr", "xrdb")):
        subprocess.Popen([sys.executable, self_path(), "xwayland-dpi", str(shell.pid)], env=env,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
    return 0


def xwayland_primary_scale() -> float | None:
    """Return the scale of the output XWayland marks primary, if both servers are ready."""
    try:
        xr = subprocess.run(["xrandr", "--query"], capture_output=True, text=True, timeout=3)
        if xr.returncode:
            return None
        primary = next((line.split()[0] for line in xr.stdout.splitlines()
                        if re.search(r"\bconnected primary\b", line)), None)
        if not primary:
            return None
        outputs = display_list()
        output = next((o for o in outputs if o["name"] == primary and o["enabled"]), None)
        scale = float(output["scale"]) if output else 0
        return max(1.0, scale) if math.isfinite(scale) and scale > 0 else None
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired):
        return None


def xwayland_dpi_config(scale: float) -> str:
    """Mirror xwayland-satellite's XSETTINGS DPI values for one chosen scale."""
    dpi = round(96 * scale * 1024)
    window_scale = max(1, int(scale))
    unscaled_dpi = round(dpi / window_scale)
    return (f"Xft/DPI {dpi}\n"
            f"Gdk/WindowScalingFactor {window_scale}\n"
            f"Gdk/UnscaledDPI {unscaled_dpi}\n")


def cmd_xwayland_dpi(args: list[str]) -> int:
    """Keep XWayland DPI aligned with the output XWayland marks primary in niri."""
    if compositor() != "niri" or not all(shutil.which(tool) for tool in ("xsettingsd", "xrandr", "xrdb")):
        return 0
    try:
        owner_pid = int(args[0])
    except (IndexError, ValueError):
        return 2

    def owner_alive() -> bool:
        try:
            os.kill(owner_pid, 0)
            return True
        except OSError:
            return False

    RUN_DIR.mkdir(parents=True, exist_ok=True)
    lock = open(RUN_DIR / "xwayland-dpi.lock", "w")
    while owner_alive():
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            break
        except BlockingIOError:
            time.sleep(0.5)
    else:
        lock.close()
        return 0

    config = STATE_DIR / "xwayland-primary-dpi.conf"
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    daemon = None
    current = ""
    stopping = False

    def stop(_signum, _frame):
        nonlocal stopping
        stopping = True

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    try:
        while not stopping and owner_alive():
            scale = xwayland_primary_scale()
            if scale is not None:
                text = xwayland_dpi_config(scale)
                dpi = round(96 * scale)
                resource = subprocess.run(["xrdb", "-query"], capture_output=True, text=True)
                match = re.search(r"^Xft\.dpi:\s*(\d+)\s*$", resource.stdout, re.M)
                if resource.returncode == 0 and (not match or int(match.group(1)) != dpi):
                    subprocess.run(["xrdb", "-merge"], input=f"Xft.dpi: {dpi}\n", text=True,
                                   capture_output=True)
                if text != current:
                    if daemon is None:
                        # Preserve a separately configured XSETTINGS manager.
                        other = subprocess.run(["pgrep", "-x", "xsettingsd"], capture_output=True)
                        if other.returncode == 0:
                            time.sleep(2)
                            continue
                        tmp = config.with_suffix(".tmp")
                        tmp.write_text(text)
                        tmp.replace(config)
                        daemon = subprocess.Popen([shutil.which("xsettingsd"), "--config", str(config)],
                                                  stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                                  stderr=subprocess.DEVNULL, start_new_session=True)
                        current = text
                    else:
                        tmp = config.with_suffix(".tmp")
                        tmp.write_text(text)
                        tmp.replace(config)
                        daemon.send_signal(signal.SIGHUP)
                        current = text
            if daemon is not None and daemon.poll() is not None:
                daemon = None
                current = ""
            time.sleep(1)
    finally:
        if daemon is not None and daemon.poll() is None:
            daemon.terminate()
            try:
                daemon.wait(timeout=2)
            except subprocess.TimeoutExpired:
                daemon.kill()
        lock.close()
    return 0


def cmd_logs(args: list[str]) -> int:
    if not LOG_FILE.exists():
        die(f"no log yet at {LOG_FILE} (the shell writes it when started with `flamenco run`)")
    if "-f" in args or "--follow" in args:
        os.execvp("tail", ["tail", "-n", "100", "-f", str(LOG_FILE)])
    print(LOG_FILE.read_text(errors="replace"), end="")
    return 0


def is_running() -> bool:
    return qs("ipc", "call", "theme", "list", capture=True).returncode == 0


def ensure_running(timeout: float = 8.0):
    if is_running():
        return
    cmd_run([])
    import time
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        time.sleep(0.3)
        if is_running():
            return
    die("the shell did not start (try `flamenco run --fg` to see why)")


def cmd_kill() -> int:
    return qs("kill").returncode


# ─────────────────────────────── color helpers ───────────────────────────────

def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    if len(h) == 8:  # AARRGGBB
        h = h[2:]
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgb_to_hex(rgb) -> str:
    return "#{:02x}{:02x}{:02x}".format(*(max(0, min(255, round(c))) for c in rgb))


def mix(a: str, b: str, t: float) -> str:
    ra, rb = hex_to_rgb(a), hex_to_rgb(b)
    return rgb_to_hex(tuple(x * (1 - t) + y * t for x, y in zip(ra, rb)))


def shade(c: str, amount: float) -> str:
    """amount > 0 lightens towards white, < 0 darkens towards black."""
    return mix(c, "#ffffff", amount) if amount >= 0 else mix(c, "#000000", -amount)


def rgba(c: str, a: float) -> str:
    r, g, b = hex_to_rgb(c)
    return f"rgba({r}, {g}, {b}, {a:.2f})"


def kde_rgb(c: str) -> str:
    return ",".join(str(x) for x in hex_to_rgb(c))


def argb(c: str) -> str:
    return "#ff" + c.lstrip("#")[-6:]


# ─────────────────────────────── theme model ─────────────────────────────────

class Spec:
    def __init__(self, raw: dict):
        self.raw = raw
        self.name = raw.get("name", "flamenco")
        self.dark = bool(raw.get("dark", True))
        c = {k: str(v) for k, v in raw.get("colors", {}).items()}
        missing = {"bg", "surface", "surfaceHigh", "surfaceHighest", "border", "text", "textDim", "accent", "onAccent"} - c.keys()
        if missing:
            die(f"theme spec is missing colors: {', '.join(sorted(missing))}")
        c.setdefault("accent2", c["accent"])
        c.setdefault("error", "#e5534b")
        c.setdefault("warning", "#d29922")
        c.setdefault("success", "#57ab5a")
        self.c = c
        self.radius = int(raw.get("radius", 8))
        self.font = raw.get("fontFamily", "Google Sans Flex")
        self.mono = raw.get("monoFamily", "monospace")
        self.font_size = int(raw.get("fontSize", 10))
        o = raw.get("options", {})
        self.o = o
        self.contrast = float(o.get("contrast", 0.0))
        self.buttons = o.get("buttons", "soft")
        self.scrollbars = o.get("scrollbars", "thin")
        self.accent_sel = bool(o.get("accentSelection", True))
        # the text cursor (Appearance → Text cursor): GTK's caret, terminals' cursor
        caret = str(raw.get("caret") or "")
        self.caret = caret if re.fullmatch(r"#[0-9a-fA-F]{6}", caret) else c["accent"]

        # Derived app-level surfaces. "contrast" pushes view/base further from window.
        k = 0.06 + 0.06 * self.contrast
        sign = -1 if self.dark else 1
        self.window = c["surface"]
        self.view = shade(c["bg"], sign * max(0.0, 0.5 * self.contrast) * 0.08) if self.dark else shade(c["surface"], 0.4 + 0.3 * self.contrast)
        self.card = c["surfaceHigh"]
        self.button = c["surfaceHigh"] if self.buttons == "soft" else self.window
        self.button_hover = c["surfaceHighest"]
        self.header = shade(self.window, sign * k)
        self.sidebar = shade(self.window, sign * k * 0.5)
        self.selection = c["accent"] if self.accent_sel else c["surfaceHighest"]
        self.selection_fg = c["onAccent"] if self.accent_sel else c["text"]
        self.disabled_fg = mix(c["text"], self.window, 0.55)


# ─────────────────────────────── file helpers ────────────────────────────────

def load_manifest() -> dict:
    try:
        return json.loads(MANIFEST.read_text())
    except Exception:
        return {"files": [], "backups": {}, "gsettings": {}}


def matches_content(path: Path, content: str) -> bool:
    """Avoid touching unchanged theme files and waking their file watchers."""
    try:
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode):
            return False
        data = content.encode("utf-8")
        return info.st_size == len(data) and path.read_bytes() == data
    except OSError:
        return False


def save_manifest(m: dict):
    content = json.dumps(m, indent=2)
    if not matches_content(MANIFEST, content):
        MANIFEST.parent.mkdir(parents=True, exist_ok=True)
        MANIFEST.write_text(content, encoding="utf-8")


def backup_once(path: Path, manifest: dict):
    """Back up a user file the first time we touch it (and never our own output)."""
    key = str(path)
    if key in manifest["backups"] or key in manifest["files"]:
        return
    if path.exists():
        try:
            with path.open(errors="ignore") as source:
                if MARKER in source.read(400):
                    return
        except Exception:
            pass
        dest = BACKUP_DIR / path.relative_to(HOME) if path.is_relative_to(HOME) else BACKUP_DIR / path.name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)
        manifest["backups"][key] = str(dest)
    else:
        manifest["backups"][key] = None  # didn't exist: restore = delete


def write(path: Path, content: str, manifest: dict, generated: bool = True):
    backup_once(path, manifest)
    if not matches_content(path, content):
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".flamenco-tmp")
        tmp.write_text(content, encoding="utf-8")
        tmp.replace(path)
    if generated and str(path) not in manifest["files"]:
        manifest["files"].append(str(path))


def ini_read(path: Path) -> configparser.RawConfigParser:
    cp = configparser.RawConfigParser(strict=False, interpolation=None, delimiters=("=",))
    cp.optionxform = str  # keep key case
    if path.exists():
        try:
            cp.read(path)
        except configparser.Error:
            pass
    return cp


def ini_update(path: Path, updates: dict[str, dict[str, str | None]], manifest: dict):
    cp = ini_read(path)
    for section, kv in updates.items():
        if not cp.has_section(section):
            cp.add_section(section)
        for k, v in kv.items():
            if v is None:
                cp.remove_option(section, k)
            else:
                cp.set(section, k, v)
    from io import StringIO
    buf = StringIO()
    cp.write(buf, space_around_delimiters=False)
    write(path, buf.getvalue(), manifest, generated=False)


# ─────────────────────────────── Qt ──────────────────────────────────────────

QPALETTE_ROLES = ["WindowText", "Button", "Light", "Midlight", "Dark", "Mid", "Text", "BrightText", "ButtonText",
                  "Base", "Window", "Shadow", "Highlight", "HighlightedText", "Link", "LinkVisited", "AlternateBase",
                  "NoRole", "ToolTipBase", "ToolTipText", "PlaceholderText", "Accent"]


def qt_palette(s: Spec, group: str) -> str:
    c = s.c
    text = c["text"]
    if group == "disabled":
        text = s.disabled_fg
    hl = s.selection if group != "inactive" else mix(s.selection, s.window, 0.35)
    roles = {
        "WindowText": text,
        "Button": s.button,
        "Light": shade(c["surfaceHighest"], 0.08 if s.dark else 0.5),
        "Midlight": c["surfaceHighest"],
        "Dark": shade(s.window, -0.35),
        "Mid": c["border"],
        "Text": text,
        "BrightText": "#ffffff" if s.dark else "#000000",
        "ButtonText": text,
        "Base": s.view,
        "Window": s.window,
        "Shadow": "#000000",
        "Highlight": hl,
        "HighlightedText": s.selection_fg,
        "Link": c["accent"],
        "LinkVisited": c.get("accent3", c["accent2"]),
        "AlternateBase": mix(s.view, s.card, 0.5),
        "NoRole": s.window,
        "ToolTipBase": c["surfaceHighest"],
        "ToolTipText": c["text"],
        "PlaceholderText": c["textDim"],
        "Accent": c["accent"],
    }
    return ", ".join(argb(roles[r]) for r in QPALETTE_ROLES)


def qt_colors_conf(s: Spec) -> str:
    return (f"# {MARKER}: palette '{s.name}'\n[ColorScheme]\n"
            f"active_colors={qt_palette(s, 'active')}\n"
            f"disabled_colors={qt_palette(s, 'disabled')}\n"
            f"inactive_colors={qt_palette(s, 'inactive')}\n")


def qss(s: Spec) -> str:
    c, r = s.c, s.radius
    btn_bg = {"soft": s.button, "flat": "transparent", "outlined": "transparent"}[s.buttons]
    btn_border = f"1px solid {c['border']}" if s.buttons == "outlined" else "none"
    focus = c["accent"] if s.accent_sel else c["border"]
    sb_w = {"thin": 8, "overlay": 6, "classic": 14}[s.scrollbars]
    sb_track = "transparent" if s.scrollbars != "classic" else s.view
    sb_handle = rgba(c["text"], 0.28)
    sb_handle_hover = rgba(c["text"], 0.45)
    out = f"""/* {MARKER}: Flamenco Qt stylesheet, palette '{s.name}'. Regenerated on theme change; put your own rules in Settings → App Theming → Custom QSS. */

QWidget {{ selection-background-color: {s.selection}; selection-color: {s.selection_fg}; }}

QPushButton, QToolButton[popupMode="1"], QComboBox {{
    background: {btn_bg};
    border: {btn_border};
    border-radius: {r}px;
    padding: 5px 14px;
    color: {c['text']};
}}
QPushButton:hover, QComboBox:hover {{ background: {s.button_hover}; }}
QPushButton:pressed {{ background: {mix(s.button_hover, c['accent'], 0.2)}; }}
QPushButton:default {{ background: {c['accent']}; color: {c['onAccent']}; border: none; }}
QPushButton:default:hover {{ background: {shade(c['accent'], 0.1 if s.dark else -0.08)}; }}
QPushButton:disabled {{ color: {s.disabled_fg}; }}
QPushButton:focus, QComboBox:focus {{ outline: none; border: 1px solid {focus}; }}

QToolButton {{ border-radius: {r}px; padding: 4px; background: transparent; }}
QToolButton:hover {{ background: {rgba(c['text'], 0.08)}; }}
QToolButton:checked, QToolButton:pressed {{ background: {rgba(c['accent'], 0.22)}; }}

QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QDoubleSpinBox, QDateTimeEdit, QAbstractSpinBox {{
    background: {s.view};
    border: 1px solid {c['border']};
    border-radius: {r}px;
    padding: 4px 8px;
    color: {c['text']};
}}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QAbstractSpinBox:focus {{ border: 1px solid {focus}; }}

QComboBox QAbstractItemView {{
    background: {c['surfaceHigh']};
    border: 1px solid {c['border']};
    border-radius: {r}px;
    padding: 4px;
    outline: none;
}}

QMenu {{
    background: {c['surfaceHigh']};
    border: 1px solid {c['border']};
    border-radius: {r + 2}px;
    padding: 6px;
}}
QMenu::item {{ padding: 6px 22px 6px 12px; border-radius: {max(0, r - 2)}px; }}
QMenu::item:selected {{ background: {s.selection}; color: {s.selection_fg}; }}
QMenu::separator {{ height: 1px; background: {c['border']}; margin: 4px 8px; }}

QToolTip {{
    background: {c['surfaceHighest']};
    color: {c['text']};
    border: 1px solid {c['border']};
    border-radius: {r}px;
    padding: 4px 8px;
}}

QTabBar::tab {{ padding: 6px 14px; border-radius: {r}px; margin: 2px; background: transparent; }}
QTabBar::tab:selected {{ background: {c['surfaceHighest']}; }}
QTabBar::tab:hover:!selected {{ background: {rgba(c['text'], 0.06)}; }}

QAbstractItemView {{ outline: none; }}
QAbstractItemView::item {{ border-radius: {max(0, r - 2)}px; padding: 2px; }}
QAbstractItemView::item:selected {{ background: {s.selection}; color: {s.selection_fg}; }}
QAbstractItemView::item:hover:!selected {{ background: {rgba(c['text'], 0.06)}; }}

QHeaderView::section {{ background: {s.header}; border: none; border-bottom: 1px solid {c['border']}; padding: 4px 8px; }}

QProgressBar {{ background: {c['surfaceHighest']}; border: none; border-radius: {r}px; text-align: center; }}
QProgressBar::chunk {{ background: {c['accent']}; border-radius: {r}px; }}

QSlider::groove:horizontal {{ height: 6px; background: {c['surfaceHighest']}; border-radius: 3px; }}
QSlider::sub-page:horizontal {{ background: {c['accent']}; border-radius: 3px; }}
QSlider::handle:horizontal {{ background: {c['accent']}; width: 16px; height: 16px; margin: -5px 0; border-radius: 8px; }}

QCheckBox::indicator, QRadioButton::indicator {{ width: 16px; height: 16px; }}

QScrollBar:vertical {{ background: {sb_track}; width: {sb_w}px; margin: 0; border: none; }}
QScrollBar:horizontal {{ background: {sb_track}; height: {sb_w}px; margin: 0; border: none; }}
QScrollBar::handle {{ background: {sb_handle}; border-radius: {sb_w // 2}px; min-height: 28px; min-width: 28px; margin: {1 if s.scrollbars != 'classic' else 2}px; }}
QScrollBar::handle:hover {{ background: {sb_handle_hover}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; border: none; background: none; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: none; }}
"""
    custom = s.o.get("customQss", "").strip()
    if custom:
        out += "\n/* ── custom ── */\n" + custom + "\n"
    return out


def qfont(family: str, size: int, qt6: bool) -> str:
    # QFont::toString() formats for Qt 5 and Qt 6
    if qt6:
        return f'"{family},{size},-1,5,400,0,0,0,0,0,0,0,0,0,0,1"'
    return f'"{family},{size},-1,5,50,0,0,0,0,0"'


def theme_for_mode(name: str, dark: bool, available) -> str:
    """The installed dark or light variant of a theme (breeze ↔ breeze-dark, KvArc ↔ KvArcDark),
    or the theme itself when it has none."""
    def split(n: str) -> tuple[tuple, str]:
        words = [w.lower() for w in re.split(r"[-_ ]+", re.sub(r"(?<=[a-z0-9])(Dark|Light)(?=$|[-_ ])", r"-\1", n))]
        return tuple(w for w in words if w not in ("dark", "light")), next((w for w in words if w in ("dark", "light")), "")
    family, mode = split(name)
    if not family or mode == ("dark" if dark else "light") or (not dark and not mode):
        return name
    variants = {split(n)[1]: n for n in sorted(available, reverse=True) if split(n)[0] == family}
    return variants.get("dark", name) if dark else variants.get("light") or variants.get("") or name


def match_mode(s: Spec):
    """Use the chosen icon, GTK and Kvantum themes' variant for the color mode. The choice in
    Settings stays as it is, so switching back brings it back."""
    if s.o.get("iconTheme"):
        s.o["iconTheme"] = theme_for_mode(s.o["iconTheme"], s.dark, [t["value"] for t in icon_and_cursor_themes()[0]])
    if s.o.get("gtkTheme"):
        s.o["gtkTheme"] = theme_for_mode(s.o["gtkTheme"], s.dark, gtk_themes())
    if s.o.get("kvantumTheme"):
        s.o["kvantumTheme"] = theme_for_mode(s.o["kvantumTheme"], s.dark, kvantum_themes())


def notify_qtct(base: Path):
    """Open Qt apps watch only this folder, not the ones inside it that hold the colors and
    the stylesheet: change something in it so they reload."""
    poke = base / ".flamenco-reload"
    try:
        poke.touch()
        poke.unlink()
    except OSError:
        pass


def notify_kde():
    """Tell open KDE apps to read kdeglobals again (0: the palette changed)."""
    if shutil.which("dbus-send"):
        try:
            subprocess.run(["dbus-send", "--session", "--type=signal", "/KGlobalSettings",
                            "org.kde.KGlobalSettings.notifyChange", "int32:0", "int32:0"], capture_output=True, timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            pass


def apply_qt(s: Spec, m: dict) -> list[str]:
    done = []
    style = s.o.get("qtStyle", "Breeze")
    for ct, qt6 in (("qt5ct", False), ("qt6ct", True)):
        base = XDG_CONFIG / ct
        colors = base / "colors/flamenco.conf"
        sheet = base / "qss/flamenco.qss"
        files = {colors: qt_colors_conf(s), **({sheet: qss(s)} if s.o.get("qss", True) else {})}
        changed = any(not matches_content(path, text) for path, text in files.items())
        for path, text in files.items():
            write(path, text, m)
        appearance = {
            "color_scheme_path": str(colors),
            "custom_palette": "true",
            "style": style,
        }
        icon_theme = s.o.get("iconTheme", "Adwaita")
        if icon_theme:
            appearance["icon_theme"] = icon_theme
        updates = {
            "Appearance": appearance,
            "Interface": {"stylesheets": str(sheet) if s.o.get("qss", True) else "@Invalid()"},
        }
        if s.o.get("syncFonts", True):
            updates["Fonts"] = {"general": qfont(s.font, s.font_size, qt6), "fixed": qfont(s.mono, s.font_size, qt6)}
        ini_update(base / f"{ct}.conf", updates, m)
        if changed:
            notify_qtct(base)
        done.append(ct)

    if style.lower() == "kvantum" and s.o.get("kvantumTheme"):
        ini_update(XDG_CONFIG / "Kvantum/kvantum.kvconfig", {"General": {"theme": s.o["kvantumTheme"]}}, m)
        done.append("kvantum")

    if s.o.get("kdeColors", True):
        apply_kde(s, m)
        notify_kde()
        done.append("kde")
    return done


def apply_kde(s: Spec, m: dict):
    c = s.c

    def group(bg, alt, fg, inactive=None):
        return {
            "BackgroundNormal": kde_rgb(bg),
            "BackgroundAlternate": kde_rgb(alt),
            "ForegroundNormal": kde_rgb(fg),
            "ForegroundInactive": kde_rgb(inactive or c["textDim"]),
            "ForegroundActive": kde_rgb(c["accent"]),
            "ForegroundLink": kde_rgb(c["accent"]),
            "ForegroundVisited": kde_rgb(c.get("accent3", c["accent2"])),
            "ForegroundNegative": kde_rgb(c["error"]),
            "ForegroundNeutral": kde_rgb(c["warning"]),
            "ForegroundPositive": kde_rgb(c["success"]),
            "DecorationFocus": kde_rgb(c["accent"]),
            "DecorationHover": kde_rgb(c["accent"]),
        }

    groups = {
        "Colors:Window": group(s.window, s.card, c["text"]),
        "Colors:View": group(s.view, mix(s.view, s.card, 0.5), c["text"]),
        "Colors:Button": group(s.button, s.button_hover, c["text"]),
        "Colors:Selection": group(s.selection, shade(s.selection, -0.1), s.selection_fg, s.selection_fg),
        "Colors:Tooltip": group(c["surfaceHighest"], c["surfaceHigh"], c["text"]),
        "Colors:Complementary": group(c["bg"], c["surface"], c["text"]),
        "Colors:Header": group(s.header, s.window, c["text"]),
    }
    general = {"ColorScheme": "Flamenco", "Name": "Flamenco"}
    wm = {
        "activeBackground": kde_rgb(s.header),
        "activeForeground": kde_rgb(c["text"]),
        "inactiveBackground": kde_rgb(s.window),
        "inactiveForeground": kde_rgb(c["textDim"]),
        "activeBlend": kde_rgb(s.header),
        "inactiveBlend": kde_rgb(s.window),
    }

    lines = [f"# {MARKER}", "[General]", "ColorScheme=Flamenco", "Name=Flamenco", ""]
    for name, kv in groups.items():
        lines.append(f"[{name}]")
        lines += [f"{k}={v}" for k, v in kv.items()]
        lines.append("")
    lines.append("[WM]")
    lines += [f"{k}={v}" for k, v in wm.items()]
    write(XDG_DATA / "color-schemes/Flamenco.colors", "\n".join(lines) + "\n", m)

    updates = dict(groups)
    updates["General"] = general
    updates["WM"] = wm
    updates["KDE"] = {"widgetStyle": s.o.get("qtStyle", "Breeze")}
    icon_theme = s.o.get("iconTheme", "Adwaita")
    if icon_theme:
        updates["Icons"] = {"Theme": icon_theme}
    ini_update(XDG_CONFIG / "kdeglobals", updates, m)


# ─────────────────────────────── GTK ─────────────────────────────────────────

def gtk_css(s: Spec, gtk4: bool) -> str:
    c = s.c
    fg = c["text"]
    defs = {
        # libadwaita / adw-gtk3 named colors
        "accent_color": c["accent"],
        "accent_bg_color": c["accent"],
        "accent_fg_color": c["onAccent"],
        "destructive_color": c["error"],
        "destructive_bg_color": c["error"],
        "destructive_fg_color": "#ffffff",
        "success_color": c["success"],
        "success_bg_color": c["success"],
        "success_fg_color": "#ffffff" if not s.dark else c["bg"],
        "warning_color": c["warning"],
        "warning_bg_color": c["warning"],
        "warning_fg_color": rgba("#000000", 0.8),
        "error_color": c["error"],
        "error_bg_color": c["error"],
        "error_fg_color": "#ffffff",
        "window_bg_color": s.window,
        "window_fg_color": fg,
        "view_bg_color": s.view,
        "view_fg_color": fg,
        "headerbar_bg_color": s.header,
        "headerbar_fg_color": fg,
        "headerbar_border_color": fg,
        "headerbar_backdrop_color": s.window,
        "headerbar_shade_color": rgba("#000000", 0.36 if s.dark else 0.12),
        "headerbar_darker_shade_color": rgba("#000000", 0.9 if s.dark else 0.12),
        "sidebar_bg_color": s.sidebar,
        "sidebar_fg_color": fg,
        "sidebar_backdrop_color": s.window,
        "sidebar_shade_color": rgba("#000000", 0.25 if s.dark else 0.07),
        "sidebar_border_color": rgba("#000000", 0.36 if s.dark else 0.07),
        "secondary_sidebar_bg_color": s.window,
        "secondary_sidebar_fg_color": fg,
        "secondary_sidebar_backdrop_color": s.window,
        "secondary_sidebar_shade_color": rgba("#000000", 0.25 if s.dark else 0.07),
        "secondary_sidebar_border_color": rgba("#000000", 0.36 if s.dark else 0.07),
        "card_bg_color": rgba(c["surfaceHighest"], 0.55) if s.dark else "#ffffff",
        "card_fg_color": fg,
        "card_shade_color": rgba("#000000", 0.36 if s.dark else 0.07),
        "dialog_bg_color": c["surfaceHigh"],
        "dialog_fg_color": fg,
        "popover_bg_color": c["surfaceHigh"],
        "popover_fg_color": fg,
        "popover_shade_color": rgba("#000000", 0.25 if s.dark else 0.07),
        "thumbnail_bg_color": c["surfaceHigh"],
        "thumbnail_fg_color": fg,
        "shade_color": rgba("#000000", 0.25 if s.dark else 0.07),
        "scrollbar_outline_color": rgba("#000000", 0.5) if s.dark else "#ffffff",
        # classic GTK3 theme names (Adwaita, adw-gtk3, many others)
        "theme_bg_color": s.window,
        "theme_fg_color": fg,
        "theme_base_color": s.view,
        "theme_text_color": fg,
        "theme_selected_bg_color": s.selection,
        "theme_selected_fg_color": s.selection_fg,
        "insensitive_bg_color": s.window,
        "insensitive_fg_color": s.disabled_fg,
        "insensitive_base_color": s.view,
        "theme_unfocused_bg_color": s.window,
        "theme_unfocused_fg_color": fg,
        "theme_unfocused_base_color": s.view,
        "theme_unfocused_text_color": fg,
        "theme_unfocused_selected_bg_color": s.selection,
        "theme_unfocused_selected_fg_color": s.selection_fg,
        "borders": c["border"],
        "unfocused_borders": c["border"],
        "warning_color_classic": c["warning"],
        "success_color_classic": c["success"],
        "link_color": c["accent"],
    }
    lines = [f"/* {MARKER}: Flamenco GTK {'4' if gtk4 else '3'} theme, palette '{s.name}'. */", ""]
    lines += [f"@define-color {k} {v};" for k, v in defs.items() if not k.endswith("_classic")]
    lines += ["", f"* {{ caret-color: {s.caret}; }}"]

    if s.o.get("gtkExtras", True):
        r = s.radius
        sb = {"thin": 6, "overlay": 4, "classic": 10}[s.scrollbars]
        lines += ["", "/* ── extras ── */"]
        lines.append(f"button, entry, spinbutton, dropdown > button, combobox button {{ border-radius: {r}px; }}")
        lines.append(f"popover > contents, popover.menu > contents {{ border-radius: {r + 4}px; }}")
        lines.append(f"selection, *:selected {{ background-color: {s.selection}; color: {s.selection_fg}; }}")
        if s.buttons == "flat":
            lines.append("button:not(.suggested-action):not(.destructive-action) { background: transparent; box-shadow: none; }")
            lines.append(f"button:not(.suggested-action):not(.destructive-action):hover {{ background: {rgba(c['text'], 0.08)}; }}")
        elif s.buttons == "outlined":
            lines.append(f"button:not(.suggested-action):not(.destructive-action):not(.flat) {{ background: transparent; box-shadow: inset 0 0 0 1px {c['border']}; }}")
        else:
            lines.append(f"button:not(.suggested-action):not(.destructive-action):not(.flat) {{ background-color: {s.button}; }}")
            lines.append(f"button:not(.suggested-action):not(.destructive-action):not(.flat):hover {{ background-color: {s.button_hover}; }}")
        if s.accent_sel:
            lines.append(f"entry:focus-within, spinbutton:focus-within {{ outline-color: {rgba(c['accent'], 0.6)}; }}")
        lines.append(f"scrollbar slider {{ min-width: {sb}px; min-height: {sb}px; border-radius: {sb}px; }}")
        if s.scrollbars == "classic":
            lines.append(f"scrollbar {{ background-color: {s.view}; }}")

    custom = s.o.get("customGtkCss", "").strip()
    if custom:
        lines += ["", "/* ── custom ── */", custom]
    return "\n".join(lines) + "\n"


_GS_MANIFEST: dict | None = None


def gsettings(schema: str, key: str, value: str):
    if not shutil.which("gsettings"):
        return
    if _GS_MANIFEST is not None:
        saved = _GS_MANIFEST.setdefault("gsettings", {})
        k = f"{schema} {key}"
        if k not in saved:
            r = subprocess.run(["gsettings", "get", schema, key], capture_output=True, text=True)
            if r.returncode == 0:
                saved[k] = r.stdout.strip()
    subprocess.run(["gsettings", "set", schema, key, value], capture_output=True)


def apply_gtk(s: Spec, m: dict) -> list[str]:
    global _GS_MANIFEST
    _GS_MANIFEST = m
    done = []
    if s.o.get("gtk3", True):
        write(XDG_CONFIG / "gtk-3.0/gtk.css", gtk_css(s, False), m)
        done.append("gtk3")
    if s.o.get("gtk4", True):
        write(XDG_CONFIG / "gtk-4.0/gtk.css", gtk_css(s, True), m)
        done.append("gtk4")

    ini = {"gtk-application-prefer-dark-theme": "true" if s.dark else "false"}
    if s.o.get("syncFonts", True):
        ini["gtk-font-name"] = f"{s.font} {s.font_size}"
    icon_theme = s.o.get("iconTheme", "Adwaita")
    if icon_theme:
        ini["gtk-icon-theme-name"] = icon_theme
    gtk_theme = s.o.get("gtkTheme", "Adwaita")
    if gtk_theme:
        ini["gtk-theme-name"] = gtk_theme
    if s.o.get("cursorTheme"):
        ini["gtk-cursor-theme-name"] = s.o["cursorTheme"]
        ini["gtk-cursor-theme-size"] = str(s.o.get("cursorSize", 24))
    for v in ("gtk-3.0", "gtk-4.0"):
        ini_update(XDG_CONFIG / v / "settings.ini", {"Settings": ini}, m)

    # gsettings drives libadwaita + the xdg portal (color-scheme is what Firefox/Chromium follow)
    iface = "org.gnome.desktop.interface"
    gsettings(iface, "color-scheme", "prefer-dark" if s.dark else "prefer-light")
    if not gtk_theme:
        adw3 = "adw-gtk3-dark" if s.dark else "adw-gtk3"
        if adw3 in gtk_themes():
            gtk_theme = adw3
    if gtk_theme:
        gsettings(iface, "gtk-theme", gtk_theme)
    if s.o.get("syncFonts", True):
        gsettings(iface, "font-name", f"{s.font} {s.font_size + 1}")
        gsettings(iface, "monospace-font-name", f"{s.mono} {s.font_size + 1}")
    if icon_theme:
        gsettings(iface, "icon-theme", icon_theme)
    if s.o.get("cursorTheme"):
        gsettings(iface, "cursor-theme", s.o["cursorTheme"])
        gsettings(iface, "cursor-size", str(s.o.get("cursorSize", 24)))
    gsettings(iface, "accent-color", nearest_gnome_accent(s.c["accent"]))
    return done


def nearest_gnome_accent(color: str) -> str:
    accents = {"blue": "#3584e4", "teal": "#2190a4", "green": "#3a944a", "yellow": "#c88800",
               "orange": "#ed5b00", "red": "#e62d42", "pink": "#d56199", "purple": "#9141ac", "slate": "#6f8396"}
    r, g, b = hex_to_rgb(color)
    return min(accents, key=lambda k: sum((x - y) ** 2 for x, y in zip((r, g, b), hex_to_rgb(accents[k]))))


# ─────────────────────────────── cursor (niri) ───────────────────────────────
# niri draws the pointer for most clients (cursor-shape protocol), from the
# `cursor { xcursor-theme … }` block in its config, so toolkit settings alone
# don't change what you see.

# niri itself reads $NIRI_CONFIG first, so edit the same file it uses
NIRI_CONFIG = Path(os.environ["NIRI_CONFIG"]).expanduser() if os.environ.get("NIRI_CONFIG") else XDG_CONFIG / "niri/config.kdl"
CURSOR_MARK = "// flamenco: cursor theme (managed by Settings → App Theming)"


BIRI_CONFIG = XDG_CONFIG / "biri/config.kdl"
if os.getenv("FLAMENCO_BIRI_PROFILE") == "1":
    NIRI_CONFIG = BIRI_CONFIG


def kdl_mask(text: str) -> str:
    """Blank out comments and strings (keeping offsets and newlines) so only real code is matched."""
    out = list(text)
    i, n = 0, len(text)

    def blank(a, b):
        for k in range(a, b):
            if out[k] != "\n":
                out[k] = " "

    while i < n:
        c = text[i]
        if text.startswith("//", i):
            j = text.find("\n", i)
            j = n if j < 0 else j
            blank(i, j)
            i = j
        elif text.startswith("/*", i):
            depth, j = 1, i + 2
            while j < n and depth:
                if text.startswith("/*", j):
                    depth, j = depth + 1, j + 2
                elif text.startswith("*/", j):
                    depth, j = depth - 1, j + 2
                else:
                    j += 1
            blank(i, j)
            i = j
        elif c == '"':
            j = i + 1
            while j < n and text[j] != '"':
                j += 2 if text[j] == "\\" else 1
            blank(i, min(n, j + 1))
            i = j + 1
        else:
            i += 1
    return "".join(out)


def kdl_block(text: str, name: str, arg: str | None = None):
    """(start, open_brace, close_brace) of a top-level `name [arg] { … }` node, or None.

    `arg` matches the node's first string argument (case-insensitively), e.g.
    kdl_block(text, "output", "eDP-1") finds `output "eDP-1" { … }`.
    """
    import re
    masked = kdl_mask(text)
    depth = 0
    starts = {m.start(): m for m in re.finditer(r"(?m)^[ \t]*" + re.escape(name) + r"(?=[\s{])[^{\n]*\{", masked)}
    for i, ch in enumerate(masked):
        if i in starts and depth == 0:
            m = starts[i]
            open_i = m.end() - 1
            if arg is not None:
                header = text[m.start():open_i]
                q = re.search(r'"((?:[^"\\]|\\.)*)"', header)
                if not q or q.group(1).lower() != arg.lower():
                    continue
            d = 0
            for j in range(open_i, len(masked)):
                if masked[j] == "{":
                    d += 1
                elif masked[j] == "}":
                    d -= 1
                    if d == 0:
                        return m.start(), open_i, j
            return None
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
    return None


def kdl_blocks(text: str, name: str) -> list[tuple[int, int]]:
    """(start, end) spans of every top-level `name … { … }` node, end exclusive."""
    import re
    masked = kdl_mask(text)
    spans, depth, i = [], 0, 0
    starts = {m.start(): m for m in re.finditer(r"(?m)^[ \t]*" + re.escape(name) + r"(?=[\s{])[^{\n]*\{", masked)}
    while i < len(masked):
        if i in starts and depth == 0:
            open_i = starts[i].end() - 1
            d = 0
            for j in range(open_i, len(masked)):
                if masked[j] == "{":
                    d += 1
                elif masked[j] == "}":
                    d -= 1
                    if d == 0:
                        spans.append((i, j + 1))
                        i = j + 1
                        break
            else:
                break
            continue
        ch = masked[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        i += 1
    return spans


def kdl_quote(v: str) -> str:
    return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'


def block_line_values(text: str, block, keys) -> dict:
    """key -> (start, end, line text) for direct child lines of `block`."""
    import re
    _, o, c = block
    inner = kdl_mask(text)[o + 1:c]
    vals = {}
    for key in keys:
        m = re.search(r"(?m)^[ \t]*" + re.escape(key) + r"(?=[\s;{]|$)[^\n]*", inner)
        if m:
            vals[key] = (o + 1 + m.start(), o + 1 + m.end(), text[o + 1 + m.start():o + 1 + m.end()].strip())
    return vals


def block_indent(text: str, block) -> str:
    """Indentation for children of `block` (its own indentation + 4 spaces)."""
    line_start = text.rfind("\n", 0, block[0]) + 1
    line_end = text.find("\n", line_start)
    line = text[line_start:line_end if line_end >= 0 else len(text)]
    return line[:len(line) - len(line.lstrip())] + "    "


def set_block_lines(text: str, block, wanted: dict) -> str:
    """wanted: key -> new line text, or None to delete that line."""
    pad = block_indent(text, block)
    vals = block_line_values(text, block, wanted.keys())
    edits = []
    for key, line in wanted.items():
        if key in vals:
            a, b, _ = vals[key]
            if line is None:
                # drop the whole line including its newline
                a = text.rfind("\n", 0, a) + 1
                b = b + 1 if b < len(text) and text[b] == "\n" else b
                edits.append((a, b, ""))
            else:
                edits.append((a, b, pad + line))
        elif line is not None:
            o = block[1]
            edits.append((o + 1, o + 1, "\n" + pad + line))
    # edit from the end so offsets stay valid
    for a, b, rep in sorted(edits, reverse=True):
        text = text[:a] + rep + text[b:]
    return text


def cursor_line_values(text: str, block) -> dict:
    return block_line_values(text, block, ("xcursor-theme", "xcursor-size"))


def set_cursor_lines(text: str, wanted: dict) -> str:
    return set_block_lines(text, kdl_block(text, "cursor"), wanted)


def niri_tmp() -> Path:
    """Scratch file next to the real config (through a symlink, for dotfiles), so
    includes resolve the same way when it's validated."""
    target = NIRI_CONFIG.resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    return target.with_name(target.name + ".flamenco-tmp")


def niri_commit(tmp: Path) -> None:
    """Put a validated scratch file in place and have niri load it right away."""
    tmp.replace(NIRI_CONFIG.resolve())
    niri_reload()


def niri_reload() -> None:
    """niri reloads when it notices the file changed, but not if it was started with
    another config (-c). Ask it directly; niri before 25.08 lacks the action."""
    if os.environ.get("NIRI_SOCKET") and shutil.which("niri"):
        try:
            subprocess.run(["niri", "msg", "action", "load-config-file"], capture_output=True, timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            pass


def niri_validate(path: Path) -> bool:
    if not shutil.which("niri"):
        return True
    r = subprocess.run(["niri", "validate", "-c", str(path)], capture_output=True, text=True)
    return r.returncode == 0


# ── the pointer recolored (App Theming → Cursor color) ──
# Cursor themes are pictures (Xcursor files), so a color takes a copy: each picture's
# fill is tinted and its outline kept readable, written as ~/.local/share/icons/
# flamenco-cursor-RRGGBB (Inherits the original for anything it lacks). The color is
# in the name because niri and apps load a cursor theme once per name.

CURSOR_TINT_PREFIX = "flamenco-cursor-"
XCURSOR_IMAGE = 0xFFFD0002


def xcursor_images(data: bytes) -> list[tuple[int, int, int]]:
    """(offset of the pixels, width, height) of each picture in an Xcursor file."""
    import struct
    if len(data) < 16 or data[:4] != b"Xcur":
        return []
    hsize, _, ntoc = struct.unpack_from("<III", data, 4)
    out = []
    for i in range(min(ntoc, 4096)):
        at = hsize + i * 12
        if at + 12 > len(data):
            break
        typ, _, pos = struct.unpack_from("<III", data, at)
        if typ != XCURSOR_IMAGE or pos + 36 > len(data):
            continue
        chsize, ctyp, _, _, w, h = struct.unpack_from("<IIIIII", data, pos)
        if ctyp != XCURSOR_IMAGE or not (0 < w <= 1024 and 0 < h <= 1024) or pos + chsize + w * h * 4 > len(data):
            continue
        out.append((pos + chsize, w, h))
    return out


def cursor_tint_pixels(data: bytes, tint: str, outline: str, dark_fill: bool) -> bytes:
    """The same Xcursor file, recolored: how light each pixel is decides how much of the
    tint (the fill) or the outline color it gets; transparency stays as it was."""
    from array import array
    tr, tg, tb = hex_to_rgb(tint)
    orr, og, ob = hex_to_rgb(outline)
    out = bytearray(data)
    cache: dict[int, int] = {}
    for off, w, h in xcursor_images(data):
        px = array("I")
        px.frombytes(bytes(data[off:off + w * h * 4]))
        if sys.byteorder == "big":
            px.byteswap()
        for i, v in enumerate(px):
            a = v >> 24
            if a == 0:
                continue
            nv = cache.get(v)
            if nv is None:
                # premultiplied: back to the plain color first
                r, g, b = ((v >> 16) & 255) * 255 / a, ((v >> 8) & 255) * 255 / a, (v & 255) * 255 / a
                lum = min(1.0, (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255)
                t = lum if dark_fill else 1 - lum
                k = a / 255
                nr, ng, nb = (round((x * (1 - t) + y * t) * k) for x, y in ((tr, orr), (tg, og), (tb, ob)))
                nv = cache[v] = (a << 24) | (min(nr, a) << 16) | (min(ng, a) << 8) | min(nb, a)
            px[i] = nv
        if sys.byteorder == "big":
            px.byteswap()
        out[off:off + w * h * 4] = px.tobytes()
    return bytes(out)


def cursor_theme_dir(name: str) -> Path | None:
    """The folder with the cursors of `name` (or of the theme it builds on)."""
    for root in icon_theme_chain(name, fallbacks=False):
        if (root / "cursors").is_dir():
            return root / "cursors"
    return None


def current_cursor_theme() -> str:
    """What the pointer is now, when App Theming doesn't pick a cursor theme."""
    if os.environ.get("XCURSOR_THEME") and not os.environ["XCURSOR_THEME"].startswith(CURSOR_TINT_PREFIX):
        return os.environ["XCURSOR_THEME"]
    if shutil.which("gsettings"):
        r = subprocess.run(["gsettings", "get", "org.gnome.desktop.interface", "cursor-theme"], capture_output=True, text=True)
        v = r.stdout.strip().strip("'")
        if r.returncode == 0 and v and not v.startswith(CURSOR_TINT_PREFIX):
            return v
    return "Adwaita"


def cursor_tint_cleanup(keep: str = "") -> None:
    """Removes Flamenco's earlier tinted copies (only folders it made)."""
    icons = XDG_DATA / "icons"
    if not icons.is_dir():
        return
    for d in icons.iterdir():
        if d.name != keep and re.fullmatch(CURSOR_TINT_PREFIX + r"[0-9a-f]{6}", d.name) and (d / ".flamenco").is_file() and not d.is_symlink():
            shutil.rmtree(d, ignore_errors=True)


def cursor_tint(base: str, tint: str) -> str:
    """Makes (or reuses) the tinted copy of cursor theme `base`; gives back its name."""
    import tempfile
    tint = tint.lower()
    src = cursor_theme_dir(base)
    if not src:
        raise ValueError(f"no cursors in the theme {base!r}")
    name = CURSOR_TINT_PREFIX + tint.lstrip("#")
    dest = XDG_DATA / "icons" / name
    stamp = json.dumps({"v": 2, "base": base, "src": str(src), "tint": tint, "mtime": src.stat().st_mtime})
    try:
        if (dest / ".flamenco").read_text() == stamp:
            return name
    except OSError:
        pass
    # is the theme's fill dark (Adwaita, Bibata Classic) or light (Bibata Ice, Breeze Light)?
    probe = next((src / n for n in ("left_ptr", "default", "arrow") if (src / n).is_file()), None)
    dark_fill = True
    if probe:
        from array import array
        data = probe.read_bytes()
        tot = lum = 0.0
        for off, w, h in xcursor_images(data)[:1]:
            px = array("I")
            px.frombytes(data[off:off + w * h * 4])
            for v in px:
                a = v >> 24
                if a > 200:
                    tot += 1
                    lum += (0.2126 * ((v >> 16) & 255) + 0.7152 * ((v >> 8) & 255) + 0.0722 * (v & 255)) / a
        dark_fill = not tot or lum / tot < 0.5
    # the theme's own outline (light around a dark fill, dark around a light one),
    # unless it would hardly show against the new color
    def contrast(x: str, y: str) -> float:
        def lum(h):
            return sum(k * ((v / 255) / 12.92 if v / 255 <= 0.03928 else ((v / 255 + 0.055) / 1.055) ** 2.4)
                       for k, v in zip((0.2126, 0.7152, 0.0722), hex_to_rgb(h)))
        la, lb = lum(x), lum(y)
        return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)
    outline = "#ffffff" if dark_fill else "#1b1b1b"
    if contrast(tint, outline) < 2.2:
        outline = "#1b1b1b" if outline == "#ffffff" else "#ffffff"
    (XDG_DATA / "icons").mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=".flamenco-cursor-", dir=XDG_DATA / "icons"))
    try:
        (tmp / "cursors").mkdir()
        done: dict[str, str] = {}               # the same file under several names: tinted once
        for f in sorted(src.iterdir()):
            if not re.fullmatch(r"[\w.+-]{1,128}", f.name):
                continue
            target = tmp / "cursors" / f.name
            if f.is_symlink():
                link = os.readlink(f)
                if "/" not in link and (src / link).exists():
                    os.symlink(link, target)
                    continue
            if not f.is_file():
                continue
            real = os.path.realpath(f)
            if real in done:
                os.symlink(done[real], target)
                continue
            data = Path(real).read_bytes()
            if len(data) > 64 * 1024 * 1024:
                continue
            target.write_bytes(cursor_tint_pixels(data, tint, outline, dark_fill) if data[:4] == b"Xcur" else data)
            done[real] = f.name
        (tmp / "index.theme").write_text(f"# {MARKER}\n[Icon Theme]\nName={base} ({tint})\n"
                                         f"Comment={base}, recolored by Flamenco\nInherits={base}\n")
        (tmp / ".flamenco").write_text(stamp)
        if dest.exists() and (dest / ".flamenco").is_file():
            shutil.rmtree(dest)
        elif dest.exists():
            raise ValueError(f"{dest} is there already and isn't Flamenco's")
        tmp.replace(dest)
    finally:
        if tmp.exists():
            shutil.rmtree(tmp, ignore_errors=True)
    return name


def apply_cursor_tint(s: "Spec") -> list[str]:
    """With a cursor color set: the cursor theme becomes its tinted copy for everything after."""
    tint = str(s.o.get("cursorTint") or "")
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", tint):
        if s.o.get("cursorTheme", "").startswith(CURSOR_TINT_PREFIX):
            s.o["cursorTheme"] = ""
        cursor_tint_cleanup()
        return []
    base = s.o.get("cursorTheme") or current_cursor_theme()
    try:
        name = cursor_tint(base, tint)
    except (OSError, ValueError) as e:
        print(f"flamenco: couldn't recolor the cursor: {e}", file=sys.stderr)
        return []
    cursor_tint_cleanup(keep=name)
    s.o["cursorTheme"] = name
    return ["cursor-color"]


def apply_cursor(s: "Spec", m: dict) -> list[str]:
    theme = s.o.get("cursorTheme") or ""
    if not theme:
        return []
    size = int(s.o.get("cursorSize", 24))
    done = []
    if compositor() == "hyprland":
        (lua_apply_cursor if hypr_lua() else hypr_apply_cursor)(theme, size)
        done.append("hypr-cursor")
    elif (wm := wm_backend()) and wm.linked():
        wm.update(cursor={"theme": theme, "size": size})
        done.append(f"{wm.name}-cursor")

    # 1) niri's own cursor
    if compositor() == "niri" and NIRI_CONFIG.is_file():
        text = NIRI_CONFIG.read_text()
        state = m.setdefault("niriCursor", None)
        block = kdl_block(text, "cursor")
        if state is None:
            if block is None:
                state = {"added": True}
            else:
                v = cursor_line_values(text, block)
                state = {"added": False,
                         "xcursor-theme": v.get("xcursor-theme", (0, 0, None))[2],
                         "xcursor-size": v.get("xcursor-size", (0, 0, None))[2]}
            m["niriCursor"] = state
        if block is None:
            new = text.rstrip("\n") + f"\n\n{CURSOR_MARK}\ncursor {{\n    xcursor-theme {kdl_quote(theme)}\n    xcursor-size {size}\n}}\n"
        else:
            new = set_cursor_lines(text, {"xcursor-theme": f"xcursor-theme {kdl_quote(theme)}", "xcursor-size": f"xcursor-size {size}"})
        if new != text:
            tmp = niri_tmp()
            tmp.write_text(new)
            if niri_validate(tmp):
                niri_commit(tmp)
                done.append("niri-cursor")
            else:
                tmp.unlink()
                print("flamenco: niri rejected the cursor change; left config.kdl untouched", file=sys.stderr)
        else:
            done.append("niri-cursor")

    # 2) default cursor for X11 / XWayland apps and anything reading the icon-theme fallback
    write(XDG_DATA / "icons/default/index.theme",
          f"# {MARKER}\n[Icon Theme]\nName=Default\nComment=Default cursor theme\nInherits={theme}\n", m)
    done.append("xcursor")
    return done


def restore_niri_cursor(m: dict):
    state = m.get("niriCursor")
    if not state or not NIRI_CONFIG.is_file():
        return
    text = NIRI_CONFIG.read_text()
    block = kdl_block(text, "cursor")
    if block is None:
        return
    if state.get("added"):
        start, _, close = block
        mark_at = text.rfind(CURSOR_MARK, 0, start)
        if mark_at >= 0 and text[mark_at:start].strip() == CURSOR_MARK:
            start = mark_at
        end = close + 1
        new = text[:start].rstrip("\n") + "\n" + text[end:].lstrip("\n")
    else:
        new = set_cursor_lines(text, {k: state.get(k) for k in ("xcursor-theme", "xcursor-size")})
    tmp = niri_tmp()
    tmp.write_text(new)
    niri_commit(tmp)


# ─────────────────────────────── displays ────────────────────────────────────
# Live changes go through `niri msg output …` (temporary); `save` persists them
# as `output "NAME" { … }` blocks in niri's config.

TRANSFORMS = ["normal", "90", "180", "270", "flipped", "flipped-90", "flipped-180", "flipped-270"]
OUTPUT_MARK = "// flamenco: display settings (managed by Settings → Displays)"


def norm_transform(t) -> str:
    """niri IPC uses Normal / _90 / 90 / Flipped90 …; config and `niri msg` use normal / 90 / flipped-90 …"""
    t = str(t or "normal").lower().lstrip("_")
    if t.startswith("flipped") and t != "flipped" and not t.startswith("flipped-"):
        t = "flipped-" + t[len("flipped"):].lstrip("_")
    return t if t in TRANSFORMS else "normal"


def fmt_mode(m: dict) -> str:
    return f"{int(m['w'])}x{int(m['h'])}@{int(m['r']) / 1000:.3f}"


def fmt_scale(v) -> str:
    v = round(float(v), 2)
    return str(int(v)) if v == int(v) else f"{v:g}"


def hypr_clean_scale(w: int, h: int, want: float) -> float:
    """The scale nearest `want` that Hyprland accepts for a w × h mode: a multiple of
    1/120 that divides both evenly (the scaled size must be whole pixels), otherwise
    Hyprland refuses it ("invalid scale")."""
    if not w or not h:
        return want
    k0 = max(1, round(float(want) * 120))
    for d in range(0, 121):
        for k in (k0 - d, k0 + d):
            if k > 0 and (w * 120) % k == 0 and (h * 120) % k == 0:
                return k / 120
    return want


def fmt_hypr_scale(o: dict) -> str:
    """The monitor's scale, made valid for its mode and written precisely enough
    (1.333333, not 1.33) for Hyprland to accept it."""
    m = o.get("mode") or {}
    v = hypr_clean_scale(int(m.get("w", 0) or 0), int(m.get("h", 0) or 0), float(o.get("scale", 1) or 1))
    return str(int(v)) if v == int(v) else f"{v:.6f}".rstrip("0").rstrip(".")


def edid_hdr_pq(data: bytes) -> bool | None:
    """Read the PQ EOTF bit in a CTA HDR Static Metadata extended block."""
    if len(data) < 128 or len(data) < 128 * (1 + data[126]):
        return None
    for index in range(1, data[126] + 1):
        block = data[index * 128:(index + 1) * 128]
        if block[0] != 2:
            continue
        end, pos = block[2], 4
        while pos < end <= 127:
            tag, length = divmod(block[pos], 32)
            pos += 1
            if pos + length > end:
                return None
            if tag == 7 and length >= 3 and block[pos] == 6 and block[pos + 1] & 4:
                return True
            pos += length
    return False


def display_hdr_capability(name: str) -> bool | None:
    if re.fullmatch(r"[A-Za-z0-9_-]+", name):
        for path in Path("/sys/class/drm").glob(f"card*-{name}/edid"):
            try:
                result = edid_hdr_pq(path.read_bytes())
                if result is not None:
                    return result
            except OSError:
                pass
    return None


def primary_config_text(text: str, name: str) -> str:
    """Set startup focus without changing output modes or coordinates."""
    for a, b in reversed(kdl_blocks(text, "output")):
        node = text[a:b]
        # Match tokens in real KDL only. A second property may share the line.
        for match in reversed(list(re.finditer(r"(?m)(?:^|(?<=[{;]))[ \t]*focus-at-startup(?=[;\s}])[ \t]*;?", kdl_mask(node)))):
            start, end = match.span()
            # The mask also blanks trailing comments. Keep those intact.
            literal = re.match(r"[ \t]*focus-at-startup[ \t]*;?", node[start:end])
            if literal:
                end = start + literal.end()
                if node[end:end + 1] == "\n" and node[start-1:start] == "\n":
                    end += 1
                node = node[:start] + node[end:]
        text = text[:a] + node + text[b:]
    block = kdl_block(text, "output", name)
    if block is None:
        return text.rstrip() + f"\n\noutput {kdl_quote(name)} {{\n    focus-at-startup\n}}\n"
    pos = block[1] + 1
    tail = text[pos:]
    return text[:pos] + "\n" + block_indent(text, block) + "focus-at-startup" + ("" if tail.startswith("\n") else "\n") + tail


BPC_VALUES = (6, 8, 10, 12, 14, 16)
HYPR_COLOR_MODES = ("auto", "srgb", "wide", "edid", "hdr", "hdredid", "dcip3", "dp3", "adobe")


def display_list(raw_json: str | None = None) -> list[dict]:
    if raw_json is None:
        if not shutil.which("niri"):
            die("niri is not installed")
        r = subprocess.run(["niri", "msg", "--json", "outputs"], capture_output=True, text=True)
        if r.returncode != 0:
            die("could not query niri outputs: " + (r.stderr.strip() or "is niri running?"))
        raw_json = r.stdout
    data = json.loads(raw_json)
    outs = data.values() if isinstance(data, dict) else data
    result = []
    for o in outs:
        modes = [{"w": m["width"], "h": m["height"], "r": m["refresh_rate"], "preferred": bool(m.get("is_preferred"))}
                 for m in o.get("modes", [])]
        cur = o.get("current_mode")
        logical = o.get("logical")
        enabled = cur is not None and logical is not None
        result.append({
            "name": o["name"],
            "make": o.get("make") or "",
            "model": o.get("model") or "",
            "modes": modes,
            "current": modes[cur] if enabled and cur < len(modes) else None,
            "enabled": enabled,
            "x": logical["x"] if logical else 0,
            "y": logical["y"] if logical else 0,
            "logicalW": logical["width"] if logical else 0,
            "logicalH": logical["height"] if logical else 0,
            "scale": logical["scale"] if logical else 1.0,
            "transform": norm_transform(logical["transform"] if logical else "normal"),
            "vrrSupported": bool(o.get("vrr_supported")),
            "vrrEnabled": bool(o.get("vrr_enabled")),
            "physical": o.get("physical_size"),
            "maxBpc": o.get("max_bpc"),
            "hdrSupported": bool(o.get("hdr_supported")),
        })
    return sorted(result, key=lambda d: (d["x"], d["y"], d["name"]))


def display_commands(spec: list[dict]) -> list[list[str]]:
    """niri msg invocations for a layout; outputs are switched on and moded before positioning."""
    cmds, later = [], []
    for o in spec:
        if o.get("drmLease"):
            continue
        base = ["niri", "msg", "output", o["name"]]
        if not o.get("enabled", True):
            cmds.append(base + ["off"])
            continue
        cmds.append(base + ["on"])
        if o.get("mode"):
            cmds.append(base + ["mode", fmt_mode(o["mode"])])
        if o.get("scale"):
            cmds.append(base + ["scale", fmt_scale(o["scale"])])
        cmds.append(base + ["transform", norm_transform(o.get("transform"))])
        if o.get("vrrSupported", True) and "vrr" in o:
            cmds.append(base + ["vrr", "on" if o["vrr"] else "off"])
        if o.get("maxBpc") in BPC_VALUES:
            cmds.append(base + ["max-bpc", str(o["maxBpc"])])
        later.append(base + ["position", "set", str(int(o.get("x", 0))), str(int(o.get("y", 0)))])
    return cmds + later


def display_apply(spec: list[dict]) -> int:
    failed = 0
    for c in display_commands(spec):
        r = subprocess.run(c, capture_output=True, text=True)
        if r.returncode != 0:
            failed += 1
            print(f"flamenco: {' '.join(c[3:])}: {r.stderr.strip() or 'failed'}", file=sys.stderr)
    return 1 if failed else 0


def display_config_text(text: str, spec: list[dict]) -> str:
    for o in spec:
        if o.get("drmLease"):
            continue
        wanted = {
            "off": None if o.get("enabled", True) else "off",
            "mode": f"mode {kdl_quote(fmt_mode(o['mode']))}" if o.get("mode") else None,
            "scale": f"scale {fmt_scale(o['scale'])}" if o.get("scale") else None,
            "transform": f"transform {kdl_quote(norm_transform(o.get('transform')))}",
            "position": f"position x={int(o.get('x', 0))} y={int(o.get('y', 0))}",
        }
        if o.get("enabled", True) and o.get("maxBpc") in (0, *BPC_VALUES):
            block = kdl_block(text, "output", o["name"])
            line = f"max-bpc {o['maxBpc']}" if o["maxBpc"] else None
            if block:
                text = set_setting(text, block, "max-bpc", line)
            elif line:
                wanted["max-bpc"] = line
        if o.get("vrrSupported") and "vrr" in o:
            wanted["variable-refresh-rate"] = "variable-refresh-rate" if o["vrr"] else None
        if not o.get("enabled", True):
            wanted = {"off": "off"}     # keep the display's other settings for when it's re-enabled
        block = kdl_block(text, "output", o["name"])
        if block is None:
            lines = [v for v in wanted.values() if v]
            body = "".join(f"\n    {l}" for l in lines)
            text = text.rstrip("\n") + f"\n\n{OUTPUT_MARK}\noutput {kdl_quote(o['name'])} {{{body}\n}}\n"
        else:
            text = set_block_lines(text, block, wanted)
    return text


def app_output_config_text(text: str, name: str) -> str:
    # Put the default before more specific user and Flamenco window rules.
    marker = "// Flamenco: default display for new windows"
    text = re.sub(r"(?m)^" + re.escape(marker) + r'\nwindow-rule \{ open-on-output "(?:[^"\\\n]|\\.)*"; \}\n?', "", text)
    if not name:
        return text
    return f"{marker}\nwindow-rule {{ open-on-output {kdl_quote(name)}; }}\n" + text


ICC_PROBES = {
    "icc": 'icc-profile "auto"',
    "icc-intent": 'icc-intent "perceptual"',
    "hdr-icc": 'hdr mode="auto" { icc-profile "/tmp/profile.icc"; }',
}
ICC_INTENTS = ("relative-colorimetric", "absolute-colorimetric", "perceptual", "saturation")


def display_icc_supported(option="icc"):
    return niri_accepts('output "DP-1" { ' + ICC_PROBES[option] + '; }')


def niri_accepts(snippet):
    # Probe the installed parser, since Biri and upstream use the same binary name.
    if not shutil.which("niri"):
        return False
    try:
        result = subprocess.run(["niri", "validate", "-c", "/dev/stdin"],
                                input=snippet + "\n",
                                text=True, capture_output=True, timeout=3)
        return result.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def hdr_child_block(text, block):
    node = output_hdr_node(text, block)
    if node:
        a, b = node
        pos = kdl_mask(text[a:b]).find("{")
        if pos >= 0:
            return a, a + pos, b - 1


def kdl_setting_node(text, block, key):
    if block:
        start = block[1] + 1
        body = text[start:block[2]]
        for a, b in kdl_top_nodes(kdl_mask(body).replace(";", "\n"), key):
            return start + a, start + b


def setting_line(text, block, key):
    node = kdl_setting_node(text, block, key)
    return text[slice(*node)].strip() if node else ""


def set_setting(text, block, key, line):
    """Edit one direct KDL child, including in semicolon-separated blocks."""
    node = kdl_setting_node(text, block, key)
    if node:
        a, b = node
        old = text[a:b]
        indent = old[:len(old) - len(old.lstrip())]
        comment = old.find("//")
        if comment >= 0:
            suffix = old[comment:]
            return text[:a] + indent + (line + " " if line else "") + suffix + text[b:]
        if line:
            return text[:a] + indent + line + text[b:]
        if text[b:b + 1] in (";", "\n"):
            b += 1
        return text[:a] + text[b:]
    if not line:
        return text
    pos = block[1] + 1
    return text[:pos] + "\n" + block_indent(text, block) + line + ("" if text[pos:pos+1] == "\n" else "\n") + text[pos:]


def output_icc_profile(text, block, key="icc-profile"):
    node = kdl_setting_node(text, block, key)
    if node:
        return kdl_string_arg(text[slice(*node)])
    return "relative-colorimetric" if key == "icc-intent" else "off"


def output_icc_text(text, name, profile, option="icc"):
    block = kdl_block(text, "output", name)
    key = "icc-intent" if option == "icc-intent" else "icc-profile"
    if option == "hdr-icc":
        hdr = output_hdr_node(text, block)
        if not hdr:
            die("Enable HDR before selecting an HDR profile.")
        block = hdr_child_block(text, block)
        if not block:
            if profile == "off":
                return text
            pos = hdr[0] + len(text[slice(*hdr)].split("//", 1)[0].rstrip())
            return text[:pos] + " { icc-profile " + kdl_quote(profile) + "; }" + text[pos:]
    node = kdl_setting_node(text, block, key)
    if node:
        a, b = node
        old = text[a:b]
        value = re.search(r'"(?:[^"\\]|\\.)*"', old)
        if not value:
            die("Cannot edit the existing ICC profile entry.")
        if profile == "off":
            if text[b:b+1] == ";":
                return text[:a] + text[b+1:]
            comment = old[value.end():]
            if comment.strip():
                return text[:a] + old[:old.index(key)] + comment.lstrip() + text[b:]
            return text[:a] + text[b + int(text[b:b+1] == "\n"):]
        return text[:a + value.start()] + kdl_quote(profile) + text[a + value.end():]
    if profile == "off":
        return text
    line = key + " " + kdl_quote(profile)
    if not block:
        return text.rstrip() + f'\n\noutput {kdl_quote(name)} {{\n    {line}\n}}\n'
    pos = block[1] + 1
    return text[:pos] + "\n" + block_indent(text, block) + line + "\n" + text[pos:]


def output_hdr_node(text, block):
    if block:
        start = block[1] + 1
        body = text[start:block[2]]
        # Treat inline KDL node separators as line breaks without changing offsets.
        nodes = kdl_mask(body).replace(";", "\n")
        for a, b in kdl_top_nodes(nodes, "hdr"):
            return start + a, start + b
    return None


def output_hdr_mode(text, block):
    node = output_hdr_node(text, block)
    if not node:
        return "off"
    header = text[node[0]:node[1]].split("{", 1)[0]
    return "on" if re.search(r'\bmode\s*=\s*"on"', header) else "auto"


def hdr_white_match(node):
    return re.search(r"\breference-luminance\s+(\d+(?:\.\d+)?)", kdl_mask(node))


def output_hdr_white(text, block):
    node = output_hdr_node(text, block)
    match = hdr_white_match(text[slice(*node)]) if node else None
    return float(match[1]) if match else 203


def output_hdr_text(text, name, mode, white=None):
    if white is not None:
        if mode == "off" or type(white) is not int or not 1 <= white <= 10000:
            raise ValueError("Invalid SDR reference luminance")
        text = output_hdr_text(text, name, mode)
        a, b = output_hdr_node(text, kdl_block(text, "output", name))
        old = text[a:b]
        match = hdr_white_match(old)
        if match:
            return text[:a + match.start(1)] + str(white) + text[a + match.end(1):]
        pos = kdl_mask(old).find("{")
        if pos >= 0:
            return text[:a + pos + 1] + f" reference-luminance {white}; " + text[a + pos + 1:]
        pos = a + len(old.split("//", 1)[0].rstrip().rstrip(";").rstrip())
        return text[:pos] + f" {{ reference-luminance {white}; }}" + text[pos:]

    if mode not in ("off", "auto", "on"):
        raise ValueError("Invalid HDR mode")
    block = kdl_block(text, "output", name)
    if output_hdr_mode(text, block) == mode:
        return text
    node = output_hdr_node(text, block)
    if node:
        a, b = node
        if mode == "off":
            return text[:a] + text[b:]
        old = text[a:b]
        updated, count = re.subn(r'\bmode\s*=\s*"(?:auto|on)"', f'mode="{mode}"', old, count=1)
        if not count:
            updated = old.replace("hdr", f'hdr mode="{mode}"', 1)
        return text[:a] + updated + text[b:]
    line = f'hdr mode="{mode}"'
    if not block:
        return text.rstrip() + f'\n\noutput {kdl_quote(name)} {{\n    {line}\n}}\n'
    pos = block[1] + 1
    return text[:pos] + "\n" + block_indent(text, block) + line + "\n" + text[pos:]


def leased_outputs(text):
    return {kdl_string_arg(text[a:b]) for a, b in kdl_blocks(text, "output")
            if setting_line(text[a:b], kdl_block(text[a:b], "output"), "drm-lease")}


def lease_config_text(text, name, enabled):
    block = kdl_block(text, "output", name)
    if enabled and not block:
        return text.rstrip() + f'\n\noutput {kdl_quote(name)} {{\n    drm-lease\n}}\n'
    return set_setting(text, block, "drm-lease", "drm-lease" if enabled else None)


def display_save(spec: list[dict], primary: str = "", *, app_output: str | None = None, hdr=None, icc=None, lease=None) -> int:
    if not NIRI_CONFIG.is_file():
        die(f"{NIRI_CONFIG} not found")
    text = NIRI_CONFIG.read_text()
    backup = BACKUP_DIR / "niri-config.before-displays.kdl"
    if not backup.exists():
        backup.parent.mkdir(parents=True, exist_ok=True)
        backup.write_text(text)
    if lease is not None:
        new = lease_config_text(text, *lease)
    elif icc is not None:
        new = output_icc_text(text, *icc)
    elif hdr is not None:
        new = output_hdr_text(text, *hdr)
    elif app_output is not None:
        new = app_output_config_text(text, app_output)
    else:
        new = primary_config_text(text, primary) if primary else display_config_text(text, spec)
    if new == text:
        print("displays: config already up to date")
        return 0
    tmp = niri_tmp()
    tmp.write_text(new)
    if not niri_validate(tmp):
        r = subprocess.run(["niri", "validate", "-c", str(tmp)], capture_output=True, text=True)
        tmp.unlink()
        msg = (r.stderr or r.stdout).strip().splitlines()
        die("niri rejected the display settings: " + (msg[-1] if msg else "invalid config") + " (config.kdl left untouched)")
    niri_commit(tmp)
    print(f"displays: saved to {NIRI_CONFIG} (first-time backup: {backup})")
    return 0


# ── never leave every screen off ──
# A laptop screen switched off in the config stays off at the next login even
# when the external monitor isn't plugged in, which leaves a black session.
# `fallback` (run by the shell at start and whenever screens come or go)
# switches the internal display back on for this session, and off again once
# another display is connected, so the saved layout is left alone.

FALLBACK_STATE = STATE_DIR / "display-fallback.json"
INTERNAL_PREFIXES = ("eDP", "LVDS", "DSI")


def is_internal(name: str) -> bool:
    return name.startswith(INTERNAL_PREFIXES)


def display_power(name: str, on: bool, hypr: bool) -> bool:
    if wm := wm_backend():
        try:
            wm.apply_outputs([{"name": name, "enabled": on}])
            return True
        except WMError:
            return False
    if hypr:
        line = f"{name}, preferred, auto, auto" if on else f"{name}, disable"
        r = subprocess.run(["hyprctl", "keyword", "monitor", line], capture_output=True, text=True)
        return r.returncode == 0 and "error" not in r.stdout.lower()
    r = subprocess.run(["niri", "msg", "output", name, "on" if on else "off"], capture_output=True, text=True)
    return r.returncode == 0


def display_create_virtual() -> int:
    if compositor() != "hyprland":
        die("creating virtual displays is currently supported on Hyprland only")
    used = {o["name"] for o in hypr_display_list()}
    number = 1
    while f"HEADLESS-FLAMENCO-{number}" in used:
        number += 1
    name = f"HEADLESS-FLAMENCO-{number}"

    created = subprocess.run(["hyprctl", "output", "create", "headless", name], capture_output=True, text=True)
    create_message = created.stderr.strip() or created.stdout.strip()
    if created.returncode != 0 or "error" in (created.stdout + created.stderr).lower():
        die("could not create virtual display: " + (create_message or "hyprctl failed"))

    enabled = subprocess.run(["hyprctl", "keyword", "monitor", f"{name},preferred,auto,1"], capture_output=True, text=True)
    enable_message = enabled.stderr.strip() or enabled.stdout.strip()
    if enabled.returncode != 0 or "error" in (enabled.stdout + enabled.stderr).lower():
        die(f"created {name}, but could not enable it: " + (enable_message or "hyprctl failed"))

    print(f"displays: created and enabled {name}")
    return 0


def display_fallback(quiet: bool = False) -> int:
    hypr = compositor() == "hyprland"
    try:
        wm = wm_backend()
        outs = wm.outputs() if wm else hypr_display_list() if hypr else display_list()
    except (SystemExit, WMError):
        return 1        # compositor not reachable
    # Hyprland adds a headless FALLBACK output when nothing is on; it doesn't count
    outs = [o for o in outs if o["name"] != "FALLBACK" and not o["name"].startswith("HEADLESS")]
    try:
        state = json.loads(FALLBACK_STATE.read_text())
    except Exception:
        state = {}
    on = [o for o in outs if o["enabled"]]
    say = (lambda m: None) if quiet else print
    if not on and outs:
        pick = next((o for o in outs if is_internal(o["name"])), outs[0])
        if display_power(pick["name"], True, hypr):
            FALLBACK_STATE.parent.mkdir(parents=True, exist_ok=True)
            FALLBACK_STATE.write_text(json.dumps({"name": pick["name"]}))
            say(f"displays: no screen was on, switched {pick['name']} on")
            return 0
        print(f"flamenco: could not switch {pick['name']} on", file=sys.stderr)
        return 1
    name = state.get("name")
    if name and any(o["enabled"] and o["name"] != name for o in outs):
        # another display is back: return to the saved layout (that screen off)
        if any(o["name"] == name and o["enabled"] for o in outs):
            display_power(name, False, hypr)
            say(f"displays: another screen is connected, switched {name} back off")
        FALLBACK_STATE.unlink(missing_ok=True)
    elif name and not any(o["name"] == name for o in outs):
        FALLBACK_STATE.unlink(missing_ok=True)
    return 0


def fallback_enabled() -> bool:
    try:
        return json.loads((CONFIG_DIR / "settings.json").read_text()).get("displays", {}).get("fallback", True) is not False
    except Exception:
        return True


def hdr_icc_signal(f):
    # ICC tag table follows the 128-byte header. Match Biri's PQ signal checks.
    import struct
    f.seek(128)
    count = int.from_bytes(f.read(4), "big")
    if count > 4096:
        return False
    for _ in range(count):
        entry = f.read(12)
        if len(entry) != 12:
            return False
        tag, offset, size = struct.unpack(">4sII", entry)
        if tag == b"cicp" and size >= 12:
            f.seek(offset)
            signal = f.read(12)
            return signal[:4] == b"cicp" and signal[9:] == bytes([16, 0, 1])
    return False


def check_icc_file(profile: str, hdr: bool = False):
    path = Path(profile).expanduser()
    if not path.is_absolute() or not path.is_file() or any(ord(c) < 32 for c in profile):
        die("Select an existing ICC profile.")
    try:
        with path.open("rb") as f:
            header = f.read(128)
            if hdr and not hdr_icc_signal(f):
                die("HDR requires a full-range RGB PQ profile with a cICP tag.")
    except OSError as e:
        die(str(e))
    if header[36:40] != b"acsp" or header[12:20] != b"mntrRGB ":
        die("Select an RGB ICC profile.")


def cmd_display(args: list[str]) -> int:
    wm = wm_backend() if "--from" not in args and args[:1] != ["commands"] else None
    if wm:
        return wm_guard(lambda: wm_display(wm, args))
    sub = args[0] if args else "list"
    hypr = compositor() == "hyprland" and "--from" not in args
    niri = compositor() == "niri" and "--from" not in args
    if sub == "drm-lease":
        if not niri or len(args) != 3 or args[2] not in ("on", "off"):
            die("usage: flamenco display drm-lease OUTPUT on|off")
        if not niri_accepts('output "DP-1" { drm-lease; }'):
            die("This compositor does not support DRM leasing.")
        name, enabled = args[1], args[2] == "on"
        if enabled:
            outputs = display_list()
            leased = leased_outputs(NIRI_CONFIG.read_text())
            if not any(o["name"] == name and o["physical"] for o in outputs):
                die("Select a physical output.")
            if not any(o["enabled"] and o["name"] != name and o["name"] not in leased for o in outputs):
                die("Keep at least one other display enabled.")
        return display_save([], lease=(name, enabled))
    if sub in ICC_PROBES:
        if not niri or not display_icc_supported(sub):
            die(f"This compositor does not support {sub}. Use an ICC-capable Biri build.")
        if len(args) != 3:
            die(f"Usage: flamenco display {sub} OUTPUT VALUE")
        name, profile = args[1:]
        output = next((o for o in display_list() if o["name"] == name and o["physical"]), None)
        if not output:
            die("Select a connected physical output.")
        if sub == "icc-intent":
            if profile not in ICC_INTENTS:
                die("Invalid ICC rendering intent.")
            return display_save([], icc=(name, profile, sub))
        if sub == "hdr-icc":
            if not output["hdrSupported"]:
                die("This output does not report HDR support.")
            if profile == "auto":
                die("HDR requires an explicit PQ profile.")
        if profile not in ("off", "auto"):
            check_icc_file(profile, sub == "hdr-icc")
        return display_save([], icc=(name, profile, sub))
    if sub == "hdr":
        if not niri or len(args) not in (3, 4) or args[2] not in ("off", "auto", "on"):
            die("usage: flamenco display hdr OUTPUT off|auto|on [NITS]")
        if NIRI_CONFIG == BIRI_CONFIG:
            die("Use Biri profile settings for HDR.")
        if not any(o["name"] == args[1] and o["hdrSupported"] for o in display_list()):
            die("This output does not report HDR support.")
        white = int(args[3]) if len(args) == 4 and re.fullmatch(r"[0-9]{1,5}", args[3]) else None
        if len(args) == 4 and (args[2] == "off" or not white or white > 10000):
            die("Invalid SDR reference luminance")
        return display_save([], hdr=(args[1], args[2], white))
    if sub == "app-output":
        if not niri or len(args) != 2:
            die("usage on niri: flamenco display app-output OUTPUT|--default")
        name = args[1]
        if name == "--default":
            return display_save([], app_output="")
        if not any(o["name"] == name and o["enabled"] for o in display_list()):
            die("Choose a connected, enabled display.")
        return display_save([], app_output=name)
    if sub == "primary":
        if len(args) != 2:
            die("usage: flamenco display primary OUTPUT")
        name = args[1]
        outputs = hypr_display_list() if hypr else display_list()
        if not any(o["name"] == name and o["enabled"] for o in outputs):
            die("Choose a connected, enabled display.")
        if niri:
            return display_save([], primary=name)
        return 0
    if sub == "fallback":
        return display_fallback("--quiet" in args)
    if sub == "create-virtual":
        return display_create_virtual()
    if sub == "virtual-support":
        supported = hypr or (niri and niri_virtual_supported())
        print(json.dumps({"supported": supported, "compositor": "hyprland" if hypr else "niri" if niri else "unknown"}))
        return 0
    if sub == "virtual-create":
        if "--json" not in args or args.index("--json") + 1 >= len(args):
            die("usage: flamenco display virtual-create --json {name,width,height,refresh}")
        spec = json.loads(args[args.index("--json") + 1])
        if not isinstance(spec, dict):
            die("virtual display settings must be a JSON object")
        if hypr:
            return hypr_virtual_create(spec)
        if niri:
            return niri_virtual_create(spec)
        die("virtual displays are unavailable for this compositor")
    if sub == "virtual-remove":
        if len(args) != 2:
            die("usage: flamenco display virtual-remove NAME")
        if hypr:
            return hypr_virtual_remove(args[1])
        if niri:
            return niri_virtual_remove(args[1])
        die("virtual displays are unavailable for this compositor")
    if sub == "list":
        raw = Path(args[args.index("--from") + 1]).read_text() if "--from" in args else None
        outs = hypr_display_list() if hypr else display_list(raw)
        if raw is None:
            primary = ""
            if niri and NIRI_CONFIG.is_file():
                config = NIRI_CONFIG.read_text()
                can_lease = niri_accepts('output "DP-1" { drm-lease; }')
                leased = leased_outputs(config) if can_lease else set()
                # Leased connectors may disappear from the compositor's output list.
                for name in sorted(leased - {o["name"] for o in outs}):
                    outs.extend(display_list(json.dumps([{"name": name}])))
                supported = {key for key in ICC_PROBES if display_icc_supported(key)}
                for out in outs:
                    block = kdl_block(config, "output", out["name"])
                    if can_lease and (out["physical"] or out["name"] in leased):
                        out["drmLease"] = out["name"] in leased
                    if out["maxBpc"] is not None:
                        out["liveBpc"] = out["maxBpc"]
                        out["maxBpc"] = int(kdl_num_arg(setting_line(config, block, "max-bpc"), 0))
                    if out.get("physical"):
                        if "icc" in supported:
                            out["iccProfile"] = output_icc_profile(config, block)
                        if "icc-intent" in supported:
                            out["iccIntent"] = output_icc_profile(config, block, "icc-intent")
                        if "hdr-icc" in supported:
                            out["hdrIccProfile"] = output_icc_profile(config, hdr_child_block(config, block))
                            out["hdrConfigured"] = output_hdr_node(config, block) is not None
                    if out.get("hdrSupported") and NIRI_CONFIG != BIRI_CONFIG:
                        out["hdrMode"] = output_hdr_mode(config, block)
                        out["referenceLuminance"] = output_hdr_white(config, block)
                    if not primary and block and block_line_values(config, block, ["focus-at-startup"]):
                        primary = out["name"]
            if not primary and os.environ.get("DISPLAY") and shutil.which("xrandr"):
                primary = next((line.split()[0] for line in run_out(["xrandr", "--query"]).splitlines()
                                if " connected primary " in line), "")
            for out in outs:
                out["hdrPq"] = display_hdr_capability(out["name"])
                out["primary"] = out["name"] == primary
        if "--json" in args:
            print(json.dumps(outs))
        else:
            for o in outs:
                state = f"{fmt_mode(o['current'])} scale {fmt_scale(o['scale'])} {o['transform']} at {o['x']},{o['y']}" if o["enabled"] else "off"
                print(f"{o['name']:<10} {(o['make'] + ' ' + o['model']).strip():<30} {state}")
        return 0
    if "--json" not in args or args.index("--json") + 1 >= len(args):
        die(f"usage: flamenco display {sub} --json SPEC")
    spec = json.loads(args[args.index("--json") + 1])
    if sub == "save":
        FALLBACK_STATE.unlink(missing_ok=True)   # a layout chosen by hand wins
    if hypr and hypr_lua() and sub in ("apply", "save"):
        return lua_display_write(spec)   # reload applies it; revert rewrites the previous layout
    if sub == "apply":
        return hypr_display_apply(spec) if hypr else display_apply(spec)
    if sub == "save":
        return hypr_display_save(spec) if hypr else display_save(spec)
    if sub == "commands":   # dry run, for debugging
        for c in display_commands(spec):
            print(" ".join(c))
        return 0
    die("usage: flamenco display list | apply --json SPEC | save --json SPEC | create-virtual | virtual-create --json SPEC | virtual-remove NAME | fallback")


# ─────────────────────────────── niri config ─────────────────────────────────

TERMINALS = ["vesper", "kitty", "foot", "alacritty", "ghostty", "wezterm", "konsole", "kgx", "ptyxis", "gnome-terminal", "xfce4-terminal", "xterm"]

DEFAULT_INPUT = """input {
    keyboard {
        xkb {
            // layout "us"
        }
        numlock
    }
    touchpad {
        tap
        natural-scroll
    }
}"""


def niri_template() -> Path:
    here = Path(__file__).resolve().parent
    for c in (here.parent / "data/niri/config.kdl",
              shell_dir().parent / "niri/config.kdl",
              Path("/usr/share/flamenco-shell/niri/config.kdl")):
        if c.is_file():
            return c
    die("niri config template not found")


def pick_terminal() -> str:
    try:
        configured = json.loads((CONFIG_DIR / "settings.json").read_text()).get("general", {}).get("terminal", "")
    except Exception:
        configured = ""
    for t in [configured] + TERMINALS:
        if t and shutil.which(t.split()[0]):
            return t
    return "kitty"


def build_niri_config(old: str) -> str:
    """Template + the machine-specific blocks of the previous config."""
    def carried(name):
        return [old[a:b] for a, b in kdl_blocks(old, name)]

    inputs = carried("input")
    outputs = carried("output")
    cursors = carried("cursor")
    term = pick_terminal().split()
    text = niri_startup_gaps(niri_template().read_text())
    text = text.replace("@@INPUT@@", ("// carried over\n" + inputs[0]) if inputs else DEFAULT_INPUT)
    text = text.replace("@@OUTPUTS@@", ("// carried over\n" + "\n\n".join(outputs)) if outputs else
                        "// Displays: configure in Settings → Displays (writes output blocks here)")
    text = text.replace("@@CURSOR@@", ("// carried over\n" + cursors[0]) if cursors else
                        "cursor {\n    xcursor-theme \"Adwaita\"\n    xcursor-size 24\n}")
    text = text.replace("@@TERMINAL@@", " ".join(kdl_quote(t) for t in term))
    # Flamenco's managed shortcuts: the ones saved in Settings, else the defaults
    try:
        saved = json.loads((CONFIG_DIR / "settings.json").read_text()).get("keyboard", {}).get("shortcuts") or None
    except Exception:
        saved = None
    try:
        text = apply_shortcuts(text, saved or DEFAULT_SHORTCUTS)
    except ValueError:
        text = apply_shortcuts(text, DEFAULT_SHORTCUTS)
    return text


# A separate opt-in profile. Keep settings in the same atomic write as their KDL.
BIRI_STATE = "// Flamenco Biri settings "
BIRI_SECTION = re.compile(r"(?ms)^ *// BEGIN Flamenco Biri\n.*?^ *// END Flamenco Biri\n")
BIRI_FILTERS = {
    "gray": "s.rgb=vec3(dot(s.rgb,vec3(0.299,0.587,0.114)));",
    "warm": "s.rgb*=vec3(1.0,0.92,0.8);",
    "crt": "s.rgb*=0.9+0.1*cos(gl_FragCoord.y*3.14159);",
    "vignette": "s.rgb*=1.0-0.6*dot(c.xy-0.5,c.xy-0.5);",
    "grain": "s.rgb+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-0.5)*0.06*s.a;",
}


def biri_filter(name):
    if name not in BIRI_FILTERS:
        raise ValueError("Unknown effect")
    return 'source "vec4 global_color(vec3 c){vec4 s=tex2D_screen(c.xy);' + BIRI_FILTERS[name] + 'return s;}"'


def biri_name(value):
    if not isinstance(value, str) or not value.strip() or not value.isprintable() or len(value) > 256:
        raise ValueError("Enter a printable name")
    return kdl_quote(value)


def biri_ring(p):
    color = p.get("accent", "#ff5d73")
    if not re.fullmatch("#[0-9a-fA-F]{6}", color):
        raise ValueError("Expected an RGB accent")
    rgb = ",".join(f"{int(color[i:i+2],16)/255:.5f}" for i in (1, 3, 5))
    speed = max(1, min(8, int(p.get("speed", 2))))
    saturation = max(0, min(100, int(p.get("saturation", 85)))) / 100
    paint = (f"mix(vec3(1.0),0.5+0.5*cos(t+coords.x*0.008+vec3(0.,2.094,4.189)),{saturation:.2f})"
             if p["ring"] == "rainbow" else f"vec3({rgb})*(0.8+0.2*sin(t))")
    return ("vec4 ring_color(vec2 coords){float d=ring_distance(coords);float a=0.5/niri_scale;"
            f"float t=niri_time*{speed}.0;return vec4({paint},smoothstep(-a,a,d)*"
            "(1.0-smoothstep(ring_width-a,ring_width+a,d)));}")


def biri_render(text, p, ring_path):
    def section(body):
        return "// BEGIN Flamenco Biri\n" + body + "\n// END Flamenco Biri\n"

    previous = text
    text = BIRI_SECTION.sub("", text)
    for name, spec in p.get("outputs", {}).items():
        header = "output " + biri_name(name)
        block = kdl_block(text, "output", name)
        if not block:
            text += f'\n{header} {{\n}}\n'
            block = kdl_block(text, "output", name)
        axis = spec.get("axis", "horizontal")
        if axis == "auto":
            axis = "vertical" if spec.get("portrait") else "horizontal"
        if axis not in ("vertical", "horizontal"):
            raise ValueError("Invalid axis")
        body = f'    layout {{ main-axis "{axis}"; }}'
        hdr = spec.get("hdr", "off")
        if hdr not in ("off", "auto", "on"):
            raise ValueError("Invalid HDR mode")
        if hdr != "off":
            white = spec.get("referenceLuminance", 203)
            if type(white) is not int or not 1 <= white <= 10000:
                raise ValueError("Invalid SDR reference luminance")
            old = kdl_block(previous, "output", name)
            profile = output_icc_profile(previous, hdr_child_block(previous, old))
            calibration = "" if profile == "off" else f" icc-profile {kdl_quote(profile)};"
            body += f'\n    hdr mode="{hdr}" {{ reference-luminance {white};{calibration} }}'
        if spec.get("isolated"):
            body += "\n    isolated"
        end = block[2]
        text = text[:end].rstrip() + "\n" + section(body) + text[end:]
    keyboards = []
    for device, spec in p.get("keyboards", {}).items():
        xkb = " ".join(k + " " + biri_name(spec[k]) + ";" for k in ("layout", "variant", "options") if spec.get(k))
        keyboards.append(f"    keyboard {biri_name(device)} {{ xkb {{ {xkb} }}; }}")
    if keyboards:
        end = kdl_block(text, "input")[2]
        text = text[:end].rstrip() + "\n" + section("\n".join(keyboards)) + text[end:]

    lines = [BIRI_STATE + json.dumps(p, sort_keys=True), "overview {"]
    zoom = [float(z) for z in p.get("zoom", "0.5 0.35 0.22").split()]
    if not 1 <= len(zoom) <= 12 or not all(0 < z <= 1 for z in zoom) or sorted(set(zoom), reverse=True) != zoom:
        raise ValueError("Use descending zoom levels between 0 and 1")
    lines.append("    zoom-presets " + " ".join(map(str, zoom)))
    if p.get("carousel"):
        lines.append("    consolidated-carousel {}")
    lines.append("}")
    duration = int(p.get("duration", 0))
    if duration:
        if not 50 <= duration <= 2000:
            raise ValueError("Invalid overview animation duration")
        lines.append(f"animations {{ overview-zoom {{ duration-ms {duration}; curve \"ease-out-cubic\"; }}; }}")
    bindings = []
    if p.get("wheel"):
        bindings += ["    Mod+Alt+WheelScrollUp { overview-zoom-in; }",
                     "    Mod+Alt+WheelScrollDown { overview-zoom-out; }"]
    if p.get("pads"):
        bindings.append(f'    Mod+Alt+S {{ toggle-workspace-visibility {biri_name(p["pads"][0])} focus=true; }}')
    if bindings:
        end = kdl_block(text, "binds")[2]
        text = text[:end].rstrip() + "\n" + section("\n".join(bindings)) + text[end:]
    for name in p.get("pads", []):
        if not re.fullmatch(r"[A-Za-z_][\w -]{0,48}", name):
            raise ValueError("Scratchpad names must begin with a letter or underscore")
        lines.append(f"workspace {biri_name(name)} {{ hidden true; }}")
    effects = not p.get("paused")
    if effects and p.get("filter"):
        lines.append("global-shader { enable; " + biri_filter(p["filter"]) + "; }")
    if effects and p.get("ring"):
        width = max(1, min(16, int(p.get("width", 3))))
        lines.append(f"window-rule {{ focus-ring {{ on; width {width}; shader {{ path {biri_name(str(ring_path))}; }}; }}; }}")
    for app, rule in p.get("apps", {}).items():
        pattern = re.sub(r'([.\\+*?\[\](){}^$|])', r'\\\1', app)
        lines.append("window-rule {\n    match app-id=" + biri_name("^" + pattern + "$"))
        if rule.get("above"):
            lines.append("    float-above-fullscreen true")
        if rule.get("pad") in p.get("pads", []):
            lines.append("    open-on-workspace " + biri_name(rule["pad"]))
        if effects and rule.get("filter"):
            lines.append("    shader { " + biri_filter(rule["filter"]) + "; }")
        lines.append("}")
    return text.rstrip() + "\n\n" + section("\n".join(lines))


def biri_run(*args):
    return subprocess.run(["niri", *args], capture_output=True, text=True, timeout=6, check=True).stdout


def ordinary_workspaces(text):
    sections = list(BIRI_SECTION.finditer(text))
    return [(a, b) for a, b in kdl_top_nodes(text, "workspace")
            if not any(m.start() <= a < m.end() for m in sections)]


def cmd_biri(args):
    import hashlib
    import tempfile
    op = args[0] if args else "status"
    try:
        help_text = biri_run("msg", "action", "--help")
        if not all(x in help_text for x in ("toggle-window-sticky", "overview-zoom-cycle", "toggle-workspace-visibility")):
            raise ValueError("Requires Biri with sticky windows, overview zoom and hidden workspaces")
        path = BIRI_CONFIG
        if op == "session":
            if not path.is_file():
                cmd_biri(["init"])
            if path.is_symlink() or not any(line.startswith(BIRI_STATE) for line in path.read_text().splitlines()):
                raise ValueError(f"{path} is not a Flamenco Biri profile")
            biri_run("validate", "-c", str(path))
            os.execvp("niri", ["niri", "--session", "-c", str(path)])
        if op == "init":
            if path.exists() or path.is_symlink():
                raise ValueError(f"Refusing to overwrite {path}")
            path.parent.mkdir(parents=True, exist_ok=True)
            base = re.sub(r"// niri configuration for Flamenco Shell.*?previous config\.",
                          "// Dedicated Flamenco Biri profile. Edit outside marked sections.",
                          build_niri_config(""), count=1, flags=re.S)
            base = base.replace("environment {", 'environment {\n    FLAMENCO_BIRI_PROFILE "1"', 1)
            p = {"pads": ["Scratch"], "carousel": True}
        else:
            if op not in ("status", "set"):
                raise ValueError("Use flamenco biri init|session|status|set")
            spaces = json.loads(biri_run("msg", "--json", "workspaces-with-hidden"))
            active = os.getenv("FLAMENCO_BIRI_PROFILE") == "1" and path.is_file()
            base = path.read_text() if active else ""
            state = next((line[len(BIRI_STATE):] for line in base.splitlines() if line.startswith(BIRI_STATE)), "")
            p = json.loads(state) if state else {}
            if op == "status":
                print(json.dumps(dict(profile=bool(state), settings=p, spaces=spaces,
                                      version=biri_run("msg", "version").strip(),
                                      floating="toggle-floating-windows" in help_text, dwt="toggle-dwt" in help_text)))
                return 0
            if not state or len(args) != 2 or path.is_symlink():
                raise ValueError("Start the dedicated Flamenco Biri session first")
            p.update(json.loads(args[1]))
            for rule in p.get("apps", {}).values():
                if rule.get("pad") not in p.get("pads", []):
                    rule.pop("pad", None)
        shader = biri_ring(p) if p.get("ring") else ""
        ring = path.parent / ("ring-" + hashlib.sha256(shader.encode()).hexdigest()[:16] + ".frag")
        new = biri_render(base, p, ring)
        if shader and not ring.exists():
            with ring.open("x") as f:
                f.write(shader)
        with tempfile.NamedTemporaryFile(dir=path.parent, suffix=".kdl", mode="w", delete=False) as f:
            tmp = Path(f.name)
            f.write(new)
        try:
            biri_run("validate", "-c", str(tmp))
            if op == "init":
                os.link(tmp, path)
                print(path)
            else:
                if path.read_text() != base:
                    raise ValueError("Profile changed during validation. Try again.")
                tmp.replace(path)
                niri_reload()
        finally:
            tmp.unlink(missing_ok=True)
        return 0
    except subprocess.CalledProcessError as e:
        die(e.stderr.strip() or "Biri IPC unavailable")
    except (OSError, ValueError, TypeError, AttributeError, subprocess.TimeoutExpired) as e:
        die(str(e))


def cmd_niri_config(args: list[str]) -> int:
    old = NIRI_CONFIG.read_text() if NIRI_CONFIG.is_file() else ""
    new = build_niri_config(old)
    if "--print" in args:
        print(new, end="")
        return 0
    if "--snippet" in args:
        print(NIRI_SNIPPET)
        return 0

    NIRI_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    tmp = niri_tmp()
    tmp.write_text(new)
    if not niri_validate(tmp):
        r = subprocess.run(["niri", "validate", "-c", str(tmp)], capture_output=True, text=True)
        print(r.stderr or r.stdout, file=sys.stderr)
        tmp.unlink()
        die("niri rejected the generated config; your config.kdl was not changed")
    backup = None
    if old:
        import time
        backup = NIRI_CONFIG.with_name(f"config.kdl.bak-{time.strftime('%Y%m%d-%H%M%S')}")
        backup.write_text(old)
    niri_commit(tmp)
    print(f"wrote {NIRI_CONFIG}")
    if backup:
        print(f"previous config saved as {backup}")
    print(f"terminal: {pick_terminal()}  (Mod+T / Mod+Return)")
    if not shutil.which("niri"):
        print("note: `niri` isn't on PATH here, so the config wasn't validated")
    print("niri reloads the config automatically; log out and back in for environment changes.")
    return 0


# ─────────────────────────────── printers (CUPS) ─────────────────────────────

def run_out(cmd: list[str]) -> str:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return r.stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""


def parse_lpstat(printers_txt: str, default_txt: str, devices_txt: str, jobs_txt: str) -> dict:
    default = ""
    m = re.search(r"system default destination:\s*(\S+)", default_txt)
    if m:
        default = m.group(1)
    uris = {}
    for line in devices_txt.splitlines():
        m = re.match(r"device for (\S+):\s*(.+)", line.strip())
        if m:
            uris[m.group(1)] = m.group(2)
    printers = []
    for line in printers_txt.splitlines():
        m = re.match(r"printer (\S+) (.*)", line.strip())
        if not m:
            continue
        name, rest = m.groups()
        state = "disabled" if "disabled" in rest else "printing" if "now printing" in rest else "idle"
        printers.append({"name": name, "state": state, "default": name == default, "uri": uris.get(name, "")})
    jobs = []
    for line in jobs_txt.splitlines():
        f = line.split()
        if len(f) >= 3:
            jobs.append({"id": f[0], "printer": f[0].rsplit("-", 1)[0], "user": f[1], "size": int(f[2]) if f[2].isdigit() else 0,
                         "when": " ".join(f[3:])})
    return {"default": default, "printers": printers, "jobs": jobs}


def systemctl_state(unit: str) -> dict:
    active = run_out(["systemctl", "is-active", unit]).strip()
    enabled = run_out(["systemctl", "is-enabled", unit]).strip()
    return {"active": active == "active", "enabled": enabled in ("enabled", "enabled-runtime", "static"), "raw": f"{active}/{enabled}"}


def printers_state() -> dict:
    installed = bool(shutil.which("lpstat")) and (Path("/usr/lib/systemd/system/cups.service").exists() or bool(shutil.which("cupsd")))
    state = {"installed": installed, "service": {"active": False, "enabled": False}, "socket": {"active": False, "enabled": False},
             "default": "", "printers": [], "jobs": [],
             "configTool": next((t for t in ("system-config-printer", "print-manager") if shutil.which(t)), "")}
    if not installed:
        return state
    state["service"] = systemctl_state("cups.service")
    state["socket"] = systemctl_state("cups.socket")
    if state["service"]["active"] or state["socket"]["active"]:
        state.update(parse_lpstat(run_out(["lpstat", "-p"]), run_out(["lpstat", "-d"]),
                                  run_out(["lpstat", "-v"]), run_out(["lpstat", "-o"])))
    return state


def privileged(cmd: list[str]) -> int:
    """Run as root: sudo in a terminal, pkexec (polkit) otherwise."""
    if os.geteuid() == 0:
        return subprocess.run(cmd).returncode
    if sys.stdin.isatty() and shutil.which("sudo"):
        return subprocess.run(["sudo", *cmd]).returncode
    if shutil.which("pkexec"):
        return subprocess.run(["pkexec", *cmd]).returncode
    die("need root: run this from a terminal (sudo) or install a polkit agent")


def cmd_printers(args: list[str]) -> int:
    sub = args[0] if args else "list"
    if sub in ("list", "--json"):
        st = printers_state()
        if "--json" in args:
            print(json.dumps(st))
            return 0
        if not st["installed"]:
            print(f"CUPS is not installed ({install_hint('cups')})")
            return 1
        print(f"cups.service: {st['service'].get('raw', '')}   cups.socket: {st['socket'].get('raw', '')}")
        for pr in st["printers"]:
            print(f"  {'*' if pr['default'] else ' '} {pr['name']:<24} {pr['state']:<9} {pr['uri']}")
        for j in st["jobs"]:
            print(f"    job {j['id']} by {j['user']} ({j['size']} bytes)")
        return 0
    if sub == "default" and len(args) > 1:
        return subprocess.run(["lpoptions", "-d", args[1]], capture_output=True).returncode
    if sub == "test" and len(args) > 1:
        page = next((p for p in ("/usr/share/cups/data/testprint", "/usr/share/cups/data/default-testpage.pdf") if Path(p).exists()), None)
        if page:
            return subprocess.run(["lp", "-d", args[1], page]).returncode
        return subprocess.run(["lp", "-d", args[1]], input="Flamenco test page\n", text=True).returncode
    if sub == "cancel" and len(args) > 1:
        return subprocess.run(["cancel", "-a"] if args[1] == "all" else ["cancel", args[1]]).returncode
    if sub == "service" and len(args) > 1:
        action = args[1]
        if action not in ("start", "stop", "restart", "enable", "disable"):
            die("usage: flamenco printers service start|stop|restart|enable|disable")
        if action in ("enable", "disable"):
            return privileged(["systemctl", action, "--now", "cups.service", "cups.socket"])
        return privileged(["systemctl", action, "cups.service"])
    if sub == "add":
        st = printers_state()
        if st["configTool"]:
            subprocess.Popen([st["configTool"]], start_new_session=True)
        else:
            subprocess.Popen(["xdg-open", "http://localhost:631/admin"], start_new_session=True)
        return 0
    die("usage: flamenco printers [list|--json] | default NAME | test NAME | cancel ID|all | service ACTION | add")


# ─────────────────────────────── keyboard & shortcuts ────────────────────────
# Settings → Keyboard writes niri's `input { keyboard { … } }` and a managed
# section at the top of `binds { … }`.

BINDS_BEGIN = "// ── flamenco: shortcuts (edit in Flamenco Settings → Keyboard) ──"
BINDS_END = "// ── end of flamenco shortcuts ──"
REPLACED = "// flamenco: replaced by a Flamenco shortcut: "

# id -> (label, flamenco CLI args)
SHELL_FUNCTIONS = {
    "launcher": ("App launcher", ["launcher"]),
    "clipboard": ("Clipboard history", ["clipboard"]),
    "switcher-next": ("App switcher", ["switcher", "next"]),
    "switcher-prev": ("App switcher (back)", ["switcher", "prev"]),
    "control": ("Control center", ["control"]),
    "notifications": ("Notification center", ["notifications"]),
    "dashboard": ("Dashboard (clock)", ["calendar"]),
    "performance": ("Performance", ["performance"]),
    "wallpapers": ("Wallpaper picker", ["wallpapers"]),
    "assistant": ("AI assistant", ["assistant"]),
    "keys": ("Keyboard shortcuts cheat sheet", ["keys", "show"]),
    "notepad": ("Notepad", ["notepad"]),
    "color-picker": ("Pick a color on screen", ["pick-color"]),
    "emoji": ("Emoji picker", ["launcher", "openWith", ":"]),
    "record-screen": ("Record the screen (again to stop)", ["record", "toggle", "screen"]),
    "record-region": ("Record an area (again to stop)", ["record", "toggle", "region"]),
    "settings": ("Settings", ["settings"]),
    "power": ("Power menu", ["power"]),
    "lock": ("Lock the screen", ["lock"]),
    "volume-up": ("Volume up", ["volume", "up"]),
    "volume-down": ("Volume down", ["volume", "down"]),
    "volume-mute": ("Mute", ["volume", "mute"]),
    "mic-mute": ("Mute microphone", ["volume", "mic-mute"]),
    "brightness-up": ("Brightness up", ["brightness", "up"]),
    "brightness-down": ("Brightness down", ["brightness", "down"]),
    "kbd-brightness-up": ("Keyboard backlight up", ["brightness", "kbd", "up"]),
    "kbd-brightness-down": ("Keyboard backlight down", ["brightness", "kbd", "down"]),
    "kbd-brightness-toggle": ("Keyboard backlight on / off", ["brightness", "kbd", "toggle"]),
    "media-toggle": ("Play / pause", ["media", "toggle"]),
    "media-next": ("Next track", ["media", "next"]),
    "media-previous": ("Previous track", ["media", "previous"]),
    "wallpaper-random": ("Random wallpaper", ["wallpaper", "random"]),
    "wallpaper-next": ("Next wallpaper", ["wallpaper", "next"]),
    "theme-toggle": ("Toggle dark / light", ["theme", "toggle"]),
    "dnd": ("Toggle Do Not Disturb", ["ipc", "notifs", "toggleDnd"]),
    "airplane": ("Toggle airplane mode", ["ipc", "toggles", "airplane"]),
    "caffeine": ("Toggle caffeine", ["ipc", "toggles", "caffeine"]),
    "bar-toggle": ("Show / hide the bar", ["bar", "toggle"]),
    "window-mode": ("Switch tiling / floating windows", ["ipc", "windows", "toggleMode"]),
    "window-resize": ("Resize the window (resize panel)", ["ipc", "windows", "resize"]),
    "task-manager": ("Task manager", ["ipc", "tasks", "toggle"]),
    "night-light": ("Toggle night light", ["ipc", "toggles", "nightLight"]),
    "screenshot": ("Screenshot (select an area)", ["screenshot", "region"]),
    "screenshot-screen": ("Screenshot of the screen", ["screenshot", "screen"]),
    "screenshot-window": ("Screenshot of the window", ["screenshot", "window"]),
    "screenshot-text": ("Copy text from the screen", ["screenshot", "text"]),
    "restart-shell": ("Restart the shell", ["restart"]),
}

DEFAULT_SHORTCUTS = [
    {"key": "Mod+Space", "type": "flamenco", "value": "launcher", "title": "Launcher"},
    {"key": "Mod+D", "type": "flamenco", "value": "launcher", "title": "Launcher"},
    {"key": "Mod+F", "type": "niri", "value": "fullscreen-window", "title": "Toggle fullscreen"},
    {"key": "Mod+A", "type": "flamenco", "value": "control", "title": "Control center"},
    {"key": "Mod+N", "type": "flamenco", "value": "notifications", "title": "Notifications"},
    {"key": "Mod+Comma", "type": "flamenco", "value": "settings", "title": "Settings"},
    {"key": "Mod+W", "type": "flamenco", "value": "wallpapers", "title": "Wallpapers"},
    {"key": "Mod+Escape", "type": "flamenco", "value": "power", "title": "Power menu"},
    {"key": "Mod+L", "type": "flamenco", "value": "lock", "title": "Lock the screen"},
    {"key": "Super+Alt+L", "type": "flamenco", "value": "lock", "title": "Lock the screen"},
    {"key": "Mod+Ctrl+V", "type": "flamenco", "value": "clipboard", "title": "Clipboard history"},
    {"key": "Alt+Tab", "type": "flamenco", "value": "switcher-next", "title": "App switcher"},
    {"key": "Alt+Shift+Tab", "type": "flamenco", "value": "switcher-prev", "title": "App switcher (back)"},
]


DISABLED = "// disabled: "


def bind_line(sc: dict) -> str:
    key = sc["key"].strip()
    if not re.fullmatch(r"[A-Za-z0-9_+]+", key):
        raise ValueError(f"invalid key combination: {key!r}")
    t, v = sc.get("type"), str(sc.get("value", "")).strip()
    if t == "none":
        # claims the key (so a user binding on it is commented out) but binds nothing
        return DISABLED + key
    if t == "flamenco":
        if v not in SHELL_FUNCTIONS:
            raise ValueError(f"unknown Flamenco function: {v!r}")
        action = "spawn " + " ".join(kdl_quote(a) for a in ["flamenco", *SHELL_FUNCTIONS[v][1]])
    elif t == "app":
        if not v:
            raise ValueError(f"{key}: no app chosen")
        action = "spawn " + " ".join(kdl_quote(a) for a in ["flamenco", "launch", v])
    elif t == "command":
        if not v:
            raise ValueError(f"{key}: empty command")
        action = "spawn-sh " + kdl_quote(v)
    elif t == "niri":
        if not re.fullmatch(r"[a-z][a-z0-9-]*(\s+.*)?", v):
            raise ValueError(f"{key}: not a niri action: {v!r}")
        action = v
    else:
        raise ValueError(f"{key}: unknown shortcut type {t!r}")
    props = ""
    if sc.get("locked") and t != "niri":
        props += " allow-when-locked=true"
    if sc.get("title"):
        props += " hotkey-overlay-title=" + kdl_quote(sc["title"])
    return f"{key}{props} {{ {action}; }}"


def app_launch_command(app_id: str) -> str:
    return shlex.join(["flamenco", "launch", app_id])


def norm_key(k: str) -> str:
    """Key combos compare case-insensitively with modifiers in any order."""
    parts = k.strip().split("+")
    mods = sorted(p.lower() for p in parts[:-1])
    return "+".join(mods + [parts[-1].lower()])


def binds_region(text: str, block):
    """(start, end) of the managed region inside the binds block, or None."""
    _, o, c = block
    a = text.find(BINDS_BEGIN, o, c)
    if a < 0:
        return None
    b = text.find(BINDS_END, a, c)
    if b < 0:
        return None
    a = text.rfind("\n", 0, a) + 1                 # start of the marker line
    b = text.find("\n", b)
    return a, (b + 1 if b >= 0 else c)


def other_bind_keys(text: str) -> list[dict]:
    """Bindings in the binds block that Flamenco doesn't manage."""
    block = kdl_block(text, "binds")
    if not block:
        return []
    _, o, c = block
    region = binds_region(text, block)
    masked = kdl_mask(text)
    out = []
    for m in re.finditer(r"(?m)^[ \t]*([A-Za-z0-9_+]+)(?=[\s{])[^\n]*", masked[o + 1:c]):
        pos = o + 1 + m.start()
        if region and region[0] <= pos < region[1]:
            continue
        line = text[pos:o + 1 + m.end()].strip()
        out.append({"key": m.group(1), "line": line})
    return out


def kdl_unquote(v: str) -> str:
    return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t"}.get(m.group(1), m.group(1)), v)


def managed_shortcuts(text: str) -> list[dict] | None:
    """Parse our own region back into shortcut dicts (best effort)."""
    block = kdl_block(text, "binds")
    if not block:
        return None
    region = binds_region(text, block)
    if not region:
        return None
    fn_by_args = {tuple(v[1]): k for k, v in SHELL_FUNCTIONS.items()}
    out = []
    for line in text[region[0]:region[1]].splitlines():
        if line.strip().startswith(DISABLED):
            out.append({"key": line.strip()[len(DISABLED):].strip(), "type": "none", "value": "", "title": "", "locked": False})
            continue
        m = re.match(r'\s*([A-Za-z0-9_+]+)(.*?)\{\s*(.*?);?\s*\}\s*$', line)
        if not m:
            continue
        key, props, action = m.groups()
        title = re.search(r'hotkey-overlay-title="((?:[^"\\]|\\.)*)"', props)
        sc = {"key": key, "title": kdl_unquote(title.group(1)) if title else "", "locked": "allow-when-locked=true" in props}
        args = [kdl_unquote(a) for a in re.findall(r'"((?:[^"\\]|\\.)*)"', action)]
        if action.startswith("spawn-sh "):
            sc.update(type="command", value=args[0] if args else "")
        elif action.startswith("spawn ") and args[:2] == ["flamenco", "launch"]:
            sc.update(type="app", value=args[2] if len(args) > 2 else "")
        elif action.startswith("spawn ") and args[:1] == ["flamenco"] and tuple(args[1:]) in fn_by_args:
            sc.update(type="flamenco", value=fn_by_args[tuple(args[1:])])
        elif action.startswith("spawn "):
            sc.update(type="command", value=" ".join(args))
        else:
            sc.update(type="niri", value=action)
        out.append(sc)
    return out


def apply_shortcuts(text: str, shortcuts: list[dict]) -> str:
    lines = [bind_line(sc) for sc in shortcuts]
    keys = [norm_key(sc["key"]) for sc in shortcuts]
    dup = {k for k in keys if keys.count(k) > 1}
    if dup:
        raise ValueError("the same key is used twice: " + ", ".join(sorted(dup)))

    block = kdl_block(text, "binds")
    if block is None:
        text = text.rstrip("\n") + "\n\nbinds {\n}\n"
        block = kdl_block(text, "binds")
    pad = block_indent(text, block)

    # 1) restore lines we commented out earlier
    _, o, c = block
    inner = text[o + 1:c].replace(REPLACED, "")
    text = text[:o + 1] + inner + text[c:]
    block = kdl_block(text, "binds")

    # 2) drop the old managed region
    region = binds_region(text, block)
    if region:
        text = text[:region[0]] + text[region[1]:]
        block = kdl_block(text, "binds")

    # 3) comment out user bindings that collide with ours
    _, o, c = block
    masked = kdl_mask(text)
    edits = []
    for m in re.finditer(r"(?m)^([ \t]*)([A-Za-z0-9_+]+)(?=[\s{])", masked[o + 1:c]):
        if norm_key(m.group(2)) in keys:
            at = o + 1 + m.start() + len(m.group(1))
            edits.append(at)
    for at in sorted(edits, reverse=True):
        text = text[:at] + REPLACED + text[at:]
    block = kdl_block(text, "binds")

    # 4) write the region right after `binds {`
    _, o, _ = block
    body = "\n".join(pad + l for l in [BINDS_BEGIN, *lines, BINDS_END])
    return text[:o + 1] + "\n" + body + "\n" + text[o + 1:].lstrip("\n")


def kdl_child_block(text: str, parent, name: str):
    """A direct child block `name { … }` of `parent`, with absolute offsets."""
    _, o, c = parent
    rel = kdl_block(text[o + 1:c], name)
    if rel is None:
        return None
    return rel[0] + o + 1, rel[1] + o + 1, rel[2] + o + 1


def keyboard_settings(text: str) -> dict:
    out = {"layout": "", "variant": "", "options": "", "model": "", "repeatDelay": 600, "repeatRate": 25,
           "numlock": False, "trackLayout": "global"}
    inp = kdl_block(text, "input")
    kb = kdl_child_block(text, inp, "keyboard") if inp else None
    if not kb:
        return out
    vals = block_line_values(text, kb, ("repeat-delay", "repeat-rate", "numlock", "track-layout"))
    num = lambda k, d: int(re.search(r"\d+", vals[k][2]).group()) if k in vals and re.search(r"\d+", vals[k][2]) else d
    out["repeatDelay"] = num("repeat-delay", 600)
    out["repeatRate"] = num("repeat-rate", 25)
    out["numlock"] = "numlock" in vals
    if "track-layout" in vals:
        q = re.search(r'"([^"]*)"', vals["track-layout"][2])
        out["trackLayout"] = q.group(1) if q else "global"
    xkb = kdl_child_block(text, kb, "xkb")
    if xkb:
        xv = block_line_values(text, xkb, ("layout", "variant", "options", "model"))
        for k in ("layout", "variant", "options", "model"):
            if k in xv:
                q = re.search(r'"([^"]*)"', xv[k][2])
                out[k] = q.group(1) if q else ""
    return out


def apply_keyboard_input(text: str, kb: dict) -> str:
    if kdl_block(text, "input") is None:
        text = text.rstrip("\n") + "\n\ninput {\n}\n"
    inp = kdl_block(text, "input")
    if kdl_child_block(text, inp, "keyboard") is None:
        pad = block_indent(text, inp)
        text = text[:inp[1] + 1] + f"\n{pad}keyboard {{\n{pad}}}" + text[inp[1] + 1:]
    keyb = kdl_child_block(text, kdl_block(text, "input"), "keyboard")
    if kdl_child_block(text, keyb, "xkb") is None:
        pad = block_indent(text, keyb)
        text = text[:keyb[1] + 1] + f"\n{pad}xkb {{\n{pad}}}" + text[keyb[1] + 1:]
    keyb = kdl_child_block(text, kdl_block(text, "input"), "keyboard")
    xkb = kdl_child_block(text, keyb, "xkb")
    q = lambda k: f"{k} {kdl_quote(str(kb[k]))}" if str(kb.get(k, "")).strip() else None
    text = set_block_lines(text, xkb, {"layout": q("layout"), "variant": q("variant"), "options": q("options"), "model": q("model")})
    keyb = kdl_child_block(text, kdl_block(text, "input"), "keyboard")
    text = set_block_lines(text, keyb, {
        "repeat-delay": f"repeat-delay {int(kb.get('repeatDelay', 600))}",
        "repeat-rate": f"repeat-rate {int(kb.get('repeatRate', 25))}",
        "numlock": "numlock" if kb.get("numlock") else None,
        "track-layout": f"track-layout {kdl_quote(kb.get('trackLayout', 'global'))}" if kb.get("trackLayout", "global") != "global" else None,
    })
    return text


# ─────────────────────────────── mouse & touchpad ────────────────────────────
# niri: input { mouse { … } touchpad { … } }. Hyprland: written with the keyboard
# settings into flamenco-input.conf / flamenco/input.lua.

POINTER_DEFAULTS = {
    "mouseSpeed": 0.0, "mouseAccel": "adaptive", "mouseNatural": False, "mouseLeftHanded": False, "mouseScroll": 1.0,
    "touchSpeed": 0.0, "touchAccel": "adaptive", "touchNatural": True, "tap": True, "dwt": True,
    "touchScroll": 1.0, "touchPinch": 1.0, "tabletFocusedWindow": False, "disableWithMouse": False,
}
POINTER_ACCEL = ("adaptive", "flat")


def _num(v, lo, hi, d):
    try:
        return max(lo, min(hi, float(v)))
    except (TypeError, ValueError):
        return d


def pointer_norm(p: dict) -> dict:
    out = dict(POINTER_DEFAULTS)
    out.update({k: v for k, v in (p or {}).items() if k in POINTER_DEFAULTS})
    for k in ("mouseSpeed", "touchSpeed"):
        out[k] = round(_num(out[k], -1, 1, 0.0), 2)
    for k in ("mouseScroll", "touchScroll", "touchPinch"):
        out[k] = round(_num(out[k], 0.1, 5, 1.0), 2)
    for k in ("mouseAccel", "touchAccel"):
        out[k] = out[k] if out[k] in POINTER_ACCEL else "adaptive"
    return out


def pointer_settings(text: str) -> dict:
    """Read mouse/touchpad settings from niri's config (missing lines = libinput defaults)."""
    out = dict(POINTER_DEFAULTS, touchNatural=False, tap=False, dwt=False)
    inp = kdl_block(text, "input")
    keys = ("accel-speed", "accel-profile", "natural-scroll", "left-handed", "scroll-factor", "tap", "dwt",
            "disabled-on-external-mouse", "off")
    num = lambda v, d: float(m.group()) if (m := re.search(r"-?\d+(\.\d+)?", v)) else d
    prof = lambda v: (m.group(1) if (m := re.search(r'"([^"]*)"', v)) else "adaptive")
    for dev, pre in (("mouse", "mouse"), ("touchpad", "touch")):
        b = kdl_child_block(text, inp, dev) if inp else None
        vals = {key: (*node, text[slice(*node)]) for key in keys
                if (node := kdl_setting_node(text, b, key))}
        if "accel-speed" in vals:
            out[pre + "Speed"] = num(vals["accel-speed"][2], 0.0)
        if "accel-profile" in vals:
            out[pre + "Accel"] = prof(vals["accel-profile"][2])
        if "scroll-factor" in vals:
            out[pre + "Scroll"] = num(vals["scroll-factor"][2], 1.0)
        out[pre + "Natural"] = "natural-scroll" in vals
        if dev == "mouse":
            out["mouseLeftHanded"] = "left-handed" in vals
        else:
            out["tap"] = "tap" in vals
            out["dwt"] = "dwt" in vals
            out["disableWithMouse"] = "disabled-on-external-mouse" in vals
    out["touchPinch"] = kdl_num_arg(setting_line(text, kdl_resolve(text, ["input", "touchpad"]), "pinch-sensitivity"), 1.0)
    out["tabletFocusedWindow"] = bool(setting_line(text, kdl_resolve(text, ["input", "tablet"]), "map-to-focused-window"))
    return pointer_norm(out)


def apply_pointer_input(text: str, p: dict) -> str:
    p = pointer_norm(p)
    if kdl_block(text, "input") is None:
        text = text.rstrip("\n") + "\n\ninput {\n}\n"
    flag = lambda on, k: k if on else None
    for dev, pre in (("mouse", "mouse"), ("touchpad", "touch")):
        inp = kdl_block(text, "input")
        if kdl_child_block(text, inp, dev) is None:
            pad = block_indent(text, inp)
            text = text[:inp[1] + 1] + f"\n{pad}{dev} {{\n{pad}}}" + text[inp[1] + 1:]
        wanted = {
            "accel-speed": f"accel-speed {p[pre + 'Speed']:g}" if p[pre + "Speed"] else None,
            "accel-profile": f'accel-profile "{p[pre + "Accel"]}"' if p[pre + "Accel"] != "adaptive" else None,
            "scroll-factor": f"scroll-factor {p[pre + 'Scroll']:g}" if p[pre + "Scroll"] != 1 else None,
            "natural-scroll": flag(p[pre + "Natural"], "natural-scroll"),
        }
        if dev == "mouse":
            wanted["left-handed"] = flag(p["mouseLeftHanded"], "left-handed")
        else:
            wanted.update({"tap": flag(p["tap"], "tap"), "dwt": flag(p["dwt"], "dwt"),
                           "disabled-on-external-mouse": flag(p["disableWithMouse"], "disabled-on-external-mouse")})
        for key, line in wanted.items():
            text = set_setting(text, kdl_resolve(text, ["input", dev]), key, line)
    pinch = p["touchPinch"]
    text = set_setting(text, kdl_resolve(text, ["input", "touchpad"]), "pinch-sensitivity",
                       f"pinch-sensitivity {pinch:g}" if pinch != 1 else None)
    if p["tabletFocusedWindow"]:
        text, tablet = kdl_ensure(text, ["input", "tablet"])
    else:
        tablet = kdl_resolve(text, ["input", "tablet"])
    return set_setting(text, tablet, "map-to-focused-window", flag(p["tabletFocusedWindow"], "map-to-focused-window"))


def cmd_pointer(args: list[str]) -> int:
    if wm := wm_backend():
        return wm_guard(lambda: wm_settings(wm, "pointer", args))
    sub = args[0] if args else "get"
    hypr = compositor() == "hyprland"
    if sub == "get":
        if hypr:
            d = lua_read_json("input") if hypr_lua() else hypr_read_json(HYPR_INPUT)
            out = pointer_norm(d.get("pointer") or {})
        else:
            out = pointer_settings(NIRI_CONFIG.read_text() if NIRI_CONFIG.is_file() else "")
            out["pinchSupported"] = niri_accepts("input { touchpad { pinch-sensitivity 1.2; }; }")
            out["tabletWindowSupported"] = niri_accepts("input { tablet { map-to-focused-window; }; }")
        print(json.dumps(out))
        return 0
    if sub == "apply":
        if "--json" not in args or args.index("--json") + 1 >= len(args):
            die("usage: flamenco pointer apply --json SPEC")
        spec = pointer_norm(json.loads(args[args.index("--json") + 1]))
        if hypr:
            (lua_apply_input if hypr_lua() else hypr_apply_input)(None, spec)
            hypr_reload()
            print("pointer: Hyprland config updated")
            return 0
        if not NIRI_CONFIG.is_file():
            die(f"{NIRI_CONFIG} not found (run `flamenco niri-config` first)")
        text = NIRI_CONFIG.read_text()
        new = apply_pointer_input(text, spec)
        write_niri_config(new, text)
        print("pointer: niri config updated" if new != text else "pointer: already up to date")
        return 0
    die("usage: flamenco pointer get | apply --json SPEC")


def xkb_catalog() -> dict:
    """Layouts, variants and options from the XKB rules database."""
    lst = next((p for p in (Path("/usr/share/X11/xkb/rules/evdev.lst"), Path("/usr/share/X11/xkb/rules/base.lst")) if p.exists()), None)
    out = {"layouts": [], "variants": {}, "options": []}
    if not lst:
        return out
    section = ""
    for line in lst.read_text(errors="replace").splitlines():
        if line.startswith("! "):
            section = line[2:].strip()
            continue
        m = re.match(r"\s+(\S+)\s+(.*)", line)
        if not m:
            continue
        code, desc = m.groups()
        if section == "layout":
            out["layouts"].append({"value": code, "label": f"{desc} ({code})"})
        elif section == "variant":
            lay, _, d = desc.partition(":")
            out["variants"].setdefault(lay.strip(), []).append({"value": code, "label": d.strip() or code})
        elif section == "option" and ":" in code:
            out["options"].append({"value": code, "label": desc})
    out["layouts"].sort(key=lambda x: x["label"].lower())
    return out


def find_desktop_entry(app_id: str) -> Path | None:
    name = app_id if app_id.endswith(".desktop") else app_id + ".desktop"
    for d in data_dirs():
        apps = d / "applications"
        for cand in (apps / name, *apps.glob("**/" + name)):
            if cand.is_file():
                return cand
    return None


def connected_controllers() -> list[dict]:
    """Ask SDL for the same GUIDs and physical bindings games see."""
    import ctypes as c
    sdl = c.CDLL("libSDL2-2.0.so.0")
    sdl.SDL_GameControllerMappingForDeviceIndex.restype = c.c_void_p
    sdl.SDL_free.argtypes = [c.c_void_p]
    sdl.SDL_JoystickNameForIndex.restype = c.c_char_p
    if sdl.SDL_Init(0x2000) != 0:  # SDL_INIT_GAMECONTROLLER
        raise OSError("Could not initialize SDL controllers")
    try:
        pads = []
        for i in range(sdl.SDL_NumJoysticks()):
            name = (sdl.SDL_JoystickNameForIndex(i) or b"Gamepad").decode(errors="replace")
            ptr = sdl.SDL_GameControllerMappingForDeviceIndex(i)
            mapping = ""
            if ptr:
                try:
                    mapping = c.string_at(ptr).decode(errors="replace")
                finally:
                    sdl.SDL_free(ptr)
            if not mapping:
                continue
            guid = mapping.partition(",")[0]
            bus = {"0300": "USB", "0500": "Bluetooth"}.get(guid[:4], "SDL")
            pads.append(dict(name=name, guid=guid, bus=bus, mapping=mapping))
        return pads
    finally:
        sdl.SDL_Quit()


def controller_mapping(profile: dict) -> str:
    fields = profile["mapping"].split(",")
    bindings = dict(field.split(":", 1) for field in fields[2:] if ":" in field)
    for a, b in (("a", "b"), ("x", "y"), ("leftshoulder", "rightshoulder")):
        if profile.get(a) and a in bindings and b in bindings:
            bindings[a], bindings[b] = bindings[b], bindings[a]
    for axis in ("lefty", "righty"):
        if profile.get(axis) and axis in bindings:
            value = bindings[axis]
            bindings[axis] = value[:-1] if value.endswith("~") else value + "~"
    return ",".join(fields[:2] + [f"{k}:{v}" for k, v in bindings.items()] + [""])


def controller_environment() -> dict:
    env = os.environ.copy()
    remote = remote_state()
    if remote.get("active"):
        env.update(remote["env"])
        return env
    try:
        profiles = json.loads((CONFIG_DIR / "settings.json").read_text()).get("controllerProfiles", {})
        mappings = [controller_mapping(p) for p in profiles.values()]
    except (OSError, ValueError, AttributeError, KeyError, TypeError):
        return env
    key = "SDL_GAMECONTROLLERCONFIG"
    if mappings:
        env[key] = "\n".join(filter(None, [env.get(key), *mappings]))
    return env


def cmd_controllers(args: list[str]) -> int:
    if args[:1] == ["run"] and len(args) > 1:
        os.execvpe(args[1], args[1:], controller_environment())
    if args != ["list"]:
        die("usage: flamenco controllers list | run COMMAND [ARGS...]")
    try:
        print(json.dumps({"devices": connected_controllers()}))
    except (OSError, AttributeError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 1
    return 0


def niri_game_output() -> dict:
    # Gamescope needs its size before Niri places the new window.
    try:
        settings = json.loads((CONFIG_DIR / "settings.json").read_text())
        target = settings.get("displays", {}).get("appOutput")
        if target:
            outputs = json.loads(run_out(["niri", "msg", "--json", "outputs"]))
            for output in outputs.values() if isinstance(outputs, dict) else outputs:
                if (output.get("name") == target and output.get("logical") is not None
                        and output.get("current_mode") is not None):
                    return output
    except (OSError, ValueError, TypeError, AttributeError):
        pass
    return json.loads(run_out(["niri", "msg", "--json", "focused-output"]))


def game_output_mode(*, remote=False):
    """Return oriented pixel size and, for Remote Play, integer Hz from the same mode."""
    try:
        if compositor() == "hyprland":
            monitors = json.loads(run_out(["hyprctl", "-j", "monitors"]))
            output = next(m for m in monitors if m.get("focused"))
            mode = output
            rotated = output.get("transform", 0) % 2
        elif wm := wm_backend():
            output = next(o for o in wm.outputs() if o["focused"] and o["current"])
            mode = {"width": output["current"]["w"], "height": output["current"]["h"], "refresh_rate": output["current"]["r"]}
            rotated = output["transform"] in ("90", "270", "flipped-90", "flipped-270")
        else:
            output = niri_game_output()
            index = output["current_mode"]
            if type(index) is not int or index < 0 or output.get("logical") is None:
                return None
            mode = output["modes"][index]
            rotated = norm_transform(output["logical"]["transform"]) in ("90", "270", "flipped-90", "flipped-270")
        w, h = int(mode["width"]), int(mode["height"])
        if w > 0 and h > 0:
            size = (h, w) if rotated else (w, h)
            hz = None
            if remote:
                mhz = mode.get("refresh_rate")
                print(f"Niri active mode {output.get('name')}: {w}x{h} @ {mhz} mHz", flush=True)
                # Niri IPC uses integer mHz. Gamescope -r takes whole Hz.
                if type(mhz) is not int or not 1000 <= mhz <= 1000000:
                    raise RuntimeError("Missing or invalid Niri refresh rate. Check niri msg outputs.")
                hz = (mhz + 500) // 1000
            return size, hz
    except (ValueError, TypeError, KeyError, IndexError, StopIteration, AttributeError):
        pass
    return None


def game_output_size() -> tuple[int, int] | None:
    mode = game_output_mode()
    return mode[0] if mode else None


def game_command(argv: list[str], app_id: str = "") -> list[str]:
    try:
        cfg = json.loads((CONFIG_DIR / "settings.json").read_text()).get("gaming", {})
    except (OSError, ValueError, AttributeError):
        return argv
    if not isinstance(cfg, dict) or not cfg.get("nativeResolution") or not argv:
        return argv
    # Steam shortcuts contact an existing client. Wrap the actual game via %command%.
    if (os.environ.get("GAMESCOPE_WAYLAND_DISPLAY") or remote_state().get("active") or
            any(Path(a).name.lower() in ("steam", "steam.sh", "com.valvesoftware.steam", "gamescope")
                or a.startswith("steam://") for a in argv[:6])):
        return argv
    key = app_id.removesuffix(".desktop") or os.getenv("SteamAppId") or os.getenv("SteamGameId") or Path(argv[0]).name
    overrides = cfg.get("overrides")
    choice = overrides.get(key) if isinstance(overrides, dict) else None
    if choice == "off" or not shutil.which("gamescope"):
        return argv
    # Game utilities such as ProtonUp-Qt need normal desktop window frames.
    # Explicit resolution overrides still opt them into Gamescope.
    if app_id and not choice:
        entry = find_desktop_entry(app_id)
        if entry:
            categories = ini_read(entry).get("Desktop Entry", "Categories", fallback="").split(";")
            if "Game" in categories and "Utility" in categories:
                return argv
    size = game_output_size()
    if not size:
        return argv
    return gamescope_command(argv, size, key, choice)


def gamescope_command(argv, size, key="", choice=None, *, refresh_hz=None):
    w, h = size
    match = re.fullmatch(r"([1-9][0-9]{2,3})x([1-9][0-9]{2,3})", str(choice))
    gw, gh = match.groups() if match else (str(w), str(h))
    # Gamescope strips SDL driver preferences from the child environment.
    # Restore them after the separator so SDL sees the nested Wayland socket
    # and relative pointer protocols. Keep explicit per-game choices intact.
    # CS2 can submit invalid xdg_surface geometry to Gamescope. Use its
    # nested X server and keep relative capture even during cursor changes.
    if key in ("730", "steam-730", "cs2", "cs2.sh"):
        flags = ["--force-grab-cursor"]
        drivers = [f"{name}=x11" for name in SDL_WAYLAND_ENV]
    else:
        flags = ["--expose-wayland"]
        drivers = [f"{name}={os.environ[name]}" for name in SDL_WAYLAND_ENV if os.getenv(name)]
    if drivers:
        argv = ["env", *drivers, *argv]
    refresh = ["-r", str(refresh_hz)] if refresh_hz is not None else []
    return ["gamescope", "-f", *flags, "-w", gw, "-h", gh,
            "-W", str(w), "-H", str(h), *refresh, "--", *argv]


# One shared Gamescope compositor per graphical session. Publish the sockets
# only after the child reports them, and never put socket names in settings.
REMOTE_STATE = RUN_DIR / "flamenco-remote-play.json"
REMOTE_KEYS = ("DISPLAY", "WAYLAND_DISPLAY", "GAMESCOPE_WAYLAND_DISPLAY",
               *SDL_WAYLAND_ENV, "SDL_GAMECONTROLLERCONFIG")


def remote_state() -> dict:
    try:
        return json.loads(REMOTE_STATE.read_text())
    except (OSError, ValueError):
        return {}


def remote_write(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data))
    tmp.replace(path)


def remote_niri(include: Path, env: dict) -> None:
    # A runtime include avoids stale display assignments after a reboot.
    # Re-read before removing our own line so unrelated edits survive.
    directive = f'include optional=true {kdl_quote(str(include))} // flamenco-remote-play'
    if env:
        def quote(value):
            return kdl_quote(value).replace("\n", r"\n").replace("\r", r"\r")
        include.write_text("environment {\n" + "".join(
            f"    {k} {quote(v)}\n" for k, v in env.items()) + "}\n")
    else:
        include.unlink(missing_ok=True)
        if not NIRI_CONFIG.is_file():
            return
    text = NIRI_CONFIG.read_text()
    marker = "\n" + directive + "\n"
    new = text + marker if env else text.replace(marker, "")
    if new == text:
        niri_reload()
        return
    tmp = niri_tmp()
    tmp.write_text(new)
    tmp.chmod(stat.S_IMODE(NIRI_CONFIG.stat().st_mode))
    try:
        if not niri_validate(tmp) or NIRI_CONFIG.read_text() != text:
            raise RuntimeError("Niri could not safely reload the temporary display environment.")
        niri_commit(tmp)
    finally:
        tmp.unlink(missing_ok=True)


def remote_publish(values: dict, previous: dict | None = None):
    # D-Bus activation has no unset API. Only change its two display addresses.
    restoring = previous is not None
    assignments = [f"{k}={v}" for k, v in values.items() if v is not None]
    unset = [k for k, v in values.items() if v is None]
    def run(cmd):
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        if proc.returncode:
            raise RuntimeError(proc.stderr.strip() or "Could not update the session environment.")
    if assignments:
        run(["systemctl", "--user", "set-environment", *assignments])
    if unset:
        run(["systemctl", "--user", "unset-environment", *unset])
    if shutil.which("dbus-update-activation-environment"):
        display = previous if restoring else values
        run(["dbus-update-activation-environment", *[f"{k}={display.get(k) or ''}"
                                                   for k in ("DISPLAY", "WAYLAND_DISPLAY")]])


def remote_clients(env):
    # Gamescope itself holds one X connection. Don't disconnect running
    # clients when switching future launches back to the desktop.
    x = "/tmp/.X11-unix/X" + env["DISPLAY"].lstrip(":")
    wl = str(RUN_DIR / env["WAYLAND_DISPLAY"])
    try:
        paths = [f[7].lstrip("@") for line in Path("/proc/net/unix").read_text().splitlines()
                 if len(f := line.split(maxsplit=7)) == 8 and f[5] == "03"]
        return wl in paths or paths.count(x) > 1
    except OSError:
        return True


def remote_child(folder: Path):
    env = {k: os.environ[k] for k in ("DISPLAY", "WAYLAND_DISPLAY", "GAMESCOPE_WAYLAND_DISPLAY")}
    remote_write(folder / "child.json", env)
    while (folder / "keep").exists():
        time.sleep(0.4)
    # Only the private keepalive exits. Gamescope exits with its last client.
    idle = 0
    while idle < 4:
        idle = 0 if remote_clients(env) else idle + 1
        time.sleep(0.5)
    return 0


def remote_restore(state):
    errors = []
    for action in (lambda: remote_niri(Path(state["folder"]) / "session.kdl", {}),
                   lambda: remote_publish(state["previous"], state["host"])):
        try:
            action()
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
            errors.append(str(exc))
    if errors:
        raise RuntimeError("; ".join(errors))
    remote_write(REMOTE_STATE, {})
    (Path(state["folder"]) / "keep").unlink(missing_ok=True)


def remote_supervise(folder: Path):
    os.umask(0o077)
    lock = (RUN_DIR / "flamenco-remote-play.lock").open("a")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    if remote_state():
        raise RuntimeError("Turn off the previous Remote Play session first.")
    if not shutil.which("gamescope"):
        raise RuntimeError("Install gamescope to use Remote Play.")
    if not os.environ.get("NIRI_SOCKET") or compositor() != "niri":
        raise RuntimeError("Session-wide Remote Play requires Niri with configuration includes.")
    mode = game_output_mode(remote=True)
    if not mode:
        raise RuntimeError("Could not determine the launch display resolution.")
    size, refresh_hz = mode
    if not NIRI_CONFIG.is_file():
        raise RuntimeError(f"Missing Niri configuration at {NIRI_CONFIG}.")
    result = subprocess.run(["systemctl", "--user", "show-environment", "--output=json"],
                            capture_output=True, text=True, timeout=5, check=True)
    old = json.loads(result.stdout)
    host = {k: os.environ.get(k) for k in REMOTE_KEYS}
    stop = folder / "stop"
    signal.signal(signal.SIGTERM, lambda *_: stop.touch())
    signal.signal(signal.SIGINT, lambda *_: stop.touch())
    (folder / "keep").touch()
    command = gamescope_command([self_path(), "remote-play", "_child", str(folder)], size,
                                refresh_hz=refresh_hz)
    print(f"Gamescope requested {size[0]}x{size[1]} @ {refresh_hz} Hz: {command!r}", flush=True)
    proc = subprocess.Popen(command, env=controller_environment())
    state = {}
    try:
        for _ in range(150):
            if proc.poll() is not None or stop.exists():
                raise RuntimeError("Gamescope stopped before it was ready.")
            if (folder / "child.json").exists():
                break
            time.sleep(0.1)
        else:
            proc.terminate()
            raise RuntimeError("Gamescope did not start in time.")
        env = json.loads((folder / "child.json").read_text())
        if env["WAYLAND_DISPLAY"] != env["GAMESCOPE_WAYLAND_DISPLAY"] or env["WAYLAND_DISPLAY"] == host["WAYLAND_DISPLAY"]:
            raise RuntimeError("Gamescope did not provide its own Wayland socket.")
        env.update({k: os.getenv(k) or v for k, v in SDL_WAYLAND_ENV.items()})
        mapping = controller_environment().get("SDL_GAMECONTROLLERCONFIG")
        if mapping:
            env["SDL_GAMECONTROLLERCONFIG"] = mapping
        state = dict(folder=str(folder), host=host, previous={k: old.get(k) for k in env},
                     env=env, size=size, refresh_hz=refresh_hz, pid=os.getpid())
        remote_write(REMOTE_STATE, dict(state, active=False))
        remote_niri(folder / "session.kdl", env)
        remote_publish(env)
        remote_write(REMOTE_STATE, dict(state, active=True))
        (folder / "ready").touch()
        while proc.poll() is None and not stop.exists():
            time.sleep(0.25)
    finally:
        if state:
            remote_restore(state)
        else:
            (folder / "keep").unlink(missing_ok=True)
    # Keep Gamescope's parent alive while existing clients finish.
    lock.close()
    proc.wait()
    return 0


def cmd_remote_play(args):
    import tempfile
    action = args[0] if args else "status"
    if action == "_child":
        return remote_child(Path(args[1]))
    if action == "_run":
        folder = Path(args[1])
        try:
            return remote_supervise(folder)
        except Exception as exc:
            (folder / "error").write_text(str(exc))
            return 1
    state = remote_state()
    if action == "status":
        print(json.dumps({"active": bool(state.get("active")), "size": state.get("size"),
                          "refresh_hz": state.get("refresh_hz")}))
        return 0
    if action == "off":
        if not state:
            return 0
        folder = Path(state["folder"])
        (folder / "stop").touch()
        for _ in range(150):
            if not remote_state():
                return 0
            if not Path(f"/proc/{state['pid']}").exists():
                remote_restore(state)
                return 0
            time.sleep(0.1)
        die("Remote Play is still shutting down. Retry off.")
    if action != "on":
        die("usage: flamenco remote-play on|off|status")
    if state.get("active"):
        return 0
    folder = Path(tempfile.mkdtemp(prefix="flamenco-gamescope-", dir=RUN_DIR))
    with (folder / "log").open("w") as log:
        proc = subprocess.Popen([self_path(), "remote-play", "_run", str(folder)],
                                start_new_session=True, stdin=subprocess.DEVNULL, stdout=log, stderr=log)
    for _ in range(300):
        if (folder / "ready").exists():
            return 0
        if proc.poll() is not None:
            error = folder / "error"
            die(error.read_text() if error.exists() else f"Gamescope stopped. See {folder}/log")
        time.sleep(0.1)
    (folder / "stop").touch()
    die("Timed out starting Remote Play.")


def cmd_game(args: list[str]) -> int:
    app_id = ""
    if args[:1] == ["--id"] and len(args) >= 2:
        app_id, args = args[1], args[2:]
    if args[:1] == ["--"]:
        args = args[1:]
    if not args:
        die("usage: flamenco game [--id APP_ID] -- COMMAND [ARGS...]")
    argv = game_command(args, app_id)
    os.execvpe(argv[0], argv, controller_environment())


def cmd_launch(args: list[str]) -> int:
    """Start a desktop app by id (what app shortcuts call)."""
    import shlex
    if not args:
        die("usage: flamenco launch APP_ID")
    entry = find_desktop_entry(args[0])
    if entry is None:
        die(f"no desktop entry for {args[0]!r}")
    cp = configparser.RawConfigParser(strict=False, interpolation=None)
    cp.optionxform = str
    cp.read(entry, encoding="utf-8")
    exe = cp.get("Desktop Entry", "Exec", fallback="")
    if not exe:
        die(f"{entry} has no Exec line")
    argv = [a for a in shlex.split(exe) if not re.fullmatch(r"%[fFuUdDnNickvm]", a)]
    argv = [a.replace("%%", "%") for a in argv]
    if "Game" in cp.get("Desktop Entry", "Categories", fallback="").split(";"):
        argv = game_command(argv, args[0])
    if cp.get("Desktop Entry", "Terminal", fallback="false").lower() == "true":
        t = pick_terminal().split()
        name = Path(t[0]).name
        argv = t + (argv if name in ("kitty", "foot") else ["start", "--", *argv] if name == "wezterm" else ["--", *argv] if name in ("gnome-terminal", "kgx", "ptyxis") else ["-e", *argv])
    subprocess.Popen(argv, env=controller_environment(), start_new_session=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return 0


def write_niri_config(new: str, old: str) -> None:
    if new == old:
        return
    tmp = niri_tmp()
    tmp.write_text(new)
    if not niri_validate(tmp):
        r = subprocess.run(["niri", "validate", "-c", str(tmp)], capture_output=True, text=True)
        tmp.unlink()
        msg = (r.stderr or r.stdout).strip().splitlines()
        die("niri rejected the change: " + (msg[-1] if msg else "invalid config") + " (config.kdl left untouched)")
    backup = BACKUP_DIR / "niri-config.before-keyboard.kdl"
    if not backup.exists():
        backup.parent.mkdir(parents=True, exist_ok=True)
        backup.write_text(old)
    niri_commit(tmp)


def cmd_keyboard(args: list[str]) -> int:
    sub = args[0] if args else "get"
    if sub in ("get", "apply") and (wm := wm_backend()):
        return wm_guard(lambda: wm_settings(wm, "keyboard", args))
    if compositor() == "hyprland" and sub in ("get", "apply"):
        if sub == "get":
            kb = {"layout": "", "variant": "", "options": "", "model": "", "repeatDelay": 600, "repeatRate": 25,
                  "numlock": True, "trackLayout": "global"}
            if hypr_lua():
                kb.update(lua_read_json("input").get("input", {}))
                kb["shortcuts"] = lua_read_json("binds").get("shortcuts")
            else:
                kb.update(hypr_read_json(HYPR_INPUT).get("input", {}))
                kb["shortcuts"] = hypr_read_json(HYPR_BINDS).get("shortcuts")
            kb["others"], kb["replaced"] = [], []
            print(json.dumps(kb))
            return 0
        if "--json" not in args or args.index("--json") + 1 >= len(args):
            die("usage: flamenco keyboard apply --json SPEC")
        spec = json.loads(args[args.index("--json") + 1])
        try:
            if spec.get("input") is not None:
                (lua_apply_input if hypr_lua() else hypr_apply_input)(spec["input"])
            if spec.get("shortcuts") is not None:
                (lua_apply_shortcuts if hypr_lua() else hypr_apply_shortcuts)(spec["shortcuts"])
        except ValueError as e:
            die(str(e))
        hypr_reload()
        print("keyboard: Hyprland config updated")
        return 0
    text = NIRI_CONFIG.read_text() if NIRI_CONFIG.is_file() else ""
    if sub == "get":
        out = keyboard_settings(text)
        out["shortcuts"] = managed_shortcuts(text)
        out["others"] = other_bind_keys(text)
        # user bindings we've commented out because a Flamenco shortcut took the key
        out["replaced"] = [{"key": m.group(1), "line": m.group(0).strip()}
                           for m in re.finditer(r"(?m)" + re.escape(REPLACED) + r"([A-Za-z0-9_+]+)[^\n]*", text)]
        print(json.dumps(out))
        return 0
    if sub == "defaults":
        print(json.dumps(DEFAULT_SHORTCUTS))
        return 0
    if sub == "functions":
        print(json.dumps([{"value": k, "label": v[0]} for k, v in SHELL_FUNCTIONS.items()]))
        return 0
    if sub == "layouts":
        print(json.dumps(xkb_catalog()))
        return 0
    if sub == "apply":
        if "--json" not in args or args.index("--json") + 1 >= len(args):
            die("usage: flamenco keyboard apply --json SPEC")
        spec = json.loads(args[args.index("--json") + 1])
        if not NIRI_CONFIG.is_file():
            die(f"{NIRI_CONFIG} not found (run `flamenco niri-config` first)")
        new = text
        try:
            if spec.get("input") is not None:
                new = apply_keyboard_input(new, spec["input"])
            if spec.get("shortcuts") is not None:
                new = apply_shortcuts(new, spec["shortcuts"])
        except ValueError as e:
            die(str(e))
        write_niri_config(new, text)
        print("keyboard: niri config updated" if new != text else "keyboard: already up to date")
        return 0
    die("usage: flamenco keyboard get | defaults | functions | layouts | apply --json SPEC")


# ─────────────────────────────── file and folder picker ─────────────────────
# The xdg-desktop-portal FileChooser first, so the file chooser picked on the
# portals page is the one that opens; kdialog / zenity / yad if there's no portal.

def portal_pick(start: str, title: str, mode: str):
    """Chosen path, "" if cancelled, None if the portal can't be used."""
    try:
        import gi
        gi.require_version("Gio", "2.0")
        from gi.repository import Gio, GLib
    except Exception:          # no PyGObject (or something else called gi)
        return None
    try:
        bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
    except GLib.Error:
        return None
    # the answer comes as a Response signal on a request object whose path is
    # known up front; subscribe before asking so it can't be missed
    token = f"flamenco_{os.getpid()}"
    sender = bus.get_unique_name().lstrip(":").replace(".", "_")
    request = f"/org/freedesktop/portal/desktop/request/{sender}/{token}"
    loop = GLib.MainLoop()
    result = {}

    def on_response(_conn, _sender, _path, _iface, _signal, params, *_):
        code, res = params.unpack()
        result["code"] = code
        result["uris"] = res.get("uris", [])
        loop.quit()

    sub = bus.signal_subscribe("org.freedesktop.portal.Desktop", "org.freedesktop.portal.Request", "Response",
                               request, None, Gio.DBusSignalFlags.NONE, on_response)
    folder = mode == "folder"
    opts = {"handle_token": GLib.Variant("s", token), "directory": GLib.Variant("b", folder),
            "modal": GLib.Variant("b", True)}
    if mode == "image":
        opts["filters"] = GLib.Variant("a(sa(us))", [("Images", [(1, "image/*")])])
    elif mode in ("file", "save"):
        opts["filters"] = GLib.Variant("a(sa(us))", [("Flamenco layout", [(0, "*.json")])])
    if mode == "save":
        opts["current_name"] = GLib.Variant("s", "layout.json")
    if start and os.path.isdir(start):
        opts["current_folder"] = GLib.Variant.new_bytestring(os.fsencode(start))
    try:
        method = "SaveFile" if mode == "save" else "OpenFile"
        bus.call_sync("org.freedesktop.portal.Desktop", "/org/freedesktop/portal/desktop",
                      "org.freedesktop.portal.FileChooser", method,
                      GLib.Variant("(ssa{sv})", ("", title, opts)), GLib.VariantType("(o)"),
                      Gio.DBusCallFlags.NONE, -1, None)
    except GLib.Error:
        # no portal running, or no FileChooser backend for this desktop
        bus.signal_unsubscribe(sub)
        return None
    loop.run()
    bus.signal_unsubscribe(sub)
    if result.get("code") == 1:
        return ""
    if result.get("code") != 0:
        return None
    uris = result.get("uris") or []
    return Gio.File.new_for_uri(uris[0]).get_path() or "" if uris else ""


def cmd_pick(args: list[str]) -> int:
    if not args or args[0] not in ("folder", "image", "file", "save"):
        die("usage: flamenco pick folder|image|file|save [START]")
    mode = args[0]
    folder = mode == "folder"
    start = Path(args[1]).expanduser() if len(args) > 1 and args[1] else Path.home()
    if mode != "folder" and start.is_file():
        start = start.parent
    start = str(start)
    title = {"folder": "Choose a folder", "image": "Choose an image", "file": "Import a Flamenco layout", "save": "Export a Flamenco layout"}[mode]
    picked = portal_pick(start, title, mode)
    if picked is None:
        images = "*.svg *.jpg *.jpeg *.png *.webp *.bmp *.gif *.avif *.jxl *.mp4 *.webm *.mkv *.mov"
        if shutil.which("kdialog"):
            if folder:
                cmd = ["kdialog", "--title", title, "--getexistingdirectory", start]
            elif mode == "save":
                cmd = ["kdialog", "--title", title, "--getsavefilename", str(Path(start) / "layout.json"), "Flamenco layout (*.json)"]
            else:
                filt = "Images ({})".format(images) if mode == "image" else "Flamenco layout (*.json)"
                cmd = ["kdialog", "--title", title, "--getopenfilename", start, filt]
        elif shutil.which("zenity"):
            if folder:
                cmd = ["zenity", "--file-selection", "--title", title, f"--filename={start}/", "--directory"]
            elif mode == "save":
                cmd = ["zenity", "--file-selection", "--title", title, f"--filename={start}/layout.json", "--save", "--confirm-overwrite", "--file-filter=Flamenco layout | *.json"]
            else:
                filt = f"Images | {images}" if mode == "image" else "Flamenco layout | *.json"
                cmd = ["zenity", "--file-selection", "--title", title, f"--filename={start}/", f"--file-filter={filt}"]
        elif shutil.which("yad"):
            if folder:
                cmd = ["yad", "--file", "--title", title, f"--filename={start}/", "--directory"]
            elif mode == "save":
                cmd = ["yad", "--file", "--title", title, f"--filename={start}/layout.json", "--save", "--confirm-overwrite", "--file-filter=Flamenco layout | *.json"]
            else:
                filt = f"Images | {images}" if mode == "image" else "Flamenco layout | *.json"
                cmd = ["yad", "--file", "--title", title, f"--filename={start}/", f"--file-filter={filt}"]
        else:
            # the shell shows this; on a terminal it's the reason nothing opened
            print("@none")
            print("flamenco: no file chooser: install xdg-desktop-portal-gtk (or -gnome / -kde), "
                  "or kdialog / zenity", file=sys.stderr)
            return 1
        picked = subprocess.run(cmd, capture_output=True, text=True).stdout.strip()
    if picked:
        print(picked)
    return 0


# ─────────────────────────────── login screen (greetd + Flamenco Greeter) ────
# greetd runs a greeter as its own user before anyone logs in. Like dms-greeter,
# Flamenco Greeter can't read your home folder, so `greeter apply` copies what it
# needs (config.json, the wallpaper, avatars) into GREETER_DIR, which it reads.
# The format of that folder is described in docs/greeter.md.

GREETD_CONFIG = Path(os.environ.get("FLAMENCO_GREETD_CONFIG", "/etc/greetd/config.toml"))
GREETER_DIR = Path(os.environ.get("FLAMENCO_GREETER_DIR", "/var/cache/flamenco-greeter"))
GREETER_BIN = "flamenco-greeter"
GREETER_SCHEMA = 1
SESSION_DIRS = [("wayland", Path("/usr/share/wayland-sessions")), ("wayland", Path("/usr/local/share/wayland-sessions")),
                ("x11", Path("/usr/share/xsessions")), ("x11", Path("/usr/local/share/xsessions"))]
VT_WORDS = ("next", "current", "none")


def login_sessions() -> list[dict]:
    out, seen = [], set()
    for kind, d in SESSION_DIRS:
        for f in sorted(d.glob("*.desktop")) if d.is_dir() else []:
            if f.name in seen:
                continue
            seen.add(f.name)
            e = read_desktop(f)
            if not e or e.get("Hidden", "").lower() == "true" or e.get("NoDisplay", "").lower() == "true":
                continue
            out.append({"id": f.name, "name": e.get("Name", f.stem), "exec": e.get("Exec", ""), "type": kind,
                        "comment": e.get("Comment", "")})
    return out


def login_users() -> list[dict]:
    import pwd
    shells = set()
    try:
        shells = {l.strip() for l in Path("/etc/shells").read_text().splitlines() if l.strip() and not l.startswith("#")}
    except OSError:
        pass
    users = []
    for p in pwd.getpwall():
        if 1000 <= p.pw_uid < 60000 and (not shells or p.pw_shell in shells):
            users.append({"name": p.pw_name, "uid": p.pw_uid, "fullName": p.pw_gecos.split(",")[0] or p.pw_name})
    return sorted(users, key=lambda u: u["uid"])


def user_exists(name: str) -> bool:
    import pwd
    try:
        pwd.getpwnam(name)
        return True
    except KeyError:
        return False


def read_greetd() -> dict:
    """greetd's config as a dict ({} if missing); "error" if it doesn't parse."""
    import tomllib
    try:
        return tomllib.loads(GREETD_CONFIG.read_text())
    except FileNotFoundError:
        return {}
    except PermissionError:
        return {"error": f"{GREETD_CONFIG} isn't readable"}
    except tomllib.TOMLDecodeError as e:
        return {"error": f"{GREETD_CONFIG}: {e}"}


def toml_value(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, list):
        return "[" + ", ".join(toml_value(x) for x in v) + "]"
    return json.dumps(str(v), ensure_ascii=False)     # a JSON string is a valid TOML basic string


def dump_greetd(cfg: dict) -> str:
    out = ["# greetd configuration, written by Flamenco Settings (flamenco greeter greetd)",
           "# The previous version is kept next to it as config.toml.bak-<date>, the very first as config.toml.orig.", ""]
    order = ["terminal", "general", "default_session", "initial_session"]
    for sec in order + [k for k in cfg if k not in order]:
        body = cfg.get(sec)
        if not isinstance(body, dict) or not body:
            continue
        out.append(f"[{sec}]")
        out += [f"{k} = {toml_value(v)}" for k, v in body.items() if not isinstance(v, dict)]
        out.append("")
    return "\n".join(out)


def command_exists(command: str) -> bool:
    import shlex
    try:
        first = shlex.split(command)[0]
    except (ValueError, IndexError):
        return False
    if "/" in first:
        return os.access(first, os.X_OK)
    return shutil.which(first) is not None or any(os.access(Path(d) / first, os.X_OK) for d in ("/usr/bin", "/usr/local/bin"))


def unit_enabled(unit: str) -> str:
    return run_out(["systemctl", "is-enabled", unit]).strip() or "not-found"


def greeter_status() -> dict:
    cfg = read_greetd()
    dm = ""
    try:
        dm = os.path.basename(os.readlink("/etc/systemd/system/display-manager.service")).removesuffix(".service")
    except OSError:
        pass
    applied = {}
    try:
        applied = json.loads((GREETER_DIR / "config.json").read_text())
    except (OSError, ValueError):
        pass
    default = cfg.get("default_session", {}) if isinstance(cfg.get("default_session"), dict) else {}
    initial = cfg.get("initial_session", {}) if isinstance(cfg.get("initial_session"), dict) else {}
    return {
        "greetdInstalled": bool(shutil.which("greetd") or Path("/usr/bin/greetd").exists()),
        "greetdEnabled": unit_enabled("greetd.service") == "enabled",
        "greetdActive": run_out(["systemctl", "is-active", "greetd.service"]).strip() == "active",
        "displayManager": dm,
        "greeterInstalled": shutil.which(GREETER_BIN) is not None,
        "greeterCommand": GREETER_BIN,
        "greeters": [g for g in (GREETER_BIN, "tuigreet", "agreety", "gtkgreet", "regreet", "nwg-hello", "dms-greeter") if shutil.which(g)],
        "config": {
            "path": str(GREETD_CONFIG),
            "exists": GREETD_CONFIG.exists(),
            "error": cfg.get("error", ""),
            "vt": cfg.get("terminal", {}).get("vt", 1) if isinstance(cfg.get("terminal"), dict) else 1,
            "command": default.get("command", ""),
            "user": default.get("user", "greeter"),
            "autologin": bool(initial.get("command")),
            "autologinCommand": initial.get("command", ""),
            "autologinUser": initial.get("user", ""),
        },
        "applied": applied,
        "appliedDir": str(GREETER_DIR),
        "fingerprintPam": pam_uses("greetd", "pam_fprintd.so"),
        "sessions": login_sessions(),
        "users": login_users(),
        "me": os.environ.get("USER") or HOME.name,
    }


def greeter_config(spec: dict) -> tuple[dict, dict]:
    """(config.json for the greeter, {staged name: source file}) from the settings page's spec."""
    files: dict[str, Path] = {}
    wp = spec.get("wallpaper", {})
    mode = wp.get("mode", "desktop")
    wallpaper = {"mode": "color", "file": "", "fillMode": wp.get("fillMode", "crop"),
                 "blur": max(0.0, min(1.0, float(wp.get("blur", 0)))), "dim": max(0.0, min(1.0, float(wp.get("dim", 0)))),
                 "color": str(wp.get("color") or "#000000")}
    src = Path(str(wp.get("path", ""))).expanduser() if mode in ("desktop", "custom") else None
    if src is not None:
        if not src.is_file():
            die(f"wallpaper not found: {src}")
        # a live wallpaper: the login screen gets its still
        if src.suffix.lower() in (".mp4", ".webm", ".mkv", ".mov", ".m4v", ".avi"):
            src = live_poster(Path(os.path.abspath(src))) or die(f"couldn't make a still of {src} for the login screen (is ffmpeg installed?)")
        name = "wallpaper" + src.suffix.lower()
        files[name] = src
        wallpaper.update(mode="image", file=name)
    avatars = {}
    for user, path in (spec.get("avatars") or {}).items():
        p = Path(str(path)).expanduser()
        if p.is_file() and re.fullmatch(r"[a-z_][a-z0-9_.-]*", user):
            name = f"avatars/{user}{p.suffix.lower() or '.png'}"
            files[name] = p
            avatars[user] = name
    s, u, a = spec.get("sessions", {}), spec.get("users", {}), spec.get("appearance", {})
    cfg = {
        "version": GREETER_SCHEMA,
        "generator": f"flamenco-shell {VERSION}",
        "appearance": {
            "dark": bool(a.get("dark", True)),
            "colors": {k: str(v) for k, v in (a.get("colors") or {}).items()},
            "fontFamily": a.get("fontFamily") or "Google Sans Flex",
            "monoFamily": a.get("monoFamily") or "monospace",
            "fontScale": max(0.5, min(2.0, float(a.get("fontScale", 1.0)))),
            "roundness": float(a.get("roundness", 1.0)),
        },
        "wallpaper": wallpaper,
        "clock": {"use24h": bool(spec.get("clock", {}).get("use24h", False)),
                  "showSeconds": bool(spec.get("clock", {}).get("showSeconds", False))},
        "sessions": {"picker": bool(s.get("picker", True)), "default": str(s.get("default", "")),
                     "hidden": [str(x) for x in s.get("hidden", [])]},
        "users": {"list": bool(u.get("list", True)), "rememberLast": bool(u.get("rememberLast", True)),
                  "default": str(u.get("default", "")), "avatars": avatars},
        "power": {"buttons": bool(spec.get("power", {}).get("buttons", True))},
        "auth": {"fingerprint": bool(spec.get("auth", {}).get("fingerprint", False))},
    }
    return cfg, files


def greeter_install_files(cfg: dict, files: dict, owner: str) -> int:
    """Stage config.json + files, then copy them into GREETER_DIR as root in one go."""
    import tempfile
    stage = Path(tempfile.mkdtemp(prefix="flamenco-greeter-"))
    try:
        (stage / "avatars").mkdir()
        (stage / "config.json").write_text(json.dumps(cfg, indent=2) + "\n")
        for name, src in files.items():
            shutil.copyfile(src, stage / name)
        os.chmod(stage, 0o755)
        for p in stage.rglob("*"):
            os.chmod(p, 0o755 if p.is_dir() else 0o644)
        # The folder belongs to the greeter user so it can keep its own state (last user
        # and session); what we put there is root's and read-only. Because the greeter
        # account can write that folder, root never follows anything in it: the new
        # files are made in a fresh root-only folder inside it (mktemp: never an existing
        # name), get their permissions there, and are renamed into place. rename()
        # replaces a planted symlink rather than writing through it, and a name that
        # reappears between the rm and the mv makes `mv -T` fail (set -e) instead.
        script = r'''set -eu
stage=$1 dest=$2 owner=$3
install -d -m 0755 -o root -g root "$dest"
if id -u "$owner" >/dev/null 2>&1; then chown -h "$owner:" "$dest"; fi
new=$(mktemp -d -p "$dest" .flamenco-new.XXXXXX)
trap 'rm -rf -- "$new"' EXIT
cp -r --no-preserve=all -- "$stage"/. "$new"/
find "$new" -type l -delete
chown -R root:root -- "$new"
find "$new" -type d -exec chmod 0755 {} +
find "$new" -type f -exec chmod 0644 {} +
chmod 0755 "$new"
rm -f -- "$dest"/wallpaper.*
rm -rf -- "$dest/avatars"
mv -T -- "$new/avatars" "$dest/avatars"
for f in "$new"/*; do
    [ -e "$f" ] || continue
    mv -fT -- "$f" "$dest/${f##*/}"
done
'''
        return privileged(["sh", "-c", script, "sh", str(stage), str(GREETER_DIR), owner])
    finally:
        shutil.rmtree(stage, ignore_errors=True)


def greetd_merge(spec: dict) -> dict:
    """The new greetd config: the current one with the page's changes, checked."""
    cfg = read_greetd()
    if cfg.get("error"):
        die(cfg["error"] + " (fix it by hand first; nothing was changed)")
    vt = spec.get("vt", cfg.get("terminal", {}).get("vt", 1))
    if isinstance(vt, str) and vt.isdigit():
        vt = int(vt)
    if not (isinstance(vt, int) and 1 <= vt <= 63) and vt not in VT_WORDS:
        die(f"vt must be a number 1-63 or one of {', '.join(VT_WORDS)}")
    command = str(spec.get("command", cfg.get("default_session", {}).get("command", ""))).strip()
    user = str(spec.get("user", cfg.get("default_session", {}).get("user", "greeter"))).strip() or "greeter"
    if not command:
        die("greetd needs a greeter command")
    # a greeter that isn't installed would leave you without a login screen
    if not command_exists(command):
        die(f"'{command.split()[0]}' isn't installed; greetd would have no login screen. Nothing was changed.")
    if not user_exists(user):
        die(f"user '{user}' doesn't exist (greetd's package creates 'greeter')")
    cfg.setdefault("terminal", {})["vt"] = vt
    cfg["default_session"] = dict(cfg.get("default_session", {}), command=command, user=user)
    if spec.get("autologin"):
        auser = str(spec.get("autologinUser", "")).strip()
        acmd = str(spec.get("autologinCommand", "")).strip()
        if not auser or not user_exists(auser):
            die(f"auto-login user '{auser}' doesn't exist")
        if not acmd or not command_exists(acmd):
            die(f"auto-login session command '{acmd}' isn't installed")
        cfg["initial_session"] = {"command": acmd, "user": auser}
    else:
        cfg.pop("initial_session", None)
    return cfg


def greetd_write(cfg: dict) -> int:
    import tempfile
    from datetime import datetime
    fd, tmp = tempfile.mkstemp(prefix="greetd-", suffix=".toml")
    with os.fdopen(fd, "w") as f:
        f.write(dump_greetd(cfg))
    os.chmod(tmp, 0o644)
    bak = f"{GREETD_CONFIG}.bak-{datetime.now():%Y%m%d-%H%M%S}"
    script = 'set -e; install -d -m 0755 "$(dirname "$2")"; if [ -f "$2" ]; then cp -p "$2" "$3"; [ -e "$2.orig" ] || cp -p "$2" "$2.orig"; fi; install -m 0644 -o root -g root "$1" "$2"'
    try:
        return privileged(["sh", "-c", script, "sh", tmp, str(GREETD_CONFIG), bak])
    finally:
        os.unlink(tmp)


def cmd_greeter(args: list[str]) -> int:
    sub = args[0] if args else "status"
    if sub == "status":
        print(json.dumps(greeter_status(), indent=None if "--json" in args else 2))
        return 0
    if sub == "sessions":
        for s in login_sessions():
            print(f"{s['id']}\t{s['name']}\t{s['exec']}")
        return 0
    if sub in ("apply", "greetd") and len(args) >= 3 and args[1] == "--json":
        try:
            spec = json.loads(args[2])
        except ValueError as e:
            die(f"bad --json: {e}")
        if sub == "apply":
            cfg, files = greeter_config(spec)
            owner = read_greetd().get("default_session", {}).get("user", "greeter") if GREETD_CONFIG.exists() else "greeter"
            if greeter_install_files(cfg, files, str(owner)) != 0:
                die("couldn't write the login screen settings")
            print(f"greeter: wrote {GREETER_DIR}/config.json" + (f" and {len(files)} file(s)" if files else ""))
            return 0
        cfg = greetd_merge(spec)
        if greetd_write(cfg) != 0:
            die(f"couldn't write {GREETD_CONFIG}")
        print(f"greetd: wrote {GREETD_CONFIG} (previous version kept as config.toml.bak-<date>, the original as config.toml.orig)")
        print("        it's used from the next time greetd starts (next boot, or log out)")
        return 0
    if sub == "enable":
        # make greetd the display manager at boot (replaces SDDM, GDM, ly…)
        if not (shutil.which("greetd") or Path("/usr/bin/greetd").exists()):
            die(f"greetd isn't installed ({install_hint('greetd')})")
        cfg = read_greetd()
        command = cfg.get("default_session", {}).get("command", "") if not cfg.get("error") else ""
        if not command or not command_exists(command):
            die("set up a greeter that's installed first (greetd's default_session command); nothing was changed")
        if privileged(["systemctl", "enable", "--force", "greetd.service"]) != 0:
            die("couldn't enable greetd")
        print("greetd: enabled; it replaces your current login manager from the next boot")
        return 0
    die("usage: flamenco greeter status [--json] | sessions | apply --json SPEC | greetd --json SPEC | enable")


# ─────────────────────────────── network connections (nmcli) ────────────────
# Settings → Network edits Wi-Fi and wired connections itself instead of handing
# off to nm-connection-editor. Values are checked here before nmcli sees them.
# Saved passwords are never read back: a new one can only be set.

UUID_RE = re.compile(r"^[0-9a-fA-F-]{36}$")
NET_FIELDS = (
    "connection.id", "connection.uuid", "connection.type", "connection.interface-name", "connection.autoconnect",
    "connection.autoconnect-priority", "connection.metered",
    "802-11-wireless.ssid", "802-11-wireless.hidden", "802-11-wireless.band", "802-11-wireless.cloned-mac-address",
    "802-11-wireless.mtu", "802-11-wireless-security.key-mgmt",
    "802-3-ethernet.cloned-mac-address", "802-3-ethernet.mtu",
    "ipv4.method", "ipv4.addresses", "ipv4.gateway", "ipv4.dns", "ipv4.ignore-auto-dns", "ipv4.dns-search", "ipv4.never-default",
    "ipv6.method", "ipv6.addresses", "ipv6.gateway", "ipv6.dns", "ipv6.ignore-auto-dns", "ipv6.dns-search", "ipv6.never-default",
    "ipv6.ip6-privacy",
    "GENERAL.STATE", "GENERAL.DEVICES",
)
IP4_METHODS = ("auto", "manual", "link-local", "shared", "disabled")
IP6_METHODS = ("auto", "dhcp", "manual", "link-local", "ignore", "disabled", "shared")
MAC_MODES = ("", "permanent", "random", "stable", "preserve")


def nm_unescape(v: str) -> str:
    return re.sub(r"\\(.)", r"\1", v)


def nm_terse_fields(line: str) -> list[str]:
    """Split one `nmcli -t` line on unescaped colons."""
    out, cur, i = [], "", 0
    while i < len(line):
        c = line[i]
        if c == "\\" and i + 1 < len(line):
            cur += line[i + 1]
            i += 2
            continue
        if c == ":":
            out.append(cur)
            cur = ""
        else:
            cur += c
        i += 1
    out.append(cur)
    return out


def nm_records(text: str) -> dict:
    """`nmcli -t` multiline output (key:value per line) → {key: value}; [n] keys become lists."""
    rec: dict = {}
    for line in text.splitlines():
        if ":" not in line:
            continue
        key, val = line.split(":", 1)
        val = nm_unescape(val)
        m = re.match(r"^(.*)\[\d+\]$", key)
        if m:
            rec.setdefault(m.group(1), []).append(val)
        else:
            rec[key] = val
    return rec


def nm_list(v) -> list[str]:
    if isinstance(v, list):
        return [x.strip() for x in v if x.strip() and x.strip() != "--"]
    return [x.strip() for x in str(v or "").split(",") if x.strip() and x.strip() != "--"]


def nm_val(v) -> str:
    v = str(v if v is not None else "")
    return "" if v == "--" else v


def nmcli(args: list[str], root: bool = False) -> subprocess.CompletedProcess:
    cmd = ["nmcli"] + args
    if root:
        rc = privileged(cmd)
        return subprocess.CompletedProcess(cmd, rc, "", "")
    return subprocess.run(cmd, capture_output=True, text=True)


def net_devices() -> list[dict]:
    out = []
    r = nmcli(["-t", "-f", "DEVICE,TYPE,STATE,CON-UUID,CONNECTION", "device"])
    for line in r.stdout.splitlines():
        f = nm_terse_fields(line)
        if len(f) < 5 or f[1] not in ("ethernet", "wifi"):
            continue
        dev = {"device": f[0], "type": f[1], "state": f[2], "uuid": f[3], "connection": f[4]}
        info = nm_records(nmcli(["-t", "device", "show", f[0]]).stdout)
        dev.update({
            "mac": info.get("GENERAL.HWADDR", ""),
            "ip4": nm_list(info.get("IP4.ADDRESS", [])), "gateway4": nm_val(info.get("IP4.GATEWAY", "")),
            "dns4": nm_list(info.get("IP4.DNS", [])),
            "ip6": nm_list(info.get("IP6.ADDRESS", [])), "gateway6": nm_val(info.get("IP6.GATEWAY", "")),
            "speed": nm_val(info.get("CAPABILITIES.SPEED", "")),
            "driver": nm_val(info.get("GENERAL.DRIVER", "")),
        })
        out.append(dev)
    return out


def net_list() -> dict:
    conns = []
    r = nmcli(["-t", "-f", "NAME,UUID,TYPE,DEVICE,ACTIVE,AUTOCONNECT,TIMESTAMP", "connection", "show"])
    for line in r.stdout.splitlines():
        f = nm_terse_fields(line)
        if len(f) < 7:
            continue
        kind = {"802-11-wireless": "wifi", "802-3-ethernet": "ethernet"}.get(f[2])
        if not kind:
            continue
        conns.append({"name": f[0], "uuid": f[1], "type": kind, "device": f[3], "active": f[4] == "yes",
                      "autoconnect": f[5] == "yes", "lastUsed": int(f[6] or 0)})
    conns.sort(key=lambda c: (not c["active"], c["type"], -c["lastUsed"], c["name"].lower()))
    return {"installed": shutil.which("nmcli") is not None, "connections": conns, "devices": net_devices(),
            "error": "" if r.returncode == 0 else (r.stderr.strip() or "nmcli failed")}


def net_get(uuid: str) -> dict:
    r = nmcli(["-t", "-f", ",".join(NET_FIELDS), "connection", "show", uuid])
    if r.returncode != 0:
        die((r.stderr.strip() or "no such connection").splitlines()[-1])
    rec = nm_records(r.stdout)
    kind = {"802-11-wireless": "wifi", "802-3-ethernet": "ethernet"}.get(rec.get("connection.type", ""), "other")
    key = "802-11-wireless" if kind == "wifi" else "802-3-ethernet"
    km = nm_val(rec.get("802-11-wireless-security.key-mgmt", ""))
    yes = lambda k: nm_val(rec.get(k, "")) == "yes"
    out = {
        "uuid": uuid, "type": kind, "name": rec.get("connection.id", ""),
        "active": bool(nm_val(rec.get("GENERAL.STATE", ""))), "device": nm_val(rec.get("GENERAL.DEVICES", "")),
        "interface": nm_val(rec.get("connection.interface-name", "")),
        "autoconnect": yes("connection.autoconnect"),
        "priority": int(nm_val(rec.get("connection.autoconnect-priority", "0")) or 0),
        "metered": nm_val(rec.get("connection.metered", "unknown")) or "unknown",
        "mac": nm_val(rec.get(f"{key}.cloned-mac-address", "")),
        "mtu": nm_val(rec.get(f"{key}.mtu", "auto")).replace("auto", "") or "",
        "ssid": nm_val(rec.get("802-11-wireless.ssid", "")), "hidden": yes("802-11-wireless.hidden"),
        "band": nm_val(rec.get("802-11-wireless.band", "")),
        "security": "none" if not km else km,
        "ip4": {"method": nm_val(rec.get("ipv4.method", "auto")) or "auto", "addresses": nm_list(rec.get("ipv4.addresses")),
                "gateway": nm_val(rec.get("ipv4.gateway", "")), "dns": nm_list(rec.get("ipv4.dns")),
                "autoDns": not yes("ipv4.ignore-auto-dns"), "search": nm_list(rec.get("ipv4.dns-search")),
                "neverDefault": yes("ipv4.never-default")},
        "ip6": {"method": nm_val(rec.get("ipv6.method", "auto")) or "auto", "addresses": nm_list(rec.get("ipv6.addresses")),
                "gateway": nm_val(rec.get("ipv6.gateway", "")), "dns": nm_list(rec.get("ipv6.dns")),
                "autoDns": not yes("ipv6.ignore-auto-dns"), "search": nm_list(rec.get("ipv6.dns-search")),
                "neverDefault": yes("ipv6.never-default"),
                "privacy": {"-1": "default", "0": "off", "1": "public", "2": "temporary"}.get(
                    (re.match(r"\s*(-?\d+)", nm_val(rec.get("ipv6.ip6-privacy", ""))) or re.match("(-1)", "-1")).group(1), "default")},
    }
    return out


def net_check_list(vals, kind: str, family: int) -> str:
    """Comma-separated, validated: kind is 'iface' (address/prefix), 'addr' or 'domain'."""
    import ipaddress
    raw = vals if isinstance(vals, list) else str(vals or "").replace(";", ",").replace(" ", ",").split(",")
    items = [str(x).strip() for x in raw if str(x).strip()]
    if kind == "iface":
        # an address without a prefix gets the usual one
        items = [it if "/" in it else it + ("/24" if family == 4 else "/64") for it in items]
    for it in items:
        try:
            if kind == "iface":
                ok = ipaddress.ip_interface(it).version == family
            elif kind == "addr":
                ok = ipaddress.ip_address(it).version == family
            else:
                ok = bool(re.fullmatch(r"~?[A-Za-z0-9.-]{1,253}", it))
        except ValueError:
            ok = False
        if not ok:
            die(f"not a valid IPv{family} {'address' if kind != 'domain' else 'search domain'}: {it}")
    return ",".join(items)


def net_set_args(cur: dict, spec: dict) -> list[str]:
    """nmcli `connection modify` arguments for what changed in spec."""
    import ipaddress
    a: list[str] = []
    key = "802-11-wireless" if cur["type"] == "wifi" else "802-3-ethernet"

    def put(k, v):
        a.extend([k, str(v)])

    if "name" in spec:
        name = str(spec["name"]).strip()
        if not name or "\n" in name:
            die("the connection needs a name")
        if name != cur["name"]:
            put("connection.id", name)
    if "autoconnect" in spec:
        put("connection.autoconnect", "yes" if spec["autoconnect"] else "no")
    if "priority" in spec:
        put("connection.autoconnect-priority", max(-999, min(999, int(spec["priority"]))))
    if "metered" in spec:
        if spec["metered"] not in ("unknown", "yes", "no"):
            die("metered must be unknown, yes or no")
        put("connection.metered", spec["metered"])
    if "mac" in spec:
        mac = str(spec["mac"]).strip().lower()
        if mac not in MAC_MODES and not re.fullmatch(r"([0-9a-f]{2}:){5}[0-9a-f]{2}", mac):
            die(f"MAC address must be default, permanent, random, stable or a MAC: {mac}")
        put(f"{key}.cloned-mac-address", mac)
    if "mtu" in spec:
        mtu = str(spec["mtu"]).strip()
        if mtu and not (mtu.isdigit() and 576 <= int(mtu) <= 9000):
            die("MTU must be empty (automatic) or 576–9000")
        put(f"{key}.mtu", mtu or "0")
    if cur["type"] == "wifi":
        if "ssid" in spec:
            ssid = str(spec["ssid"])
            if not 1 <= len(ssid.encode()) <= 32:
                die("a Wi-Fi name is 1–32 bytes")
            put("802-11-wireless.ssid", ssid)
        if "hidden" in spec:
            put("802-11-wireless.hidden", "yes" if spec["hidden"] else "no")
        if "band" in spec:
            if spec["band"] not in ("", "a", "bg"):
                die("band must be empty (any), a (5 GHz) or bg (2.4 GHz)")
            put("802-11-wireless.band", spec["band"])
            if spec["band"] == "":
                put("802-11-wireless.channel", "0")
        sec, pw = spec.get("security"), str(spec.get("password") or "")
        if sec is not None and sec != cur["security"] or pw:
            sec = sec or cur["security"]
            if sec == "none":
                pass                # cmd_net removes the security setting first
            elif sec in ("wpa-psk", "sae"):
                if not pw and cur["security"] not in ("wpa-psk", "sae"):
                    die("enter the Wi-Fi password")
                if pw and not 8 <= len(pw) <= 63:
                    die("a WPA password is 8–63 characters")
                put("802-11-wireless-security.key-mgmt", sec)
                if pw:
                    put("802-11-wireless-security.psk", pw)
            elif sec != cur["security"]:
                die("only open, WPA/WPA2 and WPA3 personal security can be set here")
    for fam in (4, 6):
        s = spec.get(f"ip{fam}")
        if not isinstance(s, dict):
            continue
        p = f"ipv{fam}"
        methods = IP4_METHODS if fam == 4 else IP6_METHODS
        method = s.get("method", cur[f"ip{fam}"]["method"])
        if method not in methods:
            die(f"IPv{fam} method must be one of: {', '.join(methods)}")
        addrs = net_check_list(s.get("addresses", cur[f"ip{fam}"]["addresses"]), "iface", fam)
        if method == "manual" and not addrs:
            die(f"manual IPv{fam} needs at least one address")
        gw = str(s.get("gateway", cur[f"ip{fam}"]["gateway"]) or "").strip()
        if gw:
            try:
                if ipaddress.ip_address(gw).version != fam:
                    raise ValueError
            except ValueError:
                die(f"not a valid IPv{fam} gateway: {gw}")
        put(f"{p}.method", method)
        put(f"{p}.addresses", addrs)
        put(f"{p}.gateway", gw)
        put(f"{p}.dns", net_check_list(s.get("dns", cur[f"ip{fam}"]["dns"]), "addr", fam))
        put(f"{p}.dns-search", net_check_list(s.get("search", cur[f"ip{fam}"]["search"]), "domain", fam))
        put(f"{p}.ignore-auto-dns", "no" if s.get("autoDns", cur[f"ip{fam}"]["autoDns"]) else "yes")
        put(f"{p}.never-default", "yes" if s.get("neverDefault", cur[f"ip{fam}"]["neverDefault"]) else "no")
        if fam == 6 and "privacy" in s:
            pv = {"default": "-1", "off": "0", "public": "1", "temporary": "2"}.get(s["privacy"])
            if pv is None:
                die("IPv6 privacy must be default, off, public or temporary")
            put("ipv6.ip6-privacy", pv)
    return a


def net_apply(cur: dict, root: bool) -> None:
    """Make a saved change take effect on an active connection."""
    if not cur["active"]:
        return
    dev = cur["device"].split(",")[0]
    if dev and nmcli(["device", "reapply", dev], root).returncode == 0:
        return
    nmcli(["connection", "up", cur["uuid"]], root)


def net_fail(r: subprocess.CompletedProcess, what: str) -> None:
    msg = (r.stderr or r.stdout or "").strip().splitlines()
    msg = msg[-1] if msg else f"nmcli exited with {r.returncode}"
    if re.search(r"(?i)insufficient privileges|not authorized|permission", msg):
        die(f"{what}: NetworkManager needs administrator rights for this (permission)", 3)
    die(f"{what}: {msg.removeprefix('Error: ')}")


def cmd_net(args: list[str]) -> int:
    root = "--sudo" in args
    args = [x for x in args if x != "--sudo"]
    sub = args[0] if args else "list"
    if not shutil.which("nmcli"):
        die("NetworkManager (nmcli) isn't installed")
    if sub == "list":
        print(json.dumps(net_list()))
        return 0
    uuid = args[1] if len(args) > 1 else ""
    if sub in ("get", "set", "delete", "up", "down") and not UUID_RE.match(uuid):
        die("usage: flamenco net get|set|delete|up|down UUID")
    if sub == "get":
        print(json.dumps(net_get(uuid)))
        return 0
    if sub == "set":
        if "--json" not in args or args.index("--json") + 1 >= len(args):
            die("usage: flamenco net set UUID --json SPEC")
        spec = json.loads(args[args.index("--json") + 1])
        cur = net_get(uuid)
        mod = net_set_args(cur, spec)
        if spec.get("security") == "none" and cur["security"] not in ("none", ""):
            r = nmcli(["connection", "modify", uuid, "remove", "802-11-wireless-security"], root)
            if r.returncode != 0:
                net_fail(r, "couldn't remove the Wi-Fi password")
        if mod:
            r = nmcli(["connection", "modify", uuid] + mod, root)
            if r.returncode != 0:
                net_fail(r, "couldn't save the connection")
        net_apply(cur, root)
        print(f"net: saved {cur['name']}" + (" and applied it" if cur["active"] else ""))
        return 0
    if sub in ("delete", "up", "down"):
        r = nmcli(["connection", sub, uuid], root)
        if r.returncode != 0:
            net_fail(r, f"couldn't {'forget' if sub == 'delete' else 'connect' if sub == 'up' else 'disconnect'} the connection")
        return 0
    if sub == "add-ethernet":
        name = args[1] if len(args) > 1 else "Wired connection"
        iface = args[2] if len(args) > 2 else ""
        if iface and not re.fullmatch(r"[\w.-]{1,15}", iface):
            die("not a valid interface name")
        r = nmcli(["connection", "add", "type", "ethernet", "con-name", name, "ifname", iface or "*"], root)
        if r.returncode != 0:
            net_fail(r, "couldn't add the connection")
        m = re.search(r"\(([0-9a-fA-F-]{36})\)", r.stdout)
        print(m.group(1) if m else "")
        return 0
    if sub == "add-wifi":
        if "--json" not in args or args.index("--json") + 1 >= len(args):
            die("usage: flamenco net add-wifi --json {ssid, password, hidden}")
        spec = json.loads(args[args.index("--json") + 1])
        ssid, pw = str(spec.get("ssid", "")), str(spec.get("password") or "")
        if not 1 <= len(ssid.encode()) <= 32:
            die("a Wi-Fi name is 1–32 bytes")
        if pw and not 8 <= len(pw) <= 63:
            die("a WPA password is 8–63 characters")
        cmd = ["device", "wifi", "connect", ssid] + (["password", pw] if pw else []) + (["hidden", "yes"] if spec.get("hidden") else [])
        r = nmcli(cmd, root)
        if r.returncode != 0:
            net_fail(r, f"couldn't connect to {ssid}")
        return 0
    die("usage: flamenco net list | get UUID | set UUID --json SPEC | up|down|delete UUID | add-ethernet [NAME [IFACE]] | add-wifi --json SPEC  [--sudo]")


# ─────────────────────────────── AI assistant ────────────────────────────────
# Connections to language models for the Assistant panel (Settings → AI).
# Anthropic goes through the official `anthropic` SDK (optional dependency);
# every other provider speaks the OpenAI-compatible chat API, which needs no
# extra packages: OpenAI, Google Gemini, OpenRouter, LM Studio, Ollama, or any
# compatible server. API keys live in the keyring (secret-tool), or a 0600 file
# when there's no keyring, and are passed over stdin, never on a command line.

AI_PROVIDERS = {
    "anthropic": {"name": "Anthropic (Claude)", "kind": "anthropic", "base": "", "model": "claude-opus-5-5",
                  "env": "ANTHROPIC_API_KEY", "key": "optional"},
    "openai": {"name": "OpenAI", "kind": "openai", "base": "https://api.openai.com/v1", "model": "",
               "env": "OPENAI_API_KEY", "key": "required"},
    "gemini": {"name": "Google Gemini", "kind": "openai", "base": "https://generativelanguage.googleapis.com/v1beta/openai",
               "model": "", "env": "GEMINI_API_KEY", "key": "required"},
    "openrouter": {"name": "OpenRouter", "kind": "openai", "base": "https://openrouter.ai/api/v1", "model": "",
                   "env": "OPENROUTER_API_KEY", "key": "required"},
    "lmstudio": {"name": "LM Studio (local)", "kind": "openai", "base": "http://localhost:1234/v1", "model": "",
                 "env": "", "key": "none"},
    "ollama": {"name": "Ollama (local)", "kind": "openai", "base": "http://localhost:11434/v1", "model": "",
               "env": "", "key": "none"},
    "custom": {"name": "Other OpenAI-compatible server", "kind": "openai", "base": "", "model": "",
               "env": "", "key": "optional"},
}
AI_KEY_FILE = CONFIG_DIR / "ai-keys.json"
# Claude models that take an effort level, and those with server-side refusal fallback
AI_EFFORT_MODELS = ("claude-fable-5-1", "claude-fable-5", "claude-opus-5-5", "claude-opus-5", "claude-sonnet-5-5",
                    "claude-sonnet-5", "claude-haiku-5-5", "claude-opus-4-8", "claude-opus-4-7", "claude-opus-4-6")
AI_FALLBACK_MODELS = ("claude-fable-5-1", "claude-opus-5-5", "claude-opus-5", "claude-sonnet-5-5")


def ai_settings() -> dict:
    try:
        return json.loads((CONFIG_DIR / "settings.json").read_text()).get("ai", {}) or {}
    except (OSError, ValueError):
        return {}


def ai_provider(pid: str) -> dict:
    """A provider preset merged with what Settings → AI saved for it (base URL, model)."""
    if pid not in AI_PROVIDERS:
        die(f"unknown provider '{pid}' (one of: {', '.join(AI_PROVIDERS)})")
    saved = (ai_settings().get("providers") or {}).get(pid) or {}
    p = dict(AI_PROVIDERS[pid], id=pid)
    if saved.get("baseUrl"):
        p["base"] = str(saved["baseUrl"]).rstrip("/")
    if saved.get("model"):
        p["model"] = str(saved["model"])
    return p


def ai_keyring() -> bool:
    # FLAMENCO_AI_NO_KEYRING=1 keeps keys in the file (tests, or a keyring you don't want used)
    return shutil.which("secret-tool") is not None and not os.environ.get("FLAMENCO_AI_NO_KEYRING")


def ai_key_get(pid: str) -> tuple[str, str]:
    """(key, where it came from): keyring | file | env | ""."""
    if ai_keyring():
        r = subprocess.run(["secret-tool", "lookup", "service", "flamenco-ai", "provider", pid],
                           capture_output=True, text=True, timeout=10)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip(), "keyring"
    try:
        k = json.loads(AI_KEY_FILE.read_text()).get(pid, "")
        if k:
            return k, "file"
    except (OSError, ValueError):
        pass
    env = AI_PROVIDERS.get(pid, {}).get("env")
    if env and os.environ.get(env):
        return os.environ[env], "env"
    return "", ""


def ai_key_set(pid: str, key: str) -> str:
    if ai_keyring():
        r = subprocess.run(["secret-tool", "store", "--label", f"Flamenco AI: {AI_PROVIDERS[pid]['name']}",
                            "service", "flamenco-ai", "provider", pid], input=key, text=True,
                           capture_output=True, timeout=30)
        if r.returncode == 0:
            ai_key_file_drop(pid)
            return "keyring"
    # no keyring (or it's locked / missing): a file only you can read
    data = {}
    try:
        data = json.loads(AI_KEY_FILE.read_text())
    except (OSError, ValueError):
        pass
    data[pid] = key
    AI_KEY_FILE.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(AI_KEY_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(data, f)
    os.chmod(AI_KEY_FILE, 0o600)
    return "file"


def ai_key_file_drop(pid: str) -> None:
    try:
        data = json.loads(AI_KEY_FILE.read_text())
    except (OSError, ValueError):
        return
    if data.pop(pid, None) is not None:
        fd = os.open(AI_KEY_FILE, os.O_WRONLY | os.O_TRUNC)
        with os.fdopen(fd, "w") as f:
            json.dump(data, f)


def ai_key_delete(pid: str) -> None:
    if ai_keyring():
        subprocess.run(["secret-tool", "clear", "service", "flamenco-ai", "provider", pid], capture_output=True, timeout=10)
    ai_key_file_drop(pid)


def ai_http(url: str, key: str, body: dict | None = None, timeout: float = 30):
    import urllib.request
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if body is not None else "GET")
    return urllib.request.urlopen(req, timeout=timeout)


def ai_http_error(e) -> str:
    import urllib.error
    if isinstance(e, urllib.error.HTTPError):
        detail = ""
        try:
            j = json.loads(e.read().decode(errors="replace"))
            err = j.get("error", j)
            detail = err.get("message") if isinstance(err, dict) else str(err)
        except Exception:
            pass
        hint = {401: "the API key was refused", 403: "the API key isn't allowed to do this",
                404: "not found (check the server address and model)", 429: "rate limited or out of credit"}.get(e.code, "")
        return f"HTTP {e.code}" + (f": {hint}" if hint else "") + (f" ({detail})" if detail else "")
    if isinstance(e, urllib.error.URLError):
        return f"couldn't reach the server ({e.reason}). Is it running?"
    return str(e)


AI_NO_SDK = "the Anthropic provider needs the official SDK: install python-anthropic (AUR), or pick another provider"


def ai_anthropic_client(key: str):
    try:
        import anthropic
    except ImportError:
        raise RuntimeError(AI_NO_SDK)
    # no saved key: the SDK finds ANTHROPIC_API_KEY or an `ant auth login` profile itself
    return anthropic, (anthropic.Anthropic(api_key=key) if key else anthropic.Anthropic())


def ai_models(p: dict) -> list[str]:
    key, _ = ai_key_get(p["id"])
    if p["kind"] == "anthropic":
        _, client = ai_anthropic_client(key)
        return [m.id for m in client.models.list()]
    if not p["base"]:
        die("set the server address first")
    with ai_http(p["base"] + "/models", key, timeout=15) as r:
        data = json.loads(r.read().decode())
    items = data.get("data", data.get("models", [])) if isinstance(data, dict) else data
    out = []
    for m in items:
        mid = m.get("id") or m.get("name") if isinstance(m, dict) else str(m)
        if mid:
            out.append(str(mid).removeprefix("models/"))
    return sorted(set(out))


def ai_emit(kind: str, **kw) -> None:
    print(json.dumps(dict(t=kind, **kw)), flush=True)


def ai_chat(spec: dict) -> int:
    """Stream one reply. Prints JSON lines: {t: delta, text} … then {t: done} or {t: error, message}."""
    p = ai_provider(str(spec.get("provider") or ai_settings().get("provider") or "anthropic"))
    model = str(spec.get("model") or p["model"])
    if not model:
        ai_emit("error", message=f"choose a model for {p['name']} in Settings → AI")
        return 1
    system = str(spec.get("system") or "")
    msgs = [{"role": m["role"], "content": str(m["content"])} for m in spec.get("messages", [])
            if isinstance(m, dict) and m.get("role") in ("user", "assistant") and str(m.get("content", "")).strip()]
    if not msgs or msgs[-1]["role"] != "user":
        ai_emit("error", message="nothing to answer")
        return 1
    key, _ = ai_key_get(p["id"])
    if p["key"] == "required" and not key:
        ai_emit("error", message=f"add your {p['name']} API key in Settings → AI")
        return 1

    if p["kind"] == "anthropic":
        try:
            anthropic, client = ai_anthropic_client(key)
        except RuntimeError as e:
            ai_emit("error", message=str(e))
            return 1
        kwargs = dict(model=model, max_tokens=64000, messages=msgs)
        if system:
            kwargs["system"] = system
        effort = spec.get("effort") or ai_settings().get("effort") or "low"
        if model in AI_EFFORT_MODELS and effort in ("low", "medium", "high", "xhigh", "max"):
            kwargs["output_config"] = {"effort": effort}
        try:
            if model in AI_FALLBACK_MODELS:
                # a policy decline is re-run on another model inside the same call
                stream_cm = client.beta.messages.stream(betas=["server-side-fallback-2026-07-01"], fallbacks="default", **kwargs)
            else:
                stream_cm = client.messages.stream(**kwargs)
            with stream_cm as stream:
                for text in stream.text_stream:
                    ai_emit("delta", text=text)
                final = stream.get_final_message()
            if final.stop_reason == "refusal":
                ai_emit("error", message="Claude declined to answer this one.")
                return 1
            ai_emit("done", stop=final.stop_reason, model=final.model)
            return 0
        except anthropic.NotFoundError:
            ai_emit("error", message=f"model not found: {model}")
        except anthropic.RateLimitError:
            ai_emit("error", message="rate limited; try again in a moment")
        except anthropic.APIStatusError as e:
            ai_emit("error", message=f"Anthropic API error {e.status_code}: {getattr(e, 'message', '') or e}")
        except anthropic.APIConnectionError:
            ai_emit("error", message="couldn't reach the Anthropic API")
        except Exception as e:  # missing credentials and the like
            ai_emit("error", message=str(e))
        return 1

    if not p["base"]:
        ai_emit("error", message="set the server address in Settings → AI")
        return 1
    body = {"model": model, "stream": True,
            "messages": ([{"role": "system", "content": system}] if system else []) + msgs}
    try:
        with ai_http(p["base"] + "/chat/completions", key, body, timeout=300) as r:
            for raw in r:
                line = raw.decode(errors="replace").strip()
                if not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if data == "[DONE]":
                    break
                try:
                    chunk = json.loads(data)
                except ValueError:
                    continue
                if chunk.get("error"):
                    err = chunk["error"]
                    ai_emit("error", message=err.get("message", str(err)) if isinstance(err, dict) else str(err))
                    return 1
                for ch in chunk.get("choices", []):
                    text = (ch.get("delta") or {}).get("content")
                    if text:
                        ai_emit("delta", text=text)
        ai_emit("done", stop="end", model=model)
        return 0
    except Exception as e:
        ai_emit("error", message=ai_http_error(e))
        return 1


def cmd_ai(args: list[str]) -> int:
    sub = args[0] if args else "providers"
    if sub == "providers":
        out = []
        for pid in AI_PROVIDERS:
            p = ai_provider(pid)
            _, where = ai_key_get(pid)
            out.append({"id": pid, "name": p["name"], "kind": p["kind"], "baseUrl": p["base"], "model": p["model"],
                        "defaultBase": AI_PROVIDERS[pid]["base"], "key": p["key"], "keyFrom": where, "env": p["env"]})
        sdk = True
        try:
            import importlib.util
            sdk = importlib.util.find_spec("anthropic") is not None
        except Exception:
            sdk = False
        print(json.dumps({"providers": out, "keyring": ai_keyring(), "anthropicSdk": sdk}))
        return 0
    if sub == "models" and len(args) > 1:
        try:
            print(json.dumps({"models": ai_models(ai_provider(args[1]))}))
        except SystemExit:
            raise
        except Exception as e:
            print(json.dumps({"models": [], "error": ai_http_error(e)}))
            return 1
        return 0
    if sub == "test" and len(args) > 1:
        p = ai_provider(args[1])
        spec = {"provider": p["id"], "model": args[2] if len(args) > 2 else p["model"], "effort": "low",
                "messages": [{"role": "user", "content": "Reply with just the word: ok"}]}
        return ai_chat(spec)
    if sub == "chat":
        # the conversation comes on stdin (one JSON line), so it never shows up in `ps`
        line = sys.stdin.readline()
        try:
            spec = json.loads(line)
        except ValueError as e:
            ai_emit("error", message=f"bad request: {e}")
            return 1
        return ai_chat(spec)
    if sub == "ask" and len(args) > 1:
        rc = 0
        spec = {"messages": [{"role": "user", "content": " ".join(args[1:])}], "system": ai_settings().get("systemPrompt", "")}
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = ai_chat(spec)
        for line in buf.getvalue().splitlines():
            ev = json.loads(line)
            if ev["t"] == "delta":
                print(ev["text"], end="")
            elif ev["t"] == "error":
                print(f"\nflamenco: {ev['message']}", file=sys.stderr)
        print()
        return rc
    if sub == "key" and len(args) > 2 and args[2] in AI_PROVIDERS:
        pid = args[2]
        if args[1] == "set":
            key = sys.stdin.readline().strip()
            if not key:
                die("no key given (it's read from stdin)")
            where = ai_key_set(pid, key)
            print(f"ai: saved the {AI_PROVIDERS[pid]['name']} key " + ("in your keyring" if where == "keyring" else f"in {AI_KEY_FILE} (only you can read it)"))
            return 0
        if args[1] == "delete":
            ai_key_delete(pid)
            print(f"ai: removed the {AI_PROVIDERS[pid]['name']} key")
            return 0
    die("usage: flamenco ai providers | models PROVIDER | test PROVIDER [MODEL] | chat (JSON on stdin) | ask TEXT… | key set|delete PROVIDER (key on stdin)")


# ─────────────────────────────── settings search ─────────────────────────────
# The Settings app's search box: every page, section and setting with a fixed
# label, read from the page files themselves so the index can't drift.

def qml_mask(text: str) -> str:
    """Same-length copy with string contents and comments blanked (for brace matching)."""
    out, i, n = list(text), 0, len(text)
    while i < n:
        c = text[i]
        if c in "\"'":
            j = i + 1
            while j < n and text[j] != c:
                j += 2 if text[j] == "\\" else 1
            for k in range(i + 1, min(j, n)):
                out[k] = " "
            i = j + 1
        elif text.startswith("//", i):
            j = text.find("\n", i)
            j = n if j < 0 else j
            for k in range(i, j):
                out[k] = " "
            i = j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            for k in range(i, j):
                if out[k] != "\n":
                    out[k] = " "
            i = j
        else:
            i += 1
    return "".join(out)


def qml_objects(masked: str, pos: int):
    """Enclosing objects of `pos`, innermost first: (type, open brace, close brace)."""
    found, depth, i = [], 0, pos
    while i > 0:
        i -= 1
        ch = masked[i]
        if ch == "}":
            depth += 1
        elif ch == "{":
            if depth:
                depth -= 1
                continue
            m = re.search(r"(\w+)\s*(?:on\s+[\w.]+\s*)?$", masked[max(0, i - 80):i])
            d, j = 1, i + 1
            while j < len(masked) and d:
                d += {"{": 1, "}": -1}.get(masked[j], 0)
                j += 1
            found.append((m.group(1) if m else "", i, j))
    return found


def qml_literal(text: str, obj: tuple, prop: str) -> str:
    """A property's plain string value, directly in this object; "" when it's computed."""
    _, a, b = obj
    body, masked = text[a + 1:b - 1], qml_mask(text[a + 1:b - 1])
    # a plain string, or one wrapped for translation: I18n.tr("…")
    for m in re.finditer(r"(?<![\w.])" + prop + r"\s*:\s*(I18n\.tr\()?\"", masked):
        # only at this object's own level
        if masked[:m.start()].count("{") != masked[:m.start()].count("}"):
            continue
        sm = re.match(r'"((?:[^"\\]|\\.)*)"\)?\s*(?=[;\n}]|$)', body[m.end() - 1:])
        if sm:
            return json.loads('"' + sm.group(1) + '"')
    return ""


def settings_index() -> list[dict]:
    pages_dir = shell_dir() / "Modules/Settings/Pages"
    win = (shell_dir() / "Modules/Settings/SettingsWindow.qml").read_text()
    comps = dict(re.findall(r"Component\s*\{\s*id:\s*(\w+);\s*(\w+)\s*\{", win))
    out = []
    for pid, icon, label, comp in re.findall(r'\{\s*id:\s*"([\w-]+)",\s*icon:\s*"([^"]+)",\s*label:\s*(?:I18n\.tr\()?"([^"]+)"\)?,\s*comp:\s*(\w+)\s*\}', win):
        if pid == "biri" and os.getenv("FLAMENCO_BIRI_PROFILE") != "1":
            continue
        out.append({"page": pid, "icon": icon, "label": label, "kind": "page", "title": label, "subtitle": "", "group": ""})
        files, seen = [comps.get(comp, "")], set()
        while files:
            name = files.pop(0)
            f = pages_dir / f"{name}.qml"
            if not name or name in seen or not f.is_file():
                continue
            seen.add(name)
            text = f.read_text()
            masked = qml_mask(text)
            # sections defined in their own file (LoginSection, FingerprintSection…)
            files += [m for m in re.findall(r"(?<![\w.])(\w+Section|SuperKeyGroup)\s*\{", masked) if m != name]
            for m in re.finditer(r"(?<![\w.])title\s*:", masked):
                objs = qml_objects(masked, m.start())
                if not objs:
                    continue
                kind = objs[0][0]
                if not (kind.endswith("Row") or kind == "Group"):
                    continue
                title = qml_literal(text, objs[0], "title")
                if not title:
                    continue
                grp = next((o for o in objs[1:] if o[0] == "Group"), None)
                out.append({"page": pid, "icon": icon, "label": label, "kind": "group" if kind == "Group" else "row",
                            "title": title, "subtitle": qml_literal(text, objs[0], "subtitle"),
                            "group": qml_literal(text, grp, "title") if grp else ""})
    seen, uniq = set(), []
    for e in out:
        k = (e["page"], e["kind"], e["title"])
        if k not in seen:
            seen.add(k)
            uniq.append(e)
    return uniq


def cmd_settings_index(args: list[str]) -> int:
    idx = settings_index()
    if "--json" in args:
        print(json.dumps(idx))
    else:
        for e in idx:
            print(f"{e['label']:<24} {e['kind']:<5} {e['group'] + ' › ' if e['group'] else ''}{e['title']}")
    return 0


# ─────────────────────────────── privacy (camera) ────────────────────────────
# Which of your programs have a camera open. Most apps open /dev/video* directly
# instead of going through PipeWire, so this looks at open files; the bar's
# privacy indicator runs `flamenco privacy watch`, which prints only on change.

def camera_users() -> list[str]:
    names = set()
    me = os.getpid()
    for pid in os.listdir("/proc"):
        if not pid.isdigit() or int(pid) == me:
            continue
        try:
            for fd in os.scandir(f"/proc/{pid}/fd"):
                try:
                    if os.readlink(fd.path).startswith("/dev/video"):
                        names.add(Path(f"/proc/{pid}/comm").read_text().strip() or pid)
                        break
                except OSError:
                    continue
        except OSError:
            continue        # gone, or not yours
    return sorted(names)


def privacy_watch():
    """Print {"camera": [...]} whenever the apps using a camera change. Scanning
    every process's open files is costly with browsers open, so this waits for
    the kernel (inotify) to say a /dev/video* device was opened or closed, or a
    camera was plugged in, and scans only then; with no camera, never."""
    import ctypes
    import select
    import struct
    import time
    IN_OPEN, IN_CLOSE_WRITE, IN_CLOSE_NOWRITE, IN_CREATE, IN_DELETE = 0x20, 0x08, 0x10, 0x100, 0x200
    last = None
    end_with_parent()

    def emit():
        nonlocal last
        now = camera_users() if any(Path("/dev").glob("video*")) else []
        if now != last:
            print(json.dumps({"camera": now}), flush=True)
            last = now

    try:
        libc = ctypes.CDLL(None, use_errno=True)
        fd = libc.inotify_init1(os.O_NONBLOCK | os.O_CLOEXEC)
        if fd < 0:
            raise OSError(ctypes.get_errno(), "inotify_init1")
    except (OSError, AttributeError):
        while True:                           # no inotify: look now and then
            emit()
            time.sleep(5)

    def add(path: str, mask: int):
        libc.inotify_add_watch(fd, path.encode(), mask)

    def watch_devices():
        for dev in Path("/dev").glob("video*"):
            add(str(dev), IN_OPEN | IN_CLOSE_WRITE | IN_CLOSE_NOWRITE)

    add("/dev", IN_CREATE | IN_DELETE)        # cameras plugged in or out
    watch_devices()
    emit()
    while True:
        ready, _, _ = select.select([fd], [], [], 60)
        if not ready:
            emit()                            # now and then anyway, in case one was missed
            continue
        replug = False
        while True:                           # take everything waiting
            try:
                data = os.read(fd, 65536)
            except BlockingIOError:
                break
            off = 0
            while off + 16 <= len(data):
                _wd, mask, _cookie, length = struct.unpack_from("iIII", data, off)
                name = data[off + 16:off + 16 + length].split(b"\0", 1)[0].decode(errors="replace")
                if mask & (IN_CREATE | IN_DELETE) and name.startswith("video"):
                    replug = True
                off += 16 + length
        if replug:
            time.sleep(0.5)                   # let udev set the new node's permissions
            watch_devices()
        time.sleep(0.25)                      # opens come in bursts: one scan for them all
        try:
            while os.read(fd, 65536):
                pass
        except BlockingIOError:
            pass
        emit()


def cmd_privacy(args: list[str]) -> int:
    if args[:1] == ["watch"]:
        privacy_watch()
        return 0
    print(json.dumps({"camera": camera_users()}))
    return 0


# ─────────────────────────────── screen recording ────────────────────────────
# wf-recorder (wlr-screencopy: niri and Hyprland, no prompts) or gpu-screen-recorder.
# The recorder runs on its own; RECORD_STATE says what's recording, so the bar
# finds it again after a shell restart, and `stop` sends it SIGINT so the file
# is finished properly.

RECORD_STATE = RUN_DIR / "flamenco-record.json"
RECORD_LOG = RUN_DIR / "flamenco-record.log"


def record_settings() -> dict:
    try:
        r = json.loads((CONFIG_DIR / "settings.json").read_text()).get("record", {}) or {}
    except (OSError, ValueError):
        r = {}
    return {"backend": r.get("backend", "auto"), "audio": r.get("audio", "none"),
            "fps": max(10, min(240, int(r.get("fps", 60) or 60))),
            "dir": str(r.get("dir") or "~/Videos/Recordings")}


def record_backend(pref: str) -> str:
    order = [pref] if pref in ("wf-recorder", "gpu-screen-recorder") else ["wf-recorder", "gpu-screen-recorder"]
    for b in order:
        if shutil.which(b):
            return b
    die("no screen recorder installed: install wf-recorder or gpu-screen-recorder")


def record_state() -> dict | None:
    try:
        st = json.loads(RECORD_STATE.read_text())
        os.kill(int(st["pid"]), 0)
        return st
    except (OSError, ValueError, KeyError, ProcessLookupError):
        RECORD_STATE.unlink(missing_ok=True)
        return None


def focused_output() -> str:
    if wm := wm_backend():
        try:
            return wm.focused_output()
        except WMError:
            return ""
    if compositor() == "hyprland":
        try:
            mons = json.loads(run_out(["hyprctl", "monitors", "-j"]) or "[]")
            return next((m["name"] for m in mons if m.get("focused")), mons[0]["name"] if mons else "")
        except (ValueError, KeyError, IndexError):
            return ""
    try:
        return json.loads(run_out(["niri", "msg", "--json", "focused-output"]) or "{}").get("name", "")
    except ValueError:
        return ""


def record_start(mode: str, output: str = "") -> int:
    import time
    if record_state():
        die("already recording (flamenco record stop)")
    cfg = record_settings()
    backend = record_backend(cfg["backend"])
    geom = ""
    if mode == "region":
        if not shutil.which("slurp"):
            die("recording an area needs slurp")
        r = subprocess.run(["slurp", "-d"], capture_output=True, text=True)
        geom = r.stdout.strip()
        if r.returncode != 0 or not geom:
            return 0                    # cancelled
    else:
        output = output or focused_output()
    folder = Path(os.path.expanduser(cfg["dir"]))
    folder.mkdir(parents=True, exist_ok=True)
    out = folder / time.strftime("Recording %Y-%m-%d %H-%M-%S.mp4")
    audio = cfg["audio"]
    if backend == "wf-recorder":
        cmd = ["wf-recorder", "-y", "-f", str(out), "-r", str(cfg["fps"])]
        if geom:
            cmd += ["-g", geom]
        elif output:
            cmd += ["-o", output]
        if audio == "desktop":
            sink = run_out(["pactl", "get-default-sink"]).strip()
            cmd.append(f"--audio={sink}.monitor" if sink else "--audio")
        elif audio in ("mic", "both"):
            cmd.append("--audio")       # wf-recorder records one source: the default input
    else:
        if geom:
            m = re.match(r"(-?\d+),(-?\d+) (\d+)x(\d+)", geom)
            target = ["-w", "region", "-region", f"{m.group(3)}x{m.group(4)}+{m.group(1)}+{m.group(2)}"] if m else ["-w", "portal"]
        else:
            target = ["-w", output or "portal"]
        cmd = ["gpu-screen-recorder"] + target + ["-f", str(cfg["fps"]), "-o", str(out)]
        a = {"desktop": "default_output", "mic": "default_input", "both": "default_output|default_input"}.get(audio)
        if a:
            cmd += ["-a", a]
    log = open(RECORD_LOG, "w")
    proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
    time.sleep(0.8)
    if proc.poll() is not None:
        lines = RECORD_LOG.read_text(errors="replace").strip().splitlines()
        die(f"{backend} stopped right away: " + (lines[-1] if lines else f"exit {proc.returncode}"))
    RECORD_STATE.write_text(json.dumps({"pid": proc.pid, "file": str(out), "started": time.time(),
                                        "backend": backend, "mode": "region" if geom else "screen", "output": output}))
    print(f"record: recording to {out}")
    return 0


def record_stop() -> int:
    import signal, time
    st = record_state()
    if not st:
        print("record: nothing is recording")
        return 0
    pid = int(st["pid"])
    try:
        os.kill(pid, signal.SIGINT)
    except ProcessLookupError:
        pass
    for _ in range(100):            # up to 10 s to finish writing
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            break
        time.sleep(0.1)
    RECORD_STATE.unlink(missing_ok=True)
    f = Path(st["file"])
    if f.exists() and f.stat().st_size > 0:
        print(f"record: saved {f}")
        if shutil.which("notify-send"):
            subprocess.Popen(["notify-send", "-a", "Screen recording", "-i", "video-x-generic",
                              "Recording saved", str(f)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        print("record: stopped (no file was written)")
    return 0


def cmd_record(args: list[str]) -> int:
    sub = args[0] if args else "status"
    if sub == "status":
        st = record_state()
        print(json.dumps({"recording": bool(st), **(st or {})}))
        return 0
    if sub == "stop":
        return record_stop()
    if sub in ("start", "toggle"):
        if sub == "toggle" and record_state():
            return record_stop()
        mode = args[1] if len(args) > 1 else "screen"
        if mode not in ("screen", "region"):
            die("usage: flamenco record start|toggle [screen|region] [OUTPUT]")
        return record_start(mode, args[2] if len(args) > 2 else "")
    die("usage: flamenco record start|toggle [screen|region] [OUTPUT] | stop | status")


# ─────────────────────────────── external monitor brightness (DDC/CI) ───────
# ddcutil talks to monitors over the video cable (VCP feature 0x10 = brightness).
# It needs the i2c-dev module and access to /dev/i2c-* (the i2c group).

def ddc_list() -> dict:
    if not shutil.which("ddcutil"):
        return {"installed": False, "displays": [], "error": ""}
    r = subprocess.run(["ddcutil", "detect", "--brief"], capture_output=True, text=True, timeout=30)
    displays, cur = [], None
    for line in r.stdout.splitlines():
        if re.match(r"^Display \d+", line):
            cur = {"bus": "", "connector": "", "name": ""}
            displays.append(cur)
        elif line.startswith("Invalid display"):
            cur = None
        elif cur is not None:
            m = re.match(r"\s*I2C bus:\s*/dev/i2c-(\d+)", line)
            if m:
                cur["bus"] = m.group(1)
            m = re.match(r"\s*DRM connector:\s*card\d+-(.+)", line)
            if m:
                cur["connector"] = m.group(1).strip()
            m = re.match(r"\s*Monitor:\s*(.+)", line)
            if m:
                parts = m.group(1).split(":")
                cur["name"] = (parts[1] if len(parts) > 1 else parts[0]).strip()
    out = []
    for d in displays:
        if not d["bus"]:
            continue
        g = subprocess.run(["ddcutil", "--bus", d["bus"], "getvcp", "10", "--brief"], capture_output=True, text=True, timeout=15)
        m = re.search(r"VCP 10 \w+ (\d+) (\d+)", g.stdout)
        if m:
            out.append(dict(d, value=int(m.group(1)), max=int(m.group(2)) or 100))
    err = ""
    if not out and r.returncode != 0:
        msg = (r.stderr or r.stdout).strip().splitlines()
        err = msg[-1] if msg else "ddcutil failed"
        if re.search(r"(?i)permission|i2c", err):
            err = "no access to /dev/i2c-*: add yourself to the i2c group and load i2c-dev"
    return {"installed": True, "displays": out, "error": err}


def cmd_ddc(args: list[str]) -> int:
    sub = args[0] if args else "list"
    if sub == "list":
        print(json.dumps(ddc_list()))
        return 0
    if sub == "set" and len(args) > 2 and args[1].isdigit():
        try:
            pct = max(0, min(100, int(float(args[2]))))
        except ValueError:
            die("usage: flamenco ddc set BUS PERCENT")
        mx = int(args[3]) if len(args) > 3 and args[3].isdigit() else 100
        r = subprocess.run(["ddcutil", "--bus", args[1], "--noverify", "setvcp", "10", str(round(pct * mx / 100))],
                           capture_output=True, text=True, timeout=15)
        if r.returncode != 0:
            die((r.stderr or r.stdout).strip().splitlines()[-1] if (r.stderr or r.stdout).strip() else "ddcutil failed")
        return 0
    die("usage: flamenco ddc list | set BUS PERCENT [MAX]")


# ─────────────────────────────── keyboard cheat sheet ────────────────────────
# Every key binding, named and grouped, for the cheat sheet (`flamenco keys`):
# niri's binds block (hotkey-overlay-title, else the action), or `hyprctl binds`.

KEY_GROUPS = (("Flamenco", ("flamenco",)), ("Screenshots", ("screenshot",)),
              ("Workspaces", ("workspace",)), ("Monitors", ("monitor",)),
              ("Windows & columns", ("window", "column", "focus", "move", "consume", "expel", "fullscreen", "maximize",
                                     "center", "width", "height", "float", "tab", "close", "resize", "swap", "pin", "group")),
              ("Media & hardware", ("xf86", "volume", "brightness", "media", "play")),
              ("Apps", ("spawn", "exec", "run")),
              ("Session", ("quit", "lock", "power", "overview", "hotkey", "exit", "dpms", "suspend")))


def key_group(key: str, action: str) -> str:
    hay = (key + " " + action).lower()
    if key.lower().startswith("xf86"):
        return "Media & hardware"
    if "flamenco" in hay:
        return "Flamenco"
    for name, words in KEY_GROUPS[1:]:
        if any(w in hay for w in words):
            return name
    return "Other"


def key_title(action: str, args: list[str]) -> str:
    if action == "spawn-sh" and args:
        # "flamenco volume up || wpctl …": named by the Flamenco part
        args = args[0].split("||")[0].split()
        action = "spawn"
    if action in ("spawn", "spawn-sh"):
        if args[:1] == ["flamenco"]:
            fn = next((v[0] for v in SHELL_FUNCTIONS.values() if v[1] == args[1:]), "")
            return fn or "Flamenco: " + " ".join(args[1:])
        prog = (args[0] if args else "").split("/")[-1]
        return "Run " + (" ".join(args) if action == "spawn-sh" else prog)
    words = action.replace("-", " ").strip()
    return (words[:1].upper() + words[1:] + (" " + " ".join(args) if args else "")).strip()


def niri_keys(text: str) -> list[dict]:
    block = kdl_block(text, "binds")
    if not block:
        return []
    _, o, c = block
    masked = kdl_mask(text)
    out = []
    for m in re.finditer(r"(?m)^[ \t]*([A-Za-z0-9_+]+)(?=[\s{])", masked[o + 1:c]):
        start = o + 1 + m.start()
        brace = masked.find("{", start, c)
        close = masked.find("}", brace, c) if brace >= 0 else -1
        if brace < 0 or close < 0 or "\n" in masked[start:brace].strip("\n"):
            continue
        head, body = text[start:brace], text[brace + 1:close]
        key = m.group(1)
        t = re.search(r'hotkey-overlay-title=(null|"((?:[^"\\]|\\.)*)")', head)
        if t and t.group(1) == "null":
            continue            # hidden from niri's overlay on purpose
        first = body.strip().split(";")[0].strip()
        if not first:
            continue
        parts = re.findall(r'"((?:[^"\\]|\\.)*)"|(\S+)', first)
        action = parts[0][0] or parts[0][1]
        # quoted arguments, and bare ones that aren't name=value properties
        args = [kdl_unquote(q) if q else b for q, b in parts[1:] if q or "=" not in b]
        title = kdl_unquote(t.group(2)) if t and t.group(2) else key_title(action, args)
        out.append({"key": key, "title": title, "group": key_group(key, action + " " + " ".join(args))})
    return out


def hypr_keys() -> list[dict]:
    try:
        binds = json.loads(run_out(["hyprctl", "binds", "-j"]) or "[]")
    except ValueError:
        return []
    bits = ((64, "Super"), (4, "Ctrl"), (8, "Alt"), (1, "Shift"))
    out = []
    for b in binds:
        mods = [n for bit, n in bits if b.get("modmask", 0) & bit]
        key = "+".join(mods + [str(b.get("key", "")).capitalize() if len(str(b.get("key", ""))) == 1 else str(b.get("key", ""))])
        action = f"{b.get('dispatcher', '')} {b.get('arg', '')}".strip()
        args = b.get("arg", "").split()
        title = b.get("description") or (key_title("spawn", args) if b.get("dispatcher") == "exec" else action)
        out.append({"key": key, "title": title, "group": key_group(key, action)})
    return out


def cmd_keys(args: list[str]) -> int:
    if compositor() == "hyprland":
        keys = hypr_keys()
    elif wm := wm_backend():
        keys = wm_keys(wm)
    else:
        keys = niri_keys(NIRI_CONFIG.read_text() if NIRI_CONFIG.is_file() else "")
    if "--json" in args:
        print(json.dumps(keys))
        return 0
    if args[:1] == ["show"]:
        return ipc("keys", "toggle")
    for k in keys:
        print(f"{k['group']:<20} {k['key']:<24} {k['title']}")
    return 0


# ─────────────────────────────── emoji & color picker ────────────────────────

EMOJI_RANGES = ((0x1F300, 0x1F5FF), (0x1F600, 0x1F64F), (0x1F680, 0x1F6FF), (0x1F900, 0x1F9FF),
                (0x1FA70, 0x1FAFF), (0x2600, 0x26FF), (0x2700, 0x27BF), (0x1F170, 0x1F1FF), (0x2B00, 0x2BFF))


def emoji_list() -> list[list[str]]:
    """[emoji, name] for every emoji in Python's Unicode database (no data file needed)."""
    import unicodedata
    out = []
    for a, b in EMOJI_RANGES:
        for cp in range(a, b + 1):
            ch = chr(cp)
            if unicodedata.category(ch) != "So":
                continue
            name = unicodedata.name(ch, "")
            if not name or name.startswith("REGIONAL INDICATOR"):
                continue
            # text-style symbols get the emoji presentation selector
            glyph = ch + ("️" if cp < 0x1F000 else "")
            out.append([glyph, name.lower()])
    return out


def cmd_emoji(args: list[str]) -> int:
    print(json.dumps(emoji_list(), ensure_ascii=False))
    return 0


def cmd_pick_color(args: list[str]) -> int:
    """Pick a color on screen: copied to the clipboard as #rrggbb (and printed)."""
    hexv = ""
    if compositor() != "niri":
        if not shutil.which("hyprpicker"):
            die("picking a color on this compositor needs hyprpicker")
        hexv = run_out(["hyprpicker", "-f", "hex"]).strip()
    else:
        out = run_out(["niri", "msg", "--json", "pick-color"]).strip()
        try:
            rgb = json.loads(out).get("rgb") if out else None
        except ValueError:
            rgb = None
        if rgb:
            hexv = "#" + "".join(f"{max(0, min(255, round(c * 255))):02x}" for c in rgb[:3])
    if not hexv:
        return 1                    # cancelled
    print(hexv)
    if shutil.which("wl-copy"):
        subprocess.run(["wl-copy", hexv])
    if "--quiet" not in args and shutil.which("notify-send"):
        subprocess.Popen(["notify-send", "-a", "Color picker", "-i", "color-select", f"Copied {hexv}", "Paste it anywhere"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return 0


# ─────────────────────────────── calendar events ─────────────────────────────
# Events for the calendar panel from ICS links (Google / Outlook "secret iCal
# address", any webcal:// feed), .ics files, or vdir folders (what vdirsyncer
# keeps CalDAV calendars in, and khal reads). A small ICS reader, stdlib only:
# time zones, all-day events, and the usual repeat rules.

CAL_CACHE = Path(os.environ.get("XDG_CACHE_HOME", HOME / ".cache")) / "flamenco/calendars"
WEEKDAYS = ["MO", "TU", "WE", "TH", "FR", "SA", "SU"]


def ics_lines(text: str) -> list[str]:
    out = []
    for raw in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if raw[:1] in (" ", "\t") and out:
            out[-1] += raw[1:]
        elif raw:
            out.append(raw)
    return out


def ics_unescape(v: str) -> str:
    return re.sub(r"\\([\;,nN])", lambda m: "\n" if m.group(1) in "nN" else m.group(1), v)


def ics_time(value: str, params: dict):
    """(local datetime, all-day?) from a DTSTART/DTEND-style value."""
    from datetime import datetime
    from zoneinfo import ZoneInfo
    value = value.strip()
    if params.get("VALUE") == "DATE" or re.fullmatch(r"\d{8}", value):
        d = datetime.strptime(value[:8], "%Y%m%d")
        return d, True
    utc = value.endswith("Z")
    dt = datetime.strptime(value.rstrip("Z")[:15], "%Y%m%dT%H%M%S")
    if utc:
        from datetime import timezone
        return dt.replace(tzinfo=timezone.utc).astimezone().replace(tzinfo=None), False
    tz = params.get("TZID")
    if tz:
        try:
            return dt.replace(tzinfo=ZoneInfo(tz.strip('"'))).astimezone().replace(tzinfo=None), False
        except Exception:
            pass                    # Windows zone names and the like: take it as local time
    return dt, False


def ics_duration(v: str):
    from datetime import timedelta
    m = re.fullmatch(r"([+-])?P(?:(\d+)W)?(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?", v.strip())
    if not m:
        return None
    sign = -1 if m.group(1) == "-" else 1
    w, d, h, mi, sec = (int(x or 0) for x in m.groups()[1:])
    return sign * timedelta(weeks=w, days=d, hours=h, minutes=mi, seconds=sec)


def ics_events(text: str, lo, hi, cal: str, color: str) -> list[dict]:
    from datetime import timedelta
    events, cur, cancelled, overrides = [], None, set(), set()
    raw_events = []
    for line in ics_lines(text):
        if line == "BEGIN:VEVENT":
            cur = {}
        elif line == "END:VEVENT" and cur is not None:
            raw_events.append(cur)
            cur = None
        elif cur is not None and ":" in line:
            head, val = line.split(":", 1)
            name, *ps = head.split(";")
            params = dict(p.split("=", 1) for p in ps if "=" in p)
            cur.setdefault(name.upper(), []).append((val, params))
    # single occurrences edited on their own replace that occurrence of the series
    for ev in raw_events:
        if "RECURRENCE-ID" in ev and "UID" in ev:
            v, p = ev["RECURRENCE-ID"][0]
            overrides.add((ev["UID"][0][0], ics_time(v, p)[0]))
    for ev in raw_events:
        if ev.get("STATUS", [("", {})])[0][0].upper() == "CANCELLED" or "DTSTART" not in ev:
            continue
        start, allday = ics_time(*ev["DTSTART"][0])
        if "DTEND" in ev:
            end = ics_time(*ev["DTEND"][0])[0]
        elif "DURATION" in ev and ics_duration(ev["DURATION"][0][0]) is not None:
            end = start + ics_duration(ev["DURATION"][0][0])
        else:
            end = start + (timedelta(days=1) if allday else timedelta(0))
        length = end - start
        uid = ev.get("UID", [("", {})])[0][0]
        exdates = set()
        for v, p in ev.get("EXDATE", []):
            for part in v.split(","):
                try:
                    exdates.add(ics_time(part, p)[0])
                except ValueError:
                    pass
        starts = [start]
        if "RRULE" in ev and "RECURRENCE-ID" not in ev:
            starts = ics_expand(start, dict(kv.split("=", 1) for kv in ev["RRULE"][0][0].split(";") if "=" in kv), hi)
        base = {"title": ics_unescape(ev.get("SUMMARY", [("(no title)", {})])[0][0]),
                "location": ics_unescape(ev.get("LOCATION", [("", {})])[0][0]),
                "allDay": allday, "calendar": cal, "color": color}
        for st in starts:
            if st in exdates or ("RECURRENCE-ID" not in ev and (uid, st) in overrides):
                continue
            en = st + length
            if en < lo or st > hi:
                continue
            events.append(dict(base, start=st.isoformat(timespec="minutes"), end=en.isoformat(timespec="minutes")))
    return events


def ics_expand(start, rule: dict, hi) -> list:
    """Occurrences of a repeat rule (FREQ DAILY/WEEKLY/MONTHLY/YEARLY, INTERVAL, COUNT, UNTIL, BYDAY for weekly)."""
    from datetime import timedelta
    freq = rule.get("FREQ", "").upper()
    step = max(1, int(rule.get("INTERVAL", "1") or 1))
    count = int(rule["COUNT"]) if rule.get("COUNT", "").isdigit() else None
    until = None
    if rule.get("UNTIL"):
        try:
            until = ics_time(rule["UNTIL"], {})[0]
        except ValueError:
            until = None
    end = min(hi, until) if until else hi
    days = [WEEKDAYS.index(d[-2:]) for d in rule.get("BYDAY", "").split(",") if d[-2:] in WEEKDAYS]
    out, n, i = [], 0, 0
    while i < 3000:
        if freq == "DAILY":
            cands = [start + timedelta(days=i * step)]
        elif freq == "WEEKLY":
            week = start + timedelta(weeks=i * step)
            monday = week - timedelta(days=week.weekday())
            cands = sorted(monday + timedelta(days=d) for d in (days or [start.weekday()]))
            cands = [c.replace(hour=start.hour, minute=start.minute, second=start.second) for c in cands if c >= start]
        elif freq == "MONTHLY":
            m = start.month - 1 + i * step
            y, mo = start.year + m // 12, m % 12 + 1
            try:
                cands = [start.replace(year=y, month=mo)]
            except ValueError:
                cands = []          # e.g. the 31st in a short month
        elif freq == "YEARLY":
            try:
                cands = [start.replace(year=start.year + i * step)]
            except ValueError:
                cands = []          # 29 February
        else:
            return [start]
        for c in cands:
            if c > end or (count is not None and n >= count):
                return out
            out.append(c)
            n += 1
        i += 1
    return out


def cal_fetch(src: dict, refresh: bool) -> tuple[list[str], str]:
    """(ICS texts, error) for one source: a URL (cached), a file, or a vdir folder."""
    import hashlib, time, urllib.request
    url = str(src.get("url", "")).strip()
    if not url:
        return [], "no address"
    if re.match(r"(?i)^(https?|webcal)://", url):
        url = re.sub(r"(?i)^webcal://", "https://", url)
        CAL_CACHE.mkdir(parents=True, exist_ok=True)
        f = CAL_CACHE / (hashlib.sha1(url.encode()).hexdigest() + ".ics")
        if refresh or not f.exists() or time.time() - f.stat().st_mtime > 900:
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "flamenco-shell"})
                with urllib.request.urlopen(req, timeout=20) as r:
                    f.write_bytes(r.read())
            except Exception as e:
                if not f.exists():
                    return [], ai_http_error(e)
        return [f.read_text(errors="replace")], ""
    path = Path(os.path.expanduser(url))
    if path.is_dir():
        return [p.read_text(errors="replace") for p in sorted(path.rglob("*.ics"))], ""
    if path.is_file():
        return [path.read_text(errors="replace")], ""
    return [], f"not found: {path}"


# ─────────────────────────────── online accounts (CalDAV) ────────────────────
# Settings → Online Accounts: sign in to a CalDAV server (iCloud, Nextcloud,
# Fastmail, Radicale, Baïkal… any with a user name and an app password), pick
# calendars, and their events show in the calendar like any other. Passwords
# stay in the keyring (or a 0600 file); settings.json only names the account.
#   flamenco accounts discover SERVER USER      password on stdin → JSON calendars
#   flamenco accounts secret ID [--clear]       store (stdin) / forget an account's password

ACCOUNT_KEYS = CONFIG_DIR / "account-keys.json"
def acct_secret_get(aid: str) -> str:
    if ai_keyring():
        r = subprocess.run(["secret-tool", "lookup", "service", "flamenco-calendar", "account", aid],
                           capture_output=True, text=True, timeout=10)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.rstrip("\n")
    try:
        return str(json.loads(ACCOUNT_KEYS.read_text()).get(aid, ""))
    except (OSError, ValueError):
        return ""


def acct_secret_file(aid: str, value: str | None) -> None:
    try:
        data = json.loads(ACCOUNT_KEYS.read_text())
    except (OSError, ValueError):
        data = {}
    if value is None:
        if data.pop(aid, None) is None:
            return
    else:
        data[aid] = value
    ACCOUNT_KEYS.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(ACCOUNT_KEYS, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(data, f)
    os.chmod(ACCOUNT_KEYS, 0o600)


def acct_secret_set(aid: str, value: str) -> str:
    if ai_keyring():
        r = subprocess.run(["secret-tool", "store", "--label", f"Flamenco calendar account {aid}",
                            "service", "flamenco-calendar", "account", aid], input=value, text=True, capture_output=True, timeout=30)
        if r.returncode == 0:
            acct_secret_file(aid, None)
            return "keyring"
    acct_secret_file(aid, value)
    return "file"


def dav_local(host: str) -> bool:
    """A server on this computer or the home network (where http:// can be all there is)."""
    import ipaddress
    h = (host or "").strip("[]").lower()
    if h in ("localhost",) or h.endswith((".local", ".lan", ".home.arpa", ".internal")):
        return True
    try:
        ip = ipaddress.ip_address(h)
        return ip.is_private or ip.is_loopback or ip.is_link_local
    except ValueError:
        return False


def dav_same_site(a: str, b: str) -> bool:
    """Whether a redirect stays with the same service (caldav.icloud.com → p12-caldav.icloud.com)."""
    a, b = a.lower(), b.lower()
    base = ".".join(a.split(".")[-2:])
    return a == b or b == base or b.endswith("." + base)


def dav_request(method: str, url: str, user: str, password: str, body: str = "", depth: str = "0"):
    """(status, final url, text) of a WebDAV request, following redirects (urllib won't for PROPFIND).
    The password (Basic auth) never goes unencrypted to a server outside your network, never
    down from https to http, and never along a redirect to another site."""
    import base64
    import urllib.error
    import urllib.parse
    import urllib.request
    auth = "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()
    first = urllib.parse.urlparse(url)
    for _ in range(6):
        u = urllib.parse.urlparse(url)
        if u.scheme not in ("https", "http"):
            raise ValueError(f"not a web address: {url}")
        if u.scheme == "http" and not dav_local(u.hostname or ""):
            raise ValueError("refusing to send your password unencrypted (http://) to a server outside your network: use https://")
        if first.scheme == "https" and u.scheme == "http":
            raise ValueError("the server redirected from https to http; not sending your password that way")
        if not dav_same_site(first.hostname or "", u.hostname or ""):
            raise ValueError(f"the server redirected to another site ({u.hostname}); not sending your password there")
        req = urllib.request.Request(url, data=body.encode() if body else None, method=method,
                                     headers={"Authorization": auth, "Depth": depth, "User-Agent": UA,
                                              "Content-Type": "application/xml; charset=utf-8"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, r.geturl(), r.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307, 308) and e.headers.get("Location"):
                import urllib.parse
                url = urllib.parse.urljoin(url, e.headers["Location"])
                continue
            if e.code == 401:
                raise ValueError("the user name or password was refused (many services need an app password)")
            raise
    raise ValueError("too many redirects")


DAV_NS = {"d": "DAV:", "c": "urn:ietf:params:xml:ns:caldav", "a": "http://apple.com/ns/ical/", "cs": "http://calendarserver.org/ns/"}


def dav_props(xml: str) -> list[tuple[str, object]]:
    import xml.etree.ElementTree as ET
    root = ET.fromstring(xml)
    return [(r.findtext("d:href", "", DAV_NS), r) for r in root.findall("d:response", DAV_NS)]


def caldav_discover(server: str, user: str, password: str) -> list[dict]:
    import urllib.parse
    server = server.strip()
    if not re.match(r"(?i)^https?://", server):
        server = "https://" + server
    # a bare host: its well-known address leads to the CalDAV root
    start = server if urllib.parse.urlparse(server).path not in ("", "/") else server.rstrip("/") + "/.well-known/caldav"
    q = lambda inner: f'<?xml version="1.0"?><d:propfind xmlns:d="DAV:" xmlns:c="urn:ietf:params:xml:ns:caldav" xmlns:a="http://apple.com/ns/ical/"><d:prop>{inner}</d:prop></d:propfind>'
    _, base, xml = dav_request("PROPFIND", start, user, password, q("<d:current-user-principal/>"))
    href = next((r.findtext(".//d:current-user-principal/d:href", "", DAV_NS) for _, r in dav_props(xml)), "")
    principal = urllib.parse.urljoin(base, href) if href else base
    _, base, xml = dav_request("PROPFIND", principal, user, password, q("<c:calendar-home-set/>"))
    href = next((r.findtext(".//c:calendar-home-set/d:href", "", DAV_NS) for _, r in dav_props(xml)), "")
    home = urllib.parse.urljoin(base, href) if href else principal
    _, base, xml = dav_request("PROPFIND", home, user, password,
                               q("<d:displayname/><d:resourcetype/><a:calendar-color/><c:supported-calendar-component-set/>"), depth="1")
    cals = []
    for href, r in dav_props(xml):
        if r.find(".//d:resourcetype/c:calendar", DAV_NS) is None:
            continue
        comps = [c.get("name") for c in r.findall(".//c:supported-calendar-component-set/c:comp", DAV_NS)]
        if comps and "VEVENT" not in comps:
            continue                          # task lists only
        color = (r.findtext(".//a:calendar-color", "", DAV_NS) or "").strip()[:7]
        url = urllib.parse.urljoin(base, href)
        cals.append({"url": url, "name": (r.findtext(".//d:displayname", "", DAV_NS) or "").strip() or url.rstrip("/").rsplit("/", 1)[-1],
                     "color": color if re.fullmatch(r"#[0-9a-fA-F]{6}", color) else ""})
    if not cals:
        raise ValueError("signed in, but no calendars were found there")
    return cals


def caldav_fetch(src: dict, lo, hi, refresh: bool) -> tuple[list[str], str]:
    """Events of one CalDAV calendar between lo and hi, as ICS texts (cached for 15 minutes)."""
    import hashlib
    import time
    import xml.etree.ElementTree as ET
    url, aid = str(src.get("url", "")), str(src.get("account", ""))
    CAL_CACHE.mkdir(parents=True, exist_ok=True)
    f = CAL_CACHE / (hashlib.sha1(("caldav:" + url).encode()).hexdigest() + ".json")
    if not refresh and f.exists() and time.time() - f.stat().st_mtime < 900:
        try:
            return json.loads(f.read_text()), ""
        except ValueError:
            pass
    acct = next((a for a in (cal_settings().get("accounts") or []) if a.get("id") == aid), None)
    if not acct:
        return [], "its account was removed"
    password = acct_secret_get(aid)
    if not password:
        return [], "no password saved for " + (acct.get("name") or acct.get("user", "the account"))
    t = lambda d: d.strftime("%Y%m%dT000000Z")
    body = ('<?xml version="1.0"?><c:calendar-query xmlns:d="DAV:" xmlns:c="urn:ietf:params:xml:ns:caldav">'
            '<d:prop><c:calendar-data/></d:prop><c:filter><c:comp-filter name="VCALENDAR"><c:comp-filter name="VEVENT">'
            f'<c:time-range start="{t(lo)}" end="{t(hi)}"/></c:comp-filter></c:comp-filter></c:filter></c:calendar-query>')
    try:
        _, _, xml = dav_request("REPORT", url, acct.get("user", ""), password, body, depth="1")
        texts = [e.text for e in ET.fromstring(xml).iter("{urn:ietf:params:xml:ns:caldav}calendar-data") if e.text]
    except Exception as e:
        if f.exists():
            return json.loads(f.read_text()), ""
        return [], ai_http_error(e) if not isinstance(e, ValueError) else str(e)
    f.write_text(json.dumps(texts))
    return texts, ""


def cal_settings() -> dict:
    try:
        return json.loads((CONFIG_DIR / "settings.json").read_text()).get("calendar", {}) or {}
    except (OSError, ValueError):
        return {}


def cmd_accounts(args: list[str]) -> int:
    sub = args[0] if args else ""
    if sub == "discover" and len(args) > 2:
        password = sys.stdin.readline().rstrip("\n")
        try:
            print(json.dumps({"calendars": caldav_discover(args[1], args[2], password)}))
        except Exception as e:
            print(json.dumps({"error": str(e) if isinstance(e, ValueError) else ai_http_error(e)}))
        return 0
    if sub == "secret" and len(args) > 1:
        if not re.fullmatch(r"[\w-]{1,64}", args[1]):
            die("bad account id")
        if "--clear" in args:
            acct_secret_file(args[1], None)
            if ai_keyring():
                subprocess.run(["secret-tool", "clear", "service", "flamenco-calendar", "account", args[1]], capture_output=True, timeout=10)
            print("cleared")
            return 0
        value = sys.stdin.readline().rstrip("\n")
        if not value:
            die("no password given on stdin")
        print(acct_secret_set(args[1], value))
        return 0
    die("usage: flamenco accounts discover SERVER USER (password on stdin) | secret ID [--clear]")


def calendar_events(days_before: int = 7, days_after: int = 62, refresh: bool = False) -> dict:
    from datetime import datetime, timedelta
    try:
        cfg = json.loads((CONFIG_DIR / "settings.json").read_text()).get("calendar", {}) or {}
    except (OSError, ValueError):
        cfg = {}
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    lo, hi = today - timedelta(days=days_before), today + timedelta(days=days_after)
    events, errors = [], {}
    for src in cfg.get("sources", []) or []:
        if not src.get("enabled", True):
            continue
        texts, err = caldav_fetch(src, lo, hi, refresh) if src.get("type") == "caldav" else cal_fetch(src, refresh)
        if err:
            errors[src.get("name") or src.get("url", "")] = err
        for t in texts:
            try:
                events += ics_events(t, lo, hi, src.get("name", ""), src.get("color", ""))
            except Exception as e:
                errors[src.get("name") or src.get("url", "")] = f"couldn't read it: {e}"
    events.sort(key=lambda e: (e["start"], not e["allDay"]))
    return {"events": events, "errors": errors}


def cmd_calendar(args: list[str]) -> int:
    if args[:1] == ["events"]:
        print(json.dumps(calendar_events(refresh="--refresh" in args)))
        return 0
    return ipc("calendar", args[0] if args else "toggle")


# ─────────────────────────────── package updates ─────────────────────────────
# Repo updates through checkupdates (pacman-contrib: its own copy of the sync
# database, no root), AUR updates through paru or yay, and Flatpak updates.

def updates_list() -> dict:
    out = {"repo": [], "aur": [], "flatpak": [], "tools": {}, "upgrade": ""}
    if shutil.which("checkupdates"):
        r = subprocess.run(["checkupdates"], capture_output=True, text=True, timeout=180)
        for line in r.stdout.splitlines():
            parts = line.split()
            if len(parts) >= 4:
                out["repo"].append({"name": parts[0], "from": parts[1], "to": parts[3]})
        out["tools"]["checkupdates"] = True
    mgr = pkg_manager()
    if mgr == "apt" and not shutil.which("checkupdates"):
        # from the last `apt update` (no root needed to read it)
        r = subprocess.run(["apt", "list", "--upgradable"], capture_output=True, text=True, timeout=120)
        for line in r.stdout.splitlines():
            m = re.match(r"^([^/\s]+)/\S+\s+(\S+)\s+\S+\s+\[upgradable from: ([^\]]+)\]", line)
            if m:
                out["repo"].append({"name": m.group(1), "from": m.group(3), "to": m.group(2)})
        out["tools"]["apt"] = True
    elif mgr == "dnf" and not shutil.which("checkupdates"):
        r = subprocess.run(["dnf", "-q", "check-update"], capture_output=True, text=True, timeout=180)
        for line in r.stdout.splitlines():
            parts = line.split()
            if len(parts) == 3 and "." in parts[0] and not line.startswith(" "):
                out["repo"].append({"name": parts[0].rsplit(".", 1)[0], "from": "", "to": parts[1]})
        out["tools"]["dnf"] = True
    aur = next((h for h in ("paru", "yay") if shutil.which(h)), "") if mgr == "pacman" else ""
    if aur:
        r = subprocess.run([aur, "-Qua"], capture_output=True, text=True, timeout=180)
        for line in r.stdout.splitlines():
            parts = line.split()
            if len(parts) >= 4 and parts[2] == "->":
                out["aur"].append({"name": parts[0], "from": parts[1], "to": parts[3]})
        out["tools"]["aur"] = aur
    if shutil.which("flatpak"):
        r = subprocess.run(["flatpak", "remote-ls", "--updates", "--columns=application,version"], capture_output=True, text=True, timeout=120)
        for line in r.stdout.splitlines():
            parts = line.split("\t")
            if parts and parts[0]:
                out["flatpak"].append({"name": parts[0], "from": "", "to": parts[1] if len(parts) > 1 else ""})
        out["tools"]["flatpak"] = True
    steps = ["sudo apt update && sudo apt upgrade" if mgr == "apt" else "sudo dnf upgrade" if mgr == "dnf"
             else f"{aur} -Syu" if aur else "sudo pacman -Syu"]
    if out["flatpak"]:
        steps.append("flatpak update")
    out["upgrade"] = " && ".join(steps)
    out["count"] = len(out["repo"]) + len(out["aur"]) + len(out["flatpak"])
    return out


def cmd_updates(args: list[str]) -> int:
    u = updates_list()
    if "--json" in args:
        print(json.dumps(u))
    else:
        for k in ("repo", "aur", "flatpak"):
            for p in u[k]:
                print(f"{k:<8} {p['name']} {p['from']} -> {p['to']}")
        print(f"{u['count']} update(s). Upgrade with: {u['upgrade']}")
    return 0


# ─────────────────────────────── wallhaven ───────────────────────────────────
# The wallpaper picker's online tab: download a Wallhaven image into
# <wallpaper folder>/wallhaven and print its path.

def cmd_wallhaven(args: list[str]) -> int:
    sub = args[0] if args else ""
    if sub == "prepare" and len(args) == 2:
        import tempfile
        url = args[1]
        if not re.fullmatch(r"https://w\.wallhaven\.cc/full/[0-9a-z]{2}/wallhaven-[0-9a-z]+\.(jpg|jpeg|png|webp)", url):
            die("not a Wallhaven image address")
        filename = url.rsplit("/", 1)[1]
        with tempfile.TemporaryDirectory(dir=get_stage()) as tmp:
            data = Path(tmp) / "files"
            data.mkdir()
            get_download(url, data / filename, 100 * 1024 * 1024)
            antivirus_scan(data)
            print(json.dumps(pending_download_create("wallhaven", filename, data, {"filename": filename})))
        return 0
    if sub == "commit" and len(args) == 2:
        data, metadata = pending_download_get(args[1], "wallhaven")
        antivirus_scan(data)
        try:
            wp = json.loads((CONFIG_DIR / "settings.json").read_text()).get("wallpaper", {}).get("dir") or "~/Pictures/Wallpapers"
        except (OSError, ValueError):
            wp = "~/Pictures/Wallpapers"
        folder = Path(os.path.expanduser(wp)) / "wallhaven"
        folder.mkdir(parents=True, exist_ok=True)
        dest = folder / metadata["filename"]
        if not dest.exists():
            shutil.move(str(data / metadata["filename"]), str(dest))
        pending_download_discard(args[1])
        print(dest)
        return 0
    if sub == "discard" and len(args) == 2:
        pending_download_discard(args[1])
        return 0
    die("usage: flamenco wallhaven prepare IMAGE_URL | commit TOKEN | discard TOKEN")


# ─────────────────────────────── users ───────────────────────────────────────
# Settings → Users: your name, picture and password, and (for administrators)
# the other accounts. Your own name and picture go through AccountsService (no
# password needed for your own account); anything needing root runs in a terminal
# (sudo), and passwords are only ever typed into `passwd` there.
#   flamenco users list [--json]
#   flamenco users name "Full Name" [USER]      USER: someone else's (needs root)
#   flamenco users avatar PICTURE | --remove
#   flamenco users password [USER]
#   flamenco users add USER "Full Name" [--admin] [--shell PATH] [--groups a,b]
#   flamenco users remove USER [--keep-home]
#   flamenco users admin USER on|off

USER_NAME = re.compile(r"^[a-z_][a-z0-9_-]{0,31}$")
FACE = HOME / ".face"


def admin_group() -> str:
    import grp
    for g in ("wheel", "sudo", "admin"):
        try:
            grp.getgrnam(g)
            return g
        except KeyError:
            continue
    return "wheel"


def accounts_path(name: str) -> str:
    """AccountsService's object for a user ("" without AccountsService)."""
    if not shutil.which("busctl"):
        return ""
    r = subprocess.run(["busctl", "--system", "call", "org.freedesktop.Accounts", "/org/freedesktop/Accounts",
                        "org.freedesktop.Accounts", "FindUserByName", "s", name], capture_output=True, text=True, timeout=10)
    m = re.search(r'"(/org/freedesktop/Accounts/[^"]+)"', r.stdout) if r.returncode == 0 else None
    return m.group(1) if m else ""


def accounts_call(name: str, method: str, value: str) -> bool:
    path = accounts_path(name)
    if not path:
        return False
    r = subprocess.run(["busctl", "--system", "call", "org.freedesktop.Accounts", path, "org.freedesktop.Accounts.User",
                        method, "s", value], capture_output=True, text=True, timeout=30)
    return r.returncode == 0


def users_list() -> dict:
    import grp
    import pwd
    me = pwd.getpwuid(os.getuid()).pw_name
    group = admin_group()
    admins = set()
    for gname in ("wheel", "sudo", "admin"):
        try:
            g = grp.getgrnam(gname)
        except KeyError:
            continue
        admins |= set(g.gr_mem) | {p.pw_name for p in pwd.getpwall() if p.pw_gid == g.gr_gid}
    out = []
    for p in sorted(pwd.getpwall(), key=lambda p: p.pw_uid):
        if not (1000 <= p.pw_uid < 60000) or p.pw_shell.endswith(("nologin", "false")):
            continue
        icon = Path("/var/lib/AccountsService/icons") / p.pw_name
        face = Path(p.pw_dir) / ".face"
        avatar = str(face) if p.pw_name == me and face.is_file() else str(icon) if os.access(icon, os.R_OK) else ""
        out.append({"name": p.pw_name, "uid": p.pw_uid, "fullName": p.pw_gecos.split(",")[0], "home": p.pw_dir,
                    "shell": p.pw_shell, "admin": p.pw_name in admins or p.pw_uid == 0, "me": p.pw_name == me, "avatar": avatar})
    shells = []
    try:
        shells = [l.strip() for l in Path("/etc/shells").read_text().splitlines() if l.strip().startswith("/") and Path(l.strip()).exists()]
    except OSError:
        pass
    return {"me": me, "adminGroup": group, "isAdmin": me in admins, "accounts": bool(accounts_path(me)), "users": out,
            "shells": sorted(set(shells)) or ["/bin/bash"], "canSudo": bool(shutil.which("sudo"))}


def pause_if_terminal() -> None:
    if sys.stdin.isatty() and os.environ.get("FLAMENCO_PAUSE"):
        try:
            input("\nPress Enter to close… ")
        except EOFError:
            pass


def cmd_users(args: list[str]) -> int:
    sub = args[0] if args else "list"
    me = users_list()["me"]
    if sub == "list":
        u = users_list()
        if "--json" in args:
            print(json.dumps(u))
        else:
            for x in u["users"]:
                print(f"{x['name']:<16} {x['fullName']:<24} {'admin' if x['admin'] else 'standard'}{'  (you)' if x['me'] else ''}")
        return 0
    if sub == "name" and len(args) > 1:
        full = re.sub(r"[\x00-\x1f\x7f,:]", " ", args[1]).strip()[:64]
        who = args[2] if len(args) > 2 else me
        if not USER_NAME.match(who):
            die(f"not a user name: {who}")
        if who == me and accounts_call(me, "SetRealName", full):
            print("name changed")
            return 0
        # without AccountsService (or for someone else): usermod as root, in the terminal
        rc = privileged(["usermod", "-c", full, who])
        pause_if_terminal()
        return rc
    if sub == "avatar" and len(args) > 1:
        if args[1] == "--remove":
            FACE.unlink(missing_ok=True)
            accounts_call(me, "SetIconFile", "")
            print("picture removed")
            return 0
        src = Path(os.path.expanduser(args[1]))
        if not src.is_file():
            die(f"no such picture: {src}")
        tmp = FACE.with_name(".face.flamenco-tmp.png")
        # a square, 512 px picture (the middle of it), when ffmpeg is there; else as it is
        if shutil.which("ffmpeg"):
            r = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", str(src), "-frames:v", "1",
                                "-vf", "crop=min(iw\\,ih):min(iw\\,ih),scale=512:512", str(tmp)], capture_output=True, timeout=60)
            if r.returncode != 0 or not tmp.is_file():
                shutil.copyfile(src, tmp)
        else:
            shutil.copyfile(src, tmp)
        tmp.replace(FACE)
        os.chmod(FACE, 0o644)
        # the login screen and other apps read AccountsService's copy
        accounts_call(me, "SetIconFile", str(FACE))
        print(FACE)
        return 0
    if sub == "password":
        who = args[1] if len(args) > 1 else me
        if not USER_NAME.match(who):
            die(f"not a user name: {who}")
        print(f"Changing the password of {who}." + (" Type your current password first." if who == me else ""))
        rc = subprocess.run(["passwd"]).returncode if who == me else privileged(["passwd", who])
        print("\nPassword changed." if rc == 0 else "\nThe password wasn't changed.")
        pause_if_terminal()
        return rc
    if sub == "add" and len(args) > 2:
        name, full = args[1], re.sub(r"[\x00-\x1f\x7f,:]", " ", args[2]).strip()[:64]
        if not USER_NAME.match(name):
            die("user names are lowercase letters, digits, _ and -, starting with a letter (up to 32)")
        if any(x["name"] == name for x in users_list()["users"]):
            die(f"{name} already exists")
        opt = lambda flag: args[args.index(flag) + 1] if flag in args and args.index(flag) + 1 < len(args) else ""
        shell = opt("--shell") or "/bin/bash"
        if shell not in users_list()["shells"]:
            die(f"not a login shell in /etc/shells: {shell}")
        import grp
        groups = [g for g in re.split(r"[,\s]+", opt("--groups")) if g]
        for g in groups:
            if not USER_NAME.match(g):
                die(f"not a group name: {g}")
            try:
                grp.getgrnam(g)
            except KeyError:
                die(f"there's no group called {g}")
        if "--admin" in args:
            groups.append(admin_group())
        cmd = ["useradd", "-m", "-c", full, "-s", shell] + (["-G", ",".join(dict.fromkeys(groups))] if groups else [])
        print(f"Adding {name} ({full})" + (f", in {', '.join(dict.fromkeys(groups))}" if groups else "") + ".")
        rc = privileged(cmd + [name])
        # always a password now: an account without one could be signed into as it is
        if rc == 0:
            print(f"\nNow a password for {name}:")
            rc = privileged(["passwd", name])
        pause_if_terminal()
        return rc
    if sub == "remove" and len(args) > 1:
        name = args[1]
        if not USER_NAME.match(name):
            die(f"not a user name: {name}")
        if name == me:
            die("you can't remove the account you're using")
        keep = "--keep-home" in args
        print(f"Removing {name}" + (" (keeping their home folder)." if keep else " and their home folder."))
        rc = privileged(["userdel"] + ([] if keep else ["-r"]) + [name])
        pause_if_terminal()
        return rc
    if sub == "admin" and len(args) > 2 and args[2] in ("on", "off"):
        name = args[1]
        if not USER_NAME.match(name):
            die(f"not a user name: {name}")
        g = admin_group()
        print(("Making " + name + " an administrator" if args[2] == "on" else "Making " + name + " a standard user") + f" (group {g}).")
        rc = privileged(["gpasswd", "-a" if args[2] == "on" else "-d", name, g])
        pause_if_terminal()
        return rc
    die("usage: flamenco users list [--json] | name \"Full Name\" [USER] | avatar PICTURE|--remove | password [USER] | add USER \"Full Name\" [--admin] | remove USER [--keep-home] | admin USER on|off")


# ─────────────────────────────── date & time ─────────────────────────────────
# Settings → Date & Time, through systemd (timedatectl, systemd-timesyncd).
# Changes need root: they run with sudo (in the terminal the shell opens), except
# the time zone when "automatic time zone" installed a polkit rule letting
# administrators change just that without a password (as GNOME does).
#   flamenco datetime status [--json]
#   flamenco datetime timezones
#   flamenco datetime detect                   the time zone of where you are (from your IP)
#   flamenco datetime timezone ZONE
#   flamenco datetime ntp on|off
#   flamenco datetime server "a.example b.example" | --default
#   flamenco datetime set "YYYY-MM-DD HH:MM[:SS]"
#   flamenco datetime auto-rule on|off          the polkit rule for automatic time zones

TZ_RULE = Path("/etc/polkit-1/rules.d/50-flamenco-timezone.rules")
TIMESYNC_DROPIN = Path("/etc/systemd/timesyncd.conf.d/50-flamenco.conf")
NTP_HOST = re.compile(r"^[A-Za-z0-9]([A-Za-z0-9.-]{0,251}[A-Za-z0-9])?$|^\[?[0-9A-Fa-f:.]{2,45}\]?$")


def timedate_status() -> dict:
    def show(*cmd):
        r = subprocess.run(["timedatectl", *cmd], capture_output=True, text=True, timeout=10) if shutil.which("timedatectl") else None
        return dict(l.split("=", 1) for l in r.stdout.splitlines() if "=" in l) if r and r.returncode == 0 else {}
    t, sync = show("show"), show("show-timesync")
    servers = ""
    try:
        if TIMESYNC_DROPIN.is_file():
            m = re.search(r"(?m)^NTP=(.*)$", TIMESYNC_DROPIN.read_text())
            servers = m.group(1).strip() if m else ""
    except OSError:
        pass
    chrony = subprocess.run(["systemctl", "is-active", "chronyd"], capture_output=True, text=True).stdout.strip() == "active" if shutil.which("systemctl") else False
    return {"timezone": t.get("Timezone", ""), "ntp": t.get("NTP", "no") == "yes", "synced": t.get("NTPSynchronized", "no") == "yes",
            "canNtp": t.get("CanNTP", "no") == "yes", "localRtc": t.get("LocalRTC", "no") == "yes",
            "server": sync.get("ServerName", ""), "customServers": servers, "chrony": chrony,
            "autoRule": TZ_RULE.is_file(), "available": bool(t)}


def detect_timezone() -> str:
    """The time zone of where this computer seems to be (ipapi / Open-Meteo, by IP)."""
    import urllib.request
    for url in ("https://ipapi.co/timezone/", "https://api.open-meteo.com/v1/forecast?latitude=0&longitude=0&timezone=auto"):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=10) as r:
                body = r.read(4096).decode("utf-8", errors="replace").strip()
        except Exception:
            continue
        if body.startswith("{"):
            # Open-Meteo answers for the coordinates, not the IP: only used as a sanity fallback
            continue
        if re.fullmatch(r"[A-Za-z_]+(/[A-Za-z0-9_+-]+){0,2}", body) and Path("/usr/share/zoneinfo", body).is_file():
            return body
    return ""


def valid_timezone(z: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z_]+(/[A-Za-z0-9_+-]+){0,2}|UTC", z)) and Path("/usr/share/zoneinfo", z).is_file()


def cmd_datetime(args: list[str]) -> int:
    sub = args[0] if args else "status"
    if sub == "status":
        st = timedate_status()
        print(json.dumps(st) if "--json" in args else "\n".join(f"{k}: {v}" for k, v in st.items()))
        return 0
    if sub == "timezones":
        zones = []
        if shutil.which("timedatectl"):
            r = subprocess.run(["timedatectl", "list-timezones"], capture_output=True, text=True, timeout=20)
            zones = r.stdout.split()
        if not zones:
            # tzdata's own list
            for tab in ("/usr/share/zoneinfo/tzdata.zi", "/usr/share/zoneinfo/zone1970.tab", "/usr/share/zoneinfo/zone.tab"):
                try:
                    text = Path(tab).read_text(errors="replace")
                except OSError:
                    continue
                if tab.endswith(".zi"):
                    zones = [l.split()[1] for l in text.splitlines() if l.startswith(("Z ", "L ")) and len(l.split()) > 1]
                else:
                    zones = [l.split("\t")[2] for l in text.splitlines() if l and not l.startswith("#") and len(l.split("\t")) > 2]
                if zones:
                    break
        print("\n".join(sorted(set(zones) | {"UTC"})))
        return 0
    if sub == "detect":
        z = detect_timezone()
        if not z:
            die("couldn't tell where you are (offline?)")
        print(z)
        return 0
    if sub == "timezone" and len(args) > 1:
        z = args[1]
        if not valid_timezone(z):
            die(f"not a time zone: {z}")
        # without a password when the polkit rule allows it; else sudo in the terminal
        r = subprocess.run(["timedatectl", "--no-ask-password", "set-timezone", z], capture_output=True, text=True)
        rc = r.returncode if r.returncode == 0 else privileged(["timedatectl", "set-timezone", z])
        pause_if_terminal()
        return rc
    if sub == "ntp" and len(args) > 1 and args[1] in ("on", "off"):
        rc = privileged(["timedatectl", "set-ntp", "true" if args[1] == "on" else "false"])
        pause_if_terminal()
        return rc
    if sub == "server" and len(args) > 1:
        if args[1] == "--default":
            rc = privileged(["rm", "-f", str(TIMESYNC_DROPIN)])
        else:
            hosts = args[1].split()
            if not hosts or len(hosts) > 8 or not all(NTP_HOST.match(h) for h in hosts):
                die("time servers are host names or IP addresses, separated by spaces")
            body = f"# {MARKER}: Flamenco Settings → Date & Time\n[Time]\nNTP={' '.join(hosts)}\n"
            # written through tee as root (no shell): the content is validated above
            rc = privileged(["mkdir", "-p", str(TIMESYNC_DROPIN.parent)])
            if rc == 0:
                if os.geteuid() == 0:
                    TIMESYNC_DROPIN.write_text(body)
                else:
                    rc = subprocess.run(["sudo", "tee", str(TIMESYNC_DROPIN)], input=body, text=True, stdout=subprocess.DEVNULL).returncode \
                        if sys.stdin.isatty() and shutil.which("sudo") else privileged(["sh", "-c", 'printf "%s" "$1" > "$2"', "sh", body, str(TIMESYNC_DROPIN)])
        if rc == 0:
            rc = privileged(["systemctl", "restart", "systemd-timesyncd"])
        print("Time servers updated." if rc == 0 else "The time servers weren't changed.")
        pause_if_terminal()
        return rc
    if sub == "set" and len(args) > 1:
        when = args[1].strip()
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}(:\d{2})?", when):
            die('the time as "YYYY-MM-DD HH:MM"')
        rc = privileged(["timedatectl", "set-ntp", "false"])
        if rc == 0:
            rc = privileged(["timedatectl", "set-time", when])
        pause_if_terminal()
        return rc
    if sub == "auto-rule" and len(args) > 1 and args[1] in ("on", "off"):
        if args[1] == "off":
            rc = privileged(["rm", "-f", str(TZ_RULE)])
        else:
            group = admin_group()
            rule = (f"// {MARKER}: Flamenco Settings → Date & Time → Automatic time zone.\n"
                    "// Lets administrators at this computer change the time zone (only that) without a password.\n"
                    "polkit.addRule(function(action, subject) {\n"
                    '    if (action.id == "org.freedesktop.timedate1.set-timezone" &&\n'
                    f'        subject.isInGroup("{group}") && subject.local && subject.active) {{\n'
                    "        return polkit.Result.YES;\n    }\n});\n")
            if os.geteuid() == 0:
                TZ_RULE.write_text(rule)
                rc = 0
            elif sys.stdin.isatty() and shutil.which("sudo"):
                rc = subprocess.run(["sudo", "tee", str(TZ_RULE)], input=rule, text=True, stdout=subprocess.DEVNULL).returncode
            else:
                rc = privileged(["sh", "-c", 'printf "%s" "$1" > "$2"', "sh", rule, str(TZ_RULE)])
        print(("Automatic time zone can now change it without a password." if args[1] == "on" else "Removed.") if rc == 0 else "Nothing was changed.")
        pause_if_terminal()
        return rc
    die('usage: flamenco datetime status [--json] | timezones | detect | timezone ZONE | ntp on|off | server "HOSTS"|--default | set "YYYY-MM-DD HH:MM" | auto-rule on|off')


# ─────────────────────────────── live wallpapers ─────────────────────────────
# Videos and GIFs in the wallpaper folder play on the desktop. The picker's
# "Live" tab finds more online through this (the shell never sees the API keys):
#   flamenco live search SOURCE [QUERY] [PAGE]   JSON: {"results": [...], "more": bool}
#   flamenco live get URL                         download into <folder>/live, print its path
#   flamenco live key SOURCE [--clear]            store an API key (read from stdin)
#   flamenco live keys                            JSON: which sources have a key
#   flamenco live poster VIDEO                    make (or find) its still, print its path
# Sources: wikimedia (Wikimedia Commons, no key), pexels and pixabay (free API keys).

LIVE_SOURCES = {
    "wikimedia": {"name": "Wikimedia Commons", "key": False, "site": "https://commons.wikimedia.org"},
    "pexels": {"name": "Pexels", "key": True, "site": "https://www.pexels.com/api/"},
    "pixabay": {"name": "Pixabay", "key": True, "site": "https://pixabay.com/api/docs/"},
}
LIVE_KEY_FILE = CONFIG_DIR / "wallpaper-keys.json"
LIVE_TYPES = {"video/mp4": ".mp4", "video/webm": ".webm", "video/quicktime": ".mov", "video/x-matroska": ".mkv", "image/gif": ".gif"}
LIVE_EXTS = (".mp4", ".webm", ".mkv", ".mov", ".m4v", ".gif")
LIVE_MAX_BYTES = 600 * 1024 * 1024
UA = "flamenco-shell/" + VERSION + " (https://github.com/niruxx/flamenco-shell)"


def _ipv4_first():
    """Web requests try IPv4 addresses first: Python waits out the whole timeout on each
    address in turn, so a network with broken IPv6 made every download hang."""
    import socket
    real = socket.getaddrinfo

    def ordered(*a, **kw):
        return sorted(real(*a, **kw), key=lambda r: r[0] != socket.AF_INET)
    socket.getaddrinfo = ordered


_ipv4_first()


def wallpaper_dir() -> Path:
    try:
        wp = json.loads((CONFIG_DIR / "settings.json").read_text()).get("wallpaper", {}).get("dir") or "~/Pictures/Wallpapers"
    except (OSError, ValueError):
        wp = "~/Pictures/Wallpapers"
    return Path(os.path.expanduser(wp))


def live_key_get(src: str) -> str:
    if ai_keyring():
        r = subprocess.run(["secret-tool", "lookup", "service", "flamenco-wallpaper", "source", src],
                           capture_output=True, text=True, timeout=10)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    try:
        return str(json.loads(LIVE_KEY_FILE.read_text()).get(src, ""))
    except (OSError, ValueError):
        return ""


def live_key_file_write(src: str, key: str | None) -> None:
    try:
        data = json.loads(LIVE_KEY_FILE.read_text())
    except (OSError, ValueError):
        data = {}
    if key is None:
        if data.pop(src, None) is None:
            return
    else:
        data[src] = key
    LIVE_KEY_FILE.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(LIVE_KEY_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(data, f)
    os.chmod(LIVE_KEY_FILE, 0o600)


def live_key_set(src: str, key: str) -> str:
    if ai_keyring():
        r = subprocess.run(["secret-tool", "store", "--label", f"Flamenco wallpapers: {LIVE_SOURCES[src]['name']}",
                            "service", "flamenco-wallpaper", "source", src], input=key, text=True,
                           capture_output=True, timeout=30)
        if r.returncode == 0:
            live_key_file_write(src, None)
            return "keyring"
    live_key_file_write(src, key)
    return "file"


def live_key_clear(src: str) -> None:
    if ai_keyring():
        subprocess.run(["secret-tool", "clear", "service", "flamenco-wallpaper", "source", src], capture_output=True, timeout=10)
    live_key_file_write(src, None)


def live_fetch_json(url: str, headers: dict | None = None):
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8", errors="replace"))


def live_best(files: list[dict], max_w: int = 2560) -> dict | None:
    """The largest of `files` ({w, h, url}) no wider than max_w, else the smallest."""
    files = [f for f in files if f.get("url")]
    fit = [f for f in files if (f.get("w") or 0) <= max_w]
    if fit:
        return max(fit, key=lambda f: f.get("w") or 0)
    return min(files, key=lambda f: f.get("w") or 0) if files else None


def live_search(src: str, query: str, page: int) -> dict:
    import urllib.parse
    q = query.strip()
    out = []
    if src == "wikimedia":
        per = 24
        params = {"action": "query", "format": "json", "formatversion": "2", "generator": "search", "gsrnamespace": "6",
                  "gsrsearch": f"filetype:video filew:>1279 {q or 'nature'}", "gsrlimit": str(per), "gsroffset": str((page - 1) * per),
                  "prop": "videoinfo", "viprop": "url|size|mime|derivatives", "viurlwidth": "480"}
        d = live_fetch_json("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params))
        for pg in sorted((d.get("query") or {}).get("pages") or [], key=lambda x: x.get("index", 0)):
            vi = (pg.get("videoinfo") or [{}])[0]
            w, h = vi.get("width") or 0, vi.get("height") or 0
            if not w or w < h:
                continue
            files = [{"w": x.get("width") or 0, "h": x.get("height") or 0, "url": x.get("src", "")}
                     for x in vi.get("derivatives") or [] if "webm" in str(x.get("type", "")) or "mp4" in str(x.get("type", ""))]
            if vi.get("mime") in ("video/webm", "video/mp4"):
                files.append({"w": w, "h": h, "url": vi.get("url", "")})
            best = live_best(files)
            if not best:
                continue
            out.append({"id": str(pg.get("pageid")), "title": re.sub(r"^File:|\.[^.]+$", "", pg.get("title", "")),
                        "thumb": vi.get("thumburl", ""), "url": best["url"], "w": best["w"] or w, "h": best["h"] or h,
                        "duration": round(float(vi.get("duration") or 0)), "author": "", "page": vi.get("descriptionurl", "")})
        return {"results": out, "more": "continue" in d}
    key = live_key_get(src)
    if not key:
        return {"results": [], "more": False, "needKey": True,
                "error": f"{LIVE_SOURCES[src]['name']} needs a free API key: add it in Settings → Wallpaper → Live wallpapers"}
    if src == "pexels":
        per = 24
        if q:
            url = "https://api.pexels.com/videos/search?" + urllib.parse.urlencode({"query": q, "orientation": "landscape", "size": "large", "per_page": per, "page": page})
        else:
            url = "https://api.pexels.com/videos/popular?" + urllib.parse.urlencode({"min_width": 1920, "per_page": per, "page": page})
        d = live_fetch_json(url, {"Authorization": key})
        for v in d.get("videos") or []:
            files = [{"w": f.get("width") or 0, "h": f.get("height") or 0, "url": f.get("link", "")}
                     for f in v.get("video_files") or [] if f.get("file_type") == "video/mp4"]
            best = live_best(files)
            if best and (v.get("width") or 0) >= (v.get("height") or 0):
                out.append({"id": str(v.get("id")), "title": "", "thumb": v.get("image", ""), "url": best["url"], "w": best["w"], "h": best["h"],
                            "duration": int(v.get("duration") or 0), "author": (v.get("user") or {}).get("name", ""), "page": v.get("url", "")})
        return {"results": out, "more": bool(d.get("next_page"))}
    if src == "pixabay":
        per = 24
        url = "https://pixabay.com/api/videos/?" + urllib.parse.urlencode({"key": key, "q": q, "page": page, "per_page": per, "safesearch": "true", "order": "popular" if not q else "popular"})
        d = live_fetch_json(url)
        for v in d.get("hits") or []:
            vids = v.get("videos") or {}
            files = [{"w": f.get("width") or 0, "h": f.get("height") or 0, "url": f.get("url", "")} for f in vids.values() if isinstance(f, dict)]
            best = live_best(files)
            thumb = next((f.get("thumbnail") for f in (vids.get("medium"), vids.get("small"), vids.get("large")) if f and f.get("thumbnail")), "")
            if best and (best["w"] >= best["h"]):
                out.append({"id": str(v.get("id")), "title": str(v.get("tags", "")).split(",")[0], "thumb": thumb, "url": best["url"],
                            "w": best["w"], "h": best["h"], "duration": int(v.get("duration") or 0), "author": v.get("user", ""), "page": v.get("pageURL", "")})
        return {"results": out, "more": page * per < int(d.get("totalHits") or 0)}
    die(f"unknown source: {src} (wikimedia, pexels or pixabay)")


def live_poster(video: Path) -> Path | None:
    """Its still in ~/.cache/flamenco/live (the shell names it the same way: md5 of the path)."""
    import hashlib
    out = XDG_CACHE / "flamenco" / "live" / (hashlib.md5(str(video).encode()).hexdigest() + ".jpg")
    if out.is_file() and out.stat().st_size > 0:
        return out
    if not shutil.which("ffmpeg"):
        return None
    out.parent.mkdir(parents=True, exist_ok=True)
    base = ["ffmpeg", "-nostdin", "-loglevel", "error", "-y"]
    subprocess.run(base + ["-ss", "1", "-i", str(video), "-frames:v", "1", "-vf", "scale=min(2560\\,iw):-2", "-q:v", "3", str(out)], capture_output=True, timeout=60)
    if not (out.is_file() and out.stat().st_size > 0):
        subprocess.run(base + ["-i", str(video), "-frames:v", "1", "-q:v", "3", str(out)], capture_output=True, timeout=60)
    return out if out.is_file() and out.stat().st_size > 0 else None


def live_prepare(url: str) -> dict:
    import tempfile
    import urllib.parse
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or not parsed.netloc:
        die("live wallpaper downloads must use an https address")
    with tempfile.TemporaryDirectory(dir=get_stage()) as tmp:
        data = Path(tmp) / "files"
        data.mkdir()
        downloaded = data / "download"
        name, content_type = get_download(url, downloaded, LIVE_MAX_BYTES, return_content_type=True)
        ext = Path(urllib.parse.unquote(parsed.path)).suffix.lower()
        if ext not in LIVE_EXTS:
            ext = Path(name).suffix.lower()
        if ext not in LIVE_EXTS:
            ext = LIVE_TYPES.get(content_type, "")
            if not ext:
                die(f"that isn't a video or a GIF ({content_type}); live wallpapers are mp4, webm, mkv, mov or gif")
        stem = re.sub(r"[^\w.-]+", "-", Path(name or parsed.path).stem).strip("-.")[:80] or "live"
        filename = stem + ext
        downloaded.rename(data / filename)
        antivirus_scan(data)
        return pending_download_create("live", filename, data, {"filename": filename})


def live_commit(token: str) -> Path:
    data, metadata = pending_download_get(token, "live")
    antivirus_scan(data)
    dest = wallpaper_dir() / "live" / metadata["filename"]
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        shutil.move(str(data / metadata["filename"]), str(dest))
    pending_download_discard(token)
    if dest.suffix != ".gif":
        live_poster(dest)
    return dest


def cmd_live(args: list[str]) -> int:
    sub = args[0] if args else ""
    if sub == "search":
        src = args[1] if len(args) > 1 else "wikimedia"
        if src not in LIVE_SOURCES:
            die(f"unknown source: {src} (wikimedia, pexels or pixabay)")
        query = args[2] if len(args) > 2 else ""
        page = max(1, int(args[3])) if len(args) > 3 and args[3].isdigit() else 1
        try:
            res = live_search(src, query, page)
        except Exception as e:
            res = {"results": [], "more": False, "error": f"{LIVE_SOURCES[src]['name']}: {ai_http_error(e)}"}
        print(json.dumps(res))
        return 0
    if sub == "prepare" and len(args) > 1:
        print(json.dumps(live_prepare(args[1])))
        return 0
    if sub == "commit" and len(args) == 2:
        print(live_commit(args[1]))
        return 0
    if sub == "discard" and len(args) == 2:
        pending_download_discard(args[1])
        return 0
    if sub == "key" and len(args) > 1:
        src = args[1]
        if src not in LIVE_SOURCES or not LIVE_SOURCES[src]["key"]:
            die("API keys are for pexels and pixabay")
        if "--clear" in args:
            live_key_clear(src)
            print("cleared")
            return 0
        key = sys.stdin.readline().strip()
        if not key:
            die("no key given (pipe it in: flamenco live key pexels <<< KEY)")
        print(live_key_set(src, key))
        return 0
    if sub == "keys":
        print(json.dumps({s: bool(live_key_get(s)) for s, v in LIVE_SOURCES.items() if v["key"]}))
        return 0
    if sub == "poster" and len(args) > 1:
        p = live_poster(Path(os.path.abspath(os.path.expanduser(args[1]))))
        if not p:
            die("couldn't make a still (is ffmpeg installed?)")
        print(p)
        return 0
    die("usage: flamenco live search SOURCE [QUERY] [PAGE] | prepare URL | commit TOKEN | discard TOKEN | key SOURCE [--clear] | keys | poster VIDEO")


# ─────────────────────────────── region & language ───────────────────────────
# Settings → Region & Language: the system's language and its formats (dates,
# numbers, measurements, paper, money) with localectl, and turning on a language
# that isn't generated yet (/etc/locale.gen + locale-gen). Apps see it after logging in again.

LOCALE_RE = re.compile(r"^[A-Za-z]{2,3}(_[A-Z]{2})?(\.(UTF-8|utf8))?(@[a-z]+)?$")
LOCALE_FORMATS = ("LC_TIME", "LC_NUMERIC", "LC_MEASUREMENT", "LC_PAPER", "LC_MONETARY")


def region_state() -> dict:
    state = {"lang": "", "formats": "", "available": [], "installable": []}
    if shutil.which("localectl"):
        r = subprocess.run(["localectl", "status"], capture_output=True, text=True, timeout=10)
        vals = dict(re.findall(r"\b(LANG|LC_TIME)=(\S+)", r.stdout))
        state["lang"] = vals.get("LANG", "")
        state["formats"] = vals.get("LC_TIME", "")
        r = subprocess.run(["localectl", "list-locales"], capture_output=True, text=True, timeout=10)
        state["available"] = [l.strip() for l in r.stdout.splitlines() if LOCALE_RE.match(l.strip())]
    try:
        sup = Path("/usr/share/i18n/SUPPORTED").read_text().splitlines()
        state["installable"] = sorted({l.split()[0] for l in sup if l.split() and l.split()[0].endswith(".UTF-8")} - set(state["available"]))
    except OSError:
        pass
    if not state["lang"]:
        state["lang"] = os.environ.get("LANG", "")
    return state


def cmd_region(args: list[str]) -> int:
    sub = args[0] if args else ""
    if sub in ("", "status"):
        print(json.dumps(region_state()))
        return 0
    if sub == "set" and len(args) > 1:
        lang, fmt = args[1], args[2] if len(args) > 2 else ""
        for v in (lang, fmt):
            if v and not LOCALE_RE.match(v):
                die(f"not a locale: {v!r} (like en_GB.UTF-8)")
        assigns = [f"LANG={lang}"] + ([f"{k}={fmt}" for k in LOCALE_FORMATS] if fmt and fmt != lang else [])
        return privileged(["localectl", "set-locale", *assigns])
    if sub == "enable" and len(args) > 1:
        loc = args[1]
        if not LOCALE_RE.match(loc) or not loc.endswith("UTF-8"):
            die(f"not a UTF-8 locale: {loc!r} (like de_DE.UTF-8)")
        # uncomment its line in /etc/locale.gen (or add it), then generate it
        script = ('set -e; f=/etc/locale.gen; l="$1"; '
                  'if grep -q "^#\\s*$l\\b" "$f"; then sed -i "s/^#\\s*\\($l\\b.*\\)/\\1/" "$f"; '
                  'elif ! grep -q "^$l\\b" "$f"; then printf "%s UTF-8\\n" "$l" >> "$f"; fi; locale-gen')
        return privileged(["sh", "-c", script, "sh", loc])
    die("usage: flamenco region [status] | set LANG [FORMATS] | enable LOCALE")


# ─────────────────────────────── task manager ────────────────────────────────

def cmd_procs(args: list[str]) -> int:
    """Processes (JSON) for the task manager; `kill PID [term|kill]` ends one."""
    import signal
    if args[:1] == ["kill"] and len(args) > 1:
        if not args[1].isdigit() or int(args[1]) <= 1:
            die("not a process id")
        pid, how = int(args[1]), (args[2] if len(args) > 2 else "term")
        sig = signal.SIGKILL if how == "kill" else signal.SIGTERM
        try:
            os.kill(pid, sig)
        except PermissionError:
            # someone else's (root's…): asks for the password
            return privileged(["kill", "-KILL" if how == "kill" else "-TERM", "--", str(pid)])
        except ProcessLookupError:
            die("it isn't running any more")
        return 0
    r = subprocess.run(["ps", "-eo", "pid=,user:32=,pcpu=,pmem=,rss=,etimes=,comm=,args="], capture_output=True, text=True)
    me = os.environ.get("USER", "")
    out = []
    for l in r.stdout.splitlines():
        f = l.split(None, 7)
        if len(f) < 7 or not f[0].isdigit():
            continue
        pid, user, cpu, mem, rss, age, comm = f[:7]
        if comm.startswith("[") or int(pid) <= 2:
            continue                                  # kernel threads
        out.append({"pid": int(pid), "user": user, "cpu": float(cpu), "mem": float(mem), "rss": int(rss) * 1024,
                    "age": int(age), "name": comm, "cmd": (f[7] if len(f) > 7 else comm)[:300], "mine": user == me})
    print(json.dumps(out))
    return 0


# ─────────────────────────────── browser picker ──────────────────────────────
# "Ask which browser" (Settings → Default apps): a small handler set as the default
# for web links; each link opens the shell's picker (`flamenco open-url`), which then
# opens it with the chosen browser (`flamenco open-with`).

PICKER_DESKTOP = XDG_DATA / "applications" / "flamenco-browser-picker.desktop"
PICKER_PREV = CONFIG_DIR / "browser-before-picker"


def exec_args(path: Path, url: str) -> list[str]:
    """A desktop file's Exec line as arguments, with the URL in place of %u / %U / %f / %F."""
    cp = read_index(path)
    line = cp.get("Desktop Entry", "Exec", fallback="")
    out = []
    for a in shlex.split(line):
        if a in ("%u", "%U", "%f", "%F"):
            out.append(url)
        elif re.fullmatch(r"%[a-zA-Z]", a):
            continue
        else:
            out.append(a.replace("%%", "%"))
    if url not in out:
        out.append(url)
    return out


def cmd_browser(args: list[str], cmd: str) -> int:
    if cmd == "open-url":
        url = args[0] if args else ""
        if not re.match(r"^(https?|file|ftp)://|^about:|^mailto:", url):
            die("not a link")
        if is_running() and ipc("browser", "pick", url) == 0:
            return 0
        # the shell isn't there: the browser from before
        prev = PICKER_PREV.read_text().strip() if PICKER_PREV.is_file() else ""
        return cmd_browser([prev, url], "open-with") if prev else 1
    if cmd == "open-with" and len(args) == 2:
        did, url = args
        if not re.fullmatch(r"[\w.-]+\.desktop", did):
            die("not a desktop file id")
        f = next((d / "applications" / did for d in data_dirs() if (d / "applications" / did).is_file()), None)
        if not f or did == PICKER_DESKTOP.name:
            die(f"no app {did}")
        subprocess.Popen(exec_args(f, url), env={**os.environ, **(remote_state().get("env") or {})}, start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return 0
    if cmd == "browser-picker":
        on = (args[0] if args else "") == "on"
        if on:
            cur = subprocess.run(["xdg-settings", "get", "default-web-browser"], capture_output=True, text=True).stdout.strip() if shutil.which("xdg-settings") else ""
            if cur and cur != PICKER_DESKTOP.name:
                PICKER_PREV.parent.mkdir(parents=True, exist_ok=True)
                PICKER_PREV.write_text(cur + "\n")
            PICKER_DESKTOP.parent.mkdir(parents=True, exist_ok=True)
            PICKER_DESKTOP.write_text("[Desktop Entry]\nType=Application\nName=Ask which browser\nComment=Flamenco asks which browser opens the link\n"
                                      f"Exec={self_path()} open-url %u\nIcon=web-browser\nNoDisplay=true\n"
                                      "MimeType=x-scheme-handler/http;x-scheme-handler/https;text/html;\n")
            target = PICKER_DESKTOP.name
        else:
            target = PICKER_PREV.read_text().strip() if PICKER_PREV.is_file() else ""
        if target and shutil.which("xdg-settings"):
            subprocess.run(["xdg-settings", "set", "default-web-browser", target], capture_output=True)
        if target and shutil.which("xdg-mime"):
            subprocess.run(["xdg-mime", "default", target, "x-scheme-handler/http", "x-scheme-handler/https", "text/html"], capture_output=True)
        if not on:
            PICKER_DESKTOP.unlink(missing_ok=True)
        print("on" if on else "off")
        return 0
    die("usage: flamenco open-url URL | open-with DESKTOP_ID URL | browser-picker on|off")


# ─────────────────────────────── QR codes ────────────────────────────────────

def cmd_qr(args: list[str]) -> int:
    """A QR code (SVG, in the cache) of the text, or with --wifi of this Wi-Fi network."""
    import hashlib
    if not shutil.which("qrencode"):
        die("qrencode isn't installed (sudo pacman -S qrencode)")
    if args[:1] == ["--wifi"]:
        r = subprocess.run(["nmcli", "-t", "-f", "active,ssid", "dev", "wifi"], capture_output=True, text=True)
        ssid = next((nm_terse_fields(l)[1] for l in r.stdout.splitlines() if l.startswith("yes:")), "")
        if not ssid:
            die("not connected to a Wi-Fi network")
        r = subprocess.run(["nmcli", "-s", "-g", "802-11-wireless-security.psk,802-11-wireless-security.key-mgmt", "connection", "show", ssid],
                           capture_output=True, text=True)
        lines = r.stdout.splitlines()
        psk, mgmt = (lines + ["", ""])[:2]
        esc = lambda v: re.sub(r'([\\;,:"])', r"\\\1", v)
        kind = "nopass" if not psk else "SAE" if "sae" in mgmt else "WPA"
        text = f"WIFI:T:{kind};S:{esc(ssid)};" + (f"P:{esc(psk)};" if psk else "") + ";"
        label = ssid
    else:
        text = " ".join(args)
        label = ""
        if not text:
            die("usage: flamenco qr TEXT | --wifi")
    out = RUN_DIR / ("qr-" + hashlib.sha1(text.encode()).hexdigest()[:12] + ".svg")
    out.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["qrencode", "-t", "SVG", "-m", "2", "-o", str(out), "--", text], capture_output=True, text=True)
    if r.returncode != 0:
        die("qrencode failed: " + r.stderr.strip())
    os.chmod(out, 0o600)
    print(json.dumps({"path": str(out), "label": label}))
    return 0


# ─────────────────────────────── terminal sessions ───────────────────────────

def cmd_mux(args: list[str]) -> int:
    """tmux and zellij sessions, for the launcher's "@" search (JSON)."""
    out = []
    if shutil.which("tmux"):
        r = subprocess.run(["tmux", "list-sessions", "-F", "#{session_name}\t#{session_windows}\t#{session_attached}"], capture_output=True, text=True)
        for l in r.stdout.splitlines():
            name, wins, att = (l.split("\t") + ["", "", ""])[:3]
            out.append({"tool": "tmux", "name": name, "detail": f"{wins} windows" + (" · attached" if att not in ("", "0") else "")})
    if shutil.which("zellij"):
        r = subprocess.run(["zellij", "list-sessions", "-n"], capture_output=True, text=True)
        for l in r.stdout.splitlines():
            name = ANSI.sub("", l).split()[0] if l.strip() else ""
            if name:
                out.append({"tool": "zellij", "name": name, "detail": "exited" if "EXITED" in l else ""})
    print(json.dumps({"sessions": out, "tools": [t for t in ("tmux", "zellij") if shutil.which(t)]}))
    return 0


# ─────────────────────────────── file search ─────────────────────────────────
# The launcher's "/" search: files and folders in your home folder whose name has
# what's typed. plocate / locate when there's a database (instant), else fd, else a
# short walk (hidden folders skipped).

def file_search(query: str, limit: int = 40) -> list[dict]:
    import time
    q = query.strip()
    if not q:
        return []
    home = str(HOME)
    words = q.lower().split()
    hits: list[str] = []

    def keep(p: str) -> bool:
        if not p.startswith(home + "/") or "/." in p[len(home):]:
            return False
        name = os.path.basename(p).lower()
        return all(w in name for w in words)

    for tool in ("plocate", "locate"):
        if shutil.which(tool):
            r = subprocess.run([tool, "-i", "-l", "2000", "-b", "--", words[0]], capture_output=True, text=True, timeout=5)
            if r.returncode in (0, 1) and r.stdout:
                hits = [p for p in r.stdout.splitlines() if keep(p)]
                break
    if not hits and shutil.which("fd"):
        r = subprocess.run(["fd", "-i", "--max-results", "2000", "--", re.escape(words[0]), home], capture_output=True, text=True, timeout=5)
        hits = [p.rstrip("/") for p in r.stdout.splitlines() if keep(p.rstrip("/"))]
    if not hits:
        end = time.monotonic() + 1.5
        for dirpath, dirnames, filenames in os.walk(home):
            dirnames[:] = [d for d in dirnames if not d.startswith(".") and d not in ("node_modules", "__pycache__")]
            hits += [os.path.join(dirpath, n) for n in dirnames + filenames if keep(os.path.join(dirpath, n))]
            if len(hits) > 400 or time.monotonic() > end:
                break
    # names that start with it first, then shorter (closer to home) paths
    hits.sort(key=lambda p: (not os.path.basename(p).lower().startswith(words[0]), p.count("/"), len(p)))
    out = []
    for p in hits[:limit]:
        out.append({"path": p, "name": os.path.basename(p), "dir": os.path.dirname(p).replace(home, "~", 1), "folder": os.path.isdir(p)})
    return out


def cmd_files(args: list[str]) -> int:
    print(json.dumps(file_search(" ".join(args))))
    return 0


# ─────────────────────────────── lock keys ───────────────────────────────────
# Caps Lock and Num Lock for the toasts (and any widget that wants them): the
# keyboards' LEDs in sysfs (any keyboard's light on = on). niri doesn't report them.

def lock_leds() -> dict[str, list[Path]]:
    paths = {"caps": [], "num": []}
    for led in Path("/sys/class/leds").glob("*::*lock"):
        for kind in paths:
            if led.name.endswith(f"::{kind}lock"):
                paths[kind].append(led / "brightness")
    return paths


def lock_keys(leds: dict[str, list[Path]]) -> dict:
    state = {"caps": False, "num": False}
    for kind, paths in leds.items():
        for path in paths:
            try:
                if int(path.read_text().strip() or 0) > 0:
                    state[kind] = True
                    break
            except (OSError, ValueError):
                continue
    return state


def cmd_lockkeys(args: list[str]) -> int:
    import time
    if args[:1] != ["watch"]:
        print(json.dumps(lock_keys(lock_leds())))
        return 0
    last = None
    next_scan = 0
    end_with_parent()
    try:
        while True:
            # Poll known LEDs promptly but discover new keyboards less often.
            if time.monotonic() >= next_scan:
                leds = lock_leds()
                next_scan = time.monotonic() + 5
            now = lock_keys(leds)
            if now != last:
                print(json.dumps({**now, "initial": last is None}), flush=True)
                last = now
            time.sleep(0.25)
    except (KeyboardInterrupt, BrokenPipeError):
        return 0


# ─────────────────────────────── bluetooth ───────────────────────────────────
# Scanning and pairing for quick settings and Settings → Bluetooth. Pairing needs a
# BlueZ agent (to show or confirm a passkey, or ask for a PIN), which the shell
# doesn't have, so `bluetooth pair` runs bluetoothctl with its agent and passes its
# questions on as JSON lines; the answers come back on stdin ("yes", "no", a PIN).

BT_MAC = re.compile(r"^[0-9A-Fa-f]{2}(:[0-9A-Fa-f]{2}){5}$")
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x01|\x02|\r")


def bt_need() -> str:
    b = shutil.which("bluetoothctl")
    if not b:
        die("bluetoothctl isn't installed (bluez-utils)")
    return b


def bt_emit(**kw) -> None:
    print(json.dumps(kw), flush=True)


def bt_pair(mac: str, timeout: float = 90) -> int:
    """Pairs, trusts and connects `mac`, asking (JSON lines out, answers in) what the device asks."""
    import select
    import time
    proc = subprocess.Popen([bt_need()], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=0)
    os.set_blocking(proc.stdout.fileno(), False)

    def send(line: str) -> None:
        try:
            proc.stdin.write((line + "\n").encode())
            proc.stdin.flush()
        except (BrokenPipeError, OSError):
            pass

    def answer() -> str:
        """The shell's answer to a question (a line on our stdin), or "" if it gave up."""
        end = time.monotonic() + 60
        while time.monotonic() < end:
            r, _, _ = select.select([sys.stdin], [], [], 0.5)
            if r:
                return sys.stdin.readline().strip()
            if proc.poll() is not None:
                return ""
        return ""

    for c in ("agent KeyboardDisplay", "default-agent", "pairable on", f"pair {mac}"):
        send(c)
    bt_emit(event="pairing", mac=mac)
    buf, stage, deadline = "", "pair", time.monotonic() + timeout
    rules = [
        (r"Confirm passkey (\d+)|Request confirmation.*?(\d{6})", "confirm"),
        (r"Enter PIN code:", "pin"),
        (r"Enter passkey[^:]*:", "passkey"),
        (r"\[agent\] (?:Passkey|PIN code): (\d+)", "display"),
        (r"Authorize service", "authorize"),
        (r"Pairing successful|AlreadyExists", "paired"),
        (r"Failed to pair: (\S+)", "failed"),
        (r"Device [0-9A-F:]+ not available", "missing"),
        (r"Connection successful", "connected"),
        (r"Failed to connect: (\S+)", "noconnect"),
    ]
    try:
        while time.monotonic() < deadline and proc.poll() is None:
            r, _, _ = select.select([proc.stdout], [], [], 0.3)
            if r:
                try:
                    chunk = proc.stdout.read(4096) or b""
                except BlockingIOError:
                    chunk = b""
                buf += ANSI.sub("", chunk.decode("utf-8", errors="replace"))
            while True:
                hits = [(m.start(), kind, m) for rx, kind in rules if (m := re.search(rx, buf))]
                if not hits:
                    break
                _, kind, m = min(hits, key=lambda h: h[0])
                buf = buf[m.end():]
                code = next((g for g in m.groups() if g), "") if m.groups() else ""
                if kind == "confirm":
                    bt_emit(event="confirm", passkey=code)
                    send("yes" if answer() == "yes" else "no")
                elif kind in ("pin", "passkey"):
                    bt_emit(event=kind)
                    a = answer()
                    send(a if re.fullmatch(r"[0-9A-Za-z]{1,16}", a) else "")
                elif kind == "display":
                    bt_emit(event="display", passkey=code)
                elif kind == "authorize":
                    send("yes")
                elif kind == "paired" and stage == "pair":
                    stage = "connect"
                    bt_emit(event="paired")
                    send(f"trust {mac}")
                    send(f"connect {mac}")
                    deadline = time.monotonic() + 30
                elif kind == "failed":
                    bt_emit(event="error", message={"org.bluez.Error.AuthenticationFailed": "Pairing was refused or the code didn't match",
                                                    "org.bluez.Error.AuthenticationCanceled": "Pairing was canceled",
                                                    "org.bluez.Error.AuthenticationRejected": "Pairing was declined",
                                                    "org.bluez.Error.ConnectionAttemptFailed": "Couldn't reach it: is it in pairing mode and close by?",
                                                    "org.bluez.Error.AuthenticationTimeout": "It took too long"}.get(code, "Pairing failed (" + code + ")"))
                    return 1
                elif kind == "missing":
                    bt_emit(event="error", message="It isn't nearby any more: scan again and put it in pairing mode")
                    return 1
                elif kind == "connected" and stage == "connect":
                    bt_emit(event="done", connected=True)
                    return 0
                elif kind == "noconnect" and stage == "connect":
                    bt_emit(event="done", connected=False, message="Paired, but it didn't connect: try connecting it again")
                    return 0
        bt_emit(event="error", message="It took too long: put it in pairing mode and try again" if stage == "pair" else "Paired, but it didn't connect")
        return 1
    finally:
        send("quit")
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()


def cmd_bluetooth(args: list[str]) -> int:
    sub = args[0] if args else ""
    if sub == "scan":
        secs = int(args[1]) if len(args) > 1 and args[1].isdigit() else 30
        # discovery lasts while this runs; the devices show up in the shell as BlueZ finds them
        subprocess.run([bt_need(), "--timeout", str(max(5, min(300, secs))), "scan", "on"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return 0
    if sub == "signal":
        # every device's signal (RSSI, dBm) BlueZ knows, in one call: {address: rssi}
        out = {}
        if shutil.which("busctl"):
            r = subprocess.run(["busctl", "--system", "--json=short", "call", "org.bluez", "/", "org.freedesktop.DBus.ObjectManager", "GetManagedObjects"],
                               capture_output=True, text=True, timeout=10)
            try:
                objs = json.loads(r.stdout)["data"][0]
            except (ValueError, KeyError, IndexError, TypeError):
                objs = {}
            for ifaces in objs.values():
                dev = ifaces.get("org.bluez.Device1") or {}
                addr, rssi = (dev.get("Address") or {}).get("data"), (dev.get("RSSI") or {}).get("data")
                if addr and isinstance(rssi, int):
                    out[addr] = rssi
        print(json.dumps(out))
        return 0
    if sub == "unblock":
        if shutil.which("rfkill"):
            subprocess.run(["rfkill", "unblock", "bluetooth"], capture_output=True)
        subprocess.run([bt_need(), "power", "on"], capture_output=True, timeout=15)
        return 0
    if sub in ("pair", "remove", "connect", "disconnect") and len(args) > 1:
        mac = args[1]
        if not BT_MAC.match(mac):
            die("not a Bluetooth address (AA:BB:CC:DD:EE:FF)")
        if sub == "pair":
            return bt_pair(mac.upper())
        r = subprocess.run([bt_need(), sub, mac.upper()], capture_output=True, text=True, timeout=30)
        ok = re.search(r"successful|removed", r.stdout, re.I) is not None
        last = (ANSI.sub("", r.stdout).strip().splitlines() or [""])[-1]
        print(json.dumps({"ok": ok, "message": "" if ok else last}))
        return 0 if ok else 1
    die("usage: flamenco bluetooth scan [SECONDS] | pair MAC | connect MAC | disconnect MAC | remove MAC | signal | unblock")


# ─────────────────────────────── devices plugged in ──────────────────────────
# Settings → Notifications → Devices: a pop-up when a drive or an accessory is
# plugged in or taken out, like GNOME's. `devices watch` follows udev and prints
# one JSON line per thing a person would call a device: a USB stick is one "drive"
# (not a USB device, a disk and its partitions), hubs and the computer's own
# devices (webcam, fingerprint reader… on fixed ports, which come back after sleep)
# are left out. `devices open` mounts a drive and opens it; `devices eject` makes it
# safe to pull out (udisks, as GNOME does).

DEV_SETTLE = 1.2          # s to wait for a USB device's disk to show up (then it's a drive)


def dev_name(p: dict) -> str:
    def clean(v):
        return re.sub(r"\s+", " ", str(v or "").replace("_", " ").replace("\\x20", " ")).strip()
    model = clean(p.get("ID_MODEL_FROM_DATABASE") or p.get("ID_MODEL"))
    vendor = clean(p.get("ID_VENDOR_FROM_DATABASE") or p.get("ID_VENDOR"))
    if vendor and model and not model.lower().startswith(vendor.split(" ")[0].lower()):
        return f"{vendor} {model}"[:80]
    return (model or vendor or "USB device")[:80]


def dev_kind(p: dict) -> str:
    """What a USB device is, from its interface classes (and what udev knows)."""
    ifs = str(p.get("ID_USB_INTERFACES") or "")
    classes = {x[:2] for x in ifs.strip(":").split(":") if len(x) >= 2}
    if p.get("ID_MTP_DEVICE") == "1" or p.get("ID_MEDIA_PLAYER") or "06" in classes:
        return "phone"
    if ":030101" in ifs:
        return "keyboard"
    if ":030102" in ifs:
        return "mouse"
    if "03" in classes:
        return "input"
    if "0e" in classes:
        return "camera"
    if "01" in classes:
        return "audio"
    if "e0" in classes:
        return "bluetooth"
    if "07" in classes:
        return "printer"
    if "02" in classes or "0a" in classes:
        return "network"
    if "08" in classes:
        return "storage"
    return "device"


def dev_fixed(devpath: str) -> bool:
    """A device on one of the computer's own ports (sysfs says "fixed")."""
    try:
        return (Path("/sys") / devpath.lstrip("/") / "removable").read_text().strip() == "fixed"
    except OSError:
        return False


def dev_size(dev: str) -> str:
    r = subprocess.run(["lsblk", "-bdno", "SIZE", dev], capture_output=True, text=True) if shutil.which("lsblk") else None
    try:
        n = int(r.stdout.strip()) if r and r.returncode == 0 else 0
    except ValueError:
        n = 0
    if not n:
        return ""
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1000 or unit == "TB":
            return f"{n:.0f} {unit}" if unit == "B" or n >= 100 else f"{n:.1f} {unit}"
        n /= 1000
    return ""


def dev_block_wanted(p: dict) -> bool:
    name = Path(str(p.get("DEVNAME") or "")).name
    if re.match(r"(loop|ram|zram|dm-|nbd|md|sr)", name):
        return False
    return p.get("ID_BUS") == "usb" or "usb" in str(p.get("ID_PATH") or "") or name.startswith("mmcblk") or p.get("ID_DRIVE_FLASH_SD") == "1"


class DevWatch:
    """udev events in (one dict each), device events out (to `emit`)."""

    def __init__(self, emit, fixed: set[str] | None = None, now=None):
        import time
        self.emit = emit
        self.now = now or time.monotonic
        self.fixed = set(fixed or ())          # devpaths on fixed ports (from sysfs, kept for their removal)
        self.pending: list[tuple[float, dict]] = []    # USB devices waiting to see if they're a drive
        self.drives: dict[str, dict] = {}      # disk devpath → what was said about it
        self.recent: list[tuple[float, str]] = []      # disks seen lately (devpath), to drop their USB events

    def event(self, p: dict) -> None:
        action, sub, path = p.get("ACTION"), p.get("SUBSYSTEM"), str(p.get("DEVPATH") or "")
        if action not in ("add", "remove") or not path:
            return
        t = self.now()
        if sub == "usb" and p.get("DEVTYPE") == "usb_device":
            ifs = str(p.get("ID_USB_INTERFACES") or "")
            if re.search(r":09", ifs) or str(p.get("DEVPATH")).rstrip("/").split("/")[-1].startswith("usb"):
                return                                     # a hub, or the controller's own root hub
            if action == "add" and dev_fixed(path):
                self.fixed.add(path)
            if path in self.fixed:
                if action == "remove":
                    self.fixed.discard(path)
                return
            if any(d.startswith(path + "/") for _, d in self.recent):
                return                                     # its disk already said it
            self.pending.append((t, p))
            return
        if sub == "block" and p.get("DEVTYPE") == "disk" and dev_block_wanted(p):
            self.recent.append((t, path))
            self.pending = [(pt, pp) for pt, pp in self.pending if not path.startswith(str(pp.get("DEVPATH")) + "/")]
            dev = str(p.get("DEVNAME") or "")
            if action == "add":
                self.drives[path] = {"dev": dev, "name": dev_name(p), "t": t, "said": False, "label": ""}
            else:
                d = self.drives.pop(path, None)
                if d and not d["said"]:
                    return                                 # in and out within a second: nothing to say
                self.emit({"action": "removed", "kind": "drive", "name": (d or {}).get("label") or (d or {}).get("name") or dev_name(p),
                           "detail": "", "dev": dev})
            return
        if sub == "block" and p.get("DEVTYPE") == "partition" and action == "add":
            parent = path.rsplit("/", 1)[0]
            d = self.drives.get(parent)
            if d and not d["label"] and p.get("ID_FS_LABEL"):
                d["label"] = str(p.get("ID_FS_LABEL")).replace("\\x20", " ")[:80]
                d.setdefault("part", str(p.get("DEVNAME") or ""))

    def settling(self) -> bool:
        return bool(self.pending) or any(not d["said"] for d in self.drives.values())

    def tick(self) -> None:
        """Says what has settled: drives (after their partitions came), other devices."""
        t = self.now()
        self.recent = [(rt, d) for rt, d in self.recent if t - rt < 10]
        for path, d in self.drives.items():
            if not d["said"] and t - d["t"] >= DEV_SETTLE:
                d["said"] = True
                self.emit({"action": "added", "kind": "drive", "name": d["label"] or d["name"],
                           "detail": " · ".join(x for x in (d["name"] if d["label"] else "", dev_size(d["dev"]) if d["dev"] else "") if x),
                           "dev": d["dev"]})
        keep = []
        for pt, p in self.pending:
            if t - pt < DEV_SETTLE:
                keep.append((pt, p))
                continue
            kind = dev_kind(p)
            if kind == "storage":
                continue                                   # a drive whose disk didn't come: nothing to open
            self.emit({"action": "added" if p.get("ACTION") == "add" else "removed", "kind": kind, "name": dev_name(p), "detail": "", "dev": ""})
        self.pending = keep


def dev_records(stream):
    """udevadm monitor --property output → one dict per event."""
    cur: dict = {}
    for line in stream:
        line = line.rstrip("\n")
        if not line.strip():
            if cur:
                yield cur
            cur = {}
        elif "=" in line and not line.startswith(("UDEV", "KERNEL", "monitor")):
            k, _, v = line.partition("=")
            cur[k] = v
    if cur:
        yield cur


def dev_watch(stdin: bool = False) -> int:
    import threading
    import time
    import queue
    end_with_parent()
    out = lambda e: print(json.dumps(e), flush=True)
    fixed = set()
    for f in Path("/sys/bus/usb/devices").glob("*/removable"):
        try:
            if f.read_text().strip() == "fixed":
                fixed.add("/" + str(f.parent.resolve().relative_to("/sys")))
        except (OSError, ValueError):
            pass
    w = DevWatch(out, fixed)
    if stdin:
        src = sys.stdin
        proc = None
    else:
        if not shutil.which("udevadm"):
            die("udevadm isn't installed (it comes with systemd)")
        proc = subprocess.Popen(["udevadm", "monitor", "--udev", "--property", "--subsystem-match=usb/usb_device", "--subsystem-match=block"],
                                stdout=subprocess.PIPE, text=True, bufsize=1, preexec_fn=end_with_parent)
        src = proc.stdout
    q: queue.Queue = queue.Queue()

    def reader():
        for rec in dev_records(src):
            q.put(rec)
        q.put(None)
    threading.Thread(target=reader, daemon=True).start()
    try:
        while True:
            try:
                # asleep until something is plugged in; ticking only while one settles
                rec = q.get(timeout=0.25 if w.settling() else None)
            except queue.Empty:
                rec = False
            if rec is None:
                break
            if rec:
                w.event(rec)
            w.tick()
        # what's still waiting when the input ends (tests)
        import time
        time.sleep(DEV_SETTLE + 0.05) if stdin else None
        w.tick()
    except KeyboardInterrupt:
        pass
    finally:
        if proc:
            proc.terminate()
    return 0


def dev_partitions(dev: str) -> list[dict]:
    r = subprocess.run(["lsblk", "-Jpo", "NAME,FSTYPE,MOUNTPOINT,TYPE", dev], capture_output=True, text=True)
    if r.returncode != 0:
        die(f"no such drive: {dev}")
    out = []

    def walk(n):
        out.append(n)
        for c in n.get("children") or []:
            walk(c)
    for n in json.loads(r.stdout).get("blockdevices") or []:
        walk(n)
    return out


def dev_open(dev: str) -> str:
    """Mounts the drive's first filesystem (if it isn't) and gives back where."""
    parts = dev_partitions(dev)
    for p in parts:
        if p.get("mountpoint"):
            return p["mountpoint"]
    fs = next((p for p in parts if p.get("fstype") and p.get("fstype") not in ("swap", "crypto_LUKS")), None)
    if not fs:
        die("nothing on it to open (no filesystem Flamenco can mount)")
    if not shutil.which("udisksctl"):
        die("udisksctl isn't installed (udisks2), so drives can't be mounted from here")
    r = subprocess.run(["udisksctl", "mount", "-b", fs["name"], "--no-user-interaction"], capture_output=True, text=True, timeout=60)
    m = re.search(r" at (.+?)\.?$", r.stdout.strip())
    if r.returncode != 0 or not m:
        die("couldn't mount it: " + (r.stderr.strip() or r.stdout.strip()))
    return m.group(1)


def dev_eject(dev: str) -> None:
    if not shutil.which("udisksctl"):
        die("udisksctl isn't installed (udisks2)")
    for p in reversed(dev_partitions(dev)):
        if p.get("mountpoint"):
            r = subprocess.run(["udisksctl", "unmount", "-b", p["name"], "--no-user-interaction"], capture_output=True, text=True, timeout=120)
            if r.returncode != 0:
                die("it's still in use: " + (r.stderr.strip() or r.stdout.strip()))
    r = subprocess.run(["udisksctl", "power-off", "-b", dev, "--no-user-interaction"], capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        # some card readers can't be powered off; unmounted is safe enough to pull
        print("unmounted (it can't be powered off, but it's safe to remove)")
        return
    print("safe to remove")


def cmd_devices(args: list[str]) -> int:
    sub = args[0] if args else ""
    if sub == "watch":
        return dev_watch("--stdin" in args)
    if sub in ("open", "eject") and len(args) > 1:
        dev = args[1]
        if not re.fullmatch(r"/dev/[\w.-]+", dev):
            die("not a device (/dev/…)")
        if sub == "open":
            print(dev_open(dev))
        else:
            dev_eject(dev)
        return 0
    die("usage: flamenco devices watch | open /dev/DISK | eject /dev/DISK")


# ─────────────────────────────── get new stuff ───────────────────────────────
# Settings → Get themes: like KDE's "Get New…", one place to find and install icon
# and cursor themes, GTK themes, KDE color schemes and wallpapers (from the KDE
# Store, store.kde.org / pling) and fonts (from Fontsource, the Google Fonts
# catalog and more). Everything goes into your home folder only, unpacked in a
# private staging folder first (no paths or links outside it), and is recorded in
# ~/.local/share/flamenco/get.json so it can be removed again.

GET_KINDS = {
    "icons": {"name": "Icon themes", "cat": "132"},
    "cursors": {"name": "Cursors", "cat": "107"},
    "gtk": {"name": "GTK themes", "cat": "135"},
    "colors": {"name": "Color schemes", "cat": "112"},
    "wallpapers": {"name": "Wallpapers", "cat": "299"},
    "fonts": {"name": "Fonts", "cat": ""},
    "palettes": {"name": "Palettes", "cat": ""},
    # searched here; installed by `flamenco plymouth get` (it goes into /usr/share, as root)
    "plymouth": {"name": "Boot splashes (Plymouth)", "cat": "108"},
}
# shell color themes: DMS's theme registry, turned into Flamenco palettes
THEME_REGISTRY = "https://github.com/duxlabs-dev/dux-plugin-registry"
THEME_RAW = "https://raw.githubusercontent.com/duxlabs-dev/dux-plugin-registry/master/themes/"
PALETTE_DIR = CONFIG_DIR / "palettes"
PALETTE_ROLES = ("bg", "surface", "surfaceHigh", "surfaceHighest", "border", "text", "textDim", "accent", "onAccent",
                 "accent2", "accent3", "error", "warning", "success")


def dms_palette(theme: dict) -> dict:
    """A DMS theme.json → a Flamenco palette {name, dark, light}: its default flavor and accent for each mode."""
    def mode(m: str) -> dict:
        c = dict(theme.get(m) or {})
        var = theme.get("variants") or {}
        d = (var.get("defaults") or {}).get(m) or {}
        flavor = next((f for f in var.get("flavors") or [] if f.get("id") == d.get("flavor")), None)
        if flavor:
            c.update(flavor.get(m) or flavor.get("dark" if m == "dark" else "light") or {})
        accent = next((a for a in var.get("accents") or [] if a.get("id") == d.get("accent")), None)
        if accent:
            c.update(accent.get(d.get("flavor", "")) or accent.get(m) or {})
        ok = lambda k: isinstance(c.get(k), str) and re.fullmatch(r"#[0-9a-fA-F]{6}([0-9a-fA-F]{2})?", c[k])
        pick = lambda *ks, default="": next((c[k][:7] for k in ks if ok(k)), default)
        dark = m == "dark"
        bg = pick("background", "surface", default="#1e1e2e" if dark else "#f5f5f5")
        out = {
            "bg": bg,
            "surface": pick("surfaceContainer", "surface", default=bg),
            "surfaceHigh": pick("surfaceContainerHigh", "surfaceVariant", default=bg),
            "surfaceHighest": pick("surfaceContainerHighest", "surfaceContainerHigh", default=bg),
            "border": pick("outline", "outlineVariant", default="#555555" if dark else "#cccccc"),
            "text": pick("surfaceText", "backgroundText", default="#eeeeee" if dark else "#222222"),
            "textDim": pick("surfaceVariantText", "outline", default="#aaaaaa" if dark else "#666666"),
            "accent": pick("primary", default="#8caaee"),
            "onAccent": pick("primaryText", "onPrimary", default="#111111" if dark else "#ffffff"),
            "accent2": pick("secondary", "primary", default="#8caaee"),
            "accent3": pick("tertiary", "info", "secondary", "primary", default="#8caaee"),
            "error": pick("error", default="#e5534b"),
            "warning": pick("warning", default="#d29922"),
            "success": pick("success", default="#57ab5a"),
        }
        return out
    return {"name": str(theme.get("name") or theme.get("id") or "Theme")[:60], "dark": mode("dark"), "light": mode("light"),
            "author": str(theme.get("author", ""))[:60], "from": "dms"}


THEME_REPOS = XDG_CACHE / "flamenco" / "repos"


def theme_registry() -> Path:
    """The palette registry's files, downloaded again every six hours."""
    import hashlib
    import time
    url = THEME_REGISTRY
    name = re.sub(r"[^A-Za-z0-9._-]", "_", re.sub(r"^https?://", "", url).rstrip("/"))[:80]
    d = THEME_REPOS / (name + "-" + hashlib.sha1(url.encode()).hexdigest()[:6])
    if not shutil.which("git"):
        die(f"git isn't installed (it's needed to fetch palettes): {install_hint('git')}")
    if d.is_dir() and (d / ".git").is_dir():
        stamp = d / ".git" / "FETCH_HEAD"
        age = time.time() - (stamp.stat().st_mtime if stamp.exists() else (d / ".git").stat().st_mtime)
        if age > 6 * 3600:
            r = subprocess.run(["git", "-C", str(d), "fetch", "--depth", "1", "--", "origin", "HEAD"], capture_output=True, text=True)
            if r.returncode == 0:
                subprocess.run(["git", "-C", str(d), "reset", "--hard", "FETCH_HEAD"], capture_output=True)
            else:
                print(f"get: couldn't update {url}, using the copy from before", file=sys.stderr)
        return d
    THEME_REPOS.mkdir(parents=True, exist_ok=True)
    cmd = ["git", "clone", "--depth", "1", "--", url, str(d)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        shutil.rmtree(d, ignore_errors=True)
        die(f"couldn't download {url}: {(r.stderr.strip().splitlines() or ['git clone failed'])[-1]}")
    return d


def get_palettes(query: str, page: int) -> dict:
    repo = theme_registry()
    done = get_manifest().get("palettes", {})
    q = query.strip().lower()
    items = []
    for d in sorted((repo / "themes").iterdir() if (repo / "themes").is_dir() else []):
        try:
            t = json.loads((d / "theme.json").read_text())
        except (OSError, ValueError):
            continue
        sid = d.name
        if not GET_NAME.match(sid):
            continue
        name, desc = str(t.get("name") or sid), str(t.get("description") or "")
        if q and q not in (name + " " + desc + " " + sid).lower():
            continue
        prev = next((p for p in ("preview-dark.svg", "preview.svg", "preview-light.svg") if (d / p).is_file()), "")
        pal = dms_palette(t)
        items.append({"id": sid, "name": name, "author": str(t.get("author", "")), "summary": desc[:240],
                      "thumb": THEME_RAW + sid + "/" + prev if prev else "", "preview": "",
                      "page": "https://github.com/duxlabs-dev/dux-plugin-registry/tree/master/themes/" + sid,
                      "swatch": [pal["dark"][k] for k in ("bg", "surfaceHigh", "accent", "accent2", "accent3")],
                      "installed": sid in done, "ours": sid in done, "names": (done.get(sid) or {}).get("names", []), "files": []})
    per = 24
    return {"results": items[(page - 1) * per: page * per], "more": page * per < len(items), "total": len(items)}


def palettes_list() -> dict:
    """Saved palettes (~/.config/flamenco/palettes/*.json) for the shell: {"x-ID": {name, dark, light}}."""
    out = {}
    for f in sorted(PALETTE_DIR.glob("*.json")) if PALETTE_DIR.is_dir() else []:
        try:
            p = json.loads(f.read_text())
        except (OSError, ValueError):
            continue
        if not GET_NAME.match(f.stem) or not all(isinstance(p.get(m), dict) for m in ("dark", "light")):
            continue
        ok = lambda v: isinstance(v, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", v)
        clean = lambda m: {k: p[m][k] for k in PALETTE_ROLES if ok(p[m].get(k))}
        dark, light = clean("dark"), clean("light")
        if len(dark) == len(PALETTE_ROLES) and len(light) == len(PALETTE_ROLES):
            out["x-" + f.stem] = {"name": str(p.get("name") or f.stem)[:60], "dark": dark, "light": light}
    return out
GET_OCS = "https://api.kde-look.org/ocs/v1/content/data"
GET_MANIFEST = XDG_DATA / "flamenco" / "get.json"
GET_MAX_DOWNLOAD = 400 * 1024 * 1024
GET_MAX_UNPACKED = 2 * 1024 * 1024 * 1024
GET_MAX_FILES = 250_000
GET_NAME = re.compile(r"^[\w][\w.+ ()@,'-]{0,99}$")
GET_IMAGES = (".jpg", ".jpeg", ".png", ".webp", ".jxl", ".avif")
GET_POPULAR_FONTS = ["inter", "roboto", "open-sans", "lato", "montserrat", "poppins", "noto-sans", "jetbrains-mono", "fira-code",
                     "source-sans-3", "nunito", "raleway", "work-sans", "ibm-plex-sans", "manrope", "outfit", "dm-sans",
                     "space-grotesk", "ubuntu", "rubik", "playfair-display", "merriweather", "lora", "fira-sans", "geist"]


def get_dirs() -> dict[str, Path]:
    return {"icons": XDG_DATA / "icons", "cursors": XDG_DATA / "icons", "gtk": XDG_DATA / "themes",
            "colors": XDG_DATA / "color-schemes", "wallpapers": wallpaper_dir() / "kde-store", "fonts": XDG_DATA / "fonts" / "flamenco",
            "palettes": PALETTE_DIR}


def get_stage() -> Path:
    """Where downloads are unpacked before they're installed: only you can get in.
    Left-overs of an install that was cut off (over an hour old) are cleared."""
    import time
    d = XDG_CACHE / "flamenco" / "get"
    d.mkdir(parents=True, exist_ok=True)
    os.chmod(d, 0o700)
    for old in d.iterdir():
        try:
            if time.time() - old.lstat().st_mtime > 3600:
                shutil.rmtree(old) if old.is_dir() and not old.is_symlink() else old.unlink()
        except OSError:
            pass
    return d


def get_manifest() -> dict:
    try:
        m = json.loads(GET_MANIFEST.read_text())
        return m if isinstance(m, dict) else {}
    except (OSError, ValueError):
        return {}


def get_manifest_save(m: dict) -> None:
    GET_MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    tmp = GET_MANIFEST.with_name(GET_MANIFEST.name + ".tmp")
    tmp.write_text(json.dumps(m, indent=1))
    tmp.replace(GET_MANIFEST)


def get_plain(text: str, limit: int = 400) -> str:
    """Store descriptions are BBCode/HTML: just the words."""
    t = re.sub(r"<[^>]*>|\[/?[a-zA-Z*][^\]]*\]", " ", str(text or ""))
    t = re.sub(r"&(amp|lt|gt|quot|#39|nbsp);", lambda x: {"amp": "&", "lt": "<", "gt": ">", "quot": '"', "#39": "'", "nbsp": " "}[x.group(1)], t)
    t = re.sub(r"\s+", " ", t).strip()
    return t[:limit] + ("…" if len(t) > limit else "")


def get_https(url: str) -> str:
    import urllib.parse
    u = urllib.parse.urlparse(url)
    if u.scheme != "https" or not u.hostname or dav_local(u.hostname):
        die(f"won't download from {u.hostname or url!r} (only https:// on the internet)")
    # store links can have spaces and such in their file names
    return urllib.parse.urlunparse(u._replace(path=urllib.parse.quote(urllib.parse.unquote(u.path), safe="/@:+,;=~!$&'()*"),
                                               query=urllib.parse.quote(u.query, safe="=&/:+,;%@~!$'()*")))


def get_pick(kind: str, files: list[dict]) -> dict:
    """The file to install when none is chosen: the first that looks installable here
    (for wallpapers: the biggest picture, one without a logo if there is one)."""
    if kind == "wallpapers":
        pics = [f for f in files if f["name"].lower().endswith(GET_IMAGES)]
        if pics:
            return max(pics, key=lambda f: (not re.search(r"with[ _-]?logo", f["name"], re.I), f["size"]))
    want = {"colors": (".colors",), "wallpapers": GET_IMAGES}.get(kind, ())
    archives = (".tar.gz", ".tgz", ".tar.xz", ".txz", ".tar.bz2", ".tbz2", ".tar.zst", ".tar", ".zip")
    for f in files:
        low = f["name"].lower()
        if low.endswith(want + archives) and not re.search(r"windows|\bwin\b|macos|\.exe", low):
            return f
    return files[0]


def get_files(item: dict) -> list[dict]:
    out = []
    for n in range(1, 40):
        link = item.get(f"downloadlink{n}")
        if not link:
            if n > 1 and not item.get(f"downloadlink{n + 1}"):
                break
            continue
        name = str(item.get(f"downloadname{n}") or Path(str(link).split("?")[0]).name)
        out.append({"n": n, "name": name, "size": int(float(item.get(f"downloadsize{n}") or 0)) * 1024,
                    "url": str(link), "md5": str(item.get(f"downloadmd5sum{n}") or "")})
    return out


def get_ocs(kind: str, query: str, page: int, sort: str) -> dict:
    import urllib.parse
    per = 24
    params = {"categories": GET_KINDS[kind]["cat"], "format": "json", "pagesize": per, "page": page - 1,
              "sortmode": {"new": "new", "rating": "high", "downloads": "down"}.get(sort, "high")}
    if query.strip():
        params["search"] = query.strip()
    d = live_fetch_json(GET_OCS + "?" + urllib.parse.urlencode(params))
    done = get_manifest().get(kind, {})
    out = []
    for it in d.get("data") or []:
        sid = str(it.get("id", ""))
        files = get_files(it)
        out.append({"id": sid, "name": get_plain(it.get("name"), 80), "author": str(it.get("personid") or ""),
                    "summary": get_plain(it.get("summary") or it.get("description"), 240),
                    "thumb": str(it.get("smallpreviewpic1") or it.get("previewpic1") or ""),
                    "preview": str(it.get("previewpic1") or ""), "page": str(it.get("detailpage") or ""),
                    "downloads": int(it.get("downloads") or 0), "score": round(int(it.get("score") or 0) / 10, 1),
                    "updated": str(it.get("changed") or "")[:10], "version": str(it.get("version") or ""),
                    "files": [{k: f[k] for k in ("n", "name", "size")} for f in files],
                    "installed": sid in done, "ours": sid in done, "names": (done.get(sid) or {}).get("names", []),
                    "paths": (done.get(sid) or {}).get("paths", [])})
    total = int(d.get("totalitems") or 0)
    return {"results": out, "more": page * per < total, "total": total}


def get_font_list(refresh: bool = False) -> list[dict]:
    import time
    cache = XDG_CACHE / "flamenco" / "fontsource.json"
    try:
        if not refresh and time.time() - cache.stat().st_mtime < 86400:
            return json.loads(cache.read_text())
    except (OSError, ValueError):
        pass
    data = live_fetch_json("https://api.fontsource.org/v1/fonts?subsets=latin")
    if not isinstance(data, list):
        die("Fontsource sent something unexpected")
    data = [f for f in data if isinstance(f, dict) and GET_NAME.match(str(f.get("id", ""))) and f.get("type") in ("google", "other")]
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(data))
    return data


def get_fonts(query: str, page: int, category: str) -> dict:
    fonts = get_font_list()
    q = query.strip().lower()
    have = {f.lower() for f in font_families()}
    done = get_manifest().get("fonts", {})
    if category and category != "all":
        fonts = [f for f in fonts if f.get("category") == category]
    if q:
        fonts = sorted((f for f in fonts if q in str(f.get("family", "")).lower()),
                       key=lambda f: (not str(f.get("family", "")).lower().startswith(q), str(f.get("family", "")).lower()))
    else:
        rank = {fid: i for i, fid in enumerate(GET_POPULAR_FONTS)}
        fonts = sorted(fonts, key=lambda f: (rank.get(f.get("id"), len(rank)), str(f.get("family", "")).lower()))
    per = 30
    chunk = fonts[(page - 1) * per: page * per]
    out = [{"id": f["id"], "name": f.get("family", f["id"]), "author": f.get("license", ""), "summary": f.get("category", ""),
            "weights": f.get("weights") or [], "italic": "italic" in (f.get("styles") or []), "category": f.get("category", ""),
            "installed": f["id"] in done or str(f.get("family", "")).lower() in have, "ours": f["id"] in done,
            "names": [f.get("family", "")], "page": f"https://fontsource.org/fonts/{f['id']}"} for f in chunk]
    return {"results": out, "more": page * per < len(fonts), "total": len(fonts)}


def get_download(url: str, dest: Path, limit: int = GET_MAX_DOWNLOAD, return_content_type: bool = False) -> str | tuple[str, str]:
    """Saves `url` to `dest`; gives back the file name the server suggested."""
    import urllib.parse
    import urllib.request
    class Checked(urllib.request.HTTPRedirectHandler):
        # every redirect is checked too: https, and not to this computer or the home network
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            get_https(newurl)
            return super().redirect_request(req, fp, code, msg, headers, newurl)

    req = urllib.request.Request(get_https(url), headers={"User-Agent": UA})
    try:
        r = urllib.request.build_opener(Checked).open(req, timeout=60)
    except Exception as e:
        die(f"download failed: {ai_http_error(e)}")
    with r:
        content_type = r.headers.get_content_type()
        if int(r.headers.get("Content-Length") or 0) > limit:
            die(f"too big (the limit is {limit // 1048576} MB)")
        cd = r.headers.get("Content-Disposition") or ""
        m = re.search(r"filename\*?=(?:UTF-8'')?\"?([^\";]+)", cd)
        name = urllib.parse.unquote(m.group(1)) if m else Path(urllib.parse.unquote(urllib.parse.urlparse(r.geturl()).path)).name
        got = 0
        with open(dest, "wb") as f:
            while chunk := r.read(1 << 16):
                got += len(chunk)
                if got > limit:
                    die(f"too big (over {limit // 1048576} MB)")
                f.write(chunk)
    result = Path(name).name
    return (result, content_type) if return_content_type else result


def get_unpack(archive: Path, name: str, into: Path) -> None:
    """Unpacks into `into` only: no absolute paths, no `..`, no links or devices leading out, a size and count cap."""
    import tarfile
    import zipfile
    into.mkdir()
    low = name.lower()
    if zipfile.is_zipfile(archive):
        total = 0
        with zipfile.ZipFile(archive) as z:
            infos = z.infolist()
            if len(infos) > GET_MAX_FILES:
                die("too many files in the archive")
            for zi in infos:
                total += zi.file_size
                if total > GET_MAX_UNPACKED:
                    die("the archive unpacks too big")
                dest = (into / zi.filename).resolve()
                if not dest.is_relative_to(into.resolve()) or dest == into.resolve():
                    continue
                if (zi.external_attr >> 16) & 0o170000 == 0o120000:
                    continue                      # a link: skipped
                if zi.is_dir():
                    dest.mkdir(parents=True, exist_ok=True)
                    continue
                dest.parent.mkdir(parents=True, exist_ok=True)
                with z.open(zi) as src, open(dest, "wb") as out:
                    shutil.copyfileobj(src, out)
        return
    src = archive
    with open(archive, "rb") as fh:
        magic = fh.read(4)
    if low.endswith((".zst", ".tzst")) or magic == b"\x28\xb5\x2f\xfd":
        if not shutil.which("zstd"):
            die("this archive is zstd-compressed and zstd isn't installed")
        src = archive.with_suffix(".tar")
        subprocess.run(["zstd", "-q", "-d", "-f", "-o", str(src), "--", str(archive)], check=True, timeout=600)
    try:
        tf = tarfile.open(src, "r:*")
    except tarfile.TarError:
        die(f"can't unpack {name} (not a tar or zip archive)")
    with tf:
        members, total = [], 0
        for ti in tf:
            if len(members) >= GET_MAX_FILES:
                die("too many files in the archive")
            total += max(0, ti.size)
            if total > GET_MAX_UNPACKED:
                die("the archive unpacks too big")
            if ti.isfile() or ti.isdir() or ti.issym() or ti.islnk():
                members.append(ti)
        def safe(ti, path):
            # tar's "data" rules (nothing outside, no devices, no setuid…); what breaks them is left out
            try:
                return tarfile.data_filter(ti, path)
            except tarfile.FilterError:
                return None
        tf.extractall(into, members=members, filter=safe)


def get_safe_links(root: Path) -> None:
    """Drops any link that points outside `root` (or nowhere)."""
    base = root.resolve()
    for dirpath, dirnames, filenames in os.walk(root):
        for n in dirnames + filenames:
            p = Path(dirpath) / n
            if p.is_symlink():
                try:
                    ok = p.resolve(strict=True).is_relative_to(base)
                except (OSError, RuntimeError):
                    ok = False
                if not ok:
                    p.unlink()


def get_find(kind: str, root: Path) -> list[Path]:
    """The theme folders (or files) inside what was unpacked."""
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        d = Path(dirpath)
        dirnames[:] = [x for x in dirnames if not x.startswith(".") and x != "__MACOSX"]
        if kind in ("icons", "cursors"):
            if "index.theme" not in filenames and not (kind == "cursors" and "cursors" in dirnames):
                continue
            idx = read_index(d / "index.theme")
            has_icons = idx.has_section("Icon Theme") and idx.get("Icon Theme", "Directories", fallback="").strip()
            if (kind == "icons" and has_icons) or (kind == "cursors" and (d / "cursors").is_dir()):
                found.append(d)
                dirnames[:] = []
        elif kind == "gtk":
            if any((d / g / f).is_file() for g in ("gtk-3.0", "gtk-4.0") for f in ("gtk.css", "gtk-dark.css", "gtk.gresource")):
                found.append(d)
                dirnames[:] = []
        elif kind == "colors":
            found += [d / f for f in filenames if f.lower().endswith(".colors")]
        elif kind == "wallpapers":
            found += [d / f for f in filenames if f.lower().endswith(GET_IMAGES)]
    if kind == "wallpapers" and found:
        # a KDE wallpaper package has the picture in several sizes: keep the biggest
        found = [max(found, key=lambda p: p.stat().st_size)]
    return found


def get_place(src: Path, dest_dir: Path, owned: set[str]) -> Path | None:
    """Moves `src` into `dest_dir` under its own name; replaces only what Flamenco put there."""
    name = src.name
    if not GET_NAME.match(name):
        name = re.sub(r"[^\w.+ ()@,'-]+", "-", name).strip("-. ()@,'+")[:100]
        if not GET_NAME.match(name):
            name = "theme" + src.suffix.lower()
    dest = dest_dir / name
    if dest.exists() or dest.is_symlink():
        if str(dest) not in owned:
            # someone else's: left alone (the same file counts as there already)
            same = src.is_file() and dest.is_file() and not dest.is_symlink() and dest.read_bytes() == src.read_bytes()
            return dest if same else None
        shutil.rmtree(dest) if dest.is_dir() and not dest.is_symlink() else dest.unlink()
    dest_dir.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(dest))
    return dest


def get_prepare(kind: str, sid: str, n: int = 0) -> dict:
    import hashlib
    import tempfile
    import urllib.parse
    if kind == "fonts":
        fonts = {f["id"]: f for f in get_font_list()}
        font = fonts.get(sid)
        if not font:
            die(f"no font {sid!r} on Fontsource")
        styles = ["normal"] + (["italic"] if "italic" in (font.get("styles") or []) else [])
        weights = [int(w) for w in font.get("weights") or [400] if str(w).isdigit()][:9]
        with tempfile.TemporaryDirectory(dir=get_stage()) as tmp:
            data = Path(tmp) / "files"
            data.mkdir()
            for weight in weights:
                for style in styles:
                    name = f"{sid}-latin-{weight}-{style}.ttf"
                    get_download(f"https://cdn.jsdelivr.net/fontsource/fonts/{sid}@latest/latin-{weight}-{style}.ttf", data / name, 20 * 1024 * 1024)
                    if (data / name).read_bytes()[:4] not in (b"\x00\x01\x00\x00", b"OTTO", b"true"):
                        die("Fontsource sent something that isn't a font")
            antivirus_scan(data)
            result = pending_download_create("get:fonts", str(font.get("family", sid)), data, {"id": sid, "category": font.get("category", "")})
            return result
    if kind == "palettes":
        if not GET_NAME.match(sid):
            die("not a theme id")
        repo = theme_registry()
        theme_file = repo / "themes" / sid / "theme.json"
        try:
            theme = json.loads(theme_file.read_text())
        except (OSError, ValueError):
            die(f"no theme {sid!r} in the registry")
        with tempfile.TemporaryDirectory(dir=get_stage()) as tmp:
            data = Path(tmp) / "files"
            data.mkdir()
            shutil.copyfile(theme_file, data / "theme.json")
            antivirus_scan(data)
            return pending_download_create("get:palettes", str(theme.get("name") or sid), data, {"id": sid})
    if kind not in GET_KINDS or kind == "plymouth":
        die(f"can't prepare a download of {kind}")
    if not sid.isdigit():
        die("not a KDE Store id")
    item_data = live_fetch_json(f"{GET_OCS}/{sid}?" + urllib.parse.urlencode({"format": "json"})).get("data") or []
    item = item_data[0] if isinstance(item_data, list) else item_data
    if not item:
        die("not found in the KDE Store")
    files = get_files(item)
    if not files:
        die("it has no files to download")
    file = next((x for x in files if x["n"] == n), None) if n else get_pick(kind, files)
    if not file:
        die(f"it has no file {n}")
    with tempfile.TemporaryDirectory(dir=get_stage()) as tmp:
        tmp = Path(tmp)
        archive = tmp / "download"
        name = get_download(file["url"], archive) or file["name"]
        if file["md5"] and re.fullmatch(r"[0-9a-fA-F]{32}", file["md5"]):
            digest = hashlib.md5(archive.read_bytes()).hexdigest().lower()
            if digest != file["md5"].lower():
                die("the download doesn't match the store's checksum: not installed")
        antivirus_scan(archive)
        data = tmp / "files"
        if kind in ("colors", "wallpapers") and name.lower().endswith(".colors" if kind == "colors" else GET_IMAGES):
            data.mkdir()
            shutil.move(str(archive), str(data / Path(name).name))
        else:
            get_unpack(archive, name, data)
        get_safe_links(data)
        scripts = check_theme_scripts(data, kind)
        antivirus_scan(data)
        found = get_find(kind, data)
        if not found:
            die({"icons": "no icon theme (a folder with an index.theme) in that download",
                 "cursors": "no cursor theme (a folder with cursors/) in that download",
                 "gtk": "no GTK 3/4 theme in that download",
                 "colors": "no .colors file in that download",
                 "wallpapers": "no picture in that download"}[kind])
        result = pending_download_create(
            "get:" + kind, get_plain(item.get("name"), 80), data,
            {"id": sid, "file": file["name"], "version": str(item.get("version") or ""),
             "changed": str(item.get("changed") or ""), "scripts": scripts},
        )
        return {**result, "scriptCount": len(scripts)}


def get_commit(token: str) -> dict:
    stage, metadata = pending_download_get(token)
    kind = str(metadata.get("kind", "")).removeprefix("get:")
    stage, metadata = pending_download_get(token, "get:" + kind)
    # Recheck the current policy even when the download was prepared earlier.
    if check_theme_scripts(stage, kind) != metadata.get("scripts", {}):
        die("theme scripts changed since the scan; download it again")
    antivirus_scan(stage)
    sid = str(metadata.get("id", ""))
    data = stage
    if kind == "fonts":
        dest = XDG_DATA / "fonts" / "flamenco" / sid
        if dest.exists():
            shutil.rmtree(dest)
        dest.mkdir(parents=True)
        names = []
        for src in sorted(data.iterdir()):
            if src.is_file() and src.suffix.lower() == ".ttf":
                shutil.move(str(src), str(dest / src.name))
                names.append(src.stem)
        if not names:
            die("prepared font files are missing")
        if shutil.which("fc-cache"):
            subprocess.run(["fc-cache", "-f", str(dest)], capture_output=True, timeout=120)
        family = metadata["label"]
        manifest = get_manifest()
        manifest.setdefault("fonts", {})[sid] = {"name": family, "names": [family], "paths": [str(dest)], "file": f"{len(names)} files"}
        get_manifest_save(manifest)
        result = {"installed": True, "names": [family], "paths": [str(dest)], "skipped": []}
    elif kind == "palettes":
        try:
            theme = json.loads((data / "theme.json").read_text())
        except (OSError, ValueError):
            die("prepared palette data is missing")
        palette = dms_palette(theme)
        PALETTE_DIR.mkdir(parents=True, exist_ok=True)
        dest = PALETTE_DIR / f"{sid}.json"
        dest.write_text(json.dumps(palette, indent=1) + "\n")
        manifest = get_manifest()
        manifest.setdefault("palettes", {})[sid] = {"name": palette["name"], "names": ["x-" + sid], "paths": [str(dest)], "file": "theme.json"}
        get_manifest_save(manifest)
        result = {"installed": True, "names": ["x-" + sid], "paths": [str(dest)], "skipped": []}
    else:
        found = get_find(kind, data)
        if not found:
            die("prepared theme files are missing")
        manifest = get_manifest()
        owned = {p for e in manifest.get(kind, {}).values() for p in e.get("paths", [])}
        placed, skipped = [], []
        for src in found:
            dest = get_place(src, get_dirs()[kind], owned)
            (placed if dest else skipped).append(dest or src.name)
        if not placed:
            die("already there from somewhere else (not replaced): " + ", ".join(str(s) for s in skipped))
        names = [p.name if kind in ("icons", "cursors", "gtk") else p.stem if kind == "colors" else p.name for p in placed]
        manifest.setdefault(kind, {})[sid] = {"name": metadata["label"], "names": names, "paths": [str(p) for p in placed],
                                               "file": metadata["file"], "version": metadata["version"], "changed": metadata["changed"]}
        get_manifest_save(manifest)
        result = {"installed": True, "names": names, "paths": [str(p) for p in placed], "skipped": [str(s) for s in skipped]}
    pending_download_discard(token)
    return result


ANTIVIRUS_DB = Path("/var/lib/clamav")
ANTIVIRUS_MAX_DB_AGE = 7 * 24 * 60 * 60
PENDING_DOWNLOADS = XDG_CACHE / "flamenco" / "pending-downloads"


def antivirus_status() -> dict:
    scanner, sandbox, updater = (shutil.which(x) for x in ("clamscan", "bwrap", "freshclam"))
    databases = [p for p in ANTIVIRUS_DB.glob("*") if p.is_file() and p.suffix in (".cvd", ".cld")]
    newest = max((p.stat().st_mtime for p in databases), default=0)
    age = max(0, int(time.time() - newest)) if newest else None
    version = ""
    if scanner:
        try:
            p = subprocess.run([scanner, "--version"], capture_output=True, text=True, timeout=10)
            version = (p.stdout or p.stderr).strip().splitlines()[0] if p.returncode == 0 else ""
        except (OSError, subprocess.TimeoutExpired):
            pass
    ready = bool(scanner and sandbox and databases and age is not None and age <= ANTIVIRUS_MAX_DB_AGE and version)
    return {
        "ready": ready, "scanner": bool(scanner), "sandbox": bool(sandbox), "updater": bool(updater),
        "version": version, "databaseCount": len(databases), "databaseAgeSeconds": age,
        "databaseCurrent": bool(age is not None and age <= ANTIVIRUS_MAX_DB_AGE),
        "daemon": systemctl_state("clamav-daemon.service"),
        "updaterService": systemctl_state("clamav-freshclam.service"),
        "maxDatabaseAgeDays": 7,
    }


def antivirus_scan(path: Path) -> None:
    st = antivirus_status()
    if not st["scanner"]:
        die(f"ClamAV isn't installed ({install_hint('clamav')})")
    if not st["sandbox"]:
        die(f"Bubblewrap isn't installed ({install_hint('bubblewrap')})")
    if not st["databaseCount"]:
        die("ClamAV virus definitions are missing; update them in Settings → Antivirus")
    if not st["databaseCurrent"]:
        die("ClamAV virus definitions are more than 7 days old; update them in Settings → Antivirus")
    if not st["version"]:
        die("ClamAV couldn't start; check its installation and virus definitions")
    try:
        target = path.resolve(strict=True)
    except OSError as e:
        die(f"can't scan download: {e}")
    cmd = [
        shutil.which("bwrap"), "--unshare-all", "--die-with-parent", "--new-session",
        "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
        "--chdir", "/tmp", "--",
        shutil.which("clamscan"), "--no-summary", "--recursive=yes", "--scan-archive=yes",
        "--max-filesize=0", "--max-scansize=0", "--max-files=250000", "--max-recursion=100",
        "--", str(target),
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    except (OSError, subprocess.TimeoutExpired) as e:
        die(f"isolated ClamAV scan failed: {e}")
    if result.returncode == 1:
        die("ClamAV found a threat; the download was blocked" + (": " + result.stdout.strip().splitlines()[-1] if result.stdout.strip() else ""))
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip().splitlines()
        die("isolated ClamAV scan failed" + (": " + detail[-1] if detail else f" (exit {result.returncode})"))


def check_theme_scripts(root: Path, kind: str) -> dict[str, str]:
    allow = False
    if kind in ("icons", "cursors", "gtk"):
        try:
            settings = json.loads((CONFIG_DIR / "settings.json").read_text())
            allow = settings["security"]["allowThemeScripts"] is True
        except (OSError, ValueError, KeyError, TypeError):
            pass  # Missing or malformed settings keep the default block.
    return inspect_download_scripts(root, allow)


def reject_install_scripts(root: Path) -> None:
    inspect_download_scripts(root, False)


def inspect_download_scripts(root: Path, allow_shell: bool) -> dict[str, str]:
    """Record reviewed shell scripts by path and digest. Never run them."""
    import hashlib
    scripts = {}
    shell_suffixes = {".sh", ".bash", ".zsh", ".fish", ".command", ".ksh", ".dash"}
    for path in root.rglob("*"):
        if path.is_symlink() or not path.is_file():
            continue
        try:
            mode = path.stat().st_mode
            with path.open("rb") as f:
                first = f.readline(512).lower()
                suffix = path.suffix.lower() in shell_suffixes
                shebang = first.startswith(b"#!")
                if not (suffix or shebang or mode & 0o111):
                    continue
                shell = re.match(rb"^#!\s*(?:/[^\s]*/)?(?:env\s+(?:-s\s+)?)?(?:sh|bash|dash|zsh|fish|ksh)(?:\s|$)", first) if shebang else suffix
                if not allow_shell or not shell:
                    die(f"download contains an executable or script ({path.name}); it was not installed")
                # Bind confirmation to the scripts actually reviewed at prepare time.
                f.seek(0)
                digest = hashlib.sha256()
                for chunk in iter(lambda: f.read(65536), b""):
                    if b"\0" in chunk:
                        die(f"binary file disguised as a script ({path.name}); it was not installed")
                    digest.update(chunk)
                if mode & 0o7111:
                    path.chmod(mode & 0o666)
                scripts[path.relative_to(root).as_posix()] = digest.hexdigest()
        except OSError as e:
            die(f"can't inspect downloaded file {path.name}: {e}")
    return scripts


def pending_download_dir() -> Path:
    PENDING_DOWNLOADS.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(PENDING_DOWNLOADS, 0o700)
    for d in PENDING_DOWNLOADS.iterdir():
        try:
            if d.is_dir() and not d.is_symlink() and time.time() - d.stat().st_mtime > 24 * 60 * 60:
                shutil.rmtree(d)
        except OSError:
            continue
    return PENDING_DOWNLOADS


def pending_download_create(kind: str, label: str, data: Path, metadata: dict) -> dict:
    import secrets
    token = secrets.token_urlsafe(24)
    dest = pending_download_dir() / token
    dest.mkdir(mode=0o700)
    shutil.move(str(data), str(dest / "data"))
    (dest / "metadata.json").write_text(json.dumps({"kind": kind, "label": label, **metadata}) + "\n")
    return {"token": token, "kind": kind, "label": label, "scan": "clean"}


def pending_download_get(token: str, kind: str = "") -> tuple[Path, dict]:
    if not re.fullmatch(r"[A-Za-z0-9_-]{20,64}", token):
        die("invalid or expired download confirmation")
    d = pending_download_dir() / token
    try:
        if d.is_symlink() or not d.is_dir() or time.time() - d.stat().st_mtime > 24 * 60 * 60:
            die("download confirmation expired; download it again")
        metadata = json.loads((d / "metadata.json").read_text())
    except (OSError, ValueError):
        die("download confirmation expired; download it again")
    if (kind and metadata.get("kind") != kind) or not (d / "data").exists():
        die("download confirmation doesn't match this item")
    return d / "data", metadata


def pending_download_discard(token: str) -> None:
    if not re.fullmatch(r"[A-Za-z0-9_-]{20,64}", token):
        die("invalid download confirmation")
    d = pending_download_dir() / token
    if d.is_symlink():
        die("invalid download confirmation")
    if d.exists():
        shutil.rmtree(d)


def cmd_antivirus(args: list[str]) -> int:
    sub = args[0] if args else "status"
    if sub == "status":
        st = antivirus_status()
        print(json.dumps(st) if "--json" in args else "\n".join(f"{k}: {v}" for k, v in st.items()))
        return 0
    if sub == "update":
        if not shutil.which("freshclam"):
            die(f"freshclam isn't installed ({install_hint('clamav')})")
        service = systemctl_state("clamav-freshclam.service")
        if service.get("active"):
            # Stop the daemon briefly so the foreground updater can own the
            # database lock and report its progress to the Settings process.
            script = ("systemctl stop clamav-freshclam.service || exit $?; "
                      "trap 'systemctl start clamav-freshclam.service' EXIT; "
                      "freshclam --stdout --verbose")
            return privileged(["sh", "-c", script])
        return privileged(["freshclam", "--stdout", "--verbose"])
    die("usage: flamenco antivirus status [--json] | update")


def get_remove(kind: str, sid: str) -> dict:
    m = get_manifest()
    e = m.get(kind, {}).pop(sid, None)
    if not e:
        die("that wasn't installed from here")
    # where it may be: its folder (wallpapers went straight into the wallpaper folder before 0.51.1)
    roots = {get_dirs()[kind].resolve()} | ({wallpaper_dir().resolve()} if kind == "wallpapers" else set())
    gone = []
    for p in map(Path, e.get("paths", [])):
        # only straight inside the folder it was put in
        if p.parent.resolve() not in roots or not GET_NAME.match(p.name):
            continue
        if p.is_symlink() or p.is_file():
            p.unlink()
        elif p.is_dir():
            shutil.rmtree(p)
        else:
            continue
        gone.append(str(p))
    get_manifest_save(m)
    if kind == "fonts" and shutil.which("fc-cache"):
        subprocess.run(["fc-cache", "-f"], capture_output=True, timeout=300)
    return {"removed": gone, "names": e.get("names", [])}


def cmd_get(args: list[str]) -> int:
    sub = args[0] if args else ""
    kind = args[1] if len(args) > 1 else ""
    if sub == "kinds":
        print(json.dumps([{"id": k, "name": v["name"]} for k, v in GET_KINDS.items()]))
        return 0
    if sub == "list":
        print(json.dumps(get_manifest()))
        return 0
    if sub == "palettes":
        print(json.dumps(palettes_list()))
        return 0
    if sub not in ("search", "prepare", "commit", "discard", "install", "remove") or (sub in ("search", "prepare", "remove", "install") and kind not in GET_KINDS):
        die("usage: flamenco get search KIND [QUERY] [PAGE] [SORT|CATEGORY] | prepare KIND ID [FILE] | commit TOKEN | discard TOKEN | remove KIND ID | list | kinds\n"
            "  KIND: " + ", ".join(GET_KINDS) + "; SORT (store): rating, downloads, new; CATEGORY (fonts): sans-serif, serif, monospace, display, handwriting")
    if sub == "search":
        query = args[2] if len(args) > 2 else ""
        page = max(1, int(args[3])) if len(args) > 3 and args[3].isdigit() else 1
        extra = args[4] if len(args) > 4 else ""
        try:
            res = get_fonts(query, page, extra) if kind == "fonts" else get_palettes(query, page) if kind == "palettes" else get_ocs(kind, query, page, extra)
        except Exception as e:
            res = {"results": [], "more": False, "error": f"{({'fonts': 'Fontsource', 'palettes': 'The theme registry'}).get(kind, 'KDE Store')}: {ai_http_error(e)}"}
        print(json.dumps(res))
        return 0
    if sub == "commit" and len(args) == 2:
        print(json.dumps(get_commit(args[1])))
        return 0
    if sub == "discard" and len(args) == 2:
        pending_download_discard(args[1])
        return 0
    if sub == "prepare":
        if len(args) < 3:
            die("usage: flamenco get prepare KIND ID [FILE]")
        n = int(args[3]) if len(args) > 3 and args[3].isdigit() else 0
        print(json.dumps(get_prepare(kind, args[2], n)))
        return 0
    if len(args) < 3:
        die(f"usage: flamenco get {sub} KIND ID")
    if sub == "remove":
        print(json.dumps(get_remove(kind, args[2])))
        return 0
    if sub == "install":
        die("direct installation is disabled; prepare the download, review the clean scan, then confirm it in Settings")
    die("direct installation is disabled; prepare the download, review the clean scan, then confirm it in Settings")


# ─────────────────────────────── boot splash (Plymouth) ──────────────────────
# Settings → Boot splash: the installed Plymouth themes with a picture of each,
# switching (plymouth-set-default-theme -R, which rebuilds the initramfs), a short
# test run, and themes from the KDE Store's "Plymouth Themes" (searched with
# `flamenco get search plymouth`). Themes live in /usr/share/plymouth/themes, so
# everything that changes them needs root: the shell runs these in a terminal.
# Store downloads are unpacked as you, in the private staging folder, and only the
# theme folders found there are copied in; get.json remembers them so Remove only
# takes away what came from here.

PLYMOUTH_THEMES = Path("/usr/share/plymouth/themes")
PLYMOUTH_CONF = Path("/etc/plymouth/plymouthd.conf")
PLYMOUTH_PICS = (".png", ".jpg", ".jpeg", ".webp", ".svg")


def plymouth_read(f: Path) -> dict:
    cp = configparser.RawConfigParser(strict=False, interpolation=None)
    cp.optionxform = str
    try:
        cp.read(f, encoding="utf-8")
    except (configparser.Error, UnicodeDecodeError, OSError):
        return {}
    return dict(cp.items("Plymouth Theme")) if cp.has_section("Plymouth Theme") else {}


def plymouth_picture(d: Path) -> str:
    """The best stand-in for a preview a theme folder has: a preview or screenshot,
    else a background, else a logo, else its biggest picture. (Animated themes are
    numbered frames: the middle one of the longest run is better than the first.)"""
    pics = []
    for root, dirs, files in os.walk(d):
        if len(Path(root).relative_to(d).parts) > 2:
            dirs[:] = []
            continue
        pics += [Path(root) / f for f in files if f.lower().endswith(PLYMOUTH_PICS)]
    if not pics:
        return ""
    def rank(f: Path):
        n = f.stem.lower()
        for i, words in enumerate((("preview", "screenshot"), ("background", "wallpaper", "bg"), ("logo", "watermark", "splash"))):
            if any(w in n for w in words):
                return (0, i, -f.stat().st_size)
        return (1, 0, -f.stat().st_size)
    best = min(pics, key=rank)
    if rank(best)[0] == 1:
        # frames like progress-0001.png / throbber-12.png: take one from the middle
        runs: dict[str, list[Path]] = {}
        for f in pics:
            m = re.fullmatch(r"(.*?)[-_]?\d+", f.stem)
            if m:
                runs.setdefault(str(f.parent / m.group(1)), []).append(f)
        if runs:
            run = sorted(max(runs.values(), key=len))
            if len(run) > 3:
                return str(run[len(run) // 2])
    return str(best)


def plymouth_current() -> str:
    if shutil.which("plymouth-set-default-theme"):
        cur = run_out(["plymouth-set-default-theme"]).strip()
        if cur:
            return cur
    for f in (PLYMOUTH_CONF, Path("/usr/share/plymouth/plymouthd.defaults")):
        try:
            m = re.search(r"(?m)^\s*Theme\s*=\s*(\S+)", f.read_text())
        except OSError:
            continue
        if m:
            return m.group(1)
    return ""


def plymouth_themes() -> list[dict]:
    if not PLYMOUTH_THEMES.is_dir():
        return []
    ours = {Path(pp).name: sid for sid, e in get_manifest().get("plymouth", {}).items() for pp in e.get("paths", [])}
    out = []
    for d in sorted(PLYMOUTH_THEMES.iterdir(), key=lambda x: x.name.lower()):
        f = d / f"{d.name}.plymouth"
        if not f.is_file():
            f = next(iter(sorted(d.glob("*.plymouth"))), None) if d.is_dir() else None
        if not f:
            continue
        info = plymouth_read(f)
        out.append({"id": d.name, "name": info.get("Name") or d.name, "description": get_plain(info.get("Description", ""), 240),
                    "module": info.get("ModuleName", ""), "picture": plymouth_picture(d), "path": str(d),
                    "storeId": ours.get(d.name, "")})
    return out


def plymouth_status() -> dict:
    hooks = ""
    try:
        m = re.search(r"(?m)^\s*HOOKS\s*=\s*\(([^)]*)\)", Path("/etc/mkinitcpio.conf").read_text())
        hooks = m.group(1) if m else ""
    except OSError:
        pass
    for f in sorted(Path("/etc/mkinitcpio.conf.d").glob("*.conf")) if Path("/etc/mkinitcpio.conf.d").is_dir() else []:
        try:
            m = re.search(r"(?m)^\s*HOOKS\s*=\s*\(([^)]*)\)", f.read_text())
            hooks = m.group(1) if m else hooks
        except OSError:
            pass
    try:
        cmdline = Path("/proc/cmdline").read_text().split()
    except OSError:
        cmdline = []
    dracut = bool(shutil.which("dracut")) and not shutil.which("mkinitcpio")
    return {
        "installed": bool(shutil.which("plymouthd") or shutil.which("plymouth-set-default-theme")),
        "canSet": bool(shutil.which("plymouth-set-default-theme")),
        "current": plymouth_current(),
        "themes": plymouth_themes(),
        "dir": str(PLYMOUTH_THEMES),
        # the splash only shows when the initramfs has it and the kernel is asked for it
        "initramfs": "dracut" if dracut else "mkinitcpio" if shutil.which("mkinitcpio") else "",
        "hook": True if dracut else ("plymouth" in hooks.split() or "sd-plymouth" in hooks.split()) if hooks else None,
        "splashArg": "splash" in cmdline,
        "quietArg": "quiet" in cmdline,
        "installHint": install_hint("plymouth"),
    }


def plymouth_check_name(name: str) -> Path:
    if not re.fullmatch(r"[\w][\w.+-]{0,99}", name or ""):
        die(f"not a theme name: {name!r}")
    d = PLYMOUTH_THEMES / name
    if not d.is_dir():
        die(f"no Plymouth theme {name!r} in {PLYMOUTH_THEMES}")
    return d


def plymouth_set(name: str) -> int:
    plymouth_check_name(name)
    if not shutil.which("plymouth-set-default-theme"):
        die(f"plymouth-set-default-theme isn't installed ({install_hint('plymouth')})")
    print(f"Setting the boot splash to {name} and rebuilding the initramfs (this takes a little while)…")
    if privileged(["plymouth-set-default-theme", "-R", name]) != 0:
        die("couldn't set the boot splash")
    print(f"plymouth: {name} shows from the next boot")
    return 0


def plymouth_test(name: str, seconds: int) -> int:
    """Shows `name` for a few seconds: plymouthd on this screen, then quits. The default
    theme is switched for the test (without rebuilding) and put back afterwards."""
    plymouth_check_name(name)
    if not shutil.which("plymouthd"):
        die(f"plymouthd isn't installed ({install_hint('plymouth')})")
    seconds = max(2, min(30, seconds))
    script = (
        'cur=$(plymouth-set-default-theme 2>/dev/null); '
        'restore() { [ -n "$cur" ] && [ "$cur" != "$1" ] && plymouth-set-default-theme "$cur"; }; '
        "trap 'plymouth --quit 2>/dev/null; restore \"$1\"' EXIT INT TERM; "
        '[ "$cur" != "$1" ] && plymouth-set-default-theme "$1"; '
        'plymouthd --tty=/dev/tty63 --mode=boot || exit 1; '
        'plymouth --show-splash; '
        'for i in $(seq 1 "$2"); do plymouth --update=test$i; sleep 1; done'
    )
    print(f"Showing {name} for {seconds} seconds. Your desktop comes back on its own.")
    return privileged(["sh", "-c", script, "sh", name, str(seconds)])


def plymouth_find(root: Path) -> list[Path]:
    """Theme folders in what was unpacked: folders with a NAME.plymouth (any .plymouth will do)."""
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [x for x in dirnames if not x.startswith(".") and x != "__MACOSX"]
        if any(f.endswith(".plymouth") for f in filenames):
            found.append(Path(dirpath))
            dirnames[:] = []
    return found


def plymouth_place(found: list[Path], sid: str, label: str, version: str = "") -> int:
    """Copies the theme folders into /usr/share/plymouth/themes as root. A folder already
    there is only replaced when it came from here."""
    m = get_manifest()
    owned = {Path(pp).name for e in m.get("plymouth", {}).values() for pp in e.get("paths", [])}
    placed, skipped = [], []
    for src in found:
        plym = sorted(src.glob("*.plymouth"))
        # the folder must carry the theme's name: its ImageDir/ScriptFile point at /usr/share/plymouth/themes/NAME
        name = next((f.stem for f in plym if f.stem == src.name), plym[0].stem if plym else src.name)
        if not re.fullmatch(r"[\w][\w.+-]{0,99}", name):
            skipped.append(f"{src.name} (odd name)")
            continue
        dest = PLYMOUTH_THEMES / name
        if dest.exists() and name not in owned:
            skipped.append(f"{name} (already installed from elsewhere)")
            continue
        script = 'rm -rf -- "$2" && mkdir -p -- "$(dirname "$2")" && cp -r --no-preserve=mode,ownership -- "$1" "$2" && chmod -R u=rwX,go=rX -- "$2"'
        if privileged(["sh", "-c", script, "sh", str(src), str(dest)]) != 0:
            die(f"couldn't copy {name} into {PLYMOUTH_THEMES}")
        placed.append(dest)
    if not placed:
        die("no theme installed: " + (", ".join(skipped) if skipped else "nothing to install"))
    if sid:
        m.setdefault("plymouth", {})[sid] = {"name": label, "names": [p.name for p in placed], "paths": [str(p) for p in placed], "version": version}
        get_manifest_save(m)
    for p in placed:
        print(f"plymouth: installed {p.name} into {PLYMOUTH_THEMES}")
    for sk in skipped:
        print(f"plymouth: skipped {sk}")
    print("Pick it in Settings → Boot splash to use it.")
    return 0


def plymouth_prepare(sid: str, n: int = 0) -> dict:
    import hashlib
    import tempfile
    import urllib.parse
    if not sid.isdigit():
        die("not a KDE Store id")
    items = live_fetch_json(f"{GET_OCS}/{sid}?" + urllib.parse.urlencode({"format": "json"})).get("data") or []
    item = items[0] if isinstance(items, list) else items
    if not item:
        die("not found in the KDE Store")
    files = get_files(item)
    if not files:
        die("it has no files to download")
    file = next((x for x in files if x["n"] == n), None) if n else get_pick("plymouth", files)
    if not file:
        die(f"it has no file {n}")
    label = get_plain(item.get("name"), 80)
    with tempfile.TemporaryDirectory(dir=get_stage()) as tmp:
        tmp = Path(tmp)
        archive = tmp / "download"
        name = get_download(file["url"], archive)
        if file["md5"] and re.fullmatch(r"[0-9a-fA-F]{32}", file["md5"]):
            if hashlib.md5(archive.read_bytes()).hexdigest().lower() != file["md5"].lower():
                die("the download doesn't match the store's checksum: not installed")
        antivirus_scan(archive)
        data = tmp / "files"
        get_unpack(archive, name or file["name"], data)
        get_safe_links(data)
        reject_install_scripts(data)
        antivirus_scan(data)
        if not plymouth_find(data):
            die("no Plymouth theme (a folder with a .plymouth file) in that download")
        return pending_download_create("plymouth", label, data, {
            "id": sid, "version": str(item.get("version") or ""), "file": file["name"],
        })


def plymouth_prepare_file(archive: Path) -> dict:
    import tempfile
    if not archive.is_file():
        die(f"no such file: {archive}")
    with tempfile.TemporaryDirectory(dir=get_stage()) as tmp:
        tmp = Path(tmp)
        antivirus_scan(archive)
        data = tmp / "files"
        get_unpack(archive, archive.name, data)
        get_safe_links(data)
        reject_install_scripts(data)
        antivirus_scan(data)
        if not plymouth_find(data):
            die("no Plymouth theme (a folder with a .plymouth file) in that archive")
        return pending_download_create("plymouth", archive.name, data, {"id": "file:" + archive.name, "version": ""})


def plymouth_commit(token: str) -> int:
    data, metadata = pending_download_get(token, "plymouth")
    reject_install_scripts(data)
    antivirus_scan(data)
    result = plymouth_place(plymouth_find(data), str(metadata["id"]), str(metadata["label"]), str(metadata.get("version", "")))
    pending_download_discard(token)
    return result


def plymouth_remove(name: str) -> int:
    d = plymouth_check_name(name)
    m = get_manifest()
    sid = next((k for k, e in m.get("plymouth", {}).items() if str(d) in e.get("paths", [])), None)
    if sid is None:
        die(f"{name} wasn't installed from Flamenco; remove it with your package manager")
    if plymouth_current() == name:
        die(f"{name} is the boot splash in use: pick another one first")
    if privileged(["rm", "-rf", "--", str(d)]) != 0:
        die(f"couldn't remove {d}")
    e = m["plymouth"][sid]
    e["paths"] = [pp for pp in e.get("paths", []) if pp != str(d)]
    if not e["paths"]:
        del m["plymouth"][sid]
    get_manifest_save(m)
    print(f"plymouth: removed {name}")
    return 0


def cmd_plymouth(args: list[str]) -> int:
    sub = args[0] if args else "status"
    if sub == "status":
        st = plymouth_status()
        if "--json" in args:
            print(json.dumps(st))
            return 0
        if not st["installed"]:
            print(f"Plymouth isn't installed ({st['installHint']})")
        print(f"current: {st['current'] or '(none)'}")
        for t in st["themes"]:
            print(("* " if t["id"] == st["current"] else "  ") + t["id"] + (f"  ({t['name']})" if t["name"] != t["id"] else ""))
        return 0
    if sub == "set" and len(args) == 2:
        return plymouth_set(args[1])
    if sub == "test" and len(args) in (2, 3):
        return plymouth_test(args[1], int(args[2]) if len(args) == 3 and args[2].isdigit() else 6)
    if sub == "prepare" and len(args) in (2, 3):
        print(json.dumps(plymouth_prepare(args[1], int(args[2]) if len(args) == 3 and args[2].isdigit() else 0)))
        return 0
    if sub == "prepare-file" and len(args) == 2:
        print(json.dumps(plymouth_prepare_file(Path(args[1]).expanduser())))
        return 0
    if sub == "commit" and len(args) == 2:
        return plymouth_commit(args[1])
    if sub == "discard" and len(args) == 2:
        pending_download_discard(args[1])
        return 0
    if sub in ("get", "install"):
        die("direct installation is disabled; prepare the download, review the clean scan, then confirm it in Settings")
    if sub == "remove" and len(args) == 2:
        return plymouth_remove(args[1])
    die("usage: flamenco plymouth status [--json] | set THEME | test THEME [SECONDS] | prepare STORE_ID [N] | prepare-file ARCHIVE | commit TOKEN | discard TOKEN | remove THEME")


# ─────────────────────────────── Standalone Super ───────────────────────────
SUPER_BIND = 'Mod { release { spawn "flamenco" "ipc" "superKey" "tap"; }; }'


def native_super_supported() -> bool:
    # Probe the syntax instead of guessing which builds have release binds.
    if compositor() == "umbriel":
        return True
    if compositor() != "niri" or not shutil.which("niri"):
        return False
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        probe = Path(tmp) / "config.kdl"
        probe.write_text("binds {\n    " + SUPER_BIND + "\n}\n")
        return niri_validate(probe)


def configure_super(enabled: bool) -> bool:
    if compositor() == "umbriel":
        wm = Umbriel()
        if not wm.linked():
            return False
        if bool(wm.state().get("superKey")) != enabled:
            wm.update(superKey=enabled)
        return enabled
    if compositor() != "niri" or not NIRI_CONFIG.is_file():
        return False
    old = NIRI_CONFIG.read_text()
    line = "    " + SUPER_BIND + "\n"
    if not enabled:
        new = "".join(row for row in old.splitlines(keepends=True) if row.strip() != SUPER_BIND)
        write_niri_config(new, old)
        return False
    if not native_super_supported():
        return False
    if SUPER_BIND in (l.strip() for l in old.splitlines()):
        return True
    block = kdl_block(old, "binds")
    if block:
        start = block[1] + 1
        new = old[:start] + "\n" + line + old[start:].removeprefix("\n")
    else:
        new = old.rstrip() + "\n\nbinds {\n" + line + "}\n"
    write_niri_config(new, old)
    return True


# Fallback for compositors without release binds.
INPUT_DIR = Path(os.environ.get("FLAMENCO_INPUT_DIR", "/dev/input"))
SYS_INPUT = Path(os.environ.get("FLAMENCO_SYS_INPUT", "/sys/class/input"))
EV_KEY, EV_REL = 1, 2
KEY_META = {125, 126}                      # KEY_LEFTMETA, KEY_RIGHTMETA
BTN_LEFT = 272
REL_WHEELS = {6, 8, 11, 12}                # (H)WHEEL and their hi-res versions


def input_devices() -> list[Path]:
    """Event devices with a Super key (keyboards) or buttons (mice, touchpads)."""
    bits = 8 * struct_size("l")
    out = []
    for dev in sorted(INPUT_DIR.glob("event*"), key=lambda d: int(re.sub(r"\D", "", d.name) or 0)):
        try:
            words = (SYS_INPUT / dev.name / "device/capabilities/key").read_text().split()
        except OSError:
            continue
        caps = 0
        for w in words:
            caps = (caps << bits) | int(w, 16)
        if any(caps >> k & 1 for k in (*KEY_META, BTN_LEFT)):
            out.append(dev)
    return out


def struct_size(fmt: str) -> int:
    import struct
    return struct.calcsize(fmt)


class SuperTap:
    """Feed it input events; it says when one was the end of a lone Super tap."""

    def __init__(self, max_hold: float = 0.6):
        self.max_hold = max_hold
        self.held: set[int] = set()
        self.since: float | None = None    # when the tap started; None = not a tap

    def feed(self, t: float, kind: int, code: int, value: int) -> bool:
        if kind == EV_REL:
            if code in REL_WHEELS:         # Super+scroll
                self.since = None
            return False
        if kind != EV_KEY or value == 2:   # autorepeat
            return False
        meta = code in KEY_META
        if value == 1:
            others = self.held - KEY_META
            if meta and not others:
                if self.since is None:
                    self.since = t
            else:                          # Super+key, Super+click, or Ctrl+Super…
                self.since = None
            self.held.add(code)
            return False
        self.held.discard(code)
        if not meta:
            return False
        tap = self.since is not None and not (self.held & KEY_META) and t - self.since <= self.max_hold
        if tap or not (self.held & KEY_META):
            self.since = None
        return tap


def cmd_super_watch(args: list[str]) -> int:
    if args in (["--configure"], ["--disable"]):
        enabled = args == ["--configure"]
        native = configure_super(enabled)
        return 2 if enabled and not native else 0
    import select
    import struct
    ev = struct.Struct("llHHi")
    max_hold = 0.6
    if "--max-hold" in args:
        i = args.index("--max-hold")
        try:
            max_hold = max(0.1, min(5.0, float(args[i + 1])))
        except (IndexError, ValueError):
            die("usage: flamenco super-watch [--max-hold SECONDS]")
    end_with_parent()
    tap = SuperTap(max_hold)
    fds: dict[Path, int] = {}
    said = ""

    def say(line: str):
        nonlocal said
        if line != said:
            said = line
            print(line, flush=True)

    def rescan():
        denied = 0
        for dev in input_devices():
            if dev in fds:
                continue
            try:
                fds[dev] = os.open(dev, os.O_RDONLY | os.O_NONBLOCK)
            except PermissionError:
                denied += 1
            except OSError:
                pass
        if fds:
            say(f"ready {len(fds)}")
        elif denied:
            say("error permission")
        else:
            say("error no-keyboard")

    rescan()
    if not fds and said == "error permission":
        print("flamenco: no access to /dev/input: add yourself to the input group, then log out and back in", file=sys.stderr)
        return 3
    try:
        while True:
            ready, _, _ = select.select(list(fds.values()), [], [], 3.0)
            if not ready:
                rescan()                    # keyboards plugged in since
                continue
            for dev, fd in list(fds.items()):
                if fd not in ready:
                    continue
                try:
                    data = os.read(fd, ev.size * 64)
                except BlockingIOError:
                    continue
                except OSError:
                    data = b""
                if not data:                # unplugged: forget what it was holding
                    os.close(fd)
                    del fds[dev]
                    tap.held.clear()
                    tap.since = None
                    continue
                for off in range(0, len(data) - ev.size + 1, ev.size):
                    sec, usec, kind, code, value = ev.unpack_from(data, off)
                    if tap.feed(sec + usec / 1e6, kind, code, value):
                        print("tap", flush=True)
    except (KeyboardInterrupt, BrokenPipeError):
        return 0


# ─────────────────────────────── fingerprints (fprintd) ──────────────────────
# Enrolling goes through fprintd's own tools (fprintd-list / -enroll / -delete),
# which talk to fprintd over D-Bus as you; polkit lets the active session manage
# its own prints. Nothing here touches /etc/pam.d: the lock screen uses its own
# PAM file (shell/assets/pam/fingerprint), and greetd's is only read.

FINGERS = ("right-index-finger", "left-index-finger", "right-thumb", "left-thumb",
           "right-middle-finger", "left-middle-finger", "right-ring-finger", "left-ring-finger",
           "right-little-finger", "left-little-finger")
ENROLL_FAIL = ("enroll-failed", "enroll-data-full", "enroll-disconnected", "enroll-unknown-error", "enroll-duplicate")
PAM_DIR = Path(os.environ.get("FLAMENCO_PAM_DIR", "/etc/pam.d"))


def pam_uses(service: str, module: str, depth: int = 0) -> bool:
    """True if /etc/pam.d/SERVICE's auth stack loads MODULE, following include / substack."""
    if depth > 6:
        return False
    try:
        text = (PAM_DIR / service).read_text(errors="ignore")
    except OSError:
        return False
    for line in text.splitlines():
        words = line.split("#", 1)[0].split()
        if not words:
            continue
        if words[0] == "@include" and len(words) > 1 and pam_uses(words[1], module, depth + 1):
            return True
        if words[0].lstrip("-") != "auth" or len(words) < 3:
            continue
        if words[1] in ("include", "substack"):
            if pam_uses(words[2], module, depth + 1):
                return True
        elif any(os.path.basename(w) == module for w in words[2:]):
            return True
    return False


def fprint_props(path: str) -> dict:
    out = run_out(["gdbus", "introspect", "--system", "--dest", "net.reactivated.Fprint", "--object-path", path, "--only-properties"])
    props = dict(re.findall(r"readonly \w+ ([\w-]+) = '?([^';]*)'?;", out))
    try:
        stages = int(props.get("num-enroll-stages", "0"))
    except ValueError:
        stages = 0
    return {"device": props.get("name", ""), "stages": max(stages, 0), "scanType": props.get("scan-type", "")}


def fprint_status() -> dict:
    me = os.environ.get("USER") or HOME.name
    st = {"installed": shutil.which("fprintd-list") is not None, "user": me, "device": "", "path": "", "stages": 0,
          "scanType": "", "fingers": [], "error": "",
          "pam": {"login": pam_uses("login", "pam_fprintd.so"), "greetd": pam_uses("greetd", "pam_fprintd.so")}}
    if not st["installed"]:
        return st
    try:
        p = subprocess.run(["fprintd-list", me], capture_output=True, text=True, timeout=15)
        text = p.stdout + p.stderr
    except (OSError, subprocess.TimeoutExpired) as e:
        st["error"] = f"fprintd didn't answer: {e}"
        return st
    if re.search(r"No devices available", text):
        st["error"] = "no reader"
        return st
    m = re.search(r"^Device at (\S+)", text, re.M)
    if m:
        st["path"] = m.group(1)
        st.update(fprint_props(m.group(1)))
    if not st["device"]:
        d = re.search(r"Fingerprints for user \S+ on (.+?) \((\w+)\):", text) or re.search(r"has no fingers enrolled for (.+?)\.?\s*$", text, re.M)
        if d:
            st["device"] = d.group(1)
            if d.lastindex and d.lastindex > 1:
                st["scanType"] = d.group(2)
    st["fingers"] = [f for f in re.findall(r"^\s*- #\d+: (\S+)", text, re.M) if f in FINGERS]
    if not st["device"] and p.returncode != 0:
        st["error"] = text.strip().splitlines()[-1] if text.strip() else f"fprintd-list exited with {p.returncode}"
    return st


def fprint_enroll(finger: str) -> int:
    """Run fprintd-enroll, printing one line per event: KIND <TAB> DETAIL.
    KIND is start | stage | retry | done | fail | info."""
    import signal
    me = os.environ.get("USER") or HOME.name
    proc = subprocess.Popen(["fprintd-enroll", "-f", finger, me], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)

    # cancelling (SIGTERM from the settings page) must release the reader too
    def stop(*_):
        proc.terminate()
        sys.exit(130)
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)

    result = ""
    for line in proc.stdout:
        line = line.strip()
        m = re.search(r"Enroll result: (\S+)", line)
        if m:
            result = m.group(1)
            kind = "done" if result == "enroll-completed" else "stage" if result == "enroll-stage-passed" \
                else "fail" if result in ENROLL_FAIL else "retry"
            print(f"{kind}\t{result}", flush=True)
        elif line.startswith("Enrolling"):
            print(f"start\t{finger}", flush=True)
        elif line and not line.startswith(("Using device", "found ")):
            print(f"info\t{line}", flush=True)
    rc = proc.wait()
    if result != "enroll-completed":
        if not result:
            print("fail\tno-result", flush=True)
        return rc or 1
    return 0


def cmd_fingerprint(args: list[str]) -> int:
    sub = args[0] if args else "status"
    if sub == "status":
        print(json.dumps(fprint_status(), indent=None if "--json" in args else 2))
        return 0
    if sub not in ("enroll", "delete"):
        die("usage: flamenco fingerprint status [--json] | enroll FINGER | delete FINGER|all")
    if not shutil.which("fprintd-list"):
        die(f"fprintd isn't installed ({install_hint('fprintd')})")
    target = args[1] if len(args) > 1 else ""
    if sub == "enroll":
        if target not in FINGERS:
            die("finger must be one of: " + ", ".join(FINGERS))
        return fprint_enroll(target)
    if target != "all" and target not in FINGERS:
        die("finger must be 'all' or one of: " + ", ".join(FINGERS))
    me = os.environ.get("USER") or HOME.name
    cmd = ["fprintd-delete", me] + ([] if target == "all" else ["-f", target])
    rc = subprocess.run(cmd).returncode
    if rc != 0:
        die("fprintd-delete failed" + ("" if target == "all" else " (fprintd older than 1.92 can only remove all fingers)"))
    return 0


# ─────────────────────────────── portals (screen sharing) ────────────────────
# Which xdg-desktop-portal backend handles each feature is set per desktop in
# ~/.config/xdg-desktop-portal/{niri,hyprland}-portals.conf.

PORTAL_CONF = XDG_CONFIG / f"xdg-desktop-portal/{compositor()}-portals.conf"
# the backend that can capture the screen on each compositor
CAPTURE_PORTALS = {"niri": "gnome", "hyprland": "hyprland", "umbriel": "umbriel", "sway": "wlr", "mango": "wlr",
                   "scroll": "wlr", "labwc": "wlr"}
PORTAL_IFACES = {
    "ScreenCast": "org.freedesktop.impl.portal.ScreenCast",
    "Screenshot": "org.freedesktop.impl.portal.Screenshot",
    "FileChooser": "org.freedesktop.impl.portal.FileChooser",
}
# What else a capture backend does that no other one can on its compositor. Our file replaces
# the packaged one, which finds these through its default.
PORTAL_EXTRAS = {"umbriel": ("GlobalShortcuts", "InputCapture")}
# How well each backend's screen capture works on niri.
PORTAL_NIRI = {
    "gnome": ("works", "screens and single windows (needs GNOME libraries)"),
    "wlr": ("no", "not supported by Flamenco's screen-sharing settings"),
    "kde": ("no", "its screen capture needs KWin (Plasma's own compositor); its file chooser and other dialogs are fine"),
    "cosmic": ("no", "relies on COSMIC compositor protocols niri doesn't implement"),
    "hyprland": ("works" if os.environ.get("HYPRLAND_INSTANCE_SIGNATURE") else "no", "screens and windows on Hyprland" if os.environ.get("HYPRLAND_INSTANCE_SIGNATURE") else "Hyprland only"),
    "umbriel": ("no", "Umbriel only"),
    "gtk": ("n/a", "file chooser, settings and other basics; no screen capture"),
}
if compositor() in ("umbriel", "sway", "mango", "scroll", "labwc"):
    PORTAL_NIRI["gnome"] = ("no", "its screen capture needs niri or GNOME; its file chooser is fine")
    PORTAL_NIRI[CAPTURE_PORTALS[compositor()]] = ("works", f"screen sharing on {compositor().capitalize()}")
if compositor() == "niri":
    PORTAL_NIRI["kde"] = ("no", "not offered on niri: use the GNOME or GTK file picker")
PORTAL_PACKAGES = {"gnome": "xdg-desktop-portal-gnome", "hyprland": "xdg-desktop-portal-hyprland",
                   "kde": "xdg-desktop-portal-kde",
                   "umbriel": "xdg-desktop-portal-umbriel", "wlr": "xdg-desktop-portal-wlr",
                   "gtk": "xdg-desktop-portal-gtk", "cosmic": "xdg-desktop-portal-cosmic"}


def installed_portals() -> list[dict]:
    found = {}
    for d in data_dirs():
        pdir = d / "xdg-desktop-portal/portals"
        if not pdir.is_dir():
            continue
        for f in sorted(pdir.glob("*.portal")):
            if f.stem in found:
                continue
            cp = read_index(f)
            sec = "portal"
            ifaces = [i.strip() for i in cp.get(sec, "Interfaces", fallback="").split(";") if i.strip()]
            found[f.stem] = {"name": f.stem, "interfaces": [i.rsplit(".", 1)[-1] for i in ifaces],
                             "niri": PORTAL_NIRI.get(f.stem, ("unknown", ""))[0],
                             "note": PORTAL_NIRI.get(f.stem, ("unknown", ""))[1]}
    return sorted(found.values(), key=lambda p: p["name"])


def read_portal_conf(path: Path) -> dict:
    cp = read_index(path) if path.is_file() else configparser.RawConfigParser()
    if not cp.has_section("preferred"):
        return {}
    out, names = {}, {p["name"] for p in installed_portals()}
    for k, v in cp.items("preferred"):
        # a list is tried in order, so what's in use is the first one that is installed
        listed = [n.strip() for n in v.split(";") if n.strip()]
        out["default" if k == "default" else k.rsplit(".", 1)[-1]] = next((n for n in listed if n in names), (listed or [""])[0])
    return out


def effective_portals() -> dict:
    """User config if present, else the one the current desktop ships."""
    packaged = (d / "xdg-desktop-portal" / PORTAL_CONF.name for d in data_dirs())
    f = next((f for f in (PORTAL_CONF, *packaged) if f.is_file()), None)
    if not f:
        return {"source": ""}
    conf = read_portal_conf(f)
    # Umbriel's and niri's packaged files name their capture backend only as the default
    if conf.get("default") == CAPTURE_PORTALS[compositor()]:
        conf = {"ScreenCast": conf["default"], "Screenshot": conf["default"], **conf}
    return {"source": str(f), **conf}


def portals_diagnose() -> int:
    """What's actually serving screen sharing, and what the portals logged: for a frozen
    or failing share, run it while sharing (or right after)."""
    def run(*cmd, timeout=10):
        try:
            r = subprocess.run(list(cmd), capture_output=True, text=True, timeout=timeout)
            return (r.stdout + r.stderr).strip()
        except (OSError, subprocess.TimeoutExpired) as e:
            return f"({e})"
    print("== Flamenco", VERSION, "on", compositor())
    print("== portal config:", effective_portals())
    print("== installed backends:", ", ".join(p["name"] for p in installed_portals()) or "none")
    # which backends are running right now (two answering ScreenCast is the classic problem)
    procs = "\n".join(l[:140] for l in run("ps", "-eo", "comm=,args=").splitlines() if l.startswith(("xdg-desktop-por", ".xdg-desktop-po")))
    print("== running portal processes:\n" + (procs or "(none)"))
    for unit in ("xdg-desktop-portal", "xdg-desktop-portal-wlr", "xdg-desktop-portal-gnome",
                 "xdg-desktop-portal-hyprland", "xdg-desktop-portal-umbriel", "plasma-xdg-desktop-portal-kde"):
        print(f"== {unit}: " + run("systemctl", "--user", "is-active", unit + ".service"))
    for b in ("niri", "Hyprland", "umbriel", "sway", "scroll", "labwc"):
        if shutil.which(b):
            print(f"== {b}:", run(b, "--version").splitlines()[0] if run(b, "--version") else "?")
    xdpw = next((p for p in ("/usr/lib/xdg-desktop-portal-wlr", "/usr/libexec/xdg-desktop-portal-wlr") if Path(p).exists()), "")
    if xdpw:
        print("== xdpw:", run(xdpw, "--version") or "?")
    if shutil.which("lspci"):
        print("== GPUs:\n" + run("sh", "-c", "lspci | grep -Ei 'vga|3d|display'"))
    if shutil.which("pw-cli"):
        print("== PipeWire:", run("pw-cli", "info", "0").splitlines()[0:4])
    if shutil.which("journalctl"):
        print("== recent portal logs:")
        print(run("journalctl", "--user", "-b", "--no-pager", "-n", "60", "-u", "xdg-desktop-portal-wlr.service",
                  "-u", "xdg-desktop-portal.service", "-u", "xdg-desktop-portal-gnome.service",
                  "-u", "xdg-desktop-portal-hyprland.service", "-u", "xdg-desktop-portal-umbriel.service", timeout=20))
    return 0


PORTAL_UNITS = {"wlr": "xdg-desktop-portal-wlr.service", "gnome": "xdg-desktop-portal-gnome.service",
                "gtk": "xdg-desktop-portal-gtk.service", "kde": "plasma-xdg-desktop-portal-kde.service",
                "hyprland": "xdg-desktop-portal-hyprland.service", "umbriel": "xdg-desktop-portal-umbriel.service",
                "cosmic": "xdg-desktop-portal-cosmic.service"}


def portals_restart(conf: dict) -> bool:
    """Makes a new portal choice take effect now, without logging out: the frontend only
    reads portals.conf when it starts, and a capture backend left running keeps its
    old sessions. So: stop the capture backends not chosen, restart the chosen ones and
    the frontend, then wait until it answers on D-Bus."""
    import time
    if not shutil.which("systemctl"):
        return False
    sysd = lambda *a: subprocess.run(["systemctl", "--user", *a], capture_output=True, timeout=20)
    # the session's display, so freshly started backends find the compositor
    sync_launch_environment()
    wanted = {v for k, v in conf.items() if v}
    capture = set(CAPTURE_PORTALS.values())
    sysd("stop", "xdg-desktop-portal.service")
    for name in capture - wanted:
        sysd("stop", PORTAL_UNITS[name])
    for name in wanted:
        if name in PORTAL_UNITS:
            sysd("restart", PORTAL_UNITS[name])
    sysd("start", "xdg-desktop-portal.service")
    if not shutil.which("busctl"):
        time.sleep(1)
        return True
    deadline = time.time() + 8
    while time.time() < deadline:
        r = subprocess.run(["busctl", "--user", "get-property", "org.freedesktop.portal.Desktop", "/org/freedesktop/portal/desktop",
                            "org.freedesktop.portal.ScreenCast", "version"], capture_output=True, timeout=5)
        if r.returncode == 0:
            return True
        time.sleep(0.3)
    return False


def screencast_store(method: str, *keys: str):
    service = "org.freedesktop.impl.portal.PermissionStore"
    result = subprocess.run([
        "busctl", "--user", "--json=short", "call", service,
        "/org/freedesktop/impl/portal/PermissionStore", service, method,
        "s" * (1 + len(keys)), "screencast", *keys
    ], capture_output=True, text=True, check=True, timeout=5)
    if method != "Delete":
        return json.loads(result.stdout)["data"][0]


def saved_screencasts() -> dict[str, list[str]]:
    # Each persistent restore token belongs to one app. Native apps may
    # share the empty app ID. Never expose restore tokens to the UI.
    apps = {}
    for token in screencast_store("List"):
        if not re.fullmatch(r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}", token):
            continue
        owners = screencast_store("Lookup", token)
        if isinstance(owners, dict) and len(owners) == 1:
            apps.setdefault(next(iter(owners)), []).append(token)
    return apps


def cmd_portals(args: list[str]) -> int:
    sub = args[0] if args else "get"
    if sub in ("shares", "revoke-share"):
        if len(args) != (2 if sub == "revoke-share" else 1):
            die("usage: flamenco portals shares | revoke-share APP_ID")
        try:
            apps = saved_screencasts()
            if sub == "revoke-share":
                for token in apps.get(args[1], []):
                    screencast_store("Delete", token)
            else:
                print(json.dumps(sorted(apps)))
        except (OSError, subprocess.SubprocessError, ValueError, KeyError, IndexError, TypeError):
            die("could not access saved screen selections in the XDG permission store")
        return 0
    if sub == "restart":
        if not sync_launch_environment():
            die("could not publish the Wayland session environment")
        try:
            for unit in ("flatpak-session-helper", "xdg-desktop-portal-gtk", "xdg-desktop-portal"):
                action = "restart" if unit == "xdg-desktop-portal" else "try-restart"
                if action == "try-restart" and subprocess.run(
                        ["systemctl", "--user", "is-active", "--quiet", unit + ".service"]).returncode:
                    continue
                subprocess.run(["systemctl", "--user", action, unit + ".service"], check=True, timeout=20)
            subprocess.run(["busctl", "--user", "get-property", "org.freedesktop.portal.Desktop",
                            "/org/freedesktop/portal/desktop", "org.freedesktop.portal.OpenURI", "version"],
                           stdout=subprocess.DEVNULL, check=True, timeout=8)
        except (OSError, subprocess.SubprocessError) as exc:
            die(f"app launch recovery failed: {exc}")
        print("The OpenURI portal is responding. Retry opening the app.")
        return 0
    if sub == "get":
        cur = effective_portals()
        if wm := wm_backend():
            gtk_portal = bool(wm.state().get("gtkPortal"))
        else:
            env = kdl_block(NIRI_CONFIG.read_text(), "environment") if NIRI_CONFIG.is_file() else None
            gtk_portal = bool(env) and "GTK_USE_PORTAL" in block_line_values(NIRI_CONFIG.read_text(), env, ("GTK_USE_PORTAL",))
        print(json.dumps({
            "gtkUsePortal": gtk_portal,
            "installed": installed_portals(),
            "current": cur,
            "packages": PORTAL_PACKAGES,
        }))
        return 0
    if sub == "apply":
        if "--json" not in args or args.index("--json") + 1 >= len(args):
            die("usage: flamenco portals apply --json SPEC")
        spec = json.loads(args[args.index("--json") + 1])
        installed = {p["name"] for p in installed_portals()}
        required_capture = CAPTURE_PORTALS[compositor()]
        for feature in ("ScreenCast", "Screenshot"):
            selected = spec.get(feature)
            if selected and selected != required_capture:
                die(f"{feature} must use the {required_capture} portal on {compositor()}")
            spec[feature] = required_capture
        if compositor() == "niri" and "kde" in (spec.get("FileChooser"), spec.get("default")):
            die("the KDE file picker isn't supported on niri; use gnome or gtk")

        def put(path: Path, content: str):
            # separate from the app-theming manifest; keep a one-time copy of the user's file
            if path.is_file() and MARKER not in path.read_text(errors="ignore")[:200]:
                bak = BACKUP_DIR / "portals" / path.name
                if not bak.exists():
                    bak.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(path, bak)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)

        lines = [f"# {MARKER}: written by Flamenco Settings → Screen sharing", "[preferred]"]
        dflt = spec.get("default") or "gtk"
        lines.append("default=" + (dflt if dflt == "gtk" else dflt + ";gtk"))
        previous = read_portal_conf(PORTAL_CONF)
        for key, iface in PORTAL_IFACES.items():
            # keys not mentioned keep their current setting
            v = (spec[key] if key in spec else previous.get(key, "")) or ""
            if v == "kde" and compositor() == "niri":
                v = ""                  # chosen before niri stopped offering it
            if v:
                if installed and v not in installed:
                    die(f"the {v} portal isn't installed ({PORTAL_PACKAGES.get(v, 'xdg-desktop-portal-' + v)})")
                lines.append(f"{iface}={v}")
        lines += [f"org.freedesktop.impl.portal.{name}={required_capture}" for name in PORTAL_EXTRAS.get(required_capture, ())]

        # optional: route every GTK app's file dialogs through the portal (the compositor's environment).
        # Before anything is written: a compositor may reject its new config.
        wm, on = wm_backend(), bool(spec.get("gtkUsePortal"))
        if wm and "gtkUsePortal" in spec and on != bool(wm.state().get("gtkPortal")):
            wm_guard(lambda: wm.update(gtkPortal=on))
        put(PORTAL_CONF, "\n".join(lines) + "\n")

        if not wm and "gtkUsePortal" in spec and NIRI_CONFIG.is_file():
            text = NIRI_CONFIG.read_text()
            if kdl_block(text, "environment") is None:
                text = text.rstrip("\n") + "\n\nenvironment {\n}\n"
            on = bool(spec["gtkUsePortal"])
            new = set_block_lines(text, kdl_block(text, "environment"), {
                "GTK_USE_PORTAL": 'GTK_USE_PORTAL "1"' if on else None,
                "GDK_DEBUG": 'GDK_DEBUG "portals"' if on else None})
            write_niri_config(new, NIRI_CONFIG.read_text())

        ready = portals_restart(read_portal_conf(PORTAL_CONF))
        print(f"portals: wrote {PORTAL_CONF}; " + ("screen sharing and the file picker are ready now" if ready
              else "restarted the portals, but xdg-desktop-portal didn't answer yet (try sharing in a moment, or Diagnose)"))
        return 0
    if sub == "diagnose":
        return portals_diagnose()
    die("usage: flamenco portals get | shares | revoke-share APP_ID | restart | apply --json SPEC | diagnose")


# ─────────────────────────────── fonts & sounds ──────────────────────────────

def font_families(mono: bool = False) -> list[str]:
    if not shutil.which("fc-list"):
        return []
    args = ["fc-list", ":spacing=mono" if mono else ":", "family"]
    names = set()
    for line in run_out(args).splitlines():
        first = line.split(",")[0].strip()      # fc-list joins localized names with commas
        if first and not first.startswith("."):
            names.add(first)
    return sorted(names, key=str.lower)


def cmd_fonts(args: list[str]) -> int:
    out = {"families": font_families(), "mono": font_families(mono=True)}
    if "--json" in args:
        print(json.dumps(out))
    else:
        print(f"{len(out['families'])} families, {len(out['mono'])} monospace")
    return 0


def bundled_sounds() -> Path | None:
    """The "flamenco" sound theme that ships with the shell (also found from a git checkout)."""
    here = Path(__file__).resolve().parent
    for c in (here.parent / "data/sounds", here.parent / "share/flamenco-shell/sounds",
              XDG_DATA / "flamenco-shell/sounds", Path("/usr/share/flamenco-shell/sounds")):
        if (c / "flamenco/index.theme").is_file():
            return c
    return None


def sound_theme_dirs() -> dict[str, Path]:
    found = {}
    roots = [d / "sounds" for d in [XDG_DATA] + data_dirs()]
    if (b := bundled_sounds()):
        roots.append(b)
    for root in roots:
        if root.is_dir():
            for t in sorted(root.iterdir()):
                if t.name not in found and (t / "index.theme").is_file():
                    found[t.name] = t
    return found


def sound_themes() -> list[dict]:
    out = []
    for name, path in sound_theme_dirs().items():
        cp = read_index(path / "index.theme")
        label = cp.get("Sound Theme", "Name", fallback=name) if cp.has_section("Sound Theme") else name
        out.append({"value": name, "label": label})
    return sorted(out, key=lambda t: t["label"].lower())


# Events the shell plays that not every theme has, with stand-ins to try next.
SOUND_ALIASES = {
    "brightness-change": ["audio-volume-change", "button-pressed"],
    "audio-volume-change": ["button-pressed", "bell"],
    "message-new-instant": ["message", "dialog-information", "bell"],
    "message": ["message-new-instant", "dialog-information", "bell"],
    "dialog-warning": ["dialog-error", "bell"],
    "dialog-error": ["dialog-warning", "bell"],
    "screen-capture": ["camera-shutter"],
    "camera-shutter": ["screen-capture"],
    "complete": ["dialog-information", "bell"],
}


def _sound_in_theme(event: str, theme: str, themes: dict[str, Path]) -> Path | None:
    """freedesktop sound-theme lookup in one theme and the themes it inherits."""
    seen, queue = set(), [theme]
    while queue:
        t = queue.pop(0)
        if t in seen or t not in themes:
            continue
        seen.add(t)
        base = themes[t]
        cp = read_index(base / "index.theme")
        dirs = [d.strip() for d in cp.get("Sound Theme", "Directories", fallback="stereo").split(",") if d.strip()] or ["stereo"]
        for sub in dirs + ["stereo", "."]:
            for ext in ("oga", "ogg", "wav"):
                f = base / sub / f"{event}.{ext}"
                if f.is_file():
                    return f
        queue[:0] = [i.strip() for i in cp.get("Sound Theme", "Inherits", fallback="").split(",") if i.strip()]
    return None


def find_sound(event: str, theme: str) -> Path | None:
    """The chosen theme first; when it isn't installed or lacks the event, fall
    back to freedesktop and then the bundled flamenco theme, so the shell is
    never silent. Each step also tries the event's stand-ins."""
    themes = sound_theme_dirs()
    events = [event] + SOUND_ALIASES.get(event, [])
    for t in dict.fromkeys([theme, "freedesktop", "flamenco"]):
        for e in events:
            if (f := _sound_in_theme(e, t, themes)):
                return f
    return None


def configured_sound_theme() -> str:
    try:
        return json.loads((CONFIG_DIR / "settings.json").read_text()).get("sound", {}).get("theme") or "flamenco"
    except Exception:
        return "flamenco"


def cmd_sound(args: list[str]) -> int:
    sub = args[0] if args else "themes"
    if sub == "themes":
        print(json.dumps(sound_themes()))
        return 0
    if sub in ("play", "find"):
        if len(args) < 2:
            die(f"usage: flamenco sound {sub} EVENT [--theme NAME]")
        theme = args[args.index("--theme") + 1] if "--theme" in args else configured_sound_theme()
        f = find_sound(args[1], theme)
        if sub == "find":
            print(f or "")
            return 0 if f else 1
        if f is None:
            return 1   # quietly: themes don't have every event
        for player in (["pw-play"], ["paplay"], ["aplay", "-q"]):
            if shutil.which(player[0]) and (player[0] != "aplay" or f.suffix == ".wav"):
                subprocess.Popen([*player, str(f)], start_new_session=True,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return 0
        die("no audio player found (pw-play, paplay or aplay)")
    die("usage: flamenco sound themes | play EVENT | find EVENT")


# ─────────────────────────────── more apps: terminals, launchers, browsers… ──
# Opt-in per app (Settings → App Theming → Other apps). Each gets a color file
# Flamenco owns, plus at most one marked line in the app's own config to load
# it; both are undone by "Restore originals" (the config is backed up first).

EXTRA_APPS = {
    "kitty": "kitty", "ghostty": "ghostty", "alacritty": "alacritty", "foot": "foot",
    "pywalfox": "pywalfox", "vesktop": "vesktop", "spicetify": "spicetify", "vscode": "code",
}


def ansi_palette(s: "Spec") -> dict:
    """16 terminal colors in the palette's spirit: red/green/yellow from error/success/warning,
    blue/magenta/cyan nudged towards the accent's hue."""
    import colorsys
    c, dark = s.c, s.dark

    def hls(h):
        r, g, b = (x / 255 for x in hex_to_rgb(h))
        return colorsys.rgb_to_hls(r, g, b)

    ah, al, asat = hls(c["accent"])
    sat = max(0.45, min(0.8, asat))
    light = 0.68 if dark else 0.40

    def hue(deg):
        d = ((ah * 360 - deg + 540) % 360) - 180        # shortest way to the accent's hue
        r, g, b = colorsys.hls_to_rgb(((deg + d * 0.15) % 360) / 360, light, sat)
        return rgb_to_hex((r * 255, g * 255, b * 255))

    normal = [c["surfaceHigh"] if dark else c["text"], c["error"], c["success"], c["warning"],
              hue(215), hue(300), hue(185), mix(c["text"], c["bg"], 0.2) if dark else c["surfaceHighest"]]
    bright = [c["textDim"]] + [shade(x, 0.18 if dark else -0.18) for x in normal[1:7]] + [c["text"] if dark else c["surface"]]
    return {"fg": c["text"], "bg": c["bg"], "cursor": s.caret, "selBg": mix(c["bg"], c["accent"], 0.35),
            "selFg": c["text"], "colors": normal + bright}


def ensure_line(path: Path, line: str, m: dict, at_top: bool = False, replace: str | None = None):
    """Make a config load our file: add `line` once (marked), or put it in place of a
    line matching `replace` (kept as a comment). The config is backed up first."""
    text = path.read_text() if path.exists() else ""
    if line in text.splitlines():
        return
    backup_once(path, m)
    lines = text.splitlines()
    if replace:
        for i, l in enumerate(lines):
            if re.match(replace, l):
                lines[i:i + 1] = [f"# {MARKER}: was: {l}", line]
                break
        else:
            lines = ([f"# {MARKER}: palette", line] + lines) if at_top else (lines + [f"# {MARKER}: palette", line])
    else:
        lines = ([f"# {MARKER}: palette", line] + lines) if at_top else (lines + [f"# {MARKER}: palette", line])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n")


def apply_extra_apps(s: "Spec", m: dict) -> list[str]:
    want = s.o.get("apps") or {}
    p = ansi_palette(s)
    col, c = p["colors"], s.c
    bare = lambda h: h.lstrip("#")
    done = []
    head = f"# {MARKER}: Flamenco palette ({s.name}, {'dark' if s.dark else 'light'}). Rewritten on palette changes.\n"

    if want.get("kitty"):
        d = XDG_CONFIG / "kitty"
        body = head + f"foreground {p['fg']}\nbackground {p['bg']}\ncursor {p['cursor']}\nselection_background {p['selBg']}\n" \
            f"selection_foreground {p['selFg']}\nactive_border_color {c['accent']}\ninactive_border_color {c['border']}\n" \
            f"active_tab_background {c['accent']}\nactive_tab_foreground {c['onAccent']}\n" \
            f"inactive_tab_background {c['surfaceHigh']}\ninactive_tab_foreground {c['textDim']}\nurl_color {c['accent']}\n" \
            + "".join(f"color{i} {x}\n" for i, x in enumerate(col))
        write(d / "flamenco-theme.conf", body, m)
        ensure_line(d / "kitty.conf", "include flamenco-theme.conf", m)
        subprocess.run(["pkill", "-USR1", "-x", "kitty"], capture_output=True)      # kitty reloads its config
        done.append("kitty")

    if want.get("ghostty"):
        d = XDG_CONFIG / "ghostty"
        body = head + f"background = {p['bg']}\nforeground = {p['fg']}\ncursor-color = {p['cursor']}\n" \
            f"selection-background = {p['selBg']}\nselection-foreground = {p['selFg']}\n" \
            + "".join(f"palette = {i}={x}\n" for i, x in enumerate(col))
        write(d / "themes/flamenco", body, m)
        ensure_line(d / "config", "theme = flamenco", m, replace=r"^\s*theme\s*=")
        subprocess.run(["pkill", "-USR2", "-x", "ghostty"], capture_output=True)    # ghostty reloads its config
        done.append("ghostty")

    if want.get("alacritty"):
        d = XDG_CONFIG / "alacritty"
        names = ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"]
        body = head + f"[colors.primary]\nbackground = \"{p['bg']}\"\nforeground = \"{p['fg']}\"\n\n" \
            f"[colors.cursor]\ncursor = \"{p['cursor']}\"\ntext = \"{p['bg']}\"\n\n" \
            f"[colors.selection]\nbackground = \"{p['selBg']}\"\ntext = \"{p['selFg']}\"\n\n[colors.normal]\n" \
            + "".join(f"{n} = \"{col[i]}\"\n" for i, n in enumerate(names)) + "\n[colors.bright]\n" \
            + "".join(f"{n} = \"{col[i + 8]}\"\n" for i, n in enumerate(names))
        write(d / "flamenco.toml", body, m)
        conf = d / "alacritty.toml"
        text = conf.read_text() if conf.exists() else ""
        imp = f'import = ["{d / "flamenco.toml"}"]'
        if "flamenco.toml" not in text:
            backup_once(conf, m)
            if re.search(r"(?m)^\[general\]", text):
                if re.search(r"(?ms)^\[general\][^\[]*^\s*import\s*=", text):
                    done.append("alacritty (add flamenco.toml to general.import yourself)")
                    imp = ""
                else:
                    text = re.sub(r"(?m)^\[general\]\s*$", f"[general]\n# {MARKER}: palette\n{imp}", text, count=1)
            else:
                text = f"# {MARKER}: palette\n[general]\n{imp}\n\n" + text
            if imp:
                conf.parent.mkdir(parents=True, exist_ok=True)
                conf.write_text(text)
        if not done or not done[-1].startswith("alacritty"):
            done.append("alacritty")                # it reloads by itself

    if want.get("foot"):
        d = XDG_CONFIG / "foot"
        ver = re.search(r"(\d+)\.(\d+)", run_out(["foot", "--version"]) if shutil.which("foot") else "")
        section = "colors-dark" if ver and (int(ver.group(1)), int(ver.group(2))) >= (1, 20) else "colors"
        body = head + f"[{section}]\nforeground={bare(p['fg'])}\nbackground={bare(p['bg'])}\n" \
            f"selection-foreground={bare(p['selFg'])}\nselection-background={bare(p['selBg'])}\n" \
            + "".join(f"regular{i}={bare(x)}\n" for i, x in enumerate(col[:8])) \
            + "".join(f"bright{i}={bare(x)}\n" for i, x in enumerate(col[8:])) \
            + f"\n[cursor]\ncolor={bare(p['bg'])} {bare(p['cursor'])}\n"
        write(d / "flamenco.ini", body, m)
        ensure_line(d / "foot.ini", f"include={d / 'flamenco.ini'}", m, at_top=True)
        done.append("foot (new windows)")

    if want.get("pywalfox"):
        wal = Path(os.environ.get("XDG_CACHE_HOME", HOME / ".cache")) / "wal/colors.json"
        data = {"wallpaper": "", "alpha": "100",
                "special": {"background": p["bg"], "foreground": p["fg"], "cursor": p["cursor"]},
                "colors": {f"color{i}": x for i, x in enumerate(col)}}
        # pywalfox reads color1–7 as accents: lead with the palette's own
        data["colors"]["color1"], data["colors"]["color2"] = c["accent"], c.get("accent2", c["accent"])
        write(wal, json.dumps(data, indent=2), m)
        if shutil.which("pywalfox"):
            subprocess.run(["pywalfox", "update"], capture_output=True, timeout=20)
        done.append("Firefox (pywalfox)")

    if want.get("vesktop"):
        css = "/**\n * @name Flamenco\n * @author flamenco-shell\n * @description Colors from your Flamenco palette (" + MARKER + ")\n */\n" \
            ":root, .theme-dark, .theme-light, .visual-refresh {\n" \
            f"  --background-primary: {c['bg']};\n  --background-secondary: {c['surface']};\n" \
            f"  --background-secondary-alt: {c['surfaceHigh']};\n  --background-tertiary: {shade(c['bg'], -0.15 if s.dark else 0.0)};\n" \
            f"  --background-floating: {c['surfaceHigh']};\n  --background-base-lowest: {shade(c['bg'], -0.15 if s.dark else 0.0)};\n" \
            f"  --background-base-lower: {c['bg']};\n  --background-base-low: {c['surface']};\n" \
            f"  --background-surface-high: {c['surfaceHigh']};\n  --background-surface-higher: {c['surfaceHighest']};\n" \
            f"  --chat-background-default: {c['bg']};\n  --channeltextarea-background: {c['surfaceHigh']};\n" \
            f"  --background-modifier-hover: {rgba(c['text'], 0.06)};\n  --background-modifier-selected: {rgba(c['accent'], 0.18)};\n" \
            f"  --brand-500: {c['accent']};\n  --brand-560: {shade(c['accent'], -0.1)};\n  --brand-experiment: {c['accent']};\n" \
            f"  --text-normal: {c['text']};\n  --text-default: {c['text']};\n  --text-muted: {c['textDim']};\n" \
            f"  --header-primary: {c['text']};\n  --header-secondary: {c['textDim']};\n" \
            f"  --interactive-normal: {c['textDim']};\n  --interactive-hover: {c['text']};\n  --interactive-active: {c['text']};\n" \
            f"  --text-link: {c['accent']};\n  --border-subtle: {c['border']};\n}}\n"
        wrote = False
        for base in (XDG_CONFIG / "vesktop", XDG_CONFIG / "Vencord", XDG_CONFIG / "equibop"):
            if base.is_dir():
                write(base / "themes/flamenco.theme.css", css, m)
                wrote = True
        done.append("Discord (turn on the Flamenco theme in Vencord → Themes)" if wrote else "Discord (no Vesktop / Vencord folder found)")

    if want.get("spicetify"):
        d = XDG_CONFIG / "spicetify/Themes/Flamenco"
        body = head.replace("#", ";") + "[flamenco]\n" + "".join(f"{k:<16}= {bare(v)}\n" for k, v in (
            ("text", c["text"]), ("subtext", c["textDim"]), ("main", c["bg"]), ("sidebar", c["surface"]),
            ("player", c["surface"]), ("card", c["surfaceHigh"]), ("shadow", c["bg"]), ("selected-row", c["textDim"]),
            ("button", c["accent"]), ("button-active", c["accent"]), ("button-disabled", c["border"]),
            ("tab-active", c["surfaceHighest"]), ("notification", c["accent"]), ("notification-error", c["error"]),
            ("misc", c["border"])))
        write(d / "color.ini", body, m)
        write(d / "user.css", f"/* {MARKER}: Flamenco */\n", m)
        if shutil.which("spicetify"):
            cur = run_out(["spicetify", "config", "current_theme"]).strip()
            if cur == "Flamenco":
                r = subprocess.run(["spicetify", "refresh", "-q"], capture_output=True, text=True, timeout=60)
            else:
                subprocess.run(["spicetify", "config", "current_theme", "Flamenco", "color_scheme", "flamenco"], capture_output=True, timeout=30)
                r = subprocess.run(["spicetify", "apply", "-q"], capture_output=True, text=True, timeout=120)
            done.append("Spotify" if r.returncode == 0 else "Spotify (spicetify failed: run `spicetify apply` in a terminal)")
        else:
            done.append("Spotify (theme written; install spicetify to apply it)")

    if want.get("vscode"):
        ui = "vs-dark" if s.dark else "vs"
        theme = {"name": "Flamenco", "type": "dark" if s.dark else "light", "colors": {
            "editor.background": c["bg"], "editor.foreground": c["text"], "editorCursor.foreground": c["accent"],
            "editor.selectionBackground": p["selBg"], "editor.lineHighlightBackground": c["surface"],
            "editorLineNumber.foreground": c["textDim"], "editorLineNumber.activeForeground": c["text"],
            "sideBar.background": c["surface"], "sideBar.foreground": c["text"], "activityBar.background": c["surface"],
            "activityBar.foreground": c["accent"], "activityBarBadge.background": c["accent"], "activityBarBadge.foreground": c["onAccent"],
            "titleBar.activeBackground": c["surface"], "titleBar.activeForeground": c["text"], "statusBar.background": c["surface"],
            "statusBar.foreground": c["textDim"], "tab.activeBackground": c["bg"], "tab.inactiveBackground": c["surface"],
            "tab.activeBorderTop": c["accent"], "editorGroupHeader.tabsBackground": c["surface"], "panel.background": c["surface"],
            "terminal.background": c["bg"], "terminal.foreground": c["text"], "focusBorder": c["accent"],
            "button.background": c["accent"], "button.foreground": c["onAccent"], "input.background": c["surfaceHigh"],
            "dropdown.background": c["surfaceHigh"], "list.activeSelectionBackground": rgba(c["accent"], 0.25),
            "list.hoverBackground": rgba(c["text"], 0.06), "textLink.foreground": c["accent"], "badge.background": c["accent"],
            "badge.foreground": c["onAccent"], "progressBar.background": c["accent"], "editorWidget.background": c["surfaceHigh"],
            **{f"terminal.ansi{n}": col[i] for i, n in enumerate(["Black", "Red", "Green", "Yellow", "Blue", "Magenta", "Cyan", "White"])},
            **{f"terminal.ansiBright{n}": col[i + 8] for i, n in enumerate(["Black", "Red", "Green", "Yellow", "Blue", "Magenta", "Cyan", "White"])}},
            "tokenColors": [
                {"scope": ["comment"], "settings": {"foreground": c["textDim"], "fontStyle": "italic"}},
                {"scope": ["keyword", "storage", "storage.type"], "settings": {"foreground": c["accent"]}},
                {"scope": ["string"], "settings": {"foreground": col[2]}},
                {"scope": ["constant.numeric", "constant.language"], "settings": {"foreground": col[3]}},
                {"scope": ["entity.name.function", "support.function"], "settings": {"foreground": col[4]}},
                {"scope": ["entity.name.type", "entity.name.class", "support.type"], "settings": {"foreground": col[6]}},
                {"scope": ["variable.parameter"], "settings": {"foreground": col[5]}},
                {"scope": ["invalid"], "settings": {"foreground": c["error"]}}]}
        pkg = {"name": "flamenco-theme", "displayName": "Flamenco", "publisher": "flamenco-shell", "version": "1.0.0",
               "engines": {"vscode": "^1.60.0"}, "categories": ["Themes"],
               "contributes": {"themes": [{"label": "Flamenco", "uiTheme": ui, "path": "./themes/flamenco.json"}]}}
        found = False
        for base in (HOME / ".vscode/extensions", HOME / ".vscode-oss/extensions", HOME / ".cursor/extensions"):
            if base.parent.is_dir():
                ext = base / "flamenco-shell.flamenco-theme-1.0.0"
                write(ext / "package.json", json.dumps(pkg, indent=2), m)
                write(ext / "themes/flamenco.json", json.dumps(theme, indent=2), m)
                found = True
        done.append("VS Code (pick the Flamenco color theme once)" if found else "VS Code (no ~/.vscode or ~/.vscode-oss found)")
    return done


def apply_sound(s: "Spec", m: dict) -> list[str]:
    """Tell GTK, GNOME and KDE apps which sound theme to use."""
    theme = s.o.get("soundTheme") or ""
    if not theme:
        return []
    events = bool(s.o.get("eventSounds", True))
    for v in ("gtk-3.0", "gtk-4.0"):
        ini_update(XDG_CONFIG / v / "settings.ini", {"Settings": {
            "gtk-sound-theme-name": theme,
            "gtk-enable-event-sounds": "true" if events else "false"}}, m)
    global _GS_MANIFEST
    _GS_MANIFEST = m
    gsettings("org.gnome.desktop.sound", "theme-name", theme)
    gsettings("org.gnome.desktop.sound", "event-sounds", "true" if events else "false")
    ini_update(XDG_CONFIG / "kdeglobals", {"Sounds": {"Theme": theme, "Enable": "true" if events else "false"}}, m)
    return ["sound"]


# ─────────────────────────────── firewall (ufw / firewalld) ──────────────────
# Reads what it can without root; changes run through `sudo` in one batch.

FW_CACHE = XDG_CACHE / "flamenco/firewall-ufw.json"
FW_FWD_CACHE = XDG_CACHE / "flamenco/firewalld.json"
PORT_RE = re.compile(r"^\d{1,5}(:\d{1,5})?(/(tcp|udp))?$")
NAME_RE = re.compile(r"^[A-Za-z0-9_.:-]+$")


def unit_state(unit: str) -> dict:
    return {"active": run_out(["systemctl", "is-active", unit]).strip() == "active",
            "enabled": run_out(["systemctl", "is-enabled", unit]).strip() == "enabled"}


def parse_ufw_numbered(text: str) -> list[dict]:
    rules = []
    for line in text.splitlines():
        m = re.match(r"\[\s*(\d+)\]\s+(.+?)\s{2,}(ALLOW|DENY|REJECT|LIMIT)(?:\s+(IN|OUT|FWD))?\s+(.+?)\s*(?:#\s*(.*))?$", line)
        if m:
            num, to, action, direction, frm, comment = m.groups()
            rules.append({"num": int(num), "to": to.strip(), "action": action, "direction": direction or "IN",
                          "from": frm.strip(), "v6": "(v6)" in to, "comment": (comment or "").strip()})
    return rules


def parse_ufw_verbose(text: str) -> dict:
    out = {}
    m = re.search(r"^Status:\s*(\w+)", text, re.M)
    if m:
        out["active"] = m.group(1) == "active"
    m = re.search(r"^Logging:\s*(\w+)(?:\s*\((\w+)\))?", text, re.M)
    if m:
        out["logging"] = m.group(2) if m.group(1) == "on" and m.group(2) else m.group(1)
    m = re.search(r"^Default:\s*(\w+) \(incoming\),\s*(\w+) \(outgoing\)", text, re.M)
    if m:
        out["incoming"], out["outgoing"] = m.group(1), m.group(2)
    return out


def ufw_state() -> dict:
    st = {"installed": True, "service": unit_state("ufw.service"), "rules": None, "rulesTime": 0}
    raw = Path("/etc/ufw/ufw.conf").read_text(errors="ignore") if Path("/etc/ufw/ufw.conf").exists() else ""
    st["enabled"] = bool(re.search(r"^ENABLED=yes", raw, re.M))
    lvl = re.search(r"^LOGLEVEL=(\w+)", raw, re.M)
    st["logging"] = lvl.group(1) if lvl else "low"
    pol = Path("/etc/default/ufw").read_text(errors="ignore") if Path("/etc/default/ufw").exists() else ""
    words = {"DROP": "deny", "REJECT": "reject", "ACCEPT": "allow"}
    for key, name in (("DEFAULT_INPUT_POLICY", "incoming"), ("DEFAULT_OUTPUT_POLICY", "outgoing")):
        m = re.search(rf'^{key}="?(\w+)"?', pol, re.M)
        st[name] = words.get(m.group(1), m.group(1).lower()) if m else ""
    # Page visits must never launch a firewall client as an ordinary user.
    if os.geteuid() == 0:
        r = subprocess.run(["ufw", "status", "numbered"], capture_output=True, text=True)
        if r.returncode:
            return st
        st["rules"] = parse_ufw_numbered(r.stdout)
        st["rulesTime"] = int(__import__("time").time())
    elif FW_CACHE.is_file():
        try:
            cached = json.loads(FW_CACHE.read_text())
            st["rules"] = cached.get("rules")
            st["rulesTime"] = cached.get("time", 0)
            st.update({k: v for k, v in cached.get("verbose", {}).items() if k in ("incoming", "outgoing", "logging")})
        except Exception:
            pass
    return st


def firewalld_state() -> dict:
    fc = lambda *a: subprocess.run(["firewall-cmd", *a], capture_output=True, text=True)
    st = {"installed": True, "service": unit_state("firewalld.service"), "readable": False,
          "defaultZone": "", "zones": [], "activeZones": {}, "services": [], "zoneInfo": {}}
    if not st["service"]["active"]:
        return st
    if os.geteuid() != 0:
        try:
            cached = json.loads(FW_FWD_CACHE.read_text())
            st.update({k: cached[k] for k in ("readable", "defaultZone", "zones", "activeZones", "services", "zoneInfo") if k in cached})
        except (OSError, ValueError):
            pass
        return st
    r = fc("--get-default-zone")
    if r.returncode != 0:
        return st          # D-Bus/polkit refused; the page offers to load with sudo
    st["readable"] = True
    st["defaultZone"] = r.stdout.strip()
    st["zones"] = fc("--get-zones").stdout.split()
    st["services"] = fc("--get-services").stdout.split()
    current = None
    for line in fc("--get-active-zones").stdout.splitlines():
        if line and not line.startswith((" ", "\t")):
            current = line.split()[0]
            st["activeZones"][current] = []
        elif current and "interfaces:" in line:
            st["activeZones"][current] = line.split(":", 1)[1].split()
    for z in st["zones"]:
        if z:
            st["zoneInfo"][z] = {"ports": fc("--zone=" + z, "--list-ports").stdout.split(),
                                 "services": fc("--zone=" + z, "--list-services").stdout.split(),
                                 "target": fc("--zone=" + z, "--get-target", "--permanent").stdout.strip()}
    return st


def firewall_state() -> dict:
    has_ufw, has_fwd = bool(shutil.which("ufw")), bool(shutil.which("firewall-cmd"))
    st = {"ufw": ufw_state() if has_ufw else {"installed": False},
          "firewalld": firewalld_state() if has_fwd else {"installed": False}}
    active = [n for n in ("firewalld", "ufw") if st[n].get("installed") and st[n].get("service", {}).get("active")]
    st["backend"] = active[0] if active else ("firewalld" if has_fwd else "ufw" if has_ufw else "")
    st["conflict"] = len(active) > 1
    return st


def firewall_commands(backend: str, op: dict) -> list[list[str]]:
    """Validated root commands for one queued change."""
    kind = op.get("op")
    port, zone, name = str(op.get("port", "")), str(op.get("zone", "")), str(op.get("name", ""))
    for v, label in ((zone, "zone"), (name, "name")):
        if v and not NAME_RE.match(v):
            raise ValueError(f"invalid {label}: {v!r}")
    if port and not PORT_RE.match(port):
        raise ValueError(f"invalid port: {port!r} (use 8080, 8080/tcp or 6000:6010/udp)")
    if backend == "ufw":
        if kind == "enable":
            return [["systemctl", "enable", "--now", "ufw.service"], ["ufw", "--force", "enable"]]
        if kind == "disable":
            return [["ufw", "disable"]]
        if kind == "default":
            pol, direction = op.get("policy"), op.get("direction")
            if pol not in ("allow", "deny", "reject") or direction not in ("incoming", "outgoing"):
                raise ValueError("bad default policy")
            return [["ufw", "default", pol, direction]]
        if kind == "logging":
            if op.get("level") not in ("off", "low", "medium", "high", "full"):
                raise ValueError("bad logging level")
            return [["ufw", "logging", op["level"]]]
        if kind == "add":
            action = op.get("action", "allow")
            if action not in ("allow", "deny", "reject", "limit"):
                raise ValueError("bad rule action")
            src = str(op.get("from", "") or "")
            if src and not re.fullmatch(r"[0-9a-fA-F.:/]+", src):
                raise ValueError(f"invalid source address: {src!r}")
            target = port if port else name
            if ":" in port and "/" not in port:
                raise ValueError("ufw needs a protocol for port ranges, e.g. 6000:6010/tcp")
            if not target:
                raise ValueError("a rule needs a port or a service name")
            cmd = ["ufw", action]
            if src:
                p, _, proto = port.partition("/")
                cmd = ["ufw", action, "from", src, "to", "any", "port", p] + (["proto", proto] if proto else [])
            else:
                cmd.append(target)
            if op.get("comment"):
                cmd += ["comment", str(op["comment"])[:60]]
            return [cmd]
        if kind == "delete":
            return [["ufw", "--force", "delete", str(int(op["num"]))]]
    if backend == "firewalld":
        if kind == "enable":
            return [["systemctl", "enable", "--now", "firewalld.service"]]
        if kind == "disable":
            return [["systemctl", "disable", "--now", "firewalld.service"]]
        z = ["--zone=" + zone] if zone else []
        if kind == "set-default-zone":
            return [["firewall-cmd", "--set-default-zone=" + zone]]
        if kind == "zone-interface":
            iface = str(op.get("interface", ""))
            if not NAME_RE.match(iface):
                raise ValueError("bad interface")
            return [["firewall-cmd", *z, "--change-interface=" + iface, "--permanent"]]
        flag = {"add-port": "--add-port=", "remove-port": "--remove-port=",
                "add-service": "--add-service=", "remove-service": "--remove-service="}.get(kind)
        if flag:
            val = port if "port" in kind else name
            if not val:
                raise ValueError(f"{kind} needs a value")
            if "port" in kind and "/" not in val:
                val += "/tcp"
            return [["firewall-cmd", *z, flag + val, "--permanent"]]
    raise ValueError(f"unknown change {kind!r} for {backend}")


def privileged_batch(cmds: list[list[str]]) -> int:
    """Run a firewall change batch with one authentication request; stop on first failure."""
    if not cmds:
        return 0
    if os.geteuid() == 0:
        for cmd in cmds:
            result = subprocess.run(cmd)
            if result.returncode:
                return result.returncode
        return 0

    script = "set -e\n" + "\n".join(shlex.join(cmd) for cmd in cmds)
    if sys.stdin.isatty() and shutil.which("sudo"):
        return subprocess.run(["sudo", "--", "sh", "-c", script]).returncode
    if shutil.which("pkexec"):
        return subprocess.run(["pkexec", "sh", "-c", script]).returncode
    die("need root: run this from a terminal (sudo) or install a polkit agent")


def privileged_firewalld_batch(cmds: list[list[str]]) -> tuple[int, dict | None]:
    """Apply firewalld changes and return its refreshed state under one auth prompt."""
    if not cmds:
        return 0, None
    if os.geteuid() == 0:
        for cmd in cmds:
            result = subprocess.run(cmd)
            if result.returncode:
                return result.returncode, None
        return 0, firewall_state()["firewalld"]

    status_cmd = [sys.executable, str(Path(__file__).resolve()), "firewall", "status", "--json"]
    script = "set -e\n" + "\n".join(shlex.join(cmd) for cmd in cmds + [status_cmd])
    if sys.stdin.isatty() and shutil.which("sudo"):
        auth = ["sudo", "--", "sh", "-c", script]
    elif shutil.which("pkexec"):
        auth = ["pkexec", "sh", "-c", script]
    else:
        die("need root: run this from a terminal (sudo) or install a polkit agent")
    result = subprocess.run(auth, capture_output=True, text=True)
    lines = result.stdout.splitlines()
    state = None
    if result.returncode == 0 and lines:
        try:
            state = json.loads(lines[-1])["firewalld"]
        except (KeyError, json.JSONDecodeError):
            result.returncode = 1
    # Keep firewall-cmd's normal output visible, while consuming the final JSON
    # line used to refresh the unprivileged settings-page cache.
    visible = "\n".join(lines[:-1] if state is not None else lines)
    if visible:
        print(visible)
    if result.stderr:
        print(result.stderr, file=sys.stderr, end="" if result.stderr.endswith("\n") else "\n")
    return result.returncode, state


def save_ufw_cache() -> int:
    """As the user, with sudo's cached credentials: keep a readable copy of ufw's status."""
    numbered = subprocess.run(["sudo", "-n", "ufw", "status", "numbered"], capture_output=True, text=True)
    if numbered.returncode:
        return numbered.returncode
    verbose = subprocess.run(["sudo", "-n", "ufw", "status", "verbose"], capture_output=True, text=True)
    FW_CACHE.parent.mkdir(parents=True, exist_ok=True)
    FW_CACHE.write_text(json.dumps({"time": int(__import__("time").time()), "rules": parse_ufw_numbered(numbered.stdout),
                                    "verbose": parse_ufw_verbose(verbose.stdout)}))
    return 0


def cmd_firewall(args: list[str]) -> int:
    sub = args[0] if args else "status"
    if sub == "status":
        st = firewall_state()
        if "--json" in args:
            print(json.dumps(st))
        else:
            print(f"backend: {st['backend'] or 'none installed'}" + ("  (both ufw and firewalld are running!)" if st["conflict"] else ""))
            b = st.get(st["backend"], {}) if st["backend"] else {}
            if b:
                print(f"service: {'active' if b['service']['active'] else 'inactive'}, {'enabled' if b['service']['enabled'] else 'disabled'} at boot")
        return 0
    if sub == "apply":
        if "--json" not in args or args.index("--json") + 1 >= len(args):
            die("usage: flamenco firewall apply --json '{\"backend\": \"ufw\", \"ops\": [...]}'")
        spec = json.loads(args[args.index("--json") + 1])
        backend = spec.get("backend")
        if backend not in ("ufw", "firewalld"):
            die("backend must be ufw or firewalld")
        try:
            cmds = [c for op in spec.get("ops", []) for c in firewall_commands(backend, op)]
        except ValueError as e:
            die(str(e))
        # ufw rule numbers shift as rules are deleted: delete from the highest number down
        dels = sorted([c for c in cmds if c[:3] == ["ufw", "--force", "delete"]], key=lambda c: -int(c[3]))
        cmds = [c for c in cmds if c[:3] != ["ufw", "--force", "delete"]] + dels
        if backend == "firewalld" and any("--permanent" in c for c in cmds):
            cmds.append(["firewall-cmd", "--reload"])
        for c in cmds:
            print("→ " + shlex.join(c), flush=True)
        refreshed_firewalld = None
        if backend == "firewalld":
            rc, refreshed_firewalld = privileged_firewalld_batch(cmds)
        else:
            rc = privileged_batch(cmds)
        if backend == "ufw":
            if rc:
                # A partial batch may have changed rule numbers. Don't invoke sudo again.
                FW_CACHE.unlink(missing_ok=True)
            elif shutil.which("sudo"):
                save_ufw_cache()
        if backend == "firewalld":
            if rc or refreshed_firewalld is None:
                FW_FWD_CACHE.unlink(missing_ok=True)
            else:
                FW_FWD_CACHE.parent.mkdir(parents=True, exist_ok=True)
                FW_FWD_CACHE.write_text(json.dumps(refreshed_firewalld))
        if rc:
            print("firewall: batch stopped after a command failed or authentication was cancelled; remaining steps were not run", file=sys.stderr)
            return rc
        print("done")
        return 0
    if sub == "load-firewalld":
        if not shutil.which("firewall-cmd"):
            die("firewalld is not installed")
        if os.geteuid() == 0:
            state = firewall_state()["firewalld"]
        else:
            if sys.stdin.isatty() and shutil.which("sudo"):
                auth = ["sudo", "--"]
            elif shutil.which("pkexec"):
                auth = ["pkexec"]
            else:
                die("need root: run this from a terminal (sudo) or install a polkit agent")
            r = subprocess.run(auth + [sys.executable, str(Path(__file__).resolve()), "firewall", "status", "--json"],
                              stdout=subprocess.PIPE, text=True)
            if r.returncode:
                return r.returncode
            try:
                state = json.loads(r.stdout)["firewalld"]
            except (KeyError, json.JSONDecodeError) as e:
                die(f"could not read firewalld status: {e}")
        if not state.get("readable"):
            die("firewalld did not return its configuration")
        FW_FWD_CACHE.parent.mkdir(parents=True, exist_ok=True)
        FW_FWD_CACHE.write_text(json.dumps(state))
        print("loaded firewalld configuration")
        return 0
    if sub == "load":
        # read ufw rules with sudo once and keep a copy the settings page can read
        if shutil.which("ufw"):
            rc = privileged(["true"])
            if rc:
                return rc
            rc = save_ufw_cache()
            if rc:
                print("firewall: could not read ufw rules", file=sys.stderr)
                return rc
            print("loaded ufw rules")
        return 0
    die("usage: flamenco firewall status [--json] | apply --json SPEC | load | load-firewalld")


# ─────────────────────────────── lid & power button (logind) ─────────────────

LOGIND_DROPIN = Path("/etc/systemd/logind.conf.d/90-flamenco.conf")
LOGIND_KEYS = ("HandleLidSwitch", "HandleLidSwitchExternalPower", "HandleLidSwitchDocked", "HandlePowerKey")
LOGIND_ACTIONS = ("suspend", "hibernate", "hybrid-sleep", "suspend-then-hibernate", "lock", "ignore", "poweroff")


def logind_settings() -> dict:
    """Effective logind values: defaults, then logind.conf, then drop-ins in name order."""
    vals = {"HandleLidSwitch": "suspend", "HandleLidSwitchExternalPower": "", "HandleLidSwitchDocked": "ignore",
            "HandlePowerKey": "poweroff"}
    files = [Path("/etc/systemd/logind.conf")]
    dropins = {}
    for d in (Path("/usr/lib/systemd/logind.conf.d"), Path("/run/systemd/logind.conf.d"), Path("/etc/systemd/logind.conf.d")):
        if d.is_dir():
            for f in d.glob("*.conf"):
                dropins[f.name] = f
    files += [dropins[k] for k in sorted(dropins)]
    for f in files:
        try:
            for line in f.read_text(errors="ignore").splitlines():
                m = re.match(r"^\s*(\w+)\s*=\s*(\S*)", line)
                if m and m.group(1) in vals:
                    vals[m.group(1)] = m.group(2)
        except OSError:
            pass
    if not vals["HandleLidSwitchExternalPower"]:
        vals["HandleLidSwitchExternalPower"] = vals["HandleLidSwitch"]
    return vals


PPD_NAMES = {"org.freedesktop.UPower.PowerProfiles", "net.hadess.PowerProfiles"}
TUNED_PROFILES = {"power-saver": "powersave", "balanced": "balanced", "performance": "throughput-performance"}


def power_backend(names) -> str:
    # tuned-ppd owns the same profile interface as power-profiles-daemon.
    # Always let the bridge handle its own mappings when it is running.
    if PPD_NAMES.intersection(names):
        return "ppd"
    return "tuned" if "com.redhat.tuned" in names else ""


def power_profiles(requested="") -> dict:
    from gi.repository import Gio, GLib
    bus = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)

    def call(name, path, interface, method, params=None):
        return bus.call_sync(name, path, interface, method, params, None,
                             Gio.DBusCallFlags.NO_AUTO_START, 5000, None).unpack()[0]

    names = call("org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus", "ListNames")
    backend = power_backend(names)
    if backend != "tuned":
        return {"backend": backend}

    def tuned(method, params=None):
        return call("com.redhat.tuned", "/Tuned", "com.redhat.tuned.control", method, params)

    profiles = tuned("profiles")
    choices = {key: name for key, name in TUNED_PROFILES.items() if name in profiles}
    if requested:
        if requested not in choices:
            raise ValueError("TuneD does not offer that profile.")
        ok, message = tuned("switch_profile", GLib.Variant("(s)", (choices[requested],)))
        if not ok:
            raise RuntimeError(message or "TuneD declined the profile change.")
    active = tuned("active_profile")
    current = next((key for key, name in choices.items() if name == active), "")
    return {"backend": backend, "choices": list(choices), "current": current, "name": active}


def cmd_power(args: list[str]) -> int:
    if args[:1] == ["profiles"]:
        try:
            result = power_profiles(args[1] if len(args) > 1 else "")
        except Exception as exc:
            print(json.dumps({"error": str(exc)}))
            return 1
        print(json.dumps(result))
        return 0
    if args[:2] == ["logind", "get"]:
        out = logind_settings()
        out["hasLid"] = any(Path("/proc/acpi/button/lid").glob("*")) if Path("/proc/acpi/button/lid").is_dir() else False
        out["managed"] = LOGIND_DROPIN.is_file()
        print(json.dumps(out))
        return 0
    if args[:2] == ["logind", "apply"]:
        if "--json" not in args or args.index("--json") + 1 >= len(args):
            die("usage: flamenco power logind apply --json '{\"HandleLidSwitch\": \"suspend\", …}'")
        spec = json.loads(args[args.index("--json") + 1])
        lines = [f"# {MARKER}: written by Flamenco Settings → Power", "[Login]"]
        for k in LOGIND_KEYS:
            v = spec.get(k)
            if v is None:
                continue
            if v not in LOGIND_ACTIONS:
                die(f"{k}: unsupported action {v!r}")
            lines.append(f"{k}={v}")
        tmp = XDG_CACHE / "flamenco/90-flamenco.conf"
        tmp.parent.mkdir(parents=True, exist_ok=True)
        tmp.write_text("\n".join(lines) + "\n")
        print("→ writing " + str(LOGIND_DROPIN))
        if privileged(["install", "-Dm644", str(tmp), str(LOGIND_DROPIN)]) != 0:
            die("could not write the logind settings")
        # SIGHUP makes logind re-read its config without ending your session
        print("→ reloading systemd-logind")
        privileged(["systemctl", "kill", "-s", "HUP", "systemd-logind.service"])
        print("done")
        return 0
    if args[:2] == ["logind", "reset"]:
        if LOGIND_DROPIN.exists():
            privileged(["rm", "-f", str(LOGIND_DROPIN)])
            privileged(["systemctl", "kill", "-s", "HUP", "systemd-logind.service"])
        print("logind back to system defaults")
        return 0
    die("usage: flamenco power logind get | apply --json SPEC | reset")


# ─────────────────────────────── keyring (Secret Service) ────────────────────
# Apps store passwords through org.freedesktop.secrets; whichever daemon owns
# that name is "the keyring". A per-user D-Bus activation file decides which
# one starts when an app asks.

SECRETS_OVERRIDE = XDG_DATA / "dbus-1/services/org.freedesktop.secrets.service"

KEYRINGS = {
    "gnome": {"label": "GNOME Keyring", "package": "gnome-keyring", "bins": ["gnome-keyring-daemon"],
              "exec": "{bin} --start --foreground --components=secrets", "systemd": "gnome-keyring-daemon.service",
              "manager": ["seahorse"], "managerPackage": "seahorse", "pam": "pam_gnome_keyring.so",
              "note": "The common choice; COSMIC uses it too."},
    "kde": {"label": "KDE Wallet", "package": "kwallet", "bins": ["kwalletd6", "kwalletd5"],
            "exec": "{bin}", "systemd": "", "manager": ["kwalletmanager"], "managerPackage": "kwalletmanager",
            "pam": "pam_kwallet5.so", "note": "Flamenco turns on its Secret Service support."},
    "keepassxc": {"label": "KeePassXC", "package": "keepassxc", "bins": ["keepassxc"],
                  "exec": "{bin}", "systemd": "", "manager": ["keepassxc"], "managerPackage": "keepassxc",
                  "pam": "", "note": "Also turn on Settings → Secret Service Integration inside KeePassXC."},
    "oo7": {"label": "oo7", "package": "oo7", "bins": ["oo7-daemon"],
            "exec": "{bin}", "systemd": "", "manager": [], "managerPackage": "",
            "pam": "pam_oo7.so", "note": "A newer Rust implementation of the Secret Service."},
}


def keyring_bin(kind: str) -> str:
    for b in KEYRINGS[kind]["bins"]:
        p = shutil.which(b) or next((str(x) for x in (Path("/usr/lib") / b, Path("/usr/libexec") / b) if x.exists()), "")
        if p:
            return p
    return ""


def secrets_owner() -> dict:
    """Which process currently answers org.freedesktop.secrets."""
    out = run_out(["busctl", "--user", "status", "org.freedesktop.secrets"]) if shutil.which("busctl") else ""
    comm = re.search(r"^Comm=(\S+)", out, re.M)
    pid = re.search(r"^PID=(\d+)", out, re.M)
    name = comm.group(1) if comm else ""
    kind = next((k for k, v in KEYRINGS.items() if any(name and (name in b or b.startswith(name)) for b in v["bins"])), "")
    return {"process": name, "pid": int(pid.group(1)) if pid else 0, "kind": kind}


def pam_unlock() -> dict:
    """Keyring modules in each service's effective PAM auth stack.

    The built-in lock calls Quickshell PamContext with config="login", which
    runs auth only. Follow auth include/substack rules and ignore session-only
    module lines so the UI does not confuse display-manager login with unlock.
    """
    pam_dir = PAM_DIR
    services = ("login", "system-login", "sddm", "greetd", "gdm-password", "lightdm", "ly")
    found = {}

    def auth_modules(service: str, seen: frozenset[str] = frozenset(), depth: int = 0) -> set[str]:
        if depth > 12 or service in seen:
            return set()
        try:
            lines = (pam_dir / service).read_text(errors="ignore").splitlines()
        except OSError:
            return set()
        result = set()
        seen = seen | {service}
        for line in lines:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            words = line.split()
            # Legacy @include files include all PAM types; only collect auth.
            if len(words) == 2 and words[0] == "@include":
                result.update(auth_modules(words[1], seen, depth + 1))
                continue
            if not words or words[0].lstrip("-") != "auth":
                continue
            # PAM stack control may be a simple word or a bracket expression
            # containing spaces (e.g. [success=1 default=ignore]).
            rest = re.sub(r"^-?auth\s+", "", line, count=1)
            if rest.startswith("["):
                control_end = rest.find("]")
                if control_end < 0:
                    continue
                control, args_text = rest[:control_end + 1], rest[control_end + 1:].strip()
            else:
                parts = rest.split(None, 1)
                if len(parts) != 2:
                    continue
                control, args_text = parts
            args = args_text.split()
            if not args:
                continue
            if control in ("include", "substack"):
                result.update(auth_modules(args[0], seen, depth + 1))
                continue
            module = args[0]
            name = Path(module).name
            for kind, spec in KEYRINGS.items():
                if spec["pam"] and name == spec["pam"]:
                    result.add(kind)
        return result

    for svc in services:
        if (pam_dir / svc).is_file():
            found[svc] = sorted(auth_modules(svc))
    return found


def cmd_keyring(args: list[str]) -> int:
    sub = args[0] if args else "get"
    if sub == "get":
        chosen = ""
        if SECRETS_OVERRIDE.is_file():
            m = re.search(r"^# flamenco-keyring: (\w+)", SECRETS_OVERRIDE.read_text(), re.M)
            chosen = m.group(1) if m else "custom"
        print(json.dumps({
            "chosen": chosen,
            "owner": secrets_owner(),
            "pam": pam_unlock(),
            "keyrings": [{"value": k, "label": v["label"], "package": v["package"], "installed": bool(keyring_bin(k)),
                          "manager": v["manager"], "managerPackage": v["managerPackage"],
                          "managerInstalled": bool(v["manager"]) and bool(shutil.which(v["manager"][0])),
                          "pam": v["pam"], "note": v["note"]} for k, v in KEYRINGS.items()],
        }))
        return 0
    if sub == "use":
        if len(args) < 2 or args[1] not in (*KEYRINGS, "none", "default"):
            die("usage: flamenco keyring use gnome|kde|keepassxc|oo7|none|default")
        kind = args[1]
        if kind == "default":
            if SECRETS_OVERRIDE.is_file():
                SECRETS_OVERRIDE.unlink()
            for unit in ("gnome-keyring-daemon.socket", "gnome-keyring-daemon.service"):
                subprocess.run(["systemctl", "--user", "unmask", unit], capture_output=True)
            print("keyring: back to the system default")
            return 0
        SECRETS_OVERRIDE.parent.mkdir(parents=True, exist_ok=True)
        if kind == "none":
            # an activation entry that can't start anything: no keyring gets launched on demand
            SECRETS_OVERRIDE.write_text("# flamenco-keyring: none\n[D-BUS Service]\nName=org.freedesktop.secrets\nExec=/bin/false\n")
        else:
            b = keyring_bin(kind)
            if not b:
                die(f"{KEYRINGS[kind]['label']} isn't installed ({install_hint(KEYRINGS[kind]['package'])})")
            lines = [f"# flamenco-keyring: {kind}", "[D-BUS Service]", "Name=org.freedesktop.secrets",
                     "Exec=" + KEYRINGS[kind]["exec"].format(bin=b)]
            if KEYRINGS[kind]["systemd"]:
                lines.append("SystemdService=" + KEYRINGS[kind]["systemd"])
            SECRETS_OVERRIDE.write_text("\n".join(lines) + "\n")

        # KDE Wallet only answers Secret Service requests when its API is on
        # (not tracked in the app-theming manifest, so "Restore originals" there won't switch keyrings)
        untracked = {"files": [], "backups": {}}
        if kind == "kde":
            ini_update(XDG_CONFIG / "kwalletrc", {"Wallet": {"Enabled": "true"},
                                                   "org.freedesktop.secrets": {"apiEnabled": "true"}}, untracked)
        elif (XDG_CONFIG / "kwalletrc").is_file():
            ini_update(XDG_CONFIG / "kwalletrc", {"org.freedesktop.secrets": {"apiEnabled": "false"}}, untracked)

        # GNOME Keyring also starts from its own systemd socket; keep it out of the way when not chosen
        for unit in ("gnome-keyring-daemon.socket", "gnome-keyring-daemon.service"):
            if kind == "gnome":
                subprocess.run(["systemctl", "--user", "unmask", unit], capture_output=True)
            else:
                subprocess.run(["systemctl", "--user", "stop", unit], capture_output=True)
                subprocess.run(["systemctl", "--user", "mask", unit], capture_output=True)

        # hand the name over now: stop whichever other keyring holds it
        owner = secrets_owner()
        if owner["pid"] and owner["kind"] != kind:
            try:
                os.kill(owner["pid"], 15)
            except OSError:
                pass
        if shutil.which("busctl"):
            # make D-Bus re-read activation files, then (for a real keyring) start it
            subprocess.run(["busctl", "--user", "call", "org.freedesktop.DBus", "/org/freedesktop/DBus",
                            "org.freedesktop.DBus", "ReloadConfig"], capture_output=True)
            if kind != "none":
                subprocess.run(["busctl", "--user", "call", "org.freedesktop.DBus", "/org/freedesktop/DBus",
                                "org.freedesktop.DBus", "StartServiceByName", "su", "org.freedesktop.secrets", "0"],
                               capture_output=True, timeout=15)
        print(f"keyring: {kind} will answer org.freedesktop.secrets")
        return 0
    die("usage: flamenco keyring get | use gnome|kde|keepassxc|oo7|none|default")


# ─────────────────────────────── Hyprland ────────────────────────────────────
# Same features on Hyprland: Settings write small files that hyprland.conf sources.

HYPR_DIR = XDG_CONFIG / "hypr"
HYPR_CONFIG = HYPR_DIR / "hyprland.conf"
HYPR_BINDS = HYPR_DIR / "flamenco-binds.conf"
HYPR_INPUT = HYPR_DIR / "flamenco-input.conf"
HYPR_CURSOR = HYPR_DIR / "flamenco-cursor.conf"
HYPR_MONITORS = HYPR_DIR / "flamenco-monitors.conf"
HYPR_TRANSFORMS = {t: i for i, t in enumerate(TRANSFORMS)}       # normal=0 … flipped-270=7
HYPR_KEYS = {"Comma": "comma", "Period": "period", "Slash": "slash", "BackSlash": "backslash", "Minus": "minus",
             "Equal": "equal", "BracketLeft": "bracketleft", "BracketRight": "bracketright", "Semicolon": "semicolon",
             "Apostrophe": "apostrophe", "Grave": "grave", "Space": "space"}
HYPR_MODS = {"mod": "SUPER", "super": "SUPER", "ctrl": "CTRL", "alt": "ALT", "shift": "SHIFT"}


def hypr_niri_action(action: str) -> str | None:
    """Translate a niri action into a Hyprland dispatcher (None if there's no equivalent)."""
    a = action.split()
    name, args = a[0], a[1:]
    simple = {"close-window": "killactive", "fullscreen-window": "fullscreen, 0", "maximize-column": "fullscreen, 1",
              "toggle-window-floating": "togglefloating", "center-column": "centerwindow",
              "focus-column-left": "movefocus, l", "focus-column-right": "movefocus, r",
              "focus-window-up": "movefocus, u", "focus-window-down": "movefocus, d",
              "move-column-left": "movewindow, l", "move-column-right": "movewindow, r",
              "focus-workspace-down": "workspace, e+1", "focus-workspace-up": "workspace, e-1",
              "focus-monitor-left": "focusmonitor, l", "focus-monitor-right": "focusmonitor, r",
              "quit": "exit", "power-off-monitors": "dpms, off", "power-on-monitors": "dpms, on", "toggle-column-tabbed-display": "togglegroup",
              "screenshot": 'exec, grim -g "$(slurp)" - | wl-copy', "screenshot-screen": "exec, grim - | wl-copy",
              "screenshot-window": 'exec, grim -g "$(hyprctl -j activewindow | jq -r \'"\\(.at[0]),\\(.at[1]) \\(.size[0])x\\(.size[1])"\')" - | wl-copy',
              "switch-layout": "exec, hyprctl switchxkblayout all next"}
    if name in ("focus-workspace", "move-column-to-workspace") and args:
        return ("workspace, " if name == "focus-workspace" else "movetoworkspace, ") + args[0].strip('"')
    return simple.get(name)


def hypr_combo(key: str) -> tuple[str, str]:
    parts = key.split("+")
    mods = " ".join(HYPR_MODS.get(p.lower(), p.upper()) for p in parts[:-1])
    k = parts[-1]
    return mods, HYPR_KEYS.get(k, k)


def hypr_bind_line(sc: dict) -> str:
    mods, key = hypr_combo(sc["key"].strip())
    t, v = sc.get("type"), str(sc.get("value", "")).strip()
    note = f"  # {sc['title']}" if sc.get("title") else ""
    if t == "none":
        return f"unbind = {mods}, {key}"
    flag = "bindl" if sc.get("locked") and t != "niri" else "bind"
    if t == "flamenco":
        if v not in SHELL_FUNCTIONS:
            raise ValueError(f"unknown Flamenco function: {v!r}")
        return f"{flag} = {mods}, {key}, exec, flamenco {' '.join(SHELL_FUNCTIONS[v][1])}{note}"
    if t == "app":
        if not v:
            raise ValueError(f"{sc['key']}: no app chosen")
        return f"{flag} = {mods}, {key}, exec, {app_launch_command(v)}{note}"
    if t == "command":
        return f"{flag} = {mods}, {key}, exec, {v}{note}"
    if t == "niri":
        d = hypr_niri_action(v)
        return f"{flag} = {mods}, {key}, {d}{note}" if d else f"# {sc['key']}: no Hyprland equivalent for niri action '{v}'"
    raise ValueError(f"{sc['key']}: unknown shortcut type {t!r}")


def hypr_write(path: Path, lines: list[str], data: dict | None = None):
    head = [f"# {MARKER}: managed by Flamenco Settings, regenerated on change"]
    if data is not None:
        head.append("# flamenco-json: " + json.dumps(data))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(head + lines) + "\n")


def hypr_read_json(path: Path) -> dict:
    try:
        m = re.search(r"^# flamenco-json: (.*)$", path.read_text(), re.M)
        return json.loads(m.group(1)) if m else {}
    except Exception:
        return {}


def hypr_reload():
    if shutil.which("hyprctl"):
        subprocess.run(["hyprctl", "reload"], capture_output=True)


def hypr_apply_shortcuts(shortcuts: list[dict]):
    keys = [norm_key(sc["key"]) for sc in shortcuts]
    dup = {k for k in keys if keys.count(k) > 1}
    if dup:
        raise ValueError("the same key is used twice: " + ", ".join(sorted(dup)))
    lines = []
    # an "unbind" must come before Flamenco's own bind for the same key
    for sc in sorted(shortcuts, key=lambda x: x.get("type") != "none"):
        lines.append(hypr_bind_line(sc))
    # a Flamenco shortcut takes its key even if hyprland.conf binds it: unbind first
    for sc in shortcuts:
        # skip niri actions Hyprland can't do: they bind nothing, so don't take the key away
        if sc.get("type") != "none" and not (sc.get("type") == "niri" and hypr_niri_action(str(sc.get("value", ""))) is None):
            mods, key = hypr_combo(sc["key"])
            lines.insert(0, f"unbind = {mods}, {key}")
    hypr_write(HYPR_BINDS, lines, {"shortcuts": shortcuts})


def hypr_pointer_fields(p: dict | None) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    """(input fields, input:touchpad fields). Hyprland has one global speed/profile: the mouse's."""
    if not p:
        return [], []
    p = pointer_norm(p)
    b = lambda v: "true" if v else "false"
    top = [("sensitivity", f"{p['mouseSpeed']:g}"), ("natural_scroll", b(p["mouseNatural"])),
           ("left_handed", b(p["mouseLeftHanded"])), ("scroll_factor", f"{p['mouseScroll']:g}")]
    if p["mouseAccel"] == "flat":
        top.append(("accel_profile", "flat"))
    tp = [("natural_scroll", b(p["touchNatural"])), ("tap-to-click", b(p["tap"])),
          ("disable_while_typing", b(p["dwt"])), ("scroll_factor", f"{p['touchScroll']:g}")]
    return top, tp


def hypr_apply_input(kb: dict | None, pointer: dict | None = None):
    """Keyboard and/or pointer settings; whichever is None keeps what the file had."""
    old = hypr_read_json(HYPR_INPUT)
    kb = kb if kb is not None else old.get("input") or {}
    pointer = pointer if pointer is not None else old.get("pointer")
    lines = ["input {"]
    for k, hk in (("layout", "kb_layout"), ("variant", "kb_variant"), ("options", "kb_options"), ("model", "kb_model")):
        if str(kb.get(k, "")).strip():
            lines.append(f"    {hk} = {kb[k]}")
    lines += [f"    repeat_delay = {int(kb.get('repeatDelay', 600))}", f"    repeat_rate = {int(kb.get('repeatRate', 25))}",
              f"    numlock_by_default = {'true' if kb.get('numlock') else 'false'}"]
    top, tp = hypr_pointer_fields(pointer)
    lines += [f"    {k} = {v}" for k, v in top]
    if tp:
        lines += ["    touchpad {", *[f"        {k} = {v}" for k, v in tp], "    }"]
    lines.append("}")
    data = {"input": kb}
    if pointer is not None:
        data["pointer"] = pointer
    hypr_write(HYPR_INPUT, lines, data)


def hypr_apply_cursor(theme: str, size: int):
    hypr_write(HYPR_CURSOR, [f"env = XCURSOR_THEME,{theme}", f"env = XCURSOR_SIZE,{size}",
                             f"env = HYPRCURSOR_THEME,{theme}", f"env = HYPRCURSOR_SIZE,{size}",
                             f"exec-once = hyprctl setcursor {theme} {size}"])
    if shutil.which("hyprctl"):
        subprocess.run(["hyprctl", "setcursor", theme, str(size)], capture_output=True)


def hypr_hdr_brightness(o):
    value = o.get("sdrBrightness")
    if o.get("colorMode") in ("hdr", "hdredid") and type(value) in (int, float) and 0 < value <= 10:
        return value
    return None


def hypr_monitor_line(o: dict) -> str:
    if not o.get("enabled", True):
        return f"monitor = {o['name']}, disable"
    m = o.get("mode") or {}
    mode = f"{m['w']}x{m['h']}@{int(m['r']) / 1000:.2f}" if m else "preferred"
    line = f"monitor = {o['name']}, {mode}, {int(o.get('x', 0))}x{int(o.get('y', 0))}, {fmt_hypr_scale(o)}"
    line += f", transform, {HYPR_TRANSFORMS.get(norm_transform(o.get('transform')), 0)}"
    if o.get("vrrSupported") and "vrr" in o:
        line += f", vrr, {1 if o['vrr'] else 0}"
    if o.get("colorMode") in HYPR_COLOR_MODES:
        line += f", cm, {o['colorMode']}"
        if o.get("bitDepth") in (8, 10):
            line += f", bitdepth, {o['bitDepth']}"
        if (brightness := hypr_hdr_brightness(o)) is not None:
            line += f", sdrbrightness, {brightness}"
    return line


def hypr_display_list() -> list[dict]:
    raw = run_out(["hyprctl", "-j", "monitors", "all"])
    try:
        mons = json.loads(raw)
    except Exception:
        die("could not query Hyprland monitors (is Hyprland running?)")
    out = []
    for mo in mons:
        modes = []
        for s_ in mo.get("availableModes", []):
            mm = re.match(r"(\d+)x(\d+)@([\d.]+)Hz", s_)
            if mm:
                modes.append({"w": int(mm.group(1)), "h": int(mm.group(2)), "r": round(float(mm.group(3)) * 1000), "preferred": False})
        if modes:
            modes[0]["preferred"] = True
        cur = {"w": mo["width"], "h": mo["height"], "r": round(mo.get("refreshRate", 60) * 1000), "preferred": False}
        enabled = not mo.get("disabled", False)
        tf = TRANSFORMS[mo.get("transform", 0)] if 0 <= mo.get("transform", 0) < 8 else "normal"
        scale = mo.get("scale", 1.0) or 1.0
        rot = tf in ("90", "270", "flipped-90", "flipped-270")
        out.append({"name": mo["name"], "make": mo.get("make", ""), "model": mo.get("model", ""), "modes": modes,
                    "current": cur if enabled else None, "enabled": enabled, "x": mo.get("x", 0), "y": mo.get("y", 0),
                    "logicalW": round((mo["height"] if rot else mo["width"]) / scale),
                    "logicalH": round((mo["width"] if rot else mo["height"]) / scale),
                    "sdrBrightness": mo.get("sdrBrightness", mo.get("sdrbrightness")),
                    "colorMode": str(mo.get("colorManagementPreset") or mo.get("cm") or "auto").lower(),
                    "bitDepth": 10 if "101010" in str(mo.get("currentFormat", "")) else 8,
                    "scale": scale, "transform": tf, "vrrSupported": True, "vrrEnabled": bool(mo.get("vrr")), "physical": None})
    return sorted(out, key=lambda d: (d["x"], d["y"], d["name"]))


def hypr_virtual_name(name: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}", name):
        die("name must start with a letter or number and contain only letters, numbers, _ or - (up to 48 characters)")
    return "HEADLESS-" + name


def hypr_output_command(*args: str) -> subprocess.CompletedProcess:
    try:
        result = subprocess.run(["hyprctl", *args], capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.TimeoutExpired) as e:
        die(f"couldn't run hyprctl: {e}")
    response = (result.stdout + result.stderr).strip()
    if result.returncode != 0 or "error" in response.lower():
        die(response or f"hyprctl {' '.join(args)} failed")
    return result


def hypr_virtual_mode_command(output: str, width: int, height: int, refresh: str):
    mode = f"{width}x{height}@{refresh}"
    if hypr_lua():
        spec = (f"hl.monitor({{ output = {lua_str(output)}, mode = {lua_str(mode)}, "
                f"position = \"auto-right\", scale = \"1\" }})")
        hypr_output_command("eval", spec)
    else:
        hypr_output_command("keyword", "monitor", f"{output},{mode},auto,1")


def hypr_virtual_create(spec: dict) -> int:
    name = spec.get("name")
    if not isinstance(name, str):
        die("name must be a string")
    output = hypr_virtual_name(name.strip())
    try:
        width, height = int(spec["width"]), int(spec["height"])
        refresh = float(spec["refresh"])
    except (KeyError, TypeError, ValueError):
        die("width, height and refresh are required numeric values")
    if isinstance(spec["width"], bool) or isinstance(spec["height"], bool) or not 320 <= width <= 16384 or not 200 <= height <= 16384:
        die("resolution must be between 320×200 and 16384×16384")
    if isinstance(spec["refresh"], bool) or not math.isfinite(refresh) or not 1 <= refresh <= 1000:
        die("refresh rate must be between 1 and 1000 Hz")
    if output in {o["name"] for o in hypr_display_list()}:
        die(f"a display named {output} already exists")

    hz = f"{refresh:.3f}".rstrip("0").rstrip(".")
    lua_config = hypr_lua()
    if lua_config:
        # Lua monitor rules must exist before Hyprland creates the output.
        hypr_virtual_mode_command(output, width, height, hz)
    hypr_output_command("output", "create", "headless", output)
    try:
        hypr_virtual_mode_command(output, width, height, hz)
    except SystemExit:
        try:
            hypr_output_command("output", "remove", output)
        except SystemExit:
            die(f"couldn't remove {output} after its mode could not be configured")
        raise

    created = next((o for o in hypr_display_list() if o["name"] == output), None)
    current = created.get("current") if created else None
    expected_refresh = round(refresh * 1000)
    if (not current or current["w"] != width or current["h"] != height
            or abs(current["r"] - expected_refresh) > 10):
        try:
            hypr_output_command("output", "remove", output)
        except SystemExit:
            die(f"Hyprland created {output} but did not apply {width}x{height}@{hz} Hz, and the output could not be removed")
        die(f"Hyprland created {output} but did not apply {width}x{height}@{hz} Hz")
    print(f"display: created {output} at {width}×{height}@{hz} Hz")
    return 0


def hypr_virtual_remove(output: str) -> int:
    if not output.startswith("HEADLESS-"):
        die("only Flamenco virtual outputs (HEADLESS-...) can be removed here")
    suffix = output.removeprefix("HEADLESS-")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}", suffix):
        die("invalid virtual display name")
    if output not in {o["name"] for o in hypr_display_list()}:
        die(f"virtual display {output} does not exist")
    hypr_output_command("output", "remove", output)
    print(f"display: removed {output}")
    return 0


def niri_virtual_supported() -> bool:
    """Return whether this niri build exposes the virtual-output IPC commands."""
    try:
        create = subprocess.run(["niri", "msg", "create-virtual-output", "--help"],
                                capture_output=True, text=True, timeout=5)
        remove = subprocess.run(["niri", "msg", "remove-virtual-output", "--help"],
                                capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.TimeoutExpired):
        return False
    create_help = create.stdout + create.stderr
    remove_help = remove.stdout + remove.stderr
    return "--width" in create_help and "--height" in create_help and "--refresh-rate" in create_help and "--name" in create_help and "remove-virtual-output" in remove_help


def niri_virtual_name(name: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}", name):
        die("name must start with a letter or number and contain only letters, numbers, _ or - (up to 48 characters)")
    return "HEADLESS-FLAMENCO-" + name


def niri_virtual_create(spec: dict) -> int:
    if not niri_virtual_supported():
        die("this niri build does not support creating virtual outputs; use a niri build with virtual-output IPC support")
    name = spec.get("name")
    if not isinstance(name, str):
        die("name must be a string")
    output = niri_virtual_name(name.strip())
    try:
        width, height = int(spec["width"]), int(spec["height"])
        refresh = float(spec["refresh"])
    except (KeyError, TypeError, ValueError):
        die("width, height and refresh are required numeric values")
    if isinstance(spec["width"], bool) or isinstance(spec["height"], bool) or not 320 <= width <= 16384 or not 200 <= height <= 16384:
        die("resolution must be between 320×200 and 16384×16384")
    if isinstance(spec["refresh"], bool) or not math.isfinite(refresh) or not 1 <= refresh <= 1000:
        die("refresh rate must be between 1 and 1000 Hz")
    if output in {o["name"] for o in display_list()}:
        die(f"a display named {output} already exists")
    hz = f"{refresh:.3f}".rstrip("0").rstrip(".")
    if os.getenv("FLAMENCO_DEBUG"):
        print(f"Requesting Niri virtual output {output}: {width}x{height} @ {hz} Hz", file=sys.stderr)
    try:
        result = subprocess.run(["niri", "msg", "create-virtual-output", "--name", output,
                                 "--width", str(width), "--height", str(height), "--refresh-rate", hz],
                                capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.TimeoutExpired) as e:
        die(f"couldn't create niri virtual output: {e}")
    response = (result.stdout + result.stderr).strip()
    if result.returncode != 0 or "error" in response.lower():
        die(response or "niri failed to create the virtual output")
    print(f"display: created {output} at {width}×{height}@{hz} Hz")
    return 0


def niri_virtual_remove(output: str) -> int:
    if not niri_virtual_supported():
        die("this niri build does not support removing virtual outputs")
    if not output.startswith("HEADLESS-FLAMENCO-"):
        die("only Flamenco virtual outputs (HEADLESS-FLAMENCO-...) can be removed here")
    suffix = output.removeprefix("HEADLESS-FLAMENCO-")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}", suffix):
        die("invalid virtual display name")
    if output not in {o["name"] for o in display_list()}:
        die(f"virtual display {output} does not exist")
    try:
        result = subprocess.run(["niri", "msg", "remove-virtual-output", output],
                                capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.TimeoutExpired) as e:
        die(f"couldn't remove niri virtual output: {e}")
    response = (result.stdout + result.stderr).strip()
    if result.returncode != 0 or "error" in response.lower():
        die(response or f"niri failed to remove {output}")
    print(f"display: removed {output}")
    return 0


def hypr_display_apply(spec: list[dict]) -> int:
    failed = 0
    for o in spec:
        r = subprocess.run(["hyprctl", "keyword", "monitor", hypr_monitor_line(o).split("=", 1)[1].strip()],
                           capture_output=True, text=True)
        if r.returncode != 0 or "error" in r.stdout.lower():
            failed += 1
            print(f"flamenco: {o['name']}: {(r.stdout or r.stderr).strip()}", file=sys.stderr)
    return 1 if failed else 0


def hypr_display_save(spec: list[dict]) -> int:
    hypr_write(HYPR_MONITORS, [hypr_monitor_line(o) for o in spec])
    print(f"displays: saved to {HYPR_MONITORS}")
    return 0


def hypr_validate(path: Path) -> bool:
    if not shutil.which("Hyprland"):
        return True
    r = subprocess.run(["Hyprland", "--verify-config", "-c", str(path)], capture_output=True, text=True)
    return r.returncode == 0 and "error" not in (r.stdout + r.stderr).lower()


def cmd_hyprland_config(args: list[str]) -> int:
    use_lua = "--lua" in args or ("--conf" not in args and hypr_lua())
    if use_lua:
        return cmd_hyprland_lua_config(args)
    here = Path(__file__).resolve().parent
    tpl = next((c for c in (here.parent / "data/hypr/hyprland.conf", shell_dir().parent / "hypr/hyprland.conf",
                            Path("/usr/share/flamenco-shell/hypr/hyprland.conf")) if c.is_file()), None)
    if tpl is None:
        die("Hyprland config template not found")
    text = tpl.read_text().replace("@@TERMINAL@@", pick_terminal())
    if "--print" in args:
        print(text, end="")
        return 0
    HYPR_DIR.mkdir(parents=True, exist_ok=True)
    # the sourced files must exist, or Hyprland reports errors
    try:
        saved = json.loads((CONFIG_DIR / "settings.json").read_text())
    except Exception:
        saved = {}
    if not HYPR_BINDS.exists():
        hypr_apply_shortcuts(saved.get("keyboard", {}).get("shortcuts") or DEFAULT_SHORTCUTS)
    if not HYPR_INPUT.exists():
        hypr_apply_input(saved.get("keyboard", {}) or {}, saved.get("pointer"))
    for f in (HYPR_CURSOR, HYPR_MONITORS, HYPR_LAYOUT):
        if not f.exists():
            if f == HYPR_LAYOUT:
                saved_windows = saved.get("windows", {})
                w = window_norm(saved_windows)
                if "focusFollowsMouse" not in saved_windows:
                    w["focusFollowsMouse"] = True
                w["workspaceScroll"] = workspace_scroll_norm(saved.get("workspaces", {}))
                hypr_write(f, hypr_layout_lines(w), {"windows": w, "workspaceScroll": w["workspaceScroll"]})
            else:
                hypr_write(f, [])
    tmp = HYPR_CONFIG.with_suffix(".conf.flamenco-tmp")
    tmp.write_text(text)
    if not hypr_validate(tmp):
        tmp.unlink()
        die("Hyprland rejected the generated config; hyprland.conf was not changed")
    if HYPR_CONFIG.exists():
        import time
        backup = HYPR_CONFIG.with_name(f"hyprland.conf.bak-{time.strftime('%Y%m%d-%H%M%S')}")
        backup.write_text(HYPR_CONFIG.read_text())
        print(f"previous config saved as {backup}")
    tmp.replace(HYPR_CONFIG)
    print(f"wrote {HYPR_CONFIG} (+ flamenco-*.conf)")
    print(f"terminal: {pick_terminal()}  (Super+T / Super+Return)")
    hypr_reload()
    return 0


# ─────────────────────────────── Hyprland (Lua config) ───────────────────────
# Newer Hyprland reads ~/.config/hypr/hyprland.lua (an `hl.*` API). Flamenco's
# parts live in ~/.config/hypr/flamenco/*.lua and are required with pcall.

HYPR_LUA = HYPR_DIR / "hyprland.lua"
HYPR_LUA_DIR = HYPR_DIR / "flamenco"


def hypr_lua() -> bool:
    """Lua config in use: hyprland.lua exists, or neither config exists yet (new Hyprland)."""
    return HYPR_LUA.exists() or not HYPR_CONFIG.exists()


def lua_str(v) -> str:
    return '"' + str(v).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def lua_keys(key: str) -> str:
    mods, k = hypr_combo(key)
    return " + ".join([*mods.split(), k]) if mods else k


def lua_norm(key: str) -> str:
    """Same normalisation as norm() in the generated hyprland.lua."""
    mods, k = hypr_combo(key)
    return "+".join(sorted(m.upper() for m in mods.split()) + [k.upper()])


def lua_niri_action(action: str) -> str | None:
    """niri action → hl.dsp call (only forms shown in Hyprland's own example config)."""
    a = action.split()
    name, args = a[0], a[1:]
    if name in ("focus-workspace", "move-column-to-workspace") and args:
        w = args[0].strip('"')
        w = w if w.isdigit() else lua_str(w)
        return f"hl.dsp.focus({{ workspace = {w} }})" if name == "focus-workspace" else f"hl.dsp.window.move({{ workspace = {w} }})"
    return {
        "close-window": "hl.dsp.window.close()",
        "fullscreen-window": 'hl.dsp.window.fullscreen({ mode = "fullscreen", action = "toggle" })',
        "maximize-column": 'hl.dsp.window.fullscreen({ mode = "maximized", action = "toggle" })',
        "toggle-window-floating": 'hl.dsp.window.float({ action = "toggle" })',
        "focus-column-left": 'hl.dsp.focus({ direction = "left" })',
        "focus-column-right": 'hl.dsp.focus({ direction = "right" })',
        "focus-window-up": 'hl.dsp.focus({ direction = "up" })',
        "focus-window-down": 'hl.dsp.focus({ direction = "down" })',
        "focus-workspace-down": 'hl.dsp.focus({ workspace = "e+1" })',
        "focus-workspace-up": 'hl.dsp.focus({ workspace = "e-1" })',
        "quit": "hl.dsp.exit()",
        "screenshot": "hl.dsp.exec_cmd(" + lua_str('grim -g "$(slurp)" - | wl-copy') + ")",
        "screenshot-screen": "hl.dsp.exec_cmd(" + lua_str("grim - | wl-copy") + ")",
        "switch-layout": "hl.dsp.exec_cmd(" + lua_str("hyprctl switchxkblayout all next") + ")",
    }.get(name)


def lua_write(name: str, lines: list[str], data: dict | None = None):
    head = [f"-- {MARKER}: managed by Flamenco Settings, regenerated on change"]
    if data is not None:
        head.append("-- flamenco-json: " + json.dumps(data))
    HYPR_LUA_DIR.mkdir(parents=True, exist_ok=True)
    (HYPR_LUA_DIR / f"{name}.lua").write_text("\n".join(head + lines) + "\n")


def lua_read_json(name: str) -> dict:
    try:
        m = re.search(r"^-- flamenco-json: (.*)$", (HYPR_LUA_DIR / f"{name}.lua").read_text(), re.M)
        return json.loads(m.group(1)) if m else {}
    except Exception:
        return {}


def lua_apply_shortcuts(shortcuts: list[dict]):
    keys = [norm_key(sc["key"]) for sc in shortcuts]
    dup = {k for k in keys if keys.count(k) > 1}
    if dup:
        raise ValueError("the same key is used twice: " + ", ".join(sorted(dup)))
    lines = ["flamenco_taken = flamenco_taken or {}", ""]
    for sc in shortcuts:
        t, v = sc.get("type"), str(sc.get("value", "")).strip()
        title = f"  -- {sc['title']}" if sc.get("title") else ""
        opts = ", { locked = true }" if sc.get("locked") and t != "niri" else ""
        if t == "none":
            action = None
        elif t == "flamenco":
            if v not in SHELL_FUNCTIONS:
                raise ValueError(f"unknown Flamenco function: {v!r}")
            action = "hl.dsp.exec_cmd(" + lua_str("flamenco " + " ".join(SHELL_FUNCTIONS[v][1])) + ")"
        elif t == "app":
            if not v:
                raise ValueError(f"{sc['key']}: no app chosen")
            action = "hl.dsp.exec_cmd(" + lua_str(app_launch_command(v)) + ")"
        elif t == "command":
            action = "hl.dsp.exec_cmd(" + lua_str(v) + ")"
        elif t == "niri":
            action = lua_niri_action(v)
            if action is None:
                lines.append(f"-- {sc['key']}: no Hyprland equivalent for niri action '{v}'")
                continue
        else:
            raise ValueError(f"{sc['key']}: unknown shortcut type {t!r}")
        # claim the key so the defaults in hyprland.lua step aside
        lines.append(f"flamenco_taken[{lua_str(lua_norm(sc['key']))}] = true{title}")
        if action:
            lines.append(f"hl.bind({lua_str(lua_keys(sc['key']))}, {action}{opts})")
    lua_write("binds", lines, {"shortcuts": shortcuts})


def lua_apply_input(kb: dict | None, pointer: dict | None = None):
    old = lua_read_json("input")
    kb = kb if kb is not None else old.get("input") or {}
    pointer = pointer if pointer is not None else old.get("pointer")
    fields = []
    for k, hk in (("layout", "kb_layout"), ("variant", "kb_variant"), ("options", "kb_options"), ("model", "kb_model")):
        if str(kb.get(k, "")).strip():
            fields.append(f"        {hk} = {lua_str(kb[k])},")
    fields += [f"        repeat_delay = {int(kb.get('repeatDelay', 600))},",
               f"        repeat_rate = {int(kb.get('repeatRate', 25))},",
               f"        numlock_by_default = {'true' if kb.get('numlock') else 'false'},"]
    lval = lambda v: v if v in ("true", "false") or re.fullmatch(r"-?[\d.]+", v) else lua_str(v)
    # the Lua config spells options with underscores (hyprlang's tap-to-click is tap_to_click)
    lkey = lambda k: k.replace("-", "_")
    top, tp = hypr_pointer_fields(pointer)
    fields += [f"        {lkey(k)} = {lval(v)}," for k, v in top]
    if tp:
        fields += ["        touchpad = {", *[f"            {lkey(k)} = {lval(v)}," for k, v in tp], "        },"]
    data = {"input": kb}
    if pointer is not None:
        data["pointer"] = pointer
    lua_write("input", ["hl.config({", "    input = {", *fields, "    },", "})"], data)


def lua_apply_cursor(theme: str, size: int):
    lua_write("cursor", [f'hl.env("XCURSOR_THEME", {lua_str(theme)})', f'hl.env("XCURSOR_SIZE", {lua_str(size)})',
                         f'hl.env("HYPRCURSOR_THEME", {lua_str(theme)})', f'hl.env("HYPRCURSOR_SIZE", {lua_str(size)})',
                         'hl.on("hyprland.start", function()',
                         f'    hl.exec_cmd({lua_str(f"hyprctl setcursor {theme} {size}")})',
                         "end)"])
    if shutil.which("hyprctl"):
        subprocess.run(["hyprctl", "setcursor", theme, str(size)], capture_output=True)


def lua_monitor(o: dict) -> str:
    if not o.get("enabled", True):
        # a separate field, like monitorv2's; "disable" isn't a mode in the Lua config
        # ("hl.monitor: error applying field mode")
        return f'hl.monitor({{ output = {lua_str(o["name"])}, disabled = true }})'
    m = o.get("mode") or {}
    mode = f"{m['w']}x{m['h']}@{int(m['r']) / 1000:.3f}" if m else "preferred"
    parts = [f"output = {lua_str(o['name'])}", f"mode = {lua_str(mode)}",
             f"position = {lua_str(str(int(o.get('x', 0))) + 'x' + str(int(o.get('y', 0))))}",
             f"scale = {fmt_hypr_scale(o)}"]
    tf = HYPR_TRANSFORMS.get(norm_transform(o.get("transform")), 0)
    if tf:
        parts.append(f"transform = {tf}")   # same name as hyprlang's monitor option
    if o.get("vrrSupported") and "vrr" in o:
        parts.append(f"vrr = {1 if o['vrr'] else 0}")
    if o.get("colorMode") in HYPR_COLOR_MODES:
        parts.append(f"cm = {lua_str(o['colorMode'])}")
        if o.get("bitDepth") in (8, 10):
            parts.append(f"bitdepth = {o['bitDepth']}")
        if (brightness := hypr_hdr_brightness(o)) is not None:
            parts.append(f"sdrbrightness = {brightness}")
    return "hl.monitor({ " + ", ".join(parts) + " })"


def lua_repair():
    """Fix files older versions wrote into hypr/flamenco/ that Hyprland's Lua config
    rejects: `mode = "disable"` (hl.monitor: error applying field mode) and dashed
    option names like ["tap-to-click"] (unknown config key). Runs as the shell starts."""
    fixes = {
        "monitors.lua": [(re.compile(r'mode = "disable"'), "disabled = true")],
        "input.lua": [(re.compile(r'\["([a-z_]+(?:-[a-z_]+)+)"\]'), lambda m: m.group(1).replace("-", "_"))],
    }
    changed = False
    for name, subs in fixes.items():
        f = HYPR_LUA_DIR / name
        try:
            text = f.read_text()
        except OSError:
            continue
        new = text
        for pat, repl in subs:
            new = pat.sub(repl, new)
        if new != text:
            f.write_text(new)
            changed = True
    if changed:
        hypr_reload()


def lua_display_write(spec: list[dict]) -> int:
    lua_write("monitors", [lua_monitor(o) for o in spec])
    hypr_reload()
    return 0


def cmd_hyprland_lua_config(args: list[str]) -> int:
    here = Path(__file__).resolve().parent
    tpl = next((c for c in (here.parent / "data/hypr/hyprland.lua", shell_dir().parent / "hypr/hyprland.lua",
                            Path("/usr/share/flamenco-shell/hypr/hyprland.lua")) if c.is_file()), None)
    if tpl is None:
        die("Hyprland Lua config template not found")
    text = tpl.read_text().replace("@@TERMINAL@@", pick_terminal())
    if "--print" in args:
        print(text, end="")
        return 0
    try:
        saved = json.loads((CONFIG_DIR / "settings.json").read_text())
    except Exception:
        saved = {}
    if not (HYPR_LUA_DIR / "binds.lua").exists():
        lua_apply_shortcuts(saved.get("keyboard", {}).get("shortcuts") or DEFAULT_SHORTCUTS)
    if not (HYPR_LUA_DIR / "input.lua").exists():
        lua_apply_input(saved.get("keyboard", {}) or {}, saved.get("pointer"))
    for name in ("cursor", "monitors", "layout"):
        if not (HYPR_LUA_DIR / f"{name}.lua").exists():
            if name == "layout":
                saved_windows = saved.get("windows", {})
                w = window_norm(saved_windows)
                if "focusFollowsMouse" not in saved_windows:
                    w["focusFollowsMouse"] = True
                w["workspaceScroll"] = workspace_scroll_norm(saved.get("workspaces", {}))
                lua_write(name, lua_layout_lines(w), {"windows": w, "workspaceScroll": w["workspaceScroll"]})
            else:
                lua_write(name, [])
    if HYPR_LUA.exists():
        import time
        backup = HYPR_LUA.with_name(f"hyprland.lua.bak-{time.strftime('%Y%m%d-%H%M%S')}")
        backup.write_text(HYPR_LUA.read_text())
        print(f"previous config saved as {backup}")
    HYPR_LUA.write_text(text)
    print(f"wrote {HYPR_LUA} (+ flamenco/*.lua)")
    print(f"terminal: {pick_terminal()}  (Super+T / Super+Return)")
    if HYPR_CONFIG.exists():
        print(f"note: {HYPR_CONFIG} is still there; Hyprland uses hyprland.lua when both exist")
    hypr_reload()
    return 0


LUA_DISPATCH = {
    # niri action → (Lua expression, legacy dispatcher) for `hyprctl dispatch`
    "focus-workspace-up": ('hl.dsp.focus({ workspace = "e-1" })', ["workspace", "e-1"]),
    "focus-workspace-down": ('hl.dsp.focus({ workspace = "e+1" })', ["workspace", "e+1"]),
    "quit": ("hl.dsp.exit()", ["exit"]),
}


def cmd_hypr_dispatch(args: list[str]) -> int:
    """Run a niri-style action on Hyprland, in whichever syntax this Hyprland accepts."""
    if not args:
        die("usage: flamenco hypr-dispatch ACTION [ARGS]")
    a, rest = args[0], args[1:]
    win = rest[rest.index("--id") + 1] if "--id" in rest else ""
    if a == "switch-layout":
        return subprocess.run(["hyprctl", "switchxkblayout", "all", "prev" if rest[:1] == ["prev"] else "next"]).returncode
    if a == "focus-workspace" and rest:
        w = rest[0] if rest[0].isdigit() else lua_str(rest[0])
        lua, legacy = f"hl.dsp.focus({{ workspace = {w} }})", ["workspace", rest[0]]
    elif a == "focus-window" and win:
        lua, legacy = f'hl.dsp.focus({{ window = "address:{win}" }})', ["focuswindow", f"address:{win}"]   # Lua form: best guess
    elif a == "move-window-to-workspace" and "--window-id" in rest:
        wid = rest[rest.index("--window-id") + 1]
        ws = [x for i, x in enumerate(rest) if not x.startswith("--") and (i == 0 or rest[i - 1] not in ("--window-id", "--focus"))][-1]
        lua, legacy = (f'hl.dsp.window.move({{ workspace = {ws if ws.isdigit() else lua_str(ws)}, window = "address:{wid}", follow = false }})',   # Lua form: best guess
                       ["movetoworkspacesilent", f"{ws},address:{wid}"])
    elif a == "close-window":
        lua, legacy = (f'hl.dsp.window.close({{ window = "address:{win}" }})', ["closewindow", f"address:{win}"]) if win \
            else ("hl.dsp.window.close()", ["killactive"])
    elif a in ("move-window-to-floating", "move-window-to-tiling") and win:
        on = a == "move-window-to-floating"
        lua, legacy = (f'hl.dsp.window.float({{ action = "{"set" if on else "unset"}", window = "address:{win}" }})',   # Lua form: best guess
                       ["setfloating" if on else "settiled", f"address:{win}"])
    elif a in ("power-off-monitors", "power-on-monitors"):
        state = "on" if a == "power-on-monitors" else "off"
        lua, legacy = f'hl.dsp.dpms({{ action = "{state}" }})', ["dpms", state]
    elif a in LUA_DISPATCH:
        lua, legacy = LUA_DISPATCH[a]
    else:
        die(f"no Hyprland equivalent for {a!r}")
    attempts = [[lua], legacy] if hypr_lua() else [legacy, [lua]]
    for cmd in attempts:
        r = subprocess.run(["hyprctl", "dispatch", *cmd], capture_output=True, text=True)
        out = (r.stdout + r.stderr).strip().lower()
        if r.returncode == 0 and not any(w in out for w in ("error", "invalid", "unknown", "not found")):
            return 0
    print(f"flamenco: Hyprland rejected {a}", file=sys.stderr)
    return 1


# ─────────────────────────────── Umbriel, Sway, Scroll, Mango, labwc ────────────────────────
# Compositors beyond niri and Hyprland. Each one is a WM subclass that
#   - reads live state and reports it in niri's shape (`flamenco wm events`),
#   - runs niri-style actions (`flamenco wm action`, or lines on events' stdin),
#   - writes one generated file, which the compositor's own config includes.
# What the generated file is made from sits next to it in flamenco.json. It isn't
# a comment in the file itself: Mango reads lines into a small fixed buffer.

class WMError(RuntimeError):
    pass


# The defaults of data/niri/config.kdl. A Flamenco shortcut on the same key wins.
WM_MEDIA_BINDS = [
    ("XF86AudioRaiseVolume", "flamenco volume up || wpctl set-volume -l 1.0 @DEFAULT_AUDIO_SINK@ 5%+"),
    ("XF86AudioLowerVolume", "flamenco volume down || wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%-"),
    ("XF86AudioMute", "flamenco volume mute || wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle"),
    ("XF86AudioMicMute", "flamenco volume mic-mute || wpctl set-mute @DEFAULT_AUDIO_SOURCE@ toggle"),
    ("XF86MonBrightnessUp", "flamenco brightness up || brightnessctl --class=backlight set +5%"),
    ("XF86MonBrightnessDown", "flamenco brightness down || brightnessctl --class=backlight set 5%-"),
    ("XF86KbdBrightnessUp", "flamenco brightness kbd up || brightnessctl --device='*::kbd_backlight' set +1"),
    ("XF86KbdBrightnessDown", "flamenco brightness kbd down || brightnessctl --device='*::kbd_backlight' set 1-"),
    ("XF86AudioPlay", "flamenco media toggle || playerctl play-pause"),
    ("XF86AudioNext", "flamenco media next || playerctl next"),
    ("XF86AudioPrev", "flamenco media previous || playerctl previous"),
]
WM_ACTION_BINDS = [
    ("Mod+Shift+Slash", "show-hotkey-overlay"), ("Mod+O", "toggle-overview"), ("Mod+Q", "close-window"),
    *[(f"Mod+{k}", a) for keys, a in (
        (("Left", "H"), "focus-column-left"), (("Down", "J"), "focus-window-down"),
        (("Up", "K"), "focus-window-up"), (("Right", "L"), "focus-column-right")) for k in keys],
    *[(f"Mod+Ctrl+{k}", a) for keys, a in (
        (("Left", "H"), "move-column-left"), (("Down", "J"), "move-window-down"),
        (("Up", "K"), "move-window-up"), (("Right", "L"), "move-column-right")) for k in keys],
    ("Mod+Home", "focus-column-first"), ("Mod+End", "focus-column-last"),
    ("Mod+Ctrl+Home", "move-column-to-first"), ("Mod+Ctrl+End", "move-column-to-last"),
    *[(f"Mod+Shift+{d.capitalize()}", f"focus-monitor-{d}") for d in ("left", "down", "up", "right")],
    *[(f"Mod+Shift+Ctrl+{d.capitalize()}", f"move-column-to-monitor-{d}") for d in ("left", "down", "up", "right")],
    ("Mod+Page_Down", "focus-workspace-down"), ("Mod+Page_Up", "focus-workspace-up"),
    ("Mod+U", "focus-workspace-down"), ("Mod+I", "focus-workspace-up"),
    ("Mod+Ctrl+Page_Down", "move-column-to-workspace-down"), ("Mod+Ctrl+Page_Up", "move-column-to-workspace-up"),
    ("Mod+Ctrl+U", "move-column-to-workspace-down"), ("Mod+Ctrl+I", "move-column-to-workspace-up"),
    ("Mod+Shift+Page_Down", "move-workspace-down"), ("Mod+Shift+Page_Up", "move-workspace-up"),
    *[(f"Mod+{n}", f"focus-workspace {n}") for n in range(1, 10)],
    *[(f"Mod+Ctrl+{n}", f"move-column-to-workspace {n}") for n in range(1, 10)],
    ("Mod+BracketLeft", "consume-or-expel-window-left"), ("Mod+BracketRight", "consume-or-expel-window-right"),
    ("Mod+R", "switch-preset-column-width"), ("Mod+Shift+R", "switch-preset-window-height"),
    ("Mod+F", "maximize-column"), ("Mod+Shift+F", "fullscreen-window"), ("Mod+C", "center-column"),
    ("Mod+Minus", 'set-column-width "-10%"'), ("Mod+Equal", 'set-column-width "+10%"'),
    ("Mod+Shift+Minus", 'set-window-height "-10%"'), ("Mod+Shift+Equal", 'set-window-height "+10%"'),
    ("Mod+V", "toggle-window-floating"), ("Mod+Shift+V", "switch-focus-between-floating-and-tiling"),
    ("Mod+Shift+W", "toggle-column-tabbed-display"),
    ("Print", "screenshot"), ("Ctrl+Print", "screenshot-screen"), ("Alt+Print", "screenshot-window"),
    ("Mod+Shift+E", "quit"), ("Ctrl+Alt+Delete", "quit"), ("Mod+Shift+P", "power-off-monitors"),
]
# niri actions the shell does itself on these compositors
WM_SHELL_ACTIONS = {
    "screenshot": "flamenco screenshot region", "screenshot-screen": "flamenco screenshot screen",
    "screenshot-window": "flamenco screenshot window", "show-hotkey-overlay": "flamenco keys show",
}
WM_ENV = {"QT_QPA_PLATFORMTHEME": "qt6ct", "ELECTRON_OZONE_PLATFORM_HINT": "auto",
          "SDL_VIDEO_DRIVER": "wayland", "SDL_VIDEODRIVER": "wayland"}


def wm_env(st: dict) -> dict:
    """The session's environment; with gtkPortal, regular GTK apps use the portal's file picker."""
    return {**WM_ENV, **({"GTK_USE_PORTAL": "1", "GDK_DEBUG": "portals"} if st.get("gtkPortal") else {})}


WM_VALUE_FLAGS = ("--id", "--window-id", "--workspace-id", "--output", "--focus", "-x", "-y")
# the shell's surfaces that get blur (not the wallpaper, desktop, frame or invisible edges)
WM_BLUR_LAYERS = ("^flamenco-(bar|dock|osd|notifications|notification-shade|power|switcher|wallpapers|widgets|"
                  "display-confirm|control|calendar|volume|launcher|clipboard|notepad|assistant|keys|performance|"
                  "wallpaper-grid|thirdparty|power-menu)$")


def wm_parse(args: list[str]) -> tuple[str, list[str], dict]:
    """niri action arguments → (name, positional arguments, options)."""
    if not args:
        raise WMError("no action given")
    pos, opts, i = [], {}, 1
    while i < len(args):
        a = args[i]
        if a in WM_VALUE_FLAGS and i + 1 < len(args):
            opts[a.lstrip("-")] = args[i + 1]
            i += 2
            continue
        if a.startswith("--"):
            opts[a[2:]] = True
        else:
            pos.append(a)
        i += 1
    return args[0], pos, opts


def wm_change(change: str) -> tuple[str, float, bool]:
    """niri's size changes: "+5%", "-40", "50%", "1200" → (sign or "", amount, is a percentage)."""
    m = re.fullmatch(r"([+-]?)(\d+(?:\.\d+)?)(%?)", change.strip())
    if not m:
        raise WMError(f"not a size: {change!r}")
    return m.group(1), float(m.group(2)), bool(m.group(3))


def wm_regex(s: str, exact: bool = False) -> str:
    """A case-insensitive pattern without inline flags or backslashes: std::regex (Umbriel)
    knows no (?i), and Sway and Mango each give backslashes, commas and colons a meaning."""
    out = []
    for c in s:
        if c.isalpha() and c.isascii():
            out.append(f"[{c.upper()}{c.lower()}]")
        elif c in ".$*+?(){}|":
            out.append(f"[{c}]")
        elif c.isalnum() or c in " -_/@#&=!~":
            out.append(c)
        else:
            out.append(".")
    return f"^{''.join(out)}$" if exact else "".join(out)


def wm_bind_key(key: str) -> str:
    return norm_key(re.sub(r"(?i)(^|\+)mod(?=\+|$)", r"\1Super", key.strip()))


class WM:
    name = label = portal = ""
    main = include = ""             # the compositor's config file, and the line that loads Flamenco's
    comment = "#"
    shell_actions = {}              # niri actions that need more than one step here
    direct_command = re.compile(r"")    # shell commands that can stand in the config as they are

    def __init__(self):
        self.dir = XDG_CONFIG / self.name
        self.config = self.dir / self.main
        self.file = self.dir / ("flamenco" + self.config.suffix if self.config.suffix else "flamenco.conf")
        self.state_file = self.dir / "flamenco.json"
        self.scripts: dict[str, str] = {}

    # ── what Settings chose ──
    def state(self) -> dict:
        try:
            d = json.loads(self.state_file.read_text())
            return d if isinstance(d, dict) else {}
        except (OSError, ValueError):
            return {}

    def windows(self, st: dict) -> dict:
        return window_norm(st.get("windows") or {})

    def linked(self) -> bool:
        try:
            return any(self.file.name in l and not l.lstrip().startswith("#")
                       for l in self.config.read_text().splitlines())
        except OSError:
            return False

    def update(self, **parts):
        """Change some settings, write the config and load it. A config the compositor
        rejects is never put in place."""
        if not self.linked():
            die(f"{self.config} doesn't load Flamenco's settings (run `flamenco {self.name}-config` first)")
        old = self.state()
        new = {**old, **parts}
        if new != old or not self.file.is_file():
            self.commit(new)
        self.reload()

    def text(self, st: dict) -> str:
        """The generated file."""
        return "\n".join([f"{self.comment} {MARKER}: managed by Flamenco Settings, regenerated on change",
                          f"{self.comment} Your own settings belong in {self.config.name}.", *self.render(st)]) + "\n"

    def main_text(self, name: str) -> str:
        """A config of the user's own, with nothing in it but the line that loads the generated file."""
        return (f"# {self.label} configuration for Flamenco Shell, written by `flamenco {name}-config`.\n"
                f"# {self.file.name} is generated by Flamenco Settings; your own settings go in this file.\n"
                f"\n{self.include}\n")

    def embed(self, st: dict):
        """Where the compositor can't load the generated file: put its settings where they're read."""

    def commit(self, st: dict):
        self.scripts = {}
        text = self.text(st)
        self.dir.mkdir(parents=True, exist_ok=True)
        if self.scripts:
            self.script_dir().mkdir(exist_ok=True)
        for name, body in self.scripts.items():
            (self.script_dir() / name).write_text(body)
        tmp = self.file.with_name(".flamenco-check" + self.file.suffix)
        try:
            tmp.write_text(text)
            error = self.validate(tmp)
            if error:
                raise ValueError(f"{self.label} rejected the new settings, nothing was changed: {error}")
            tmp.replace(self.file)
        finally:
            tmp.unlink(missing_ok=True)
        tmp = self.state_file.with_name(".flamenco-state.json")
        tmp.write_text(json.dumps(st, indent=1) + "\n")
        tmp.replace(self.state_file)
        if self.linked():
            self.embed(st)
        if self.script_dir().is_dir():
            for f in self.script_dir().glob("*.sh"):
                if f.name not in self.scripts:
                    f.unlink(missing_ok=True)

    def check(self, cmd: list[str]) -> str:
        """Run the compositor's own config check: "" when fine (or it isn't installed)."""
        if not shutil.which(cmd[0]):
            return ""
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        except (OSError, subprocess.TimeoutExpired):
            return ""
        return "" if r.returncode == 0 else ((r.stderr or r.stdout).strip().splitlines() or ["invalid config"])[-1]

    # ── key bindings ──
    def script_dir(self) -> Path:
        return self.dir / "flamenco-commands"

    def command(self, cmd: str) -> str:
        """A shell command as the config can carry it: as is, or through a small script when it
        has characters the config format would interpret."""
        if self.direct_command.fullmatch(cmd) and len(cmd) < 160:
            return cmd
        import hashlib
        name = hashlib.sha256(cmd.encode()).hexdigest()[:12] + ".sh"
        self.scripts[name] = f"#!/bin/sh\n{cmd}\n"
        return f"sh {shlex.quote(str(self.script_dir() / name))}"

    def binds(self, st: dict) -> list[dict]:
        """Every binding: {key, title, locked, exec: shell command} or {…, native: compositor action}."""
        shortcuts = st.get("shortcuts") or []
        keys = [wm_bind_key(sc["key"]) for sc in shortcuts]
        dup = {k for k in keys if keys.count(k) > 1}
        if dup:
            raise ValueError("the same key is used twice: " + ", ".join(sorted(dup)))
        out, taken = [], set()
        for sc in shortcuts:
            key, t, v = sc["key"].strip(), sc.get("type"), str(sc.get("value", "")).strip()
            if not re.fullmatch(r"[A-Za-z0-9_+]+", key):
                raise ValueError(f"invalid key combination: {key!r}")
            b = {"key": key, "title": sc.get("title", ""), "locked": bool(sc.get("locked"))}
            if t == "none":
                pass
            elif t == "flamenco":
                if v not in SHELL_FUNCTIONS:
                    raise ValueError(f"unknown Flamenco function: {v!r}")
                b["exec"] = shlex.join(["flamenco", *SHELL_FUNCTIONS[v][1]])
            elif t == "app":
                if not v:
                    raise ValueError(f"{key}: no app chosen")
                b["exec"] = app_launch_command(v)
            elif t == "command":
                if not v or "\n" in v:
                    raise ValueError(f"{key}: not a one-line command")
                b["exec"] = v
            elif t == "niri":
                b["locked"] = False
                if not self.bind_action(b, v, st):
                    continue            # nothing to bind here: leave the key to the defaults
            else:
                raise ValueError(f"{key}: unknown shortcut type {t!r}")
            taken.add(wm_bind_key(key))
            if t != "none":
                out.append(b)
        base = [{"key": k, "title": "Terminal", "exec": st.get("terminal") or pick_terminal()} for k in ("Mod+T", "Mod+Return")]
        base += [{"key": k, "title": key_title("spawn-sh", [c]), "exec": c, "locked": True} for k, c in WM_MEDIA_BINDS]
        for k, action in WM_ACTION_BINDS:
            b = {"key": k, "title": ""}
            if self.bind_action(b, action, st):
                base.append(b)
        return out + [b for b in base if wm_bind_key(b["key"]) not in taken]

    def bind_action(self, b: dict, action: str, st: dict) -> bool:
        shell = {**WM_SHELL_ACTIONS, **self.shell_actions}
        try:
            name, pos, _ = wm_parse(shlex.split(action))
            native = None if name in shell else self.native(name, pos, st)
        except (ValueError, WMError):
            return False
        if name in shell:
            b["exec"] = shell[name]
        elif native:
            b["native"] = native
        else:
            return False
        b["title"] = b["title"] or key_title(name, pos)
        b["once"] = name.startswith(("toggle-", "close-", "fullscreen-", "maximize-")) or name == "quit"
        return True

    def wheel(self, st: dict) -> tuple[str, str] | None:
        """(action for wheel down, for wheel up) with Super held; None when switched off."""
        cfg = workspace_scroll_norm(st.get("workspaceScroll"))
        pair = ("focus-workspace-down", "focus-workspace-up")
        return None if not cfg["enabled"] else pair[::-1] if cfg["inverted"] else pair

    # ── actions ──
    def perform(self, args: list[str]):
        name, pos, opts = wm_parse(args)
        win = opts.get("id") or opts.get("window-id")
        if name in WM_SHELL_ACTIONS:
            subprocess.Popen(["sh", "-c", WM_SHELL_ACTIONS[name].replace("flamenco", shlex.quote(self_path()), 1)],
                             start_new_session=True)
        elif name in ("overview", "toggle-overview"):
            self.run_native("toggle-overview", [], None)
        elif name in ("power-off-monitors", "power-on-monitors"):
            self.power(name == "power-on-monitors")
        elif name == "quit":
            self.quit("skip-confirmation" in opts)
        elif name == "focus-window" and win:
            self.focus_window(win)
        elif name == "focus-workspace" and "workspace-id" in opts:
            self.focus_workspace(opts["workspace-id"], opts.get("output", ""), pos[0] if pos else "")
        elif name == "move-window-to-workspace" and win:
            self.move_to_workspace(win, opts.get("workspace-id", ""), opts.get("output", ""), pos[-1] if pos else "")
        elif name == "move-window-to-monitor" and win and pos:
            self.move_to_output(win, pos[-1])
        elif name in ("move-window-to-floating", "move-window-to-tiling") and win:
            self.set_floating(win, name == "move-window-to-floating")
        elif name == "move-floating-window" and win:
            self.move_by(win, int(opts.get("x", 0)), int(opts.get("y", 0)))
        elif name == "center-window":
            self.center(win)
        else:
            self.run_native({"set-window-width": "set-column-width"}.get(name, name), pos, win)

    def run_native(self, name: str, pos: list[str], win: str | None):
        native = self.native(name, pos, self.state())
        if not native:
            raise WMError(f"{self.label} has no equivalent for {name!r}")
        self.send(native, win)

    # ── displays ──
    def output_spec(self, st: dict, spec: list[dict]) -> dict:
        """Saved outputs with `spec` merged in. Displays that aren't connected keep their settings."""
        saved = dict(st.get("outputs") or {})
        for o in spec:
            keep = {k: o[k] for k in ("mode", "scale", "transform", "x", "y", "vrr") if o.get(k) is not None}
            saved[o["name"]] = {**saved.get(o["name"], {}), **(keep if o.get("enabled", True) else {}),
                                "enabled": bool(o.get("enabled", True))}
        return saved

    def focused_output(self) -> str:
        return next((w["output"] for w in self.snapshot().get("workspaces", []) if w["is_focused"]), "")

    def focused_window_geometry(self) -> str:
        w = next((w for w in self.snapshot().get("windows", []) if w["is_focused"]), None)
        if not w or not w.get("rect"):
            raise WMError("no focused window")
        x, y, width, height = w["rect"]
        return f"{x},{y} {width}x{height}"

    # each backend's own part
    def reload(self): raise NotImplementedError
    def validate(self, path: Path) -> str: raise NotImplementedError
    def render(self, st: dict) -> list[str]: raise NotImplementedError
    def native(self, name: str, pos: list[str], st: dict) -> str | None: raise NotImplementedError
    def send(self, native: str, win: str | None = None): raise NotImplementedError
    def snapshot(self) -> dict: raise NotImplementedError
    def watch(self, emit): raise NotImplementedError
    def outputs(self) -> list[dict]: raise NotImplementedError
    def apply_outputs(self, spec: list[dict]): raise NotImplementedError
    def version(self) -> str: raise NotImplementedError


def wm_connect(path: str):
    import socket
    if not path:
        raise WMError("the compositor's socket isn't set in this environment")
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    s.settimeout(5)
    try:
        s.connect(path)
    except OSError as e:
        s.close()
        raise WMError(f"couldn't reach the compositor: {e}") from None
    return s


def wm_ask(path: str, line: str) -> dict:
    """One JSON reply to one line of text (Umbriel, Mango)."""
    try:
        with wm_connect(path) as s, s.makefile("rb") as f:
            s.sendall(line.encode() + b"\n")
            return json.loads(f.readline() or b"{}")
    except (OSError, ValueError) as e:
        raise WMError(f"no answer from the compositor: {e}") from None


def wm_mode_list(modes, refresh_key: str, scale: int = 1) -> list[dict]:
    return [{"w": m["width"], "h": m["height"], "r": round(m.get(refresh_key, 0) * scale),
             "preferred": bool(m.get("preferred"))} for m in modes or []]


def toml_str(v) -> str:
    return json.dumps(re.sub(r"[\x00-\x1f\x7f]", " ", str(v)), ensure_ascii=False)


# ── Umbriel ──

class Umbriel(WM):
    name, label, portal = "umbriel", "Umbriel", "umbriel"
    main, include = "config.toml", '[include]\nfiles = ["flamenco.toml"]'
    direct_command = re.compile(r"[^\x00-\x1f\x7f]+")
    ACTIONS = {
        "toggle-overview": "overview-toggle", "close-window": "window-close",
        "fullscreen-window": "window-toggle-fullscreen", "maximize-column": "window-toggle-maximize",
        "maximize-window-to-edges": "window-toggle-maximize-to-edges",
        "toggle-window-floating": "window-toggle-floating", "center-column": "column-center",
        "switch-focus-between-floating-and-tiling": "window-focus-switch-floating",
        "toggle-column-tabbed-display": "column-toggle-tabbed", "focus-window-previous": "window-focus-last",
        "focus-column-left": "window-focus-left", "focus-column-right": "window-focus-right",
        "focus-window-up": "window-focus-up", "focus-window-down": "window-focus-down",
        "focus-column-first": "column-focus-first", "focus-column-last": "column-focus-last",
        "move-column-left": "column-move-left", "move-column-right": "column-move-right",
        "move-window-up": "window-move-up", "move-window-down": "window-move-down",
        "move-column-to-first": "column-move-to-first", "move-column-to-last": "column-move-to-last",
        "consume-or-expel-window-left": "window-consume-or-expel-left",
        "consume-or-expel-window-right": "window-consume-or-expel-right",
        "focus-workspace-up": "workspace-previous", "focus-workspace-down": "workspace-next",
        "focus-workspace-previous": "workspace-focus-last",
        "move-workspace-up": "workspace-move-up", "move-workspace-down": "workspace-move-down",
        "move-column-to-workspace-up": "column-move-to-workspace-previous",
        "move-column-to-workspace-down": "column-move-to-workspace-next",
        "move-window-to-workspace-up": "window-move-to-workspace-previous",
        "move-window-to-workspace-down": "window-move-to-workspace-next",
        "switch-preset-column-width": "window-cycle-primary-extent",
        "switch-preset-window-height": "window-cycle-secondary-extent",
        "toggle-keyboard-shortcuts-inhibit": "shortcuts-inhibit-toggle",
        "power-off-monitors": "dpms-off", "power-on-monitors": "dpms-on", "quit": "session-quit",
        "open-overview": "overview-open", "close-overview": "overview-close", "center-window": "window-center",
        "toggle-windowed-fullscreen": "window-toggle-windowed-fullscreen",
        "consume-window-into-column": "window-consume-from-right",
        "swap-window-left": "window-swap-left", "swap-window-right": "window-swap-right",
        "switch-preset-column-width-back": "window-cycle-primary-extent-back",
        "switch-preset-window-height-back": "window-cycle-secondary-extent-back",
        "focus-column-or-monitor-left": "window-focus-or-output-left",
        "focus-column-or-monitor-right": "window-focus-or-output-right",
        "move-column-left-or-to-monitor-left": "window-move-or-output-left",
        "move-column-right-or-to-monitor-right": "window-move-or-output-right",
        **{f"focus-window-or-monitor-{d}": f"window-focus-or-output-{d}" for d in ("up", "down")},
        **{f"focus-window-or-workspace-{d}": f"window-focus-or-workspace-{d}" for d in ("up", "down")},
        **{f"move-window-{d}-or-to-workspace-{d}": f"window-move-or-workspace-{d}" for d in ("up", "down")},
        **{f"move-column-to-monitor-{d}": f"column-move-to-output-{d}" for d in ("left", "right", "up", "down")},
        **{f"{niri}-{d}": f"{own}-{d}" for d in ("left", "right", "up", "down", "next", "previous") for niri, own in (
            ("focus-monitor", "output-focus"), ("move-window-to-monitor", "window-move-to-output"),
            ("move-workspace-to-monitor", "workspace-move-to-output"))},
    }
    # actions that take the window they're for; the others act on the focused one
    TARGETED = ("window-close", "window-toggle-floating")
    LAYOUTS = {"never": "never", "always": "always", "on-overflow": "on_overflow"}

    def socket_path(self) -> str:
        if os.environ.get("UMBRIEL_SOCKET"):
            return os.environ["UMBRIEL_SOCKET"]
        run, display = os.environ.get("XDG_RUNTIME_DIR"), os.environ.get("WAYLAND_DISPLAY")
        return f"{run}/umbriel-{display}.sock" if run and display else ""

    def ask(self, cmd: str, **fields):
        r = wm_ask(self.socket_path(), json.dumps({"cmd": cmd, **fields}))
        if "err" in r:
            raise WMError(str(r["err"]))
        return r.get("ok")

    def act(self, action: str, **fields):
        self.ask("action", action=action, **fields)

    def reload(self):
        # it also watches its files; this only makes the change immediate
        try:
            self.act("config-reload")
        except WMError:
            pass

    def validate(self, path: Path) -> str:
        if not shutil.which("umbriel"):
            return ""
        try:
            d = json.loads(run_out(["umbriel", "config", "validate", "-c", str(path), "--json"]))
            return next((x["message"] for x in d["diagnostics"] if x["severity"] == "error"), "")
        except (ValueError, KeyError, TypeError):
            return self.check(["umbriel", "config", "validate", "-c", str(path)])

    def version(self) -> str:
        return re.sub(r"(?i)^umbriel\s*v?", "", first_line(["umbriel", "--version"]))

    def native(self, name, pos, st):
        if name in self.ACTIONS:
            return self.ACTIONS[name]
        if name in ("focus-workspace", "move-column-to-workspace", "move-window-to-workspace") and pos:
            verb = {"focus": "workspace-switch", "move-c": "column-move-to-workspace"}.get(
                name[:5] if name.startswith("focus") else name[:6], "window-move-to-workspace")
            if pos[0].isdigit():
                return f"{verb} --index {pos[0]}" if 1 <= int(pos[0]) <= 64 else None
            # the action syntax is split at spaces and has no quoting
            return f"{verb} {pos[0]}" if re.fullmatch(r"[^\s-]\S*", pos[0]) else None
        if name == "switch-layout":
            return "keyboard-layout-next" if pos[:1] != ["prev"] else None
        if name in ("set-column-width", "set-window-height") and pos:
            sign, amount, percent = wm_change(pos[0])
            if not percent or not amount:
                return None             # pixels need the screen's size: send() works them out
            extent = "primary" if name == "set-column-width" else "secondary"
            if sign:
                return f"window-modify-{extent}-extent {sign}{min(amount, 90) / 100:g}"
            return f"window-set-{extent}-extent {max(10, min(amount, 100)) / 100:g}"
        return None

    def run_native(self, name, pos, win):
        if name in ("set-column-width", "set-window-height") and pos and not pos[0].endswith("%"):
            sign, amount, _ = wm_change(pos[0])
            out = next((o for o in self.ask("outputs") if o.get("focused")), None)
            size = (out or {}).get("logical_size", {}).get("width" if name == "set-column-width" else "height", 0)
            if not size:
                raise WMError("no focused output")
            pos = [f"{sign}{100 * amount / size:.3f}%"]
        elif name == "switch-layout" and pos[:1] == ["prev"]:
            # Umbriel 1.1 can only go forward, and wraps around
            for _ in self.ask("keyboard-layouts")["names"][1:]:
                self.act("keyboard-layout-next")
            return
        super().run_native(name, pos, win)

    def send(self, native, win=None):
        words = native.split()
        if win and words[0] in self.TARGETED:
            self.act(words[0], window=win)
        elif win:
            self.with_window(win, lambda: self.send(native))
        else:
            fields = {}
            if words[0].endswith("-to-workspace") or words[0] == "workspace-switch":
                fields["workspace"] = int(words[2]) if words[1] == "--index" else words[1]
            elif len(words) > 1:
                fields["delta" if "-modify-" in words[0] else "fraction"] = float(words[1])
            self.act(words[0], **fields)

    def with_window(self, win: str, do):
        """Umbriel's other actions only act on the focused window: focus it, act, go back."""
        before = next((w["id"] for w in self.ask("windows") if w.get("active")), "")
        if before != win:
            self.act("window-focus", window=win)
        do()
        if before and before != win:
            self.act("window-focus", window=before)

    def power(self, on):
        self.act("dpms-on" if on else "dpms-off")

    def quit(self, skip):
        self.act("session-quit", skip_confirmation=skip)

    def focus_window(self, win):
        self.act("window-focus", window=win)

    def workspace(self, ident: str) -> dict:
        ws = next((w for w in self.ask("workspaces") if w["id"] == ident), None)
        if not ws or not ws.get("output"):
            raise WMError("that workspace is gone")
        return ws

    def focus_workspace(self, ident, output, idx):
        # workspace-activate would take the id, but Umbriel 1.1 doesn't have it
        ws = self.workspace(ident)
        if not ws["focused"]:               # with back_and_forth, switching to it again would leave it
            self.act("workspace-switch", workspace=ws["index"], output=ws["output"])

    def move_to_workspace(self, win, ident, output, ref):
        if ident:
            ws = self.workspace(ident)
            fields = {"workspace": ws["index"], "output": ws["output"]}
        else:
            fields = {"workspace": int(ref) if ref.isdigit() else ref}
        self.with_window(win, lambda: self.act("window-move-to-workspace-silent", **fields))

    def move_to_output(self, win, output):
        ws = next((w for w in self.ask("workspaces") if w.get("output") == output and w["active"]), None)
        if not ws:
            raise WMError(f"no workspace on {output}")
        self.move_to_workspace(win, ws["id"], output, "")

    def set_floating(self, win, on):
        w = next((w for w in self.ask("windows") if w["id"] == win), None)
        if w and bool(w["floating"]) != on:
            self.act("window-toggle-floating", window=win)

    def move_by(self, win, dx, dy):
        self.act("window-move-by", dx=dx, dy=dy, window=win)

    def center(self, win):
        if win:
            self.with_window(win, lambda: self.act("window-center"))
        else:
            self.act("window-center")

    # live state
    @staticmethod
    def shape(family: str, data) -> dict:
        if family == "workspaces":
            # one without an output waits for its unplugged screen
            return {"workspaces": [{"id": w["id"], "idx": w["index"], "name": w["name"] if w.get("named") else "",
                                    "output": w["output"], "is_active": bool(w["active"]), "is_focused": bool(w["focused"]),
                                    "is_urgent": bool(w.get("urgent")), "active_window_id": w.get("focused_window") or None}
                                   for w in data or [] if w.get("output")]}
        if family == "windows":
            return {"windows": [{"id": w["id"], "app_id": w.get("app_id", ""), "title": w.get("title", ""),
                                 "workspace_id": w.get("workspace") or None, "pid": max(0, w.get("pid", 0)),
                                 "is_floating": bool(w.get("floating")), "is_focused": bool(w.get("active")),
                                 "is_urgent": bool(w.get("urgent")), "rect": [w["x"], w["y"], w["w"], w["h"]],
                                 "layout": {"window_size": [w["w"], w["h"]]}} for w in data or []]}
        if family == "overview":
            return {"overviewOpen": bool((data or {}).get("open"))}
        if family == "keyboard_layout":
            return {"layouts": (data or {}).get("names", []), "layoutIndex": (data or {}).get("current_index", 0)}
        if family == "outputs":
            on = [o for o in data or [] if o.get("enabled")]
            return {"outputsAsleep": bool(on) and any(not o.get("powered") for o in on)}
        return {}

    def snapshot(self):
        return {**self.shape("workspaces", self.ask("workspaces")), **self.shape("windows", self.ask("windows"))}

    def watch(self, emit):
        with wm_connect(self.socket_path()) as s, s.makefile("rb") as f:
            s.sendall(json.dumps({"cmd": "subscribe", "events": ["workspaces", "windows", "overview",
                                                                 "keyboard_layout", "outputs"]}).encode() + b"\n")
            s.settimeout(None)
            for line in f:
                ev = json.loads(line)
                if "err" in ev:
                    raise WMError(str(ev["err"]))
                if "event" in ev:
                    emit(self.shape(ev["event"], ev.get("data")))

    # displays
    def outputs(self):
        saved = self.state().get("outputs") or {}
        try:
            profiles = {c["name"]: c["color_profile"] for c in self.ask("color")["outputs"]}
        except (WMError, KeyError, TypeError):
            profiles = {}
        out = []
        for o in self.ask("outputs"):
            modes = wm_mode_list(o.get("modes"), "refresh_mhz")
            cur = next((i for i, m in enumerate(o.get("modes") or []) if m.get("current")), None)
            size, at, phys = o.get("logical_size") or {}, o.get("position") or {}, o.get("physical_size") or {}
            on = bool(o.get("enabled"))
            item = {"name": o["name"], "make": o.get("make") or "", "model": o.get("model") or "", "modes": modes,
                    "current": modes[cur] if on and cur is not None else None, "enabled": on,
                    "x": at.get("x", 0), "y": at.get("y", 0), "logicalW": size.get("width", 0), "logicalH": size.get("height", 0),
                    "scale": o.get("scale") or 1.0, "transform": norm_transform(o.get("transform")),
                    "vrrSupported": o.get("adaptive_sync") is not None, "vrrEnabled": bool(o.get("adaptive_sync")),
                    "physical": [phys["width_mm"], phys["height_mm"]] if phys.get("width_mm") else None,
                    "focused": bool(o.get("focused")), "hdrSupported": display_hdr_capability(o["name"]) is True}
            if item["hdrSupported"]:
                item["hdrMode"] = saved.get(o["name"], {}).get("hdr", "off")
                item["referenceLuminance"] = saved.get(o["name"], {}).get("sdrWhite", 203)
            if item["physical"] and o["name"] in profiles:
                item["iccProfile"] = {"none": "off"}.get(profiles[o["name"]], profiles[o["name"]])
            out.append(item)
        return out

    @staticmethod
    def output_fields(o: dict) -> dict:
        if not o.get("enabled", True):
            return {"enabled": "false"}
        f = {"enabled": "true"}
        if o.get("mode"):
            f["mode"] = toml_str(fmt_mode(o["mode"]))
        if o.get("x") is not None:
            f["position"] = f"[{int(o['x'])}, {int(o.get('y', 0))}]"
        if o.get("scale"):
            f["scale"] = repr(max(0.25, min(4.0, float(o["scale"]))))
        if o.get("transform"):
            f["transform"] = toml_str(norm_transform(o["transform"]))
        if "vrr" in o:
            f["vrr"] = toml_str("always" if o["vrr"] else "disabled")
        if o.get("hdr"):
            f["hdr"] = toml_str(o["hdr"])
        if o.get("sdrWhite"):
            f["sdr_white"] = repr(float(max(80, min(1000, o["sdrWhite"]))))
        if o.get("icc"):
            # without the gamut, a profile changes nothing for apps that aren't color managed
            f["color_profile"], f["sdr_gamut"] = toml_str(o["icc"]), '"srgb"'
        return f

    def set_icc(self, name: str, profile: str, saved: dict):
        """Use a color profile ("off", "edid" or a file) on a display; back to the old one if Umbriel can't."""
        import time
        entry = {k: v for k, v in saved.get(name, {}).items() if k != "icc"}
        before = self.state().get("outputs") or {}
        self.update(outputs={**saved, name: {**entry, **({"icc": profile} if profile != "off" else {})}})
        want = "none" if profile == "off" else profile
        for _ in range(20):
            got = next((c for c in self.ask("color")["outputs"] if c["name"] == name), {})
            if got.get("color_profile") == want:
                break
            time.sleep(0.1)
        else:
            self.update(outputs=before)
            raise WMError(f"{self.config} sets another color_profile for {name}, which wins")
        if got.get("color_profile_resolved") != want:
            self.update(outputs=before)
            raise WMError(f"{name} doesn't describe its colors" if want == "edid" else "Umbriel can't use this profile")

    def apply_outputs(self, spec):
        # Runtime overrides, held in memory only: a mode that turns out not to work is gone
        # with the session. Screens go on before others go off, so one is always left.
        merged = self.output_spec(self.state(), spec)
        for o in sorted(spec, key=lambda o: not o.get("enabled", True)):
            fields = self.output_fields(merged[o["name"]])
            self.ask("config-set", args=[f"output.{toml_str(o['name'])}",
                                         "{ " + ", ".join(f"{k} = {v}" for k, v in fields.items()) + " }"])

    def saved_outputs(self, spec):
        # the file has it now: drop the overrides on top of it
        for o in spec:
            try:
                self.ask("config-unset", args=[f"output.{toml_str(o['name'])}"])
            except WMError:
                pass

    def render(self, st):
        w, b = self.windows(st), lambda v: "true" if v else "false"
        kb, p, cur = st.get("input") or {}, st.get("pointer"), st.get("cursor") or {}
        ring = max(w["focusRingWidth"] if w["focusRing"] else 0, w["borderWidth"] if w["border"] else 0)
        active, inactive = ((w["borderActiveColor"] or w["activeColor"], w["borderInactiveColor"] or w["inactiveColor"])
                            if w["border"] else (w["activeColor"], w["inactiveColor"]))
        out = ["", "[general]", 'autostart = ["flamenco run"]', f"show_cheatsheet = {b(not w['skipHotkeyOverlay'])}"]
        if st.get("primary"):
            out.append(f"xwayland_primary_output = {toml_str(st['primary'])}")
        out += ["", "[environment]", *[f"{k} = {toml_str(v)}" for k, v in wm_env(st).items()],
                "", "[layout]", 'mode = "scrolling"', f"gap = {w['gaps']}",
                "", "[layout.struts]", f"left = {w['struts']}", f"right = {w['struts']}",
                "", "[layout.scrolling]", f"center_focused = {toml_str(self.LAYOUTS[w['centerColumn']])}"]
        if w["defaultWidth"]:
            out.append(f"default_extent_fraction = {max(0.1, w['defaultWidth']):.5g}")
        out += ["", "[workspaces]", f"back_and_forth = {b(w['workspaceBackForth'])}",
                "", "[appearance]", f"prefer_no_csd = {b(w['preferNoCsd'])}", f"border_width = {ring}",
                f"corner_radius = {w['cornerRadius']}",
                "", "[appearance.shadow]", f"enabled = {b(w['shadows'])}",
                "", "[colors.border]", f"focused = {toml_str(active)}", f"unfocused = {toml_str(inactive)}",
                "", "[input.focus]", f"follows_mouse = {toml_str('sloppy' if w['focusFollowsMouse'] else 'off')}",
                "follows_mouse_max_scroll = 0.0",
                "", "[input.cursor]", f"follows_focus = {b(w['warpMouse'])}", f"hide_when_typing = {b(w['hideCursorTyping'])}",
                f"hide_timeout_ms = {w['hideCursorAfter']}"]
        if cur.get("theme"):
            out += [f"theme = {toml_str(cur['theme'])}", f"size = {int(cur.get('size', 24))}"]
        out += ["", "[input.keyboard]"]
        out += [f"{k} = {toml_str(kb[k])}" for k in ("layout", "variant", "options", "model") if str(kb.get(k) or "").strip()]
        out += [f"repeat_delay = {int(kb.get('repeatDelay', 600))}", f"repeat_rate = {int(kb.get('repeatRate', 25))}",
                f"numlock_toggle = {b(kb.get('numlock', True))}",
                f"track_layout = {toml_str('window' if kb.get('trackLayout') == 'window' else 'global')}"]
        if p is not None:
            p = pointer_norm(p)
            out += ["", "[input.mouse]", f"natural_scroll = {b(p['mouseNatural'])}", f"left_handed = {b(p['mouseLeftHanded'])}",
                    f"sensitivity = {float(p['mouseSpeed'])}", f"accel_profile = {toml_str(self.accel(p['mouseAccel']))}",
                    f"scroll_factor = {float(p['mouseScroll'])}",
                    "", "[input.touchpad]", f"natural_scroll = {b(p['touchNatural'])}", f"tap = {b(p['tap'])}",
                    f"disable_while_typing = {b(p['dwt'])}", f"disable_on_external_mouse = {b(p['disableWithMouse'])}",
                    f"sensitivity = {float(p['touchSpeed'])}", f"accel_profile = {toml_str(self.accel(p['touchAccel']))}",
                    f"scroll_factor = {float(p['touchScroll'])}",
                    "", "[input.tablet]", f"map_to_focused_window = {b(p['tabletFocusedWindow'])}"]
        for corner in HOT_CORNERS:
            out += ["", f"[hot_corners.{corner.replace('-', '_')}]", f"enabled = {b(corner in w['overviewCorners'])}",
                    'action = "overview-open"']
        for name, o in sorted((st.get("outputs") or {}).items()):
            out += ["", f"[output.{toml_str(name)}]", *[f"{k} = {v}" for k, v in self.output_fields(o).items()]]
            if name == st.get("primary"):
                out.append("focus_at_startup = true")
        if st.get("primary") and st["primary"] not in (st.get("outputs") or {}):
            out += ["", f"[output.{toml_str(st['primary'])}]", "focus_at_startup = true"]
        for ws in w["workspaces"]:
            out += ["", "[[workspace]]", f"name = {toml_str(ws['name'])}"]
            if ws["output"]:
                out.append(f"home_output = {toml_str(ws['output'])}")
        if w["floating"]:
            out += ["", "[[window_rule]]", "default_floating = true"]
        out += ["", "[[window_rule]]", 'match.title = "^Flamenco (Settings|Setup)$"', "default_floating = true",
                "", "[[window_rule]]", 'match.app_id = "[Ff]irefox$"', 'match.title = "^Picture-in-Picture$"',
                "default_floating = true"]
        for r in w["windowRules"]:
            rule = self.window_rule(r)
            if rule:
                out += ["", "[[window_rule]]", *rule]
        if w["blur"]:
            out += ["", "[[layer_rule]]", f"match.namespace = {toml_str(WM_BLUR_LAYERS)}", "blur = true", "blur_ignore_alpha = 0.2"]
        out += ["", "[keybinds]"]
        if st.get("superKey"):
            out.append('"Mod" = "spawn flamenco ipc superKey tap"')
        # "Super" and "Mod" are different keys to Umbriel, whose own bindings all use "Mod"
        chord = lambda key: re.sub(r"(?i)(^|\+)super(?=\+)", r"\1Mod", key)
        binds = self.binds(st)
        # Its bindings stay unless the key does something else, and 1.1 has no way to remove one.
        off = [sc["key"].strip() for sc in st.get("shortcuts") or [] if sc.get("type") == "none"]
        if wm_bind_key("Mod+Escape") not in {wm_bind_key(k) for k in [*off, *(b["key"] for b in binds)]}:
            off.append("Mod+Escape")        # quits the session
        out += [f'{toml_str(chord(key))} = "spawn true"' for key in off]
        for bind in binds:
            native = bind.get("native")
            fields = [f"action = {toml_str(native or 'spawn ' + self.command(bind['exec']))}"]
            if bind.get("locked"):
                fields.append("allow_when_locked = true")
            if bind.get("once") or (not native and not bind["key"].startswith("XF86")):
                fields.append("repeat = false")
            out.append(f"{toml_str(chord(bind['key']))} = {{ {', '.join(fields)} }}")
        wheel = self.wheel(st)
        if not wheel:
            out += ['"Mod+WheelDown" = "spawn true"', '"Mod+WheelUp" = "spawn true"']
        for key, action in (("WheelDown", wheel and wheel[0]), ("WheelUp", wheel and wheel[1]),
                            ("Ctrl+WheelDown", "move-column-to-workspace-down"), ("Ctrl+WheelUp", "move-column-to-workspace-up"),
                            ("Shift+WheelDown", "focus-column-right"), ("Shift+WheelUp", "focus-column-left"),
                            ("WheelRight", "focus-column-right"), ("WheelLeft", "focus-column-left")):
            if action:
                cooldown = ", cooldown_ms = 150" if "workspace" in action else ""
                out.append(f'"Mod+{key}" = {{ action = {toml_str(self.ACTIONS[action])}{cooldown} }}')
        return out

    @staticmethod
    def accel(profile: str) -> str:
        return "flat" if profile == "flat" else "adaptive"

    @staticmethod
    def window_rule(r: dict) -> list[str]:
        rule = []
        if r["floating"]:
            rule.append(f"default_floating = {'true' if r['floating'] == 'yes' else 'false'}")
        size = {}
        for k in ("width", "height"):
            v = r[k]
            if v:
                size[k] = (int(v[:-1]) / 100, True) if v.endswith("%") else (int(v), False)
        if "width" in size and size["width"][0]:
            v, percent = size["width"]
            rule.append(f"default_scrolling_extent = {max(0.1, min(4.0, v)):g}" if percent else f"default_scrolling_extent_px = {v}")
        if len(size) == 2 and size["width"][1] == size["height"][1] and all(v for v, _ in size.values()):
            percent = size["width"][1]
            fit = lambda v: f"{max(0.1, min(1.0, v)):g}" if percent else str(v)
            rule.append(f"default_floating_size{'' if percent else '_px'} = "
                        f"{{ width = {fit(size['width'][0])}, height = {fit(size['height'][0])} }}")
        if r["maximized"]:
            rule.append("default_maximize = true")
        if r["fullscreen"]:
            rule.append("default_fullscreen = true")
        if r["output"]:
            rule.append(f"default_output = {toml_str(r['output'])}")
        if r["workspace"]:
            position = r["workspace"].isdigit() and 1 <= int(r["workspace"]) <= 64
            rule.append(f"default_workspace = {int(r['workspace']) if position else toml_str(r['workspace'])}")
        if r["opacity"] < 1:
            rule.append(f"opacity = {r['opacity']:g}")
        if r["noScreencast"]:
            rule.append("block_capture = true")
        if not rule:
            return []
        match = ([f"match.app_id = {toml_str(wm_regex(r['app'], True))}"] if r["app"] else []) \
            + ([f"match.title = {toml_str(wm_regex(r['title']))}"] if r["title"] else [])
        return match + rule if match else []


# ── Sway ──

SWAY_KEYS = {**HYPR_KEYS}


def sway_str(v) -> str:
    return '"' + re.sub(r"[\x00-\x1f\x7f]", " ", str(v)).replace("\\", "\\\\").replace('"', '\\"') + '"'


class Sway(WM):
    name, label, portal, program = "sway", "Sway", "wlr", "sway"    # its message tool is program + "msg"
    main, include = "config", "include flamenco.conf"
    # `;` and `,` separate Sway commands, `$` is a variable, and quotes are Sway's own
    direct_command = re.compile(r"[A-Za-z0-9 _@%+=:./|&-]+")
    EVENTS = ("workspace", "window", "output", "input")
    COMMAND, WORKSPACES, SUBSCRIBE, OUTPUTS, TREE, VERSION, INPUTS = 0, 1, 2, 3, 4, 7, 100
    ACTIONS = {
        "close-window": "kill", "fullscreen-window": "fullscreen toggle", "toggle-window-floating": "floating toggle",
        "switch-focus-between-floating-and-tiling": "focus mode_toggle", "center-window": "move position center",
        "toggle-column-tabbed-display": "layout toggle tabbed split",
        "focus-column-left": "focus left", "focus-column-right": "focus right",
        "focus-window-up": "focus up", "focus-window-down": "focus down",
        "move-column-left": "move left", "move-column-right": "move right",
        "move-window-up": "move up", "move-window-down": "move down",
        "focus-workspace-up": "workspace prev_on_output", "focus-workspace-down": "workspace next_on_output",
        "focus-workspace-previous": "workspace back_and_forth",
        **{f"move-{what}-to-workspace-{d}": f"move container to workspace {to}_on_output"
           for what in ("column", "window") for d, to in (("up", "prev"), ("down", "next"))},
        "power-off-monitors": "output * power off", "power-on-monitors": "output * power on", "quit": "exit",
        **{f"focus-monitor-{d}": f"focus output {d}" for d in ("left", "right", "up", "down")},
        **{f"move-{what}-to-monitor-{d}": f"move container to output {d}"
           for what in ("column", "window") for d in ("left", "right", "up", "down")},
    }
    # Sway counts rotation clockwise, niri (and wl_output) counter-clockwise
    TRANSFORM = {"90": "270", "270": "90", "flipped-90": "flipped-270", "flipped-270": "flipped-90"}

    def exchange(self, sock, kind: int, payload: str = ""):
        body = payload.encode()
        sock.sendall(b"i3-ipc" + len(body).to_bytes(4, sys.byteorder) + kind.to_bytes(4, sys.byteorder) + body)

    @staticmethod
    def receive(sock) -> tuple[int, object]:
        def exactly(n: int) -> bytes:
            data = b""
            while len(data) < n:
                chunk = sock.recv(n - len(data))
                if not chunk:
                    raise WMError("the compositor closed the connection")
                data += chunk
            return data
        head = exactly(14)
        if head[:6] != b"i3-ipc":
            raise WMError("not a Sway socket")
        size = int.from_bytes(head[6:10], sys.byteorder)
        return int.from_bytes(head[10:14], sys.byteorder), json.loads(exactly(size) or b"null")

    def ask(self, kind: int, payload: str = ""):
        try:
            with wm_connect(os.environ.get(COMPOSITOR_ENV[self.name], "")) as s:
                self.exchange(s, kind, payload)
                return self.receive(s)[1]
        except (OSError, ValueError) as e:
            raise WMError(f"no answer from {self.label}: {e}") from None

    def send(self, native, win=None):
        if win and not str(win).isdigit():
            raise WMError(f"not a window: {win!r}")
        for r in self.ask(self.COMMAND, (f"[con_id={win}] " if win else "") + native) or []:
            if not r.get("success"):
                raise WMError(r.get("error") or f"{self.label} rejected {native!r}")

    def reload(self):
        try:
            self.send("reload")
        except WMError:
            pass

    def validate(self, path):
        return self.check([self.program, "-C", "-c", str(path)])

    def version(self):
        return re.sub(rf"(?i)^{self.program} (version )?", "", first_line([self.program, "--version"]))

    def workspace_name(self, ref: str, st: dict) -> str:
        """Sway knows a workspace by its whole name: number 2 may be called "2: web"."""
        if ref.isdigit():
            named = self.windows(st)["workspaces"]
            return f"{ref}: {named[int(ref) - 1]['name']}" if 1 <= int(ref) <= len(named) else ref
        return next((f"{i}: {w['name']}" for i, w in enumerate(self.windows(st)["workspaces"], 1) if w["name"] == ref), ref)

    def workspace_ref(self, ref: str, st: dict) -> str:
        name = self.workspace_name(ref, st)
        return ("number " if name[:1].isdigit() else "") + sway_str(name)

    def native(self, name, pos, st):
        if name in self.ACTIONS:
            return self.ACTIONS[name]
        if name == "focus-workspace" and pos:
            return "workspace " + self.workspace_ref(pos[0], st)
        if name in ("move-column-to-workspace", "move-window-to-workspace") and pos:
            return "move container to workspace " + self.workspace_ref(pos[0], st)
        if name == "switch-layout":
            return "input type:keyboard xkb_switch_layout " + ("prev" if pos[:1] == ["prev"] else "next")
        if name in ("set-column-width", "set-window-height") and pos:
            sign, amount, percent = wm_change(pos[0])
            verb = {"+": "grow", "-": "shrink", "": "set"}[sign]
            return f"resize {verb} {'width' if name == 'set-column-width' else 'height'} {amount:g} {'ppt' if percent else 'px'}"
        return None

    def power(self, on):
        self.send("output * power " + ("on" if on else "off"))

    def quit(self, skip):
        self.send("exit")

    def focus_window(self, win):
        self.send("focus", win)

    def focus_workspace(self, ident, output, idx):
        self.send("workspace " + sway_str(ident))

    def move_to_workspace(self, win, ident, output, ref):
        self.send("move container to workspace " + (sway_str(ident) if ident else self.workspace_ref(ref, self.state())), win)

    def move_to_output(self, win, output):
        self.send("move container to output " + sway_str(output), win)

    def set_floating(self, win, on):
        self.send("floating " + ("enable" if on else "disable"), win)

    def move_by(self, win, dx, dy):
        for value, more, less in ((dx, "right", "left"), (dy, "down", "up")):
            if value:
                self.send(f"move {more if value > 0 else less} {abs(value)} px", win)

    def center(self, win):
        self.send("move position center", win)

    @staticmethod
    def shape(tree: dict, listed: list[dict]) -> dict:
        info = {w["name"]: w for w in listed}
        spaces, windows = [], []

        def walk(node, workspace):
            for child in [*node.get("nodes", []), *node.get("floating_nodes", [])]:
                if child.get("pid") and not child.get("nodes"):
                    r = child.get("rect") or {}
                    rect = [r.get(k, 0) for k in ("x", "y", "width", "height")]
                    windows.append({"id": child["id"], "app_id": child.get("app_id") or (child.get("window_properties") or {}).get("class") or "",
                                    "title": child.get("name") or "", "workspace_id": workspace, "pid": child["pid"],
                                    "is_floating": child.get("type") == "floating_con", "is_focused": bool(child.get("focused")),
                                    "is_urgent": bool(child.get("urgent")), "rect": rect, "layout": {"window_size": rect[2:]}})
                else:
                    walk(child, workspace)

        for output in tree.get("nodes", []):
            for i, ws in enumerate(output.get("nodes", []), 1):
                if output.get("name") == "__i3":        # the scratchpad: windows without a workspace
                    walk(ws, None)
                    continue
                name, more = ws["name"], info.get(ws["name"], {})
                m = re.match(r"(\d+)(?::\s*)?(.*)$", name)
                spaces.append({"id": name, "idx": int(m.group(1)) if m else i, "name": m.group(2) if m else name,
                               "output": output["name"], "is_active": bool(more.get("visible")),
                               "is_focused": bool(more.get("focused")), "is_urgent": bool(more.get("urgent"))})
                walk(ws, name)
        return {"workspaces": spaces, "windows": windows}

    def snapshot(self):
        return self.shape(self.ask(self.TREE), self.ask(self.WORKSPACES))

    def extra_state(self) -> dict:
        return {}

    def keyboard(self) -> dict:
        boards = [i for i in self.ask(self.INPUTS) if i.get("type") == "keyboard" and i.get("xkb_layout_names")]
        kb = max(boards, key=lambda i: len(i["xkb_layout_names"]), default={})
        return {"layouts": [n or "" for n in kb.get("xkb_layout_names", [])], "layoutIndex": kb.get("xkb_active_layout_index", 0)}

    def watch(self, emit):
        import select
        with wm_connect(os.environ.get(COMPOSITOR_ENV[self.name], "")) as s:
            self.exchange(s, self.SUBSCRIBE, json.dumps(self.EVENTS))
            self.receive(s)
            changed = {"input", "output", "window"}
            while True:
                if "input" in changed:
                    emit(self.keyboard())
                if "output" in changed:
                    on = [o for o in self.ask(self.OUTPUTS) if o.get("active")]
                    emit({"outputsAsleep": bool(on) and any(o.get("power", o.get("dpms")) is False for o in on)})
                if changed - {"input"}:
                    emit({**self.snapshot(), **self.extra_state()})
                changed = set()
                s.settimeout(None)
                # wait for one event, then take the burst that comes with it
                while not changed or select.select([s], [], [], 0.02)[0]:
                    s.settimeout(None if not changed else 5)
                    kind = self.receive(s)[0] & 0x7f
                    changed.add({1: "output", 21: "input"}.get(kind, "window"))

    def outputs(self):
        out = []
        for o in self.ask(self.OUTPUTS):
            if o.get("non_desktop"):
                continue
            modes = wm_mode_list(o.get("modes"), "refresh")
            on, cur, rect = bool(o.get("active")), o.get("current_mode") or {}, o.get("rect") or {}
            current = {"w": cur.get("width", 0), "h": cur.get("height", 0), "r": cur.get("refresh", 0), "preferred": False}
            t = norm_transform(o.get("transform"))
            sync = o.get("adaptive_sync_status")
            out.append({"name": o["name"], "make": o.get("make") or "", "model": o.get("model") or "", "modes": modes,
                        "current": next((m for m in modes if (m["w"], m["h"], m["r"]) == (current["w"], current["h"], current["r"])), current) if on else None,
                        "enabled": on, "x": rect.get("x", 0), "y": rect.get("y", 0),
                        "logicalW": rect.get("width", 0), "logicalH": rect.get("height", 0),
                        "scale": o.get("scale") if (o.get("scale") or 0) > 0 else 1.0, "transform": self.TRANSFORM.get(t, t),
                        "vrrSupported": (o.get("features") or {}).get("adaptive_sync", sync is not None),
                        "vrrEnabled": sync == "enabled", "physical": None, "focused": bool(o.get("focused")), "hdrSupported": False})
        return out

    def output_command(self, name: str, o: dict) -> str:
        if not o.get("enabled", True):
            return f"output {sway_str(name)} disable"
        t = norm_transform(o.get("transform"))
        parts = ["enable"]
        if o.get("mode"):
            parts.append(f"mode {fmt_mode(o['mode'])}Hz")
        if "x" in o:
            parts.append(f"position {int(o['x'])} {int(o.get('y', 0))}")
        if o.get("scale"):
            parts.append(f"scale {float(o['scale']):g}")
        if o.get("transform"):
            parts.append(f"transform {self.TRANSFORM.get(t, t)}")
        if "vrr" in o:
            parts.append(f"adaptive_sync {'on' if o['vrr'] else 'off'}")
        return f"output {sway_str(name)} " + " ".join(parts)

    def apply_outputs(self, spec):
        merged = self.output_spec(self.state(), spec)
        for o in sorted(spec, key=lambda o: not o.get("enabled", True)):
            self.send(self.output_command(o["name"], merged[o["name"]]))

    def key(self, key: str) -> str:
        *mods, k = key.split("+")
        mods = [{"mod": "Mod4", "super": "Mod4", "alt": "Mod1", "ctrl": "Ctrl", "control": "Ctrl", "shift": "Shift"}
                .get(m.lower(), m) for m in mods]
        return "+".join([*mods, k.lower() if len(k) == 1 else SWAY_KEYS.get(k, k)])

    def render(self, st):
        w, b = self.windows(st), lambda v: "yes" if v else "no"
        kb, p, cur = st.get("input") or {}, st.get("pointer"), st.get("cursor") or {}
        ring = max(w["focusRingWidth"] if w["focusRing"] else 0, w["borderWidth"] if w["border"] else 0)
        active, inactive = ((w["borderActiveColor"] or w["activeColor"], w["borderInactiveColor"] or w["inactiveColor"])
                            if w["border"] else (w["activeColor"], w["inactiveColor"]))
        # Sway has no environment section: hand these to what the session starts
        env = " ".join(f"{k}={v}" for k, v in wm_env(st).items())
        out = ["", f"exec {env} flamenco run",
               "", f"gaps inner {w['gaps']}", "gaps outer 0"]
        if w["struts"]:
            out.append(f"gaps horizontal {w['struts']}")
        # default_border only reaches new windows: for_window covers those already open after a reload
        out += [f"default_border pixel {ring}", f"default_floating_border pixel {ring}", "titlebar_border_thickness 0"]
        out += self.render_look(w)
        for kind, c in (("focused", active), ("focused_inactive", inactive), ("unfocused", inactive)):
            out.append(f"client.{kind} {c} {c} #ffffff {c} {c}")
        out += [f"focus_follows_mouse {b(w['focusFollowsMouse'])}",
                f"mouse_warping {'container' if w['warpMouse'] else 'none'}",
                f"workspace_auto_back_and_forth {b(w['workspaceBackForth'])}",
                "floating_modifier Mod4 normal",
                f"seat * hide_cursor {w['hideCursorAfter']}",
                f"seat * hide_cursor when-typing {'enable' if w['hideCursorTyping'] else 'disable'}"]
        if cur.get("theme"):
            out.append(f"seat * xcursor_theme {sway_str(cur['theme'])} {int(cur.get('size', 24))}")
        out += ["", "input type:keyboard {"]
        out += [f"    xkb_{k} {sway_str(kb[k])}" for k in ("layout", "variant", "options", "model") if str(kb.get(k) or "").strip()]
        out += [f"    repeat_delay {int(kb.get('repeatDelay', 600))}", f"    repeat_rate {int(kb.get('repeatRate', 25))}",
                f"    xkb_numlock {'enabled' if kb.get('numlock', True) else 'disabled'}", "}"]
        if p is not None:
            p, e = pointer_norm(p), lambda v: "enabled" if v else "disabled"
            accel = lambda v: "flat" if v == "flat" else "adaptive"
            out += ["input type:pointer {", f"    pointer_accel {p['mouseSpeed']:g}", f"    accel_profile {accel(p['mouseAccel'])}",
                    f"    natural_scroll {e(p['mouseNatural'])}", f"    left_handed {e(p['mouseLeftHanded'])}",
                    f"    scroll_factor {p['mouseScroll']:g}", "}",
                    "input type:touchpad {", f"    pointer_accel {p['touchSpeed']:g}", f"    accel_profile {accel(p['touchAccel'])}",
                    f"    natural_scroll {e(p['touchNatural'])}", f"    tap {e(p['tap'])}", f"    dwt {e(p['dwt'])}",
                    f"    scroll_factor {p['touchScroll']:g}",
                    f"    events {'disabled_on_external_mouse' if p['disableWithMouse'] else 'enabled'}", "}"]
        out.append("")
        out += [self.output_command(name, o) for name, o in sorted((st.get("outputs") or {}).items())]
        if st.get("primary"):
            out += [f"exec {self.program}msg focus output {sway_str(st['primary'])}"] if re.fullmatch(r"[\w.-]+", st["primary"]) else []
        for i, ws in enumerate(w["workspaces"], 1):
            if ws["output"]:
                out.append(f"workspace {sway_str(self.workspace_name(str(i), st))} output {sway_str(ws['output'])}")
        out.append("")
        if w["floating"]:
            out += ['for_window [app_id=".*"] floating enable', 'for_window [class=".*"] floating enable']
        out += ['for_window [title="^Flamenco (Settings|Setup)$"] floating enable',
                'for_window [app_id="[Ff]irefox$" title="^Picture-in-Picture$"] floating enable, sticky enable']
        for r in w["windowRules"]:
            out += self.window_rule(r, st)
        out.append("")
        for bind in self.binds(st):
            native = bind.get("native")
            flags = ("--locked " if bind.get("locked") else "") \
                + ("--no-repeat " if bind.get("once") or (not native and not bind["key"].startswith("XF86")) else "")
            out.append(f"bindsym {flags}{self.key(bind['key'])} {native or 'exec ' + self.command(bind['exec'])}")
        wheel = self.wheel(st)
        for key, action in (("button5", wheel and wheel[0]), ("button4", wheel and wheel[1]),
                            ("Ctrl+button5", "move-column-to-workspace-down"), ("Ctrl+button4", "move-column-to-workspace-up"),
                            ("Shift+button5", "focus-column-right"), ("Shift+button4", "focus-column-left")):
            if action:
                out.append(f"bindsym --whole-window Mod4+{key} {self.ACTIONS[action]}")
        return out

    def render_look(self, w: dict) -> list[str]:
        return []

    def rule_commands(self, r: dict) -> list[str]:
        return []

    def window_rule(self, r: dict, st: dict) -> list[str]:
        cmds = []
        if r["floating"]:
            cmds.append("floating " + ("enable" if r["floating"] == "yes" else "disable"))
        for k in ("width", "height"):
            if r[k]:
                cmds.append(f"resize set {k} {r[k][:-1] + ' ppt' if r[k].endswith('%') else r[k] + ' px'}")
        cmds += self.rule_commands(r)
        if r["output"]:
            cmds.append("move container to output " + sway_str(r["output"]))
        if r["workspace"]:
            cmds.append("move container to workspace " + self.workspace_ref(r["workspace"], st))
        if r["fullscreen"]:
            cmds.append("fullscreen enable")
        if r["opacity"] < 1:
            cmds.append(f"opacity {r['opacity']:g}")
        title = f' title="{wm_regex(r["title"])}"' if r["title"] else ""
        # Wayland apps have an app_id, X11 ones a class
        matches = [f'{k}="{wm_regex(r["app"], True)}"{title}' for k in ("app_id", "class")] if r["app"] else [title.strip()]
        return [f"for_window [{m}] {', '.join(cmds)}" for m in matches if m and cmds]


# ── displays through wlr-randr (Mango, labwc) ──

class WlrRandr:
    def live_outputs(self) -> dict:
        """What the compositor itself says about each output: width, height, active."""
        raise NotImplementedError

    def outputs(self):
        # wlr-output-management has the modes, which these compositors tell no other way
        if not shutil.which("wlr-randr"):
            raise WMError(f"display settings on {self.label} need wlr-randr")
        try:
            listed = json.loads(run_out(["wlr-randr", "--json"]))
        except ValueError:
            raise WMError("wlr-randr couldn't list the displays") from None
        live = self.live_outputs()
        out = []
        for o in listed:
            modes = wm_mode_list(o.get("modes"), "refresh", 1000)
            cur = next((i for i, m in enumerate(o.get("modes") or []) if m.get("current")), None)
            on, at, m = bool(o.get("enabled")), o.get("position") or {}, live.get(o["name"], {})
            phys = o.get("physical_size") or {}
            if on and cur is not None and "width" not in m:     # not told: work it out
                size = [round(modes[cur][k] / (o.get("scale") or 1)) for k in "wh"]
                size = size[::-1] if norm_transform(o.get("transform")).endswith(("90", "270")) else size
                m = {**m, "width": size[0], "height": size[1]}
            out.append({"name": o["name"], "make": o.get("make") or "", "model": o.get("model") or "", "modes": modes,
                        "current": modes[cur] if on and cur is not None else None, "enabled": on,
                        "x": at.get("x", 0), "y": at.get("y", 0), "logicalW": m.get("width", 0), "logicalH": m.get("height", 0),
                        "scale": o.get("scale") or 1.0, "transform": norm_transform(o.get("transform")),
                        "vrrSupported": "adaptive_sync" in o, "vrrEnabled": bool(o.get("adaptive_sync")),
                        "physical": [phys["width"], phys["height"]] if phys.get("width") else None,
                        "focused": bool(m.get("active")), "hdrSupported": False})
        return out

    def randr_command(self, outputs: list[dict]) -> list[str]:
        cmd = ["wlr-randr"]
        for m in outputs:
            cmd += ["--output", m["name"]]
            if not m.get("enabled", True):
                cmd.append("--off")
                continue
            cmd.append("--on")
            if m.get("mode"):
                cmd += ["--mode", fmt_mode(m["mode"]) + "Hz"]
            if "x" in m:
                cmd += ["--pos", f"{int(m['x'])},{int(m.get('y', 0))}"]
            if m.get("scale"):
                cmd += ["--scale", f"{float(m['scale']):g}"]
            if m.get("transform"):
                cmd += ["--transform", norm_transform(m["transform"])]
            if "vrr" in m and m.get("vrrSupported", True):
                cmd += ["--adaptive-sync", "enabled" if m["vrr"] else "disabled"]
        return cmd

    def apply_outputs(self, spec):
        merged = self.output_spec(self.state(), spec)
        # one call, so the layout changes as a whole
        cmd = self.randr_command([{**merged[o["name"]], "name": o["name"], "vrrSupported": o.get("vrrSupported", True)} for o in spec])
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        except (OSError, subprocess.TimeoutExpired) as e:
            raise WMError(f"couldn't run wlr-randr: {e}") from None
        if r.returncode != 0:
            raise WMError((r.stderr or r.stdout).strip() or "wlr-randr failed")


# ── Mango (MangoWM, MangoWC) ──

class Mango(WlrRandr, WM):
    name, label, portal = "mango", "Mango", "wlr"
    main, include = "config.conf", "source=./flamenco.conf"
    direct_command = re.compile(r"[A-Za-z0-9 _@%+=:./|&-]+")    # a comma ends an argument
    shell_actions = {f"power-{x}-monitors": f"flamenco wm action power-{x}-monitors" for x in ("off", "on")}
    ACTIONS = {
        "toggle-overview": "toggleoverview", "close-window": "killclient", "fullscreen-window": "togglefullscreen",
        "maximize-column": "togglemaximizescreen", "toggle-window-floating": "togglefloating",
        "center-window": "centerwin", "focus-window-previous": "focuslast",
        "focus-column-left": "focusdir,left", "focus-column-right": "focusdir,right",
        "focus-window-up": "focusdir,up", "focus-window-down": "focusdir,down",
        "move-column-left": "exchange_client,left", "move-column-right": "exchange_client,right",
        "move-window-up": "exchange_client,up", "move-window-down": "exchange_client,down",
        "consume-or-expel-window-left": "scroller_stack,left", "consume-or-expel-window-right": "scroller_stack,right",
        "focus-workspace-up": "viewtoleft", "focus-workspace-down": "viewtoright", "focus-workspace-previous": "view,-1",
        **{f"move-{what}-to-workspace-{d}": f"tagto{to}" for what in ("column", "window") for d, to in (("up", "left"), ("down", "right"))},
        "switch-preset-column-width": "switch_proportion_preset", "switch-layout": "switch_keyboard_layout", "quit": "quit",
        **{f"focus-monitor-{d}": f"focusmon,{d}" for d in ("left", "right", "up", "down")},
        **{f"move-{what}-to-monitor-{d}": f"tagmon,{d}" for what in ("column", "window") for d in ("left", "right", "up", "down")},
    }

    def socket_path(self) -> str:
        return os.environ.get("MANGO_INSTANCE_SIGNATURE", "")

    def ask(self, what: str) -> dict:
        r = wm_ask(self.socket_path(), what)
        if "error" in r:
            raise WMError(str(r["error"]))
        return r

    def send(self, native, win=None):
        self.ask(f"dispatch {native}" + (f" client,{int(win)}" if win else ""))

    def reload(self):
        try:
            self.send("reload_config")
        except WMError:
            pass

    def validate(self, path):
        return self.check(["mango", "-c", str(path), "-p"])

    def version(self):
        return re.sub(r"(?i)^mango\s*", "", first_line(["mango", "-v"]))

    @staticmethod
    def tag(ref: str, w: dict) -> int | None:
        """Mango's workspaces are tags 1-9; a name is Flamenco's, for the tag at its place."""
        n = int(ref) if ref.isdigit() else next((i for i, x in enumerate(w["workspaces"], 1) if x["name"] == ref), 0)
        return n if 1 <= n <= 9 else None

    def native(self, name, pos, st):
        if name in self.ACTIONS:
            return self.ACTIONS[name]
        if name in ("focus-workspace", "move-column-to-workspace", "move-window-to-workspace") and pos:
            tag = self.tag(pos[0], self.windows(st))
            return tag and f"{'view' if name == 'focus-workspace' else 'tag'},{tag}"
        if name == "set-column-width" and pos and re.fullmatch(r"\d+%", pos[0]):
            return f"set_proportion,{max(10, min(100, int(pos[0][:-1]))) / 100:g}"
        if name in ("set-column-width", "set-window-height") and pos:
            sign, amount, percent = wm_change(pos[0])
            if not sign:
                return None             # on a tiled window Mango would add it: run_native() works out the change
            # a key binding can't know the screen, so a share is of 1080p there
            px = round(amount * (19.2 if name == "set-column-width" else 10.8)) if percent else round(amount)
            return f"resizewin,{sign}{px},+0" if name == "set-column-width" else f"resizewin,+0,{sign}{px}"
        return None

    def run_native(self, name, pos, win):
        if name in ("set-column-width", "set-window-height") and pos:
            sign, amount, percent = wm_change(pos[0])
            side = "width" if name == "set-column-width" else "height"
            client = next((c for c in self.ask("get all-clients").get("clients", [])
                           if (str(c["id"]) == str(win) if win else c.get("is_focused"))), None)
            if not client:
                raise WMError("that window is gone")
            if sign or not percent or side == "height" or client.get("is_floating"):
                if percent:
                    amount *= next(m[side] for m in self.monitors() if m["name"] == client["monitor"]) / 100
                change = round(amount) if sign == "+" else -round(amount) if sign else round(amount) - client[side]
                pos = [f"{change:+d}"]
        super().run_native(name, pos, win)

    def monitors(self) -> list[dict]:
        return self.ask("get all-monitors").get("monitors", [])

    def power(self, on):
        for m in self.monitors():
            self.send(f"{'wakeup' if on else 'sleep'}_monitor,{m['name']}")

    def quit(self, skip):
        self.send("quit")

    def focus_window(self, win):
        self.send("focusid", win)

    def focus_workspace(self, ident, output, idx):
        output, _, tag = ident.rpartition(":")
        if output != self.focused_output():
            self.send(f"focusmon,{output}")
        self.send(f"view,{int(tag)}")

    def move_to_workspace(self, win, ident, output, ref):
        client = next((c for c in self.ask("get all-clients").get("clients", []) if str(c["id"]) == str(win)), None)
        if not client:
            raise WMError("that window is gone")
        if ident:
            output, _, tag = ident.rpartition(":")
        else:
            output, tag = client["monitor"], self.tag(ref, self.windows(self.state()))
        if not tag:
            raise WMError(f"no workspace {ref!r}")
        self.send(f"tagsilent,{tag}" if output == client["monitor"] else f"tagcrossmon,{tag},{output}", win)

    def move_to_output(self, win, output):
        self.send(f"tagmon,{output}", win)

    def set_floating(self, win, on):
        client = next((c for c in self.ask("get all-clients").get("clients", []) if str(c["id"]) == str(win)), None)
        if client and bool(client["is_floating"]) != on:
            self.send("togglefloating", win)

    def move_by(self, win, dx, dy):
        self.send(f"movewin,{dx:+d},{dy:+d}", win)

    def center(self, win):
        self.send("centerwin", win)

    @staticmethod
    def shape(monitors: list[dict], clients: list[dict], names: list[str]) -> dict:
        spaces, windows, shown = [], [], {}
        for m in monitors:
            active = [t["index"] for t in m["tags"] if t["is_active"]]
            shown[m["name"]] = active
            for t in m["tags"]:
                n = t["index"]
                spaces.append({"id": f"{m['name']}:{n}", "idx": n, "name": names[n - 1] if n <= len(names) else "",
                               "output": m["name"], "is_active": n in active,
                               # several tags can be on view at once; one of them is the focused workspace
                               "is_focused": bool(m.get("active")) and active[:1] == [n], "is_urgent": bool(t.get("is_urgent"))})
        for c in clients:
            tags = c.get("tags") or []
            tag = next((t for t in tags if t in shown.get(c["monitor"], [])), tags[0] if tags else 0)
            hidden = c.get("is_minimized") or (c.get("is_scratchpad") and not c.get("is_visible"))
            windows.append({"id": c["id"], "app_id": c.get("appid") or "", "title": c.get("title") or "",
                            "workspace_id": f"{c['monitor']}:{tag}" if tag and not hidden else None, "pid": max(0, c.get("pid", 0)),
                            "is_floating": bool(c.get("is_floating")), "is_focused": bool(c.get("is_focused")),
                            "is_urgent": bool(c.get("is_urgent")), "rect": [c["x"], c["y"], c["width"], c["height"]],
                            "layout": {"window_size": [c["width"], c["height"]]}})
        return {"workspaces": spaces, "windows": windows}

    def names(self) -> list[str]:
        return [w["name"] for w in self.windows(self.state())["workspaces"]]

    def snapshot(self):
        return self.shape(self.monitors(), self.ask("get all-clients").get("clients", []), self.names())

    def watch(self, emit):
        import select
        # one stream per connection
        streams, state, buffers = {}, {"monitors": [], "clients": []}, {}
        try:
            for what in ("all-monitors", "all-clients", "keyboardlayout"):
                s = wm_connect(self.socket_path())
                streams[s], buffers[s] = what, b""
                s.sendall(f"watch {what}\n".encode())
            while True:
                changed = False
                for s in select.select(list(streams), [], [])[0]:
                    chunk = s.recv(65536)
                    if not chunk:
                        raise WMError("Mango closed the connection")
                    *lines, buffers[s] = (buffers[s] + chunk).split(b"\n")
                    for line in filter(None, lines):
                        d = json.loads(line)
                        if "layout" in d:
                            # Mango names only the layout in use; the others are known by their codes
                            codes = [c for c in str((self.state().get("input") or {}).get("layout", "")).split(",") if c]
                            emit({"layouts": [d["layout"], *codes[1:]], "layoutIndex": 0})
                        for k in state:
                            if k in d:
                                state[k], changed = d[k], True
                if changed and state["monitors"]:
                    emit(self.shape(state["monitors"], state["clients"], self.names()))
        finally:
            for s in streams:
                s.close()

    def live_outputs(self):
        return {m["name"]: m for m in self.monitors()}

    def key(self, key: str) -> tuple[str, str]:
        mods, k = hypr_combo(key)
        return "+".join(mods.split()) or "NONE", k

    def render(self, st):
        w, b = self.windows(st), lambda v: 1 if v else 0
        kb, p, cur = st.get("input") or {}, st.get("pointer"), st.get("cursor") or {}
        ring = max(w["focusRingWidth"] if w["focusRing"] else 0, w["borderWidth"] if w["border"] else 0)
        active, inactive = ((w["borderActiveColor"] or w["activeColor"], w["borderInactiveColor"] or w["inactiveColor"])
                            if w["border"] else (w["activeColor"], w["inactiveColor"]))
        color = lambda c: "0x" + (c.lstrip("#") + "ff")[:8]
        safe = lambda v: re.sub(r"[\x00-\x1f\x7f]", "", str(v)).strip()
        out = ["", "exec_once=flamenco run", *[f"env={k},{v}" for k, v in wm_env(st).items()],
               "", f"gap_inner_horizontal={w['gaps']}", f"gap_inner_vertical={w['gaps']}",
               f"gap_outer_horizontal={w['gaps']}", f"gap_outer_vertical={w['gaps']}", f"border_px={ring}",
               f"border_radius={w['cornerRadius']}", f"focus_color={color(active)}", f"border_color={color(inactive)}",
               f"shadows={b(w['shadows'])}", "shadow_only_floating=0", f"blur_layer={b(w['blur'])}",
               f"sloppy_focus={b(w['focusFollowsMouse'])}", f"warp_cursor={b(w['warpMouse'])}",
               f"cursor_hide_on_keypress={b(w['hideCursorTyping'])}",
               f"cursor_hide_timeout={math.ceil(w['hideCursorAfter'] / 1000)}",
               f"view_current_to_back={b(w['workspaceBackForth'])}",
               f"scroller_structs={w['struts']}", "scroller_prefer_overspread=0",
               f"scroller_focus_center={b(w['centerColumn'] == 'always')}",
               f"scroller_prefer_center={b(w['centerColumn'] == 'on-overflow')}"]
        if w["defaultWidth"]:
            out.append(f"scroller_default_proportion={max(0.1, w['defaultWidth']):.5g}")
        if cur.get("theme"):
            out += [f"cursor_theme={safe(cur['theme'])}", f"cursor_size={int(cur.get('size', 24))}"]
        out.append("")
        out += [f"xkb_rules_{k}={safe(kb[k])}" for k in ("layout", "variant", "options", "model") if str(kb.get(k) or "").strip()]
        out += [f"repeat_delay={int(kb.get('repeatDelay', 600))}", f"repeat_rate={int(kb.get('repeatRate', 25))}",
                f"numlock_on={b(kb.get('numlock', True))}"]
        if p is not None:
            p, accel = pointer_norm(p), lambda v: 1 if v == "flat" else 2
            out += [f"mouse_natural_scrolling={b(p['mouseNatural'])}", f"mouse_left_handed={b(p['mouseLeftHanded'])}",
                    f"mouse_accel_speed={p['mouseSpeed']:g}", f"mouse_accel_profile={accel(p['mouseAccel'])}",
                    f"axis_scroll_factor={p['mouseScroll']:g}", f"trackpad_natural_scrolling={b(p['touchNatural'])}",
                    f"tap_to_click={b(p['tap'])}", f"trackpad_disable_while_typing={b(p['dwt'])}",
                    f"trackpad_accel_speed={p['touchSpeed']:g}", f"trackpad_accel_profile={accel(p['touchAccel'])}",
                    f"trackpad_scroll_factor={p['touchScroll']:g}",
                    f"trackpad_send_events_mode={2 if p['disableWithMouse'] else 0}"]
        out.append("")
        outputs = dict(st.get("outputs") or {})
        if st.get("primary"):
            outputs.setdefault(st["primary"], {})
        for name, o in sorted(outputs.items()):
            f = [f"name:^{wm_regex(name)}$"]
            if not o.get("enabled", True):
                f.append("disable:1")
            else:
                if o.get("mode"):
                    f += [f"width:{int(o['mode']['w'])}", f"height:{int(o['mode']['h'])}", f"refresh:{int(o['mode']['r']) / 1000:.3f}"]
                if "x" in o:
                    f += [f"x:{int(o['x'])}", f"y:{int(o.get('y', 0))}"]
                if o.get("scale"):
                    f.append(f"scale:{float(o['scale']):g}")
                f.append(f"rr:{TRANSFORMS.index(norm_transform(o.get('transform')))}")
                if "vrr" in o:
                    f.append(f"vrr:{b(o['vrr'])}")
            if name == st.get("primary"):
                f.append("primary:1")
            out.append("monitor_rule=" + ",".join(f))
        layout = "layout_name:scroller" + (",open_as_floating:1" if w["floating"] else "")
        out.append(f"tag_rule=id:*,{layout}")
        for i, ws in enumerate(w["workspaces"][:9], 1):
            on = f"monitor_name:{ws['output']}," if ws["output"] else ""
            out.append(f"tag_rule=id:{i},{on}no_hide:1,{layout}")
        out += ["", "window_rule=is_floating:1,title:^Flamenco (Settings|Setup)$",
                "window_rule=is_floating:1,app_id:[Ff]irefox$,title:^Picture-in-Picture$"]
        for r in w["windowRules"]:
            rule = self.window_rule(r, w)
            if rule:
                out.append(rule)
        out.append("")
        for bind in self.binds(st):
            mods, key = self.key(bind["key"])
            out.append(f"bind{'l' if bind.get('locked') else ''}={mods},{key},"
                       + (bind.get("native") or "spawn_shell," + self.command(bind.get("exec", ""))))
        out += ["mousebind=SUPER,btn_left,moveresize,curmove", "mousebind=SUPER,btn_right,moveresize,curresize"]
        wheel = self.wheel(st)
        for mods, way, action in (("SUPER", "DOWN", wheel and wheel[0]), ("SUPER", "UP", wheel and wheel[1]),
                                  ("SUPER+CTRL", "DOWN", "move-column-to-workspace-down"), ("SUPER+CTRL", "UP", "move-column-to-workspace-up"),
                                  ("SUPER+SHIFT", "DOWN", "focus-column-right"), ("SUPER+SHIFT", "UP", "focus-column-left")):
            if action:
                out.append(f"axisbind={mods},{way},{self.ACTIONS[action]}")
        too_long = next((l for l in out if len(l.partition("=")[2].encode()) > 255), None)
        if too_long:
            raise ValueError(f"too long for Mango's config: {too_long[:60]}…")
        return out

    def window_rule(self, r: dict, w: dict) -> str:
        f = []
        if r["floating"]:
            f.append(f"is_floating:{1 if r['floating'] == 'yes' else 0}")
        for k in ("width", "height"):
            if r[k]:
                # below 1 is a share of the screen, so 100% has to be just under it
                f.append(f"{k}:{min(int(r[k][:-1]) / 100, 0.999):g}" if r[k].endswith("%") else f"{k}:{int(r[k])}")
        if r["maximized"]:
            f.append("is_maximized:1")
        if r["fullscreen"]:
            f.append("is_fullscreen:1")
        if r["output"]:
            f.append(f"monitor:{r['output']}")
        if r["workspace"] and self.tag(r["workspace"], w):
            f.append(f"tags:{self.tag(r['workspace'], w)}")
        if r["opacity"] < 1:
            f += [f"focused_opacity:{r['opacity']:g}", f"unfocused_opacity:{r['opacity']:g}"]
        if r["noScreencast"]:
            f.append("shield_when_capture:1")
        match = ([f"app_id:{wm_regex(r['app'], True)}"] if r["app"] else []) + ([f"title:{wm_regex(r['title'])}"] if r["title"] else [])
        return "window_rule=" + ",".join(f + match) if f and match else ""


# ── Scroll (a Sway fork with niri-like columns) ──

class Scroll(Sway):
    name, label, program = "scroll", "Scroll", "scroll"
    SCROLLER = 120
    EVENTS = (*Sway.EVENTS, "scroller")
    ACTIONS = {
        **{k: v for k, v in Sway.ACTIONS.items() if k != "toggle-column-tabbed-display"},   # it has no `layout` command
        "toggle-overview": "scale_workspaces toggle",
        "focus-column-first": "focus beginning", "focus-column-last": "focus end",
        "move-column-to-first": "move beginning", "move-column-to-last": "move end",
        # nomode moves the window alone: out of its column, or into the next one
        "consume-or-expel-window-left": "move left nomode", "consume-or-expel-window-right": "move right nomode",
        "switch-preset-column-width": "cycle_size h next", "switch-preset-window-height": "cycle_size v next",
        "maximize-column": "toggle_size this 1.0 1.0", "center-column": "align center",
    }

    def native(self, name, pos, st):
        if name in ("set-column-width", "set-window-height") and pos and re.fullmatch(r"\d+%", pos[0]):
            return f"set_size {'h' if name == 'set-column-width' else 'v'} {max(5, min(100, int(pos[0][:-1]))) / 100:g}"
        return super().native(name, pos, st)

    def extra_state(self) -> dict:
        try:
            return {"overviewOpen": bool((self.ask(self.SCROLLER) or {}).get("scroller", {}).get("overview"))}
        except WMError:
            return {}

    def render_look(self, w):
        b = lambda v: "true" if v else "false"
        out = [f"default_decoration border_radius {w['cornerRadius']} shadow {b(w['shadows'])}",
               f"layout_default_mode {'center_horiz' if w['centerColumn'] == 'always' else 'nocenter_horiz'}"]
        if w["defaultWidth"]:
            out.append(f"layout_default_width {max(0.1, w['defaultWidth']):.5g}")
        return out

    def rule_commands(self, r):
        return ["set_size h 1.0"] if r["maximized"] else []


# ── labwc ──
# It has no IPC of its own. What the shell needs comes from Wayland protocols any client
# may use: ext-workspace, wlr-foreign-toplevel-management and wlr-output-power-management.
# They don't say which workspace a window is on, nor where it is or how to move it.

class Wayland:
    """The little of Wayland's wire format this takes. No file descriptors: nothing bound here sends any."""

    def __init__(self):
        import threading
        display = os.environ.get("WAYLAND_DISPLAY", "")
        self.sock = wm_connect(display and os.path.join(os.environ.get("XDG_RUNTIME_DIR", ""), display))
        self.lock, self.data, self.last = threading.Lock(), b"", 1
        self.handlers = {1: self.on_display}
        self.registry = self.new(self.on_registry)
        self.send(1, 1, self.registry)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.sock.close()

    def new(self, handler=None) -> int:
        self.last += 1
        if handler:
            self.handlers[self.last] = handler
        return self.last

    def send(self, obj: int, opcode: int, *args):
        body = b""
        for a in args:
            if isinstance(a, str):
                raw = a.encode() + b"\0"
                body += len(raw).to_bytes(4, sys.byteorder) + raw + b"\0" * (-len(raw) % 4)
            else:
                body += (a & 0xffffffff).to_bytes(4, sys.byteorder)
        head = obj.to_bytes(4, sys.byteorder) + ((len(body) + 8) << 16 | opcode).to_bytes(4, sys.byteorder)
        with self.lock:
            self.sock.sendall(head + body)

    @staticmethod
    def args(signature: str, body: bytes) -> list:
        """u: number, s: string, a: array of numbers."""
        out, at = [], 0
        for kind in signature:
            n = int.from_bytes(body[at:at + 4], sys.byteorder)
            at += 4
            if kind != "u":
                raw = body[at:at + n]
                at += n + -n % 4
                n = raw[:-1].decode(errors="replace") if kind == "s" else [
                    int.from_bytes(raw[i:i + 4], sys.byteorder) for i in range(0, len(raw), 4)]
            out.append(n)
        return out

    def pump(self, timeout: float | None) -> bool:
        """Handle what the compositor sent. False when nothing came in time."""
        import select
        if not select.select([self.sock], [], [], timeout)[0]:
            return False
        chunk = self.sock.recv(65536)
        if not chunk:
            raise WMError("the compositor closed the connection")
        self.data += chunk
        while len(self.data) >= 8:
            obj, word = (int.from_bytes(self.data[i:i + 4], sys.byteorder) for i in (0, 4))
            size = word >> 16
            if size < 8:
                raise WMError("unreadable Wayland message")
            if len(self.data) < size:
                break
            body, self.data = self.data[8:size], self.data[size:]
            if handler := self.handlers.get(obj):
                handler(word & 0xffff, body)
        return True

    def roundtrip(self):
        done = []
        self.send(1, 0, self.new(lambda *_: done.append(True)))
        while not done:
            if not self.pump(5):
                raise WMError("the compositor doesn't answer")

    def bind(self, name: int, interface: str, version: int, handler=None) -> int:
        obj = self.new(handler)
        self.send(self.registry, 0, name, interface, version, obj)
        return obj

    def on_display(self, op, body):
        if op == 0:
            raise WMError("Wayland error: " + self.args("uus", body)[2])
        self.handlers.pop(self.args("u", body)[0], None)

    def on_registry(self, op, body):
        raise NotImplementedError


class LabwcSession(Wayland):
    MAXIMIZED, MINIMIZED, ACTIVATED, FULLSCREEN = range(4)
    NEEDED = {"zwlr_foreign_toplevel_manager_v1": 3, "ext_workspace_manager_v1": 1}

    def __init__(self):
        self.outputs, self.tops, self.spaces = {}, {}, {}
        self.seat = self.toplevels = self.manager = self.power = 0
        self.count, self.changed, self.focused = 0, True, ""
        super().__init__()
        self.roundtrip()                # what there is
        for interface, bound in (("wlr-foreign-toplevel-management", self.toplevels), ("ext-workspace", self.manager)):
            if not bound:
                self.sock.close()
                raise WMError(f"this labwc doesn't offer {interface}: it's too old, or privilegedInterfaces in rc.xml leaves it out")
        self.roundtrip()                # what those hold
        self.settle()

    def on_registry(self, op, body):
        if op == 1:
            name = self.args("u", body)[0]
            self.outputs = {k: o for k, o in self.outputs.items() if o["global"] != name}
            self.changed = True
            return
        name, interface, version = self.args("usu", body)
        if interface == "wl_output":
            obj = self.bind(name, interface, min(version, 4), lambda op, body: self.on_output(obj, op, body))
            self.outputs[obj] = {"global": name, "name": "", "on": True, "power": 0}
            if self.power:
                self.watch_power(obj)
        elif interface == "wl_seat" and not self.seat:
            self.seat = self.bind(name, interface, 1)
        elif interface == "zwlr_output_power_manager_v1":
            self.power = self.bind(name, interface, 1)
            for obj in self.outputs:
                self.watch_power(obj)
        elif interface == "zwlr_foreign_toplevel_manager_v1":
            self.toplevels = self.bind(name, interface, min(version, 3), self.on_toplevels)
        elif interface == "ext_workspace_manager_v1":
            self.manager = self.bind(name, interface, 1, self.on_workspaces)

    def on_output(self, obj, op, body):
        if op == 4 and obj in self.outputs:
            self.outputs[obj]["name"], self.changed = self.args("s", body)[0], True

    def watch_power(self, obj):
        def on(op, body):
            if op == 0 and obj in self.outputs:
                self.outputs[obj]["on"], self.changed = self.args("u", body)[0] == 1, True
        self.outputs[obj]["power"] = self.new(on)
        self.send(self.power, 0, self.outputs[obj]["power"], obj)

    def on_toplevels(self, op, body):
        if op == 0:
            obj = self.args("u", body)[0]
            self.count += 1             # Wayland reuses its numbers
            self.tops[obj] = {"id": self.count, "title": "", "app_id": "", "outputs": [], "state": [], "space": None}
            self.handlers[obj] = lambda op, body: self.on_toplevel(obj, op, body)

    def on_toplevel(self, obj, op, body):
        t = self.tops[obj]
        if op in (0, 1):
            t[("title", "app_id")[op]] = self.args("s", body)[0]
        elif op in (2, 3):
            output = self.args("u", body)[0]
            t["outputs"] = [o for o in t["outputs"] if o != output] + ([output] if op == 2 else [])
        elif op == 4:
            t["state"] = self.args("a", body)[0]
        elif op == 5:
            self.changed = True
        elif op == 6:
            del self.tops[obj], self.handlers[obj]
            self.send(obj, 7)
            self.changed = True

    def on_workspaces(self, op, body):
        if op == 0:
            group = self.args("u", body)[0]
            self.handlers[group] = lambda *_: None      # labwc has one group, on every output
        elif op == 1:
            obj = self.args("u", body)[0]
            self.spaces[obj] = {"name": "", "state": 0}
            self.handlers[obj] = lambda op, body: self.on_workspace(obj, op, body)
        elif op == 2:
            self.changed = True

    def on_workspace(self, obj, op, body):
        if op == 1:
            self.spaces[obj]["name"] = self.args("s", body)[0]
        elif op == 3:
            self.spaces[obj]["state"] = self.args("u", body)[0]
        elif op == 5:
            del self.spaces[obj], self.handlers[obj]
            self.send(obj, 0)

    def active_space(self) -> int | None:
        return next((o for o, s in self.spaces.items() if s["state"] & 1), None)

    def settle(self):
        """Which workspace each window is on. New windows open on the one in view, and focusing
        a window brings its workspace into view, so the focused window is always on that one."""
        current = self.active_space()
        for t in self.tops.values():
            if self.ACTIVATED in t["state"] or t["space"] not in self.spaces:
                t["space"] = current
            if self.ACTIVATED in t["state"] and t["outputs"]:
                self.focused = self.outputs.get(t["outputs"][0], {}).get("name", "")

    def follow(self):
        """Wait for a change, and take the burst that comes with it."""
        self.changed = False
        while not self.changed:
            self.pump(None)
            while self.pump(0.02):
                pass
        self.settle()

    def model(self) -> dict:
        names = [o["name"] for o in self.outputs.values() if o["name"]]
        focused = self.focused if self.focused in names else next(iter(names), "")
        order, spaces, windows = list(self.spaces), [], []
        for name in names:
            for i, (obj, s) in enumerate(self.spaces.items(), 1):
                on = bool(s["state"] & 1)
                spaces.append({"id": f"{name}:{i}", "idx": i, "name": "" if s["name"] == str(i) else s["name"], "output": name,
                               "is_active": on, "is_focused": on and name == focused, "is_urgent": bool(s["state"] & 2)})
        for t in self.tops.values():
            on = next((self.outputs[o]["name"] for o in t["outputs"] if o in self.outputs), focused)
            full = self.MAXIMIZED in t["state"] or self.FULLSCREEN in t["state"]
            windows.append({"id": t["id"], "app_id": t["app_id"], "title": t["title"], "pid": 0,
                            "workspace_id": f"{on}:{order.index(t['space']) + 1}" if t["space"] in order and on else None,
                            # every window floats; one that covers the screen counts as tiled
                            "is_floating": not full, "is_focused": self.ACTIVATED in t["state"], "is_urgent": False})
        return {"workspaces": spaces, "windows": windows,
                "outputsAsleep": bool(self.outputs) and any(not o["on"] for o in self.outputs.values())}

    # ── requests ──
    def top(self, win=None) -> tuple[int, dict]:
        found = next(((o, t) for o, t in list(self.tops.items())
                      if (str(t["id"]) == str(win) if win else self.ACTIVATED in t["state"])), None)
        if not found:
            raise WMError("that window is gone" if win else "no focused window")
        return found

    def activate(self, win):
        obj, t = self.top(win)
        if self.MINIMIZED in t["state"]:
            self.send(obj, 3)
        self.send(obj, 4, self.seat)

    def toggle(self, win, state: int, on: int, off: int, *extra):
        obj, t = self.top(win)
        self.send(obj, off) if state in t["state"] else self.send(obj, on, *extra)

    def show_space(self, index: int):
        order = list(self.spaces)
        if not 1 <= index <= len(order):
            raise WMError(f"no workspace {index}")
        self.send(order[index - 1], 1)
        self.send(self.manager, 0)

    def set_power(self, on: bool):
        if not self.power:
            raise WMError("this labwc can't switch displays off")
        for o in list(self.outputs.values()):
            self.send(o["power"], 0, int(on))


def xml_el(name: str, body: str = "", /, **attrs) -> str:
    from xml.sax.saxutils import quoteattr
    clean = lambda v: re.sub(r"[\x00-\x1f\x7f]", " ", str(v))
    head = name + "".join(f" {k}={quoteattr(clean(v))}" for k, v in attrs.items())
    return f"<{head}>{body}</{name}>" if body else f"<{head} />"


def block_write(path: Path, begin: str, end: str, body: str):
    """Put `body` between two marker lines, after whatever else the file has."""
    text = path.read_text() if path.is_file() else ""
    block = f"{begin}\n{body.rstrip()}\n{end}\n"
    old = re.search(re.escape(begin) + r"\n.*?" + re.escape(end) + r"\n?", text, re.S)
    new = text[:old.start()] + block + text[old.end():] if old else text + ("\n" if text and not text.endswith("\n") else "") + block
    if new != text:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(new)


def labwc_act(action: str, **options) -> str:
    return xml_el("action", name=action, **options)


class Labwc(WlrRandr, WM):
    name, label, portal = "labwc", "labwc", "wlr"
    main = "rc.xml"
    # labwc can't include one file in another: Flamenco's settings go between these lines
    BEGIN = "<!-- flamenco.xml begin: managed by Flamenco Settings, regenerated on change -->"
    END = "<!-- flamenco.xml end -->"
    include = f"{BEGIN}\n{END}"
    # Execute runs programs, not shell commands
    direct_command = re.compile(r"[A-Za-z0-9 _@%+=:./-]+")
    shell_actions = {f"power-{x}-monitors": f"flamenco wm action power-{x}-monitors" for x in ("off", "on")}
    WORKSPACES = 9
    ACTIONS = {
        "close-window": labwc_act("Close"), "fullscreen-window": labwc_act("ToggleFullscreen"), "maximize-column": labwc_act("ToggleMaximize"),
        "center-window": labwc_act("AutoPlace", policy="center"), "center-column": labwc_act("AutoPlace", policy="center"),
        "focus-column-left": labwc_act("PreviousWindowImmediate"), "focus-column-right": labwc_act("NextWindowImmediate"),
        **{f"move-{what}-{d}": labwc_act("SnapToEdge", direction=d, combine="yes")
           for what, ways in (("column", ("left", "right")), ("window", ("up", "down"))) for d in ways},
        "focus-workspace-up": labwc_act("GoToDesktop", to="left", wrap="no"), "focus-workspace-down": labwc_act("GoToDesktop", to="right", wrap="no"),
        "focus-workspace-previous": labwc_act("GoToDesktop", to="last"), "quit": labwc_act("Exit"),
        **{f"move-{what}-to-workspace-{d}": labwc_act("SendToDesktop", to=to, wrap="no")
           for what in ("column", "window") for d, to in (("up", "left"), ("down", "right"))},
        **{f"focus-monitor-{d}": labwc_act("FocusOutput", direction=d) for d in ("left", "right", "up", "down")},
        **{f"move-{what}-to-monitor-{d}": labwc_act("MoveToOutput", direction=d)
           for what in ("column", "window") for d in ("left", "right", "up", "down")},
    }
    live = None         # the shell's connection, while events are being watched

    def __init__(self):
        super().__init__()
        self.file = self.dir / "flamenco.xml"

    # ── files ──
    def linked(self) -> bool:
        try:
            text = self.config.read_text()
        except OSError:
            return False
        return -1 < text.find(self.BEGIN) < text.find(self.END)

    def main_text(self, name: str) -> str:
        return ('<?xml version="1.0"?>\n<labwc_config>\n'
                f"<!-- labwc configuration for Flamenco Shell, written by `flamenco {name}-config`.\n"
                "     Your own settings go outside the lines Flamenco manages. -->\n\n"
                f"{self.include}\n\n</labwc_config>\n")

    def text(self, st):
        return "\n".join(['<?xml version="1.0"?>', "<labwc_config>", f"<!-- {MARKER}: managed by Flamenco Settings, regenerated on change."
                          f" labwc doesn't read this copy: {self.main} has the same between its Flamenco lines. -->",
                          *self.render(st), "</labwc_config>"]) + "\n"

    def validate(self, path):
        # labwc has no config check: at least never write XML it can't read
        import xml.etree.ElementTree as ET
        try:
            ET.parse(path)
        except ET.ParseError as e:
            return str(e)
        return ""

    def embed(self, st):
        block_write(self.config, self.BEGIN, self.END, "\n".join(self.render(st)))
        env = self.dir / "environment.d/flamenco.env"
        env.parent.mkdir(exist_ok=True)
        env.write_text("\n".join([f"# {MARKER}: managed by Flamenco Settings, regenerated on change", *self.environment(st)]) + "\n")
        marks = ("# flamenco begin: managed by Flamenco Settings", "# flamenco end")
        block_write(self.dir / "autostart", *marks, "\n".join(self.autostart(st)))
        block_write(self.dir / "themerc-override", *marks, "\n".join(self.theme(st)))

    @staticmethod
    def environment(st) -> list[str]:
        kb, cur = st.get("input") or {}, st.get("cursor") or {}
        # an empty layout is an error; the others are written out so that clearing one takes effect
        env = {**wm_env(st), **{f"XKB_DEFAULT_{k.upper()}": kb.get(k) or {"layout": "us"}.get(k, "")
                                for k in ("layout", "variant", "options", "model")}}
        if cur.get("theme"):
            env |= {"XCURSOR_THEME": cur["theme"], "XCURSOR_SIZE": int(cur.get("size", 24))}
        # labwc expands $ and ~ in here
        return [f"{k}={re.sub(r'[\x00-\x1f\x7f$~]', '', str(v)).strip()}" for k, v in env.items()]

    def autostart(self, st) -> list[str]:
        # (adaptive sync only when on: asking a display without it to switch it off fails too)
        outputs = [{"name": n, **{k: v for k, v in o.items() if k != "vrr" or v}} for n, o in sorted((st.get("outputs") or {}).items())]
        # labwc keeps no display settings. One call each: a display that isn't connected fails its own.
        return [*[shlex.join(self.randr_command([o])) for o in sorted(outputs, key=lambda o: not o.get("enabled", True))],
                "flamenco run &"]

    def theme(self, st) -> list[str]:
        w = self.windows(st)
        ring = max(w["focusRingWidth"] if w["focusRing"] else 0, w["borderWidth"] if w["border"] else 0)
        active, inactive = ((w["borderActiveColor"] or w["activeColor"], w["borderInactiveColor"] or w["inactiveColor"])
                            if w["border"] else (w["activeColor"], w["inactiveColor"]))
        return [f"border.width: {ring}", f"window.active.border.color: {active}", f"window.inactive.border.color: {inactive}"]

    # ── the running compositor ──
    @staticmethod
    def signal(sig: str):
        import signal
        pid = os.environ.get("LABWC_PID", "")
        if not pid.isdigit() or int(pid) < 2:
            raise WMError("LABWC_PID isn't set in this environment")
        try:
            os.kill(int(pid), getattr(signal, sig))
        except OSError as e:
            raise WMError(f"couldn't reach labwc: {e}") from None

    def reload(self):
        try:
            self.signal("SIGHUP")
        except WMError:
            pass

    def quit(self, skip):
        self.signal("SIGTERM")

    def version(self):
        return re.sub(r"(?i)^labwc\s*", "", first_line(["labwc", "--version"]))

    def ask(self, run):
        """run(session), on the shell's connection or one of its own."""
        if self.live:
            return run(self.live)
        with LabwcSession() as s:
            out = run(s)
            s.roundtrip()
            return out

    def snapshot(self):
        return self.ask(lambda s: s.model())

    def watch(self, emit):
        with LabwcSession() as s:
            self.live = s
            try:
                while True:
                    emit(s.model())
                    s.follow()
            finally:
                self.live = None

    def live_outputs(self):
        focused = self.focused_output()
        return {w["output"]: {"active": w["output"] == focused} for w in self.snapshot()["workspaces"]}

    def focused_window_geometry(self):
        raise WMError("labwc doesn't tell where windows are; capture a region instead")

    def power(self, on):
        self.ask(lambda s: s.set_power(on))

    def known(self, win):
        # window numbers belong to the shell's connection
        if win and not self.live:
            raise WMError("on labwc, only the running shell can address a window")

    def focus_window(self, win):
        self.known(win)
        self.ask(lambda s: s.activate(win))

    def focus_workspace(self, ident, output, idx):
        self.ask(lambda s: s.show_space(int(ident.rpartition(":")[2])))

    def run_native(self, name, pos, win):
        self.known(win)
        S = LabwcSession

        def near(s, step):
            order = list(s.spaces)
            at = order.index(s.active_space()) + 1 + step
            if 1 <= at <= len(order):
                s.show_space(at)
        run = {"close-window": lambda s: s.send(s.top(win)[0], 5),
               "fullscreen-window": lambda s: s.toggle(win, S.FULLSCREEN, 8, 9, 0),
               "maximize-column": lambda s: s.toggle(win, S.MAXIMIZED, 0, 1),
               "focus-workspace-up": lambda s: near(s, -1), "focus-workspace-down": lambda s: near(s, 1)}.get(name)
        if name == "focus-workspace" and pos:
            run = lambda s: s.show_space(self.space(pos[0], self.state()))
        if not run:
            raise WMError(f"labwc only does {name!r} from a key binding")
        self.ask(run)

    def cannot(self, *_):
        raise WMError("labwc has no way for other programs to move windows")

    move_to_workspace = move_to_output = set_floating = move_by = center = cannot

    # ── config ──
    def names(self, st) -> list[str]:
        named = [w["name"] for w in self.windows(st)["workspaces"]]
        return named + [str(i) for i in range(len(named) + 1, self.WORKSPACES + 1)]

    def space(self, ref: str, st: dict) -> int:
        names = self.names(st)
        if ref in names:
            return names.index(ref) + 1
        if ref.isdigit() and 1 <= int(ref) <= len(names):
            return int(ref)
        raise WMError(f"no workspace {ref!r}")

    def native(self, name, pos, st):
        if name in self.ACTIONS:
            return self.ACTIONS[name]
        if name in ("focus-workspace", "move-column-to-workspace", "move-window-to-workspace") and pos:
            return labwc_act("GoToDesktop" if name == "focus-workspace" else "SendToDesktop", to=self.names(st)[self.space(pos[0], st) - 1])
        if name in ("set-column-width", "set-window-height") and pos:
            sign, amount, percent = wm_change(pos[0])
            if sign:
                return labwc_act("ResizeRelative", **{"right" if name == "set-column-width" else "bottom":
                                                     f"{sign.replace('+', '')}{amount:g}{'%' if percent else ''}"})
        return None

    @staticmethod
    def key(key: str) -> str:
        *mods, k = key.split("+")
        mods = [{"mod": "W", "super": "W", "alt": "A", "ctrl": "C", "control": "C", "shift": "S"}.get(m.lower(), m) for m in mods]
        return "-".join([*mods, k.lower() if len(k) == 1 else HYPR_KEYS.get(k, k)])

    def render(self, st):
        w, b = self.windows(st), lambda v: "yes" if v else "no"
        kb, p = st.get("input") or {}, st.get("pointer")
        el = lambda name, value: xml_el(name, str(value))
        from xml.sax.saxutils import escape
        out = ["<core>", el("decoration", "server" if w["preferNoCsd"] else "client"), el("gap", w["gaps"]), "</core>",
               "<theme>", el("cornerRadius", w["cornerRadius"]), el("dropShadows", b(w["shadows"])), "</theme>",
               "<focus>", el("followMouse", b(w["focusFollowsMouse"])), "</focus>"]
        if w["struts"]:
            out.append(xml_el("margin", left=w["struts"], right=w["struts"], top=0, bottom=0))
        out += ["<desktops>", el("popupTime", 0), "<names>", *[el("name", escape(n)) for n in self.names(st)], "</names>", "</desktops>"]
        out += [f"<keyboard layoutScope=\"{'window' if kb.get('trackLayout') == 'window' else 'global'}\">",
                el("numlock", "on" if kb.get("numlock", True) else "off"),
                el("repeatDelay", int(kb.get("repeatDelay", 600))), el("repeatRate", int(kb.get("repeatRate", 25)))]
        for bind in self.binds(st):
            action = bind.get("native") or labwc_act("Execute", command=self.command(bind["exec"]))
            more = {"allowWhenLocked": "yes"} if bind.get("locked") else {}
            out.append(xml_el("keybind", action, key=self.key(bind["key"]), **more))
        out += ["</keyboard>", "<mouse>", "<default />"]
        if w["hideCursorAfter"]:
            out += [el("hideCursor", "yes"), el("hideCursorDelay", w["hideCursorAfter"])]
        wheel = self.wheel(st)
        out.append('<context name="All">')
        for way, action in (("W-Down", wheel and wheel[0]), ("W-Up", wheel and wheel[1]),
                            ("W-C-Down", "move-column-to-workspace-down"), ("W-C-Up", "move-column-to-workspace-up")):
            if action:
                out.append(xml_el("mousebind", self.ACTIONS[action], direction=way, action="Scroll"))
        out += ["</context>", '<context name="Frame">',
                *[xml_el("mousebind", labwc_act(a), button=f"W-{k}", action="Drag") for k, a in (("Left", "Move"), ("Right", "Resize"))], "</context>", "</mouse>"]
        if p is not None:
            p, accel = pointer_norm(p), lambda v: "flat" if v == "flat" else "adaptive"
            out += ["<libinput>", '<device category="non-touch">', el("naturalScroll", b(p["mouseNatural"])),
                    el("leftHanded", b(p["mouseLeftHanded"])), el("pointerSpeed", f"{p['mouseSpeed']:g}"),
                    el("accelProfile", accel(p["mouseAccel"])), el("scrollFactor", f"{p['mouseScroll']:g}"), "</device>",
                    '<device category="touchpad">', el("naturalScroll", b(p["touchNatural"])), el("tap", b(p["tap"])),
                    el("disableWhileTyping", b(p["dwt"])), el("pointerSpeed", f"{p['touchSpeed']:g}"),
                    el("accelProfile", accel(p["touchAccel"])), el("scrollFactor", f"{p['touchScroll']:g}"),
                    el("sendEventsMode", "disabledOnExternalMouse" if p["disableWithMouse"] else "yes"), "</device>", "</libinput>"]
        rules = [r for r in (self.window_rule(r, st) for r in w["windowRules"]) if r]
        return out + (["<windowRules>", *rules, "</windowRules>"] if rules else [])

    def window_rule(self, r: dict, st: dict) -> str:
        glob = lambda s: re.sub(r"([*?\[])", r"[\1]", s)
        acts = []
        if r["output"]:
            acts.append(labwc_act("MoveToOutput", output=r["output"]))
        if r["width"].isdigit() and r["height"].isdigit():
            acts.append(labwc_act("ResizeTo", width=r["width"], height=r["height"]))
        if r["maximized"]:
            acts.append(labwc_act("Maximize"))
        if r["fullscreen"]:
            acts.append(labwc_act("ToggleFullscreen"))
        if r["workspace"]:
            try:
                acts.append(labwc_act("SendToDesktop", to=self.names(st)[self.space(r["workspace"], st) - 1]))
            except WMError:
                pass
        match = ({"identifier": glob(r["app"])} if r["app"] else {}) | ({"title": f"*{glob(r['title'])}*"} if r["title"] else {})
        return xml_el("windowRule", "".join(acts), **match) if acts and match else ""


WMS = {c.name: c for c in (Umbriel, Sway, Scroll, Mango, Labwc)}


def wm_backend() -> WM | None:
    """The running compositor's backend; None on niri and Hyprland, which have their own code."""
    cls = WMS.get(compositor())
    return cls() if cls else None


def wm_seed() -> dict:
    """A first state for a new config, from what's already chosen in Settings."""
    try:
        saved = json.loads((CONFIG_DIR / "settings.json").read_text())
    except (OSError, ValueError):
        saved = {}
    keyboard, spaces = saved.get("keyboard") or {}, saved.get("workspaces") or {}
    st = {"shortcuts": keyboard.get("shortcuts") or DEFAULT_SHORTCUTS,
          "input": {k: keyboard[k] for k in ("layout", "variant", "options", "model", "repeatDelay", "repeatRate",
                                             "numlock", "trackLayout") if k in keyboard},
          "windows": window_norm({**(saved.get("windows") or {}), "workspaces": spaces.get("named") or []}),
          "workspaceScroll": workspace_scroll_norm(spaces)}
    if saved.get("pointer"):
        st["pointer"] = pointer_norm(saved["pointer"])
    # set up from inside niri or Hyprland: the displays stay as they are now
    listing = {"NIRI_SOCKET": display_list, "HYPRLAND_INSTANCE_SIGNATURE": hypr_display_list}.get(
        COMPOSITOR_ENV.get(compositor(), ""))
    if listing and os.environ.get(COMPOSITOR_ENV[compositor()]):
        try:
            st["outputs"] = WM().output_spec({}, [
                {**o, "mode": o["current"], "vrr": o["vrrEnabled"] if o["vrrSupported"] else None} for o in listing()])
        except (SystemExit, OSError, ValueError, KeyError, subprocess.SubprocessError):
            print("note: couldn't read the current displays; set them in Settings → Displays", file=sys.stderr)
    return st


def cmd_wm_config(name: str, args: list[str]) -> int:
    import time
    wm = WMS[name]()
    st = {**wm_seed(), **wm.state()}
    if "--print" in args:
        print("\n".join(wm.render(st)).lstrip("\n"))
        return 0
    try:
        wm.commit(st)
    except ValueError as e:
        die(str(e))
    if wm.linked():
        print(f"{wm.config} already loads Flamenco's settings; left as it is")
    else:
        if wm.config.exists():
            backup = wm.config.with_name(f"{wm.config.name}.bak-{time.strftime('%Y%m%d-%H%M%S')}")
            backup.write_text(wm.config.read_text())
            print(f"previous config saved as {backup}")
        wm.config.write_text(wm.main_text(name))
        wm.embed(st)
        print(f"wrote {wm.config}")
    print(f"wrote {wm.file}")
    print(f"terminal: {pick_terminal()}  (Super+T / Super+Return)")
    if compositor() == name:
        wm.reload()
    return 0


def cmd_wm(args: list[str]) -> int:
    """events: live state as JSON lines, taking actions (JSON arrays) on stdin with --stdin.
    action: one niri-style action."""
    import threading
    import time
    wm = wm_backend()
    if not wm:
        die("`flamenco wm` is for Umbriel, Sway, Scroll, Mango and labwc")
    sub, rest = (args[0], args[1:]) if args else ("", [])
    if sub == "action" and rest:
        try:
            wm.perform(rest)
        except (WMError, ValueError) as e:
            print(f"flamenco: {wm.label}: {e}", file=sys.stderr)
            return 1
        return 0
    if sub != "events":
        die("usage: flamenco wm events [--stdin] | action ACTION [ARGS]")

    end_with_parent()

    def actions():
        for line in sys.stdin:
            try:
                wm.perform([str(a) for a in json.loads(line)])
            except Exception as e:      # one failed action mustn't end the stream
                print(f"flamenco: {wm.label}: {e}", file=sys.stderr, flush=True)
        os._exit(0)                     # the shell is gone

    if "--stdin" in rest:
        threading.Thread(target=actions, daemon=True).start()

    def emit(patch: dict):
        if patch:
            print(json.dumps(patch), flush=True)

    while True:
        try:
            wm.watch(emit)
        except BrokenPipeError:
            os._exit(0)
        except (WMError, OSError, ValueError, KeyError, TypeError) as e:
            print(f"flamenco: {wm.label}: {e}; trying again", file=sys.stderr, flush=True)
        time.sleep(2)


def wm_virtual(wm: WM, sub: str, args: list[str]) -> int:
    if wm.name != "umbriel":
        die(f"virtual displays aren't available on {wm.label}")
    if sub == "virtual-remove":
        if len(args) != 2 or not args[1].startswith("HEADLESS-FLAMENCO-"):
            die("only Flamenco virtual outputs (HEADLESS-FLAMENCO-...) can be removed here")
        wm.ask("output-destroy", args=[args[1]])
        print(f"display: removed {args[1]}")
        return 0
    spec = json.loads(args[args.index("--json") + 1]) if "--json" in args[:-1] else None
    if not isinstance(spec, dict) or not isinstance(spec.get("name"), str):
        die("usage: flamenco display virtual-create --json {name,width,height,refresh}")
    name = niri_virtual_name(spec["name"].strip())
    try:
        width, height, refresh = int(spec["width"]), int(spec["height"]), float(spec["refresh"])
    except (KeyError, TypeError, ValueError):
        die("width, height and refresh are required numeric values")
    if not 320 <= width <= 16384 or not 200 <= height <= 16384 or not 1 <= refresh <= 1000:
        die("use a resolution from 320×200 to 16384×16384, at 1 to 1000 Hz")
    wm.ask("output-create", args=[name, f"{width}x{height}@{refresh:g}"])
    print(f"display: created {name} at {width}×{height}@{refresh:g} Hz")
    return 0


def wm_display(wm: WM, args: list[str]) -> int:
    """`flamenco display …` on the compositors `flamenco wm` is for."""
    sub = args[0] if args else "list"
    if sub == "virtual-support":
        print(json.dumps({"supported": wm.name == "umbriel", "compositor": wm.name}))
        return 0
    if sub in ("virtual-create", "virtual-remove"):
        return wm_virtual(wm, sub, args)
    if sub == "fallback":
        return display_fallback("--quiet" in args)
    if sub == "list":
        st, outs = wm.state(), sorted(wm.outputs(), key=lambda d: (d["x"], d["y"], d["name"]))
        for o in outs:
            o["hdrPq"], o["primary"] = display_hdr_capability(o["name"]), o["name"] == st.get("primary")
        if "--json" in args:
            print(json.dumps(outs))
        else:
            for o in outs:
                state = f"{fmt_mode(o['current'])} scale {fmt_scale(o['scale'])} {o['transform']} at {o['x']},{o['y']}" if o["current"] else "on" if o["enabled"] else "off"
                print(f"{o['name']:<10} {(o['make'] + ' ' + o['model']).strip():<30} {state}")
        return 0

    def with_live(name: str) -> dict:
        """Saved outputs, with this one's current layout if it was never saved."""
        saved = wm.state().get("outputs") or {}
        if name in saved:
            return saved
        o = next(o for o in wm.outputs() if o["name"] == name)
        return wm.output_spec(wm.state(), [{**o, "mode": o["current"], "vrr": o["vrrEnabled"] if o["vrrSupported"] else None}])

    if sub == "primary" and len(args) == 2:
        if not any(o["name"] == args[1] and o["enabled"] for o in wm.outputs()):
            die("Choose a connected, enabled display.")
        wm.update(primary=args[1], outputs=with_live(args[1]))
        return 0
    if sub == "hdr" and wm.name == "umbriel":
        if len(args) not in (3, 4) or args[2] not in ("off", "auto", "on"):
            die("usage: flamenco display hdr OUTPUT off|auto|on [NITS]")
        if not any(o["name"] == args[1] and o["hdrSupported"] for o in wm.outputs()):
            die("This output does not report HDR support.")
        saved = with_live(args[1])
        entry = {**saved.get(args[1], {}), "hdr": args[2]}
        if len(args) == 4:
            if not re.fullmatch(r"\d{2,4}", args[3]) or not 80 <= int(args[3]) <= 1000:
                die("Invalid SDR reference luminance")
            entry["sdrWhite"] = int(args[3])
        wm.update(outputs={**saved, args[1]: entry})
        return 0
    if sub == "icc" and wm.name == "umbriel":
        if len(args) != 3:
            die("usage: flamenco display icc OUTPUT off|edid|PATH")
        if not any(o["name"] == args[1] and "iccProfile" in o for o in wm.outputs()):
            die("Select a connected physical output.")
        if args[2] not in ("off", "edid"):
            check_icc_file(args[2])
        wm.set_icc(args[1], args[2], with_live(args[1]))
        return 0
    if sub in ("apply", "save") and "--json" in args[:-1]:
        spec = json.loads(args[args.index("--json") + 1])
        if not any(o.get("enabled", True) for o in spec):
            die("Keep at least one display enabled.")
        if sub == "apply":
            wm.apply_outputs(spec)
            return 0
        FALLBACK_STATE.unlink(missing_ok=True)      # a layout chosen by hand wins
        wm.update(outputs=wm.output_spec(wm.state(), spec))
        if hasattr(wm, "saved_outputs"):
            wm.saved_outputs(spec)
        print(f"displays: saved to {wm.file}")
        return 0
    die(f"`flamenco display {sub}` isn't available on {wm.label}")


def wm_settings(wm: WM, part: str, args: list[str]) -> int:
    """`flamenco keyboard | pointer | compositor  get | apply --json SPEC`."""
    st, sub = wm.state(), args[0] if args else "get"
    if sub == "get":
        if part == "keyboard":
            out = {"layout": "", "variant": "", "options": "", "model": "", "repeatDelay": 600, "repeatRate": 25,
                   "numlock": True, "trackLayout": "global", **(st.get("input") or {}),
                   "shortcuts": st.get("shortcuts"), "others": [], "replaced": []}
        elif part == "pointer":
            out = {**pointer_norm(st.get("pointer") or {}), "pinchSupported": False,
                   "tabletWindowSupported": wm.name == "umbriel"}
        else:
            out = {**wm.windows(st), "imported": bool(st.get("windows")), "compositor": wm.name, "outputsOnlySupported": False}
        print(json.dumps(out))
        return 0
    if sub != "apply" or "--json" not in args[:-1]:
        die(f"usage: flamenco {part} get | apply --json SPEC")
    spec = json.loads(args[args.index("--json") + 1])
    if part == "keyboard":
        parts = {k: spec[k] for k in ("input", "shortcuts") if spec.get(k) is not None}
    elif part == "pointer":
        parts = {"pointer": pointer_norm(spec)}
    else:
        parts = {"windows": window_norm(spec), "workspaceScroll": workspace_scroll_norm(spec.get("workspaceScroll"))}
    wm.update(**parts)
    print(f"{part}: {wm.label} config updated")
    return 0


def wm_answers(wm: WM) -> bool:
    try:
        return bool(wm.snapshot())
    except (WMError, KeyError, TypeError):
        return False


def wm_guard(run) -> int:
    """Turn a backend's failure into the CLI's usual one-line error."""
    try:
        return run()
    except (WMError, ValueError) as e:
        die(str(e))


def wm_keys(wm: WM) -> list[dict]:
    st = wm.state()
    return [{"key": b["key"], "title": b["title"] or key_title("spawn-sh", [b.get("exec", "")]),
             "group": key_group(b["key"], b.get("native") or "spawn " + b.get("exec", ""))} for b in wm.binds(st)]


# ─────────────────────────────── apps-theme ──────────────────────────────────

# ─────────────────────────────── theming: back to a desktop's defaults ───────
# For using GNOME or Plasma (even for a while): Flamenco's colors leak into them
# through files they read too (gtk.css overrides that GNOME Tweaks can't undo,
# kdeglobals, gsettings). `apps-theme --reset gnome|kde` puts back the files that
# were there before Flamenco (its backups), removes everything it generated, and
# resets every key it changed to that desktop's own defaults: GNOME (Adwaita,
# its fonts, no color scheme) or KDE (Breeze). The shell stops re-applying its
# theme to apps until you pick Flamenco again in Settings → App Theming.

GTK_KEYS = ("gtk-application-prefer-dark-theme", "gtk-font-name", "gtk-icon-theme-name", "gtk-theme-name",
            "gtk-cursor-theme-name", "gtk-cursor-theme-size")
GS_KEYS = ("color-scheme", "gtk-theme", "font-name", "monospace-font-name", "document-font-name", "icon-theme",
           "cursor-theme", "cursor-size", "accent-color")


def ini_edit(path: Path, edit) -> bool:
    """Change an ini file in place (no backups: this is undoing ours). False if it isn't there."""
    if not path.is_file():
        return False
    cp = ini_read(path)
    edit(cp)
    from io import StringIO
    buf = StringIO()
    cp.write(buf, space_around_delimiters=False)
    path.write_text(buf.getvalue())
    return True


def generated(path: Path) -> bool:
    try:
        return path.is_file() and MARKER in path.read_text(errors="ignore")[:400]
    except OSError:
        return False


def theme_reset(target: str) -> list[str]:
    done = []
    restore()                                         # the user's own files back, ours removed
    kde = target == "kde"
    breeze_gtk = "Breeze" in gtk_themes()
    # GTK: no colour overrides, no forced theme / fonts / icons / cursor
    for v in ("gtk-3.0", "gtk-4.0"):
        css = XDG_CONFIG / v / "gtk.css"
        if generated(css):
            css.unlink()
            done.append(f"{v}/gtk.css removed")

        def gtk_edit(cp, v=v):
            if not cp.has_section("Settings"):
                return
            for k in GTK_KEYS:
                cp.remove_option("Settings", k)
            if kde:
                if breeze_gtk and v == "gtk-3.0":
                    cp.set("Settings", "gtk-theme-name", "Breeze")
                cp.set("Settings", "gtk-icon-theme-name", "breeze")
        if ini_edit(XDG_CONFIG / v / "settings.ini", gtk_edit):
            done.append(f"{v}/settings.ini")
    # GNOME settings: each key back to the schema's default (Adwaita, its fonts, no dark preference)
    if shutil.which("gsettings"):
        iface = "org.gnome.desktop.interface"
        for k in GS_KEYS:
            subprocess.run(["gsettings", "reset", iface, k], capture_output=True)
        if kde:
            if breeze_gtk:
                subprocess.run(["gsettings", "set", iface, "gtk-theme", "Breeze"], capture_output=True)
            subprocess.run(["gsettings", "set", iface, "icon-theme", "breeze"], capture_output=True)
            subprocess.run(["gsettings", "set", iface, "cursor-theme", "breeze_cursors"], capture_output=True)
        done.append("GNOME settings reset" + (" (Breeze for GTK)" if kde else " (Adwaita)"))
    # KDE / Qt: Flamenco's colour scheme out, Breeze (Plasma's default) in
    scheme = XDG_DATA / "color-schemes/Flamenco.colors"
    if scheme.is_file():
        scheme.unlink()

    def kde_edit(cp):
        if cp.has_section("General") and cp.get("General", "ColorScheme", fallback="") == "Flamenco":
            for sec in [x for x in cp.sections() if x.startswith("Colors:")] + ["WM"]:
                cp.remove_section(sec)
            cp.remove_option("General", "ColorScheme")
            if cp.get("General", "Name", fallback="") == "Flamenco":
                cp.remove_option("General", "Name")
        if cp.has_section("KDE"):
            cp.set("KDE", "widgetStyle", "Breeze")
        if kde:
            if not cp.has_section("Icons"):
                cp.add_section("Icons")
            cp.set("Icons", "Theme", "breeze")
            if not cp.has_section("General"):
                cp.add_section("General")
            cp.set("General", "ColorScheme", "BreezeLight")
    if ini_edit(XDG_CONFIG / "kdeglobals", kde_edit):
        done.append("kdeglobals")
    if kde and shutil.which("plasma-apply-colorscheme"):
        subprocess.run(["plasma-apply-colorscheme", "BreezeLight"], capture_output=True)
    # qt5ct / qt6ct (Qt apps in niri): the style's own palette, no stylesheet, no forced fonts
    for ct in ("qt5ct", "qt6ct"):
        def qt_edit(cp):
            if not cp.has_section("Appearance"):
                cp.add_section("Appearance")
            cp.set("Appearance", "custom_palette", "false")
            cp.remove_option("Appearance", "color_scheme_path")
            cp.set("Appearance", "style", "Breeze" if kde else "Fusion")
            if cp.has_section("Interface"):
                cp.set("Interface", "stylesheets", "@Invalid()")
            if cp.has_section("Fonts"):
                cp.remove_section("Fonts")
        if ini_edit(XDG_CONFIG / ct / f"{ct}.conf", qt_edit):
            done.append(ct)
    # the default X cursor Flamenco set
    cur = XDG_DATA / "icons/default/index.theme"
    if generated(cur):
        cur.unlink()
    save_manifest({"files": [], "backups": {}, "gsettings": {}})
    return done


def cmd_apps_theme(args: list[str]) -> int:
    if "--restore" in args:
        return restore()
    if "--reset" in args:
        i = args.index("--reset")
        target = args[i + 1] if i + 1 < len(args) else "gnome"
        if target not in ("gnome", "kde"):
            die("usage: flamenco apps-theme --reset gnome|kde")
        for d in theme_reset(target):
            print(d)
        print("Apps are back to " + ("KDE's defaults (Breeze)" if target == "kde" else "GNOME's defaults (Adwaita)") + ". Restart open apps to see it.")
        return 0
    raw = None
    if "--json" in args:
        i = args.index("--json")
        if i + 1 >= len(args):
            die("--json needs an argument")
        raw = args[i + 1]
    elif "--stdin" in args:
        raw = sys.stdin.read()
    elif "--file" in args:
        raw = Path(args[args.index("--file") + 1]).read_text()
    else:
        die("usage: flamenco apps-theme --json SPEC | --stdin | --file PATH | --restore | --reset gnome|kde")
    try:
        spec = Spec(json.loads(raw))
    except json.JSONDecodeError as e:
        die(f"invalid theme JSON: {e}")

    match_mode(spec)
    m = load_manifest()
    done = apply_cursor_tint(spec)          # first: the cursor theme may become its tinted copy
    try:
        if spec.o.get("qt", True):
            done += apply_qt(spec, m)
        if spec.o.get("gtk", True):
            done += apply_gtk(spec, m)
        done += apply_cursor(spec, m)
        done += apply_sound(spec, m)
        done += apply_extra_apps(spec, m)
    finally:
        save_manifest(m)
    print("themed: " + (", ".join(done) or "nothing (Qt and GTK disabled)"))
    return 0


def restore() -> int:
    m = load_manifest()
    restored = removed = 0
    for target, backup in m.get("backups", {}).items():
        t = Path(target)
        if backup is None:
            if t.exists():
                t.unlink()
                removed += 1
        elif Path(backup).exists():
            t.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(backup, t)
            restored += 1
    for f in m.get("files", []):
        p = Path(f)
        if p.exists() and f not in m.get("backups", {}):
            p.unlink()
            removed += 1
    restore_niri_cursor(m)
    gs = 0
    if shutil.which("gsettings"):
        for k, v in m.get("gsettings", {}).items():
            schema, key = k.split(" ", 1)
            # values come back GVariant-formatted ('foo'); strip quotes for `gsettings set`
            if len(v) >= 2 and v[0] == v[-1] == "'":
                v = v[1:-1]
            subprocess.run(["gsettings", "set", schema, key, v], capture_output=True)
            gs += 1
    save_manifest({"files": [], "backups": {}})
    print(f"restored {restored} file(s), removed {removed} generated file(s), reset {gs} gsettings key(s)")
    return 0


# ─────────────────────────────── UI icons from an icon theme ─────────────────
# Settings → Appearance → UI icons: the shell's own icons (Material Symbols names)
# drawn from an installed icon theme (Adwaita, Papirus, Breeze…) instead. Each
# Material name maps to freedesktop / Adwaita names to try; `icons map THEME`
# looks them up through the theme and what it inherits (hicolor last), the
# "-symbolic" ones first (one color, so the shell tints them), and prints
# {material: {p: path, s: symbolic}}. Names a theme lacks stay Material Symbols.

UI_ICON_MAP = {
    # system and status
    "wifi": ["network-wireless-signal-excellent", "network-wireless"], "wifi_off": ["network-wireless-offline", "network-wireless-disabled"],
    "signal_wifi_4_bar": ["network-wireless-signal-excellent"], "network_wifi_3_bar": ["network-wireless-signal-good"],
    "network_wifi_2_bar": ["network-wireless-signal-ok"], "network_wifi_1_bar": ["network-wireless-signal-weak"],
    "signal_wifi_statusbar_not_connected": ["network-wireless-no-route", "network-wireless-offline"],
    "wifi_find": ["network-wireless-acquiring"], "wifi_password": ["network-wireless-encrypted"],
    "lan": ["network-wired"], "settings_ethernet": ["network-wired"], "router": ["network-workgroup", "network-server"],
    "network_check": ["network-transmit-receive"], "vpn_key": ["network-vpn"], "vpn_lock": ["network-vpn"], "vpn_key_off": ["network-vpn-disabled", "network-vpn"],
    "bluetooth": ["bluetooth-active", "bluetooth"], "bluetooth_connected": ["bluetooth-active"], "bluetooth_disabled": ["bluetooth-disabled"],
    "volume_up": ["audio-volume-high"], "volume_down": ["audio-volume-medium"], "volume_mute": ["audio-volume-low"], "volume_off": ["audio-volume-muted"],
    "mic": ["audio-input-microphone"], "mic_off": ["microphone-sensitivity-muted", "audio-input-microphone-muted"],
    "speaker": ["audio-speakers", "audio-card"], "headphones": ["audio-headphones"], "graphic_eq": ["audio-x-generic", "multimedia-equalizer"],
    "battery_full": ["battery-full", "battery-level-100"], "battery_charging_full": ["battery-full-charging", "battery-level-100-charging"],
    "battery_5_bar": ["battery-good"], "battery_alert": ["battery-caution", "battery-empty"], "battery_saver": ["power-profile-power-saver", "battery-good"],
    "brightness_6": ["display-brightness"], "brightness_low": ["display-brightness-low", "display-brightness"], "brightness_4": ["display-brightness"],
    "nightlight": ["night-light"], "bedtime": ["night-light", "weather-clear-night"], "dark_mode": ["weather-clear-night", "night-light"], "light_mode": ["weather-clear"],
    "contrast": ["display-brightness", "applications-graphics"],
    "power_settings_new": ["system-shutdown"], "power": ["system-shutdown"], "logout": ["system-log-out"], "exit_to_app": ["system-log-out"], "login": ["system-users"],
    "restart_alt": ["system-reboot", "view-refresh"], "lock": ["system-lock-screen", "changes-prevent"], "lock_open": ["changes-allow"], "lock_clock": ["system-lock-screen"],
    "bolt": ["power-profile-performance", "battery-full-charging"], "eco": ["power-profile-power-saver"], "balance": ["power-profile-balanced"], "speed": ["power-profile-performance"],
    "rocket_launch": ["power-profile-performance"],
    "notifications": ["preferences-system-notifications", "notification"], "notifications_active": ["preferences-system-notifications"],
    "notifications_unread": ["notification-new", "preferences-system-notifications"], "notifications_off": ["notifications-disabled", "notification-disabled"],
    "do_not_disturb_on": ["notifications-disabled", "action-unavailable"],
    "coffee": ["caffeine-cup-full", "preferences-desktop-screensaver"], "screen_record": ["media-record"], "stop_circle": ["media-playback-stop"],
    "screenshot_region": ["screenshot-recorded", "applets-screenshooter"], "screenshot_monitor": ["applets-screenshooter", "camera-photo"], "screenshot_frame": ["applets-screenshooter"],
    "colorize": ["color-select", "applications-graphics"], "palette": ["preferences-desktop-theme", "applications-graphics"], "format_paint": ["preferences-desktop-theme"],
    "wallpaper": ["preferences-desktop-wallpaper"], "image": ["image-x-generic"], "photo": ["image-x-generic"], "add_photo_alternate": ["insert-image"],
    "photo_camera": ["camera-photo"], "videocam": ["camera-video", "camera-web"], "movie": ["video-x-generic"], "video_library": ["folder-videos"],
    "monitor": ["video-display"], "desktop_windows": ["video-display", "computer"], "computer": ["computer"], "tv": ["video-display"], "developer_board": ["computer"],
    "memory": ["computer", "drive-harddisk"], "memory_alt": ["computer"], "storage": ["drive-harddisk"], "hard_drive": ["drive-harddisk"],
    "keyboard": ["input-keyboard"], "mouse": ["input-mouse"], "touch_app": ["input-touchpad"], "print": ["printer"], "print_add": ["printer"], "print_disabled": ["printer-error", "printer"],
    "fingerprint": ["fingerprint", "auth-fingerprint"], "key": ["dialog-password", "channel-secure"], "password": ["dialog-password"], "shield": ["security-high"],
    "verified_user": ["security-high"], "admin_panel_settings": ["security-high", "system-users"], "health_and_safety": ["security-high", "emblem-ok"],
    "account_circle": ["avatar-default", "system-users"], "person": ["avatar-default"], "person_add": ["contact-new", "list-add"], "person_remove": ["list-remove"],
    "group": ["system-users"], "group_add": ["system-users"], "manage_accounts": ["system-users", "preferences-system"], "badge": ["contact-new", "avatar-default"],
    # apps, places and things
    "apps": ["view-app-grid", "view-grid"], "grid_view": ["view-grid"], "dashboard": ["view-grid"], "dashboard_customize": ["view-grid"], "widgets": ["view-grid", "applications-other"],
    "space_dashboard": ["view-grid"], "view_module": ["view-grid"], "view_list": ["view-list"], "view_column": ["view-dual", "view-paged"], "view_quilt": ["view-grid"],
    "view_carousel": ["view-paged", "view-grid"], "workspaces": ["view-paged", "workspace-switcher"], "overview_key": ["view-app-grid", "view-grid"],
    "select_window": ["preferences-system-windows", "window-new"], "picture_in_picture": ["view-restore", "window-restore"], "web_asset": ["window-new"],
    "terminal": ["utilities-terminal"], "code": ["text-x-script", "applications-development"], "folder": ["folder"], "folder_open": ["folder-open"],
    "description": ["text-x-generic"], "sticky_note_2": ["accessories-text-editor", "text-x-generic"], "content_paste": ["edit-paste"], "content_copy": ["edit-copy"],
    "calendar_month": ["x-office-calendar"], "event": ["x-office-calendar"], "today": ["x-office-calendar"], "event_upcoming": ["x-office-calendar"], "edit_calendar": ["x-office-calendar"],
    "date_range": ["x-office-calendar"], "schedule": ["preferences-system-time", "appointment-soon"], "more_time": ["preferences-system-time"], "timer": ["alarm", "preferences-system-time"],
    "timer_off": ["alarm"], "hourglass_bottom": ["preferences-system-time"], "history": ["document-open-recent"], "update": ["software-update-available"],
    "system_update": ["software-update-available", "system-software-update"], "system_update_alt": ["software-update-available"],
    "music_note": ["audio-x-generic", "folder-music"], "music_off": ["audio-x-generic"], "library_music": ["folder-music"], "album": ["media-optical"],
    "play_arrow": ["media-playback-start"], "pause": ["media-playback-pause"], "stop": ["media-playback-stop"], "skip_next": ["media-skip-forward"],
    "skip_previous": ["media-skip-backward"], "shuffle": ["media-playlist-shuffle"], "play_circle": ["media-playback-start"],
    "mail": ["mail-unread", "mail-message"], "send": ["mail-send"], "chat": ["user-available", "mail-message-new"], "chat_bubble": ["mail-message-new"], "forum": ["system-users"],
    "language": ["preferences-desktop-locale", "web-browser"], "public": ["preferences-desktop-locale", "web-browser"], "web": ["web-browser"], "travel_explore": ["web-browser", "system-search"],
    "cloud": ["weather-overcast"], "cloud_off": ["network-offline"], "cloud_sync": ["emblem-synchronizing", "weather-overcast"], "cloud_circle": ["weather-overcast"],
    "sync": ["emblem-synchronizing", "view-refresh"], "sync_alt": ["emblem-synchronizing"], "autorenew": ["view-refresh"], "refresh": ["view-refresh"],
    "download": ["folder-download", "document-save"], "downloading": ["folder-download"], "upload_file": ["document-send"], "publish": ["document-send"], "save": ["document-save"],
    "inventory_2": ["package-x-generic"], "deployed_code": ["package-x-generic"], "deployed_code_history": ["package-x-generic"], "extension": ["application-x-addon", "applications-other"],
    "extension_off": ["application-x-addon"], "category": ["applications-other"], "storefront": ["system-software-install"], "videogame_asset": ["applications-games", "input-gaming"],
    "auto_awesome": ["starred", "emblem-favorite"], "star": ["starred"], "neurology": ["dialog-information"], "psychology": ["dialog-information"], "assistant": ["dialog-information"],
    "location_on": ["mark-location", "find-location"], "location_off": ["mark-location"], "map": ["mark-location"],
    "partly_cloudy_day": ["weather-few-clouds"], "partly_cloudy_night": ["weather-few-clouds-night"], "clear_night": ["weather-clear-night"], "wb_sunny": ["weather-clear"],
    "wb_twilight": ["daytime-sunset", "weather-clear"], "weather_snowy": ["weather-snow"], "thunderstorm": ["weather-storm"], "rainy": ["weather-showers"], "foggy": ["weather-fog"],
    "air": ["weather-windy"], "humidity_percentage": ["weather-showers"], "water_drop": ["weather-showers"], "thermostat": ["temperature", "sensors-temperature"],
    # actions
    "settings": ["emblem-system", "preferences-system"], "tune": ["preferences-other", "configure"], "settings_applications": ["preferences-system"],
    "settings_backup_restore": ["document-revert"], "search": ["system-search", "edit-find"], "close": ["window-close"], "cancel": ["window-close"], "add": ["list-add"],
    "add_circle": ["list-add"], "remove": ["list-remove"], "delete": ["user-trash", "edit-delete"], "delete_sweep": ["user-trash-full", "edit-clear-all"], "clear_all": ["edit-clear-all"],
    "edit": ["document-edit", "edit"], "check": ["object-select", "emblem-ok"], "done": ["object-select"], "check_circle": ["emblem-ok", "object-select"],
    "info": ["dialog-information"], "help": ["help-browser", "help-about"], "warning": ["dialog-warning"], "error": ["dialog-error"], "block": ["action-unavailable"],
    "undo": ["edit-undo"], "redo": ["edit-redo"], "open_in_new": ["external-link", "window-new"], "link": ["insert-link"], "menu": ["open-menu"], "more_horiz": ["view-more-horizontal", "view-more"],
    "more_vert": ["view-more"], "chevron_right": ["go-next"], "chevron_left": ["go-previous"], "arrow_back": ["go-previous"], "arrow_forward": ["go-next"],
    "arrow_upward": ["go-up"], "arrow_downward": ["go-down"], "expand_more": ["pan-down", "go-down"], "expand_less": ["pan-up", "go-up"], "unfold_more": ["pan-down"],
    "fullscreen": ["view-fullscreen"], "open_in_full": ["view-fullscreen"], "close_fullscreen": ["view-restore"], "zoom_in": ["zoom-in"], "zoom_out_map": ["zoom-fit-best"],
    "visibility": ["view-reveal"], "visibility_off": ["view-conceal"], "push_pin": ["view-pin"], "pin": ["view-pin"], "filter_9_plus": ["view-filter"],
    "drag_indicator": ["list-drag-handle"], "swap_horiz": ["object-flip-horizontal"], "swap_vert": ["object-flip-vertical"], "open_with": ["transform-move"],
    "crop_free": ["transform-crop"], "crop": ["transform-crop"], "aspect_ratio": ["zoom-fit-best"], "rotate_right": ["object-rotate-right"], "screen_rotation": ["object-rotate-right"],
    "content_cut": ["edit-cut"], "slideshow": ["media-playlist-repeat"], "casino": ["media-playlist-shuffle"], "toggle_on": ["object-select"], "list": ["view-list"],
    "format_list_bulleted": ["view-list"], "font_download": ["preferences-desktop-font"], "format_size": ["preferences-desktop-font"], "title": ["preferences-desktop-font"],
    "calculate": ["accessories-calculator"], "receipt_long": ["text-x-generic"], "menu_book": ["accessories-dictionary", "help-contents"], "dns": ["network-server"],
    "hub": ["network-workgroup"], "radar": ["network-wireless-acquiring"], "share": ["emblem-shared"], "screen_share": ["emblem-shared", "video-display"],
    "self_improvement": ["emblem-favorite", "face-smile"], "mood": ["face-smile"], "waving_hand": ["face-smile"], "celebration": ["face-smile"],
    "accessibility_new": ["preferences-desktop-accessibility"], "emergency_home": ["dialog-warning"], "local_fire_department": ["starred"],
}
UI_ICON_MAP.update({
    # more of what the bar, quick settings and Settings show
    "battery_2_bar": ["battery-low", "battery-level-30"], "battery_4_bar": ["battery-good", "battery-level-60"], "battery_6_bar": ["battery-full", "battery-level-90"],
    "battery_std": ["battery-full", "battery"], "battery_charging_20": ["battery-low-charging", "battery-level-20-charging"],
    "battery_charging_50": ["battery-good-charging", "battery-level-50-charging"], "battery_charging_80": ["battery-full-charging", "battery-level-80-charging"],
    "notifications_paused": ["notifications-disabled", "notification-disabled"], "wifi_lock": ["network-wireless-encrypted"],
    "animated_images": ["video-x-generic"], "animation": ["media-playlist-repeat"], "transition_fade": ["view-presentation", "media-playlist-repeat"],
    "arrow_selector_tool": ["input-mouse", "pointer"], "ads_click": ["input-mouse"], "back_hand": ["input-touchpad"], "touchpad_mouse": ["input-touchpad"],
    "build": ["applications-engineering", "preferences-other"], "troubleshoot": ["system-search", "applications-engineering"], "rule": ["view-list"],
    "dock_to_bottom": ["view-split-top-bottom", "view-dual"], "dock_to_left": ["view-split-left-right", "view-dual"], "view_sidebar": ["sidebar-show", "view-split-left-right"],
    "side_navigation": ["sidebar-show"], "toolbar": ["view-split-top-bottom"], "tab": ["tab-new"], "web_asset_off": ["window-close"],
    "view_column_2": ["view-dual"], "view_day": ["view-list"], "view_week": ["view-calendar-week", "x-office-calendar"],
    "equalizer": ["multimedia-equalizer", "audio-x-generic"], "monitoring": ["utilities-system-monitor"], "data_usage": ["utilities-system-monitor"],
    "trending_up": ["utilities-system-monitor"], "inbox": ["mail-inbox", "mail-folder-inbox"], "label": ["tag"], "style": ["preferences-desktop-theme"],
    "colors": ["preferences-desktop-color", "color-select"], "gradient": ["color-select"], "format_color_fill": ["color-fill", "color-select"],
    "format_color_reset": ["edit-clear"], "border_color": ["color-select"], "blur_on": ["preferences-desktop-effects"], "motion_blur": ["preferences-desktop-effects"],
    "motion_mode": ["preferences-desktop-effects"], "shadow": ["preferences-desktop-effects"], "texture": ["preferences-desktop-theme"], "opacity": ["preferences-desktop-effects"],
    "interests": ["preferences-desktop-icons", "applications-other"], "rounded_corner": ["transform-crop"], "crop_square": ["transform-crop"], "select_all": ["edit-select-all"],
    "fit_screen": ["zoom-fit-best"], "photo_size_select_large": ["zoom-fit-best"], "preview": ["view-preview", "view-reveal"], "highlight": ["format-text-highlight", "draw-highlight"],
    "straighten": ["measure", "zoom-original"], "width": ["object-flip-horizontal"], "height": ["object-flip-vertical"], "padding": ["zoom-fit-best"], "line_weight": ["format-stroke-width", "draw-line"],
    "format_align_left": ["format-justify-left"], "format_align_center": ["format-justify-center"], "format_align_right": ["format-justify-right"],
    "align_horizontal_left": ["align-horizontal-left", "format-justify-left"], "align_horizontal_center": ["align-horizontal-center", "format-justify-center"],
    "align_horizontal_right": ["align-horizontal-right", "format-justify-right"], "vertical_align_bottom": ["align-vertical-bottom", "go-bottom"],
    "vertical_align_center": ["align-vertical-center"], "format_list_numbered": ["format-list-ordered"], "space_bar": ["input-keyboard"], "keyboard_return": ["input-keyboard"],
    "keyboard_capslock": ["input-keyboard"], "keyboard_command_key": ["input-keyboard"], "keyboard_option_key": ["input-keyboard"], "keyboard_keys": ["input-keyboard"],
    "keyboard_hide": ["input-keyboard"], "north_east": ["go-up"], "north_west": ["go-up"], "south_east": ["go-down"], "south_west": ["go-down"],
    "call_made": ["go-up"], "call_received": ["go-down"], "start": ["go-last"], "low_priority": ["go-down"], "jump_to_element": ["go-jump"], "join": ["merge"],
    "alt_route": ["merge"], "stack": ["view-list"], "event_available": ["x-office-calendar"], "pending_actions": ["appointment-soon", "x-office-calendar"], "routine": ["preferences-system-time"],
    "verified": ["emblem-ok", "security-high"], "check_box_outline_blank": ["checkbox"], "arrow_drop_down_circle": ["pan-down"], "smart_button": ["preferences-other"],
    "center_focus_strong": ["zoom-fit-best"], "flip": ["object-flip-horizontal"], "settings_input_antenna": ["network-wireless"], "desktop_access_disabled": ["video-display"],
    "alternate_email": ["mail-message"], "css": ["text-css", "text-x-generic"], "feather": ["draw-freehand", "applications-graphics"], "percent": ["accessories-calculator"],
    "looks_3": ["view-grid"], "looks_4": ["view-grid"], "border_style": ["format-border-style", "draw-rectangle"], "border_outer": ["draw-rectangle"], "border_top": ["draw-rectangle"],
    "border_bottom": ["draw-rectangle"], "border_left": ["draw-rectangle"], "border_right": ["draw-rectangle"], "download_done": ["emblem-ok", "folder-download"],
    "usb": ["drive-removable-media-usb", "drive-removable-media", "media-removable"], "smartphone": ["phone", "smartphone"],
    "devices": ["computer", "drive-removable-media"], "eject": ["media-eject"], "science": ["applications-science"],
    "format_color_text": ["format-text-color", "format-fill-color"], "text_select_end": ["edit-select-text", "insert-text"],
})
UI_ICON_CACHE = XDG_CACHE / "flamenco" / "ui-icons"


def icon_theme_root(name: str) -> Path | None:
    for base in [HOME / ".icons"] + [d / "icons" for d in data_dirs()]:
        p = base / name
        if (p / "index.theme").is_file() or p.is_dir():
            return p
    return None


def icon_theme_chain(name: str, fallbacks: bool = True) -> list[Path]:
    chain, seen, todo = [], set(), [name]
    while todo:
        n = todo.pop(0)
        if n in seen:
            continue
        seen.add(n)
        root = icon_theme_root(n)
        if not root:
            continue
        chain.append(root)
        inh = read_index(root / "index.theme").get("Icon Theme", "Inherits", fallback="")
        todo += [x.strip() for x in inh.split(",") if x.strip()]
    for fallback in ("Adwaita", "hicolor") if fallbacks else ():
        r = icon_theme_root(fallback) if fallback not in seen else None
        if r:
            chain.append(r)
    return chain


def icon_index(root: Path) -> dict[str, str]:
    """name → the best file for it in one theme folder: SVG first, then the biggest PNG.
    Linked folders are followed (Papirus-Dark, Tela's colors… are mostly links to the main theme)."""
    best: dict[str, tuple[int, str]] = {}
    seen: set[str] = set()
    for dirpath, dirnames, filenames in os.walk(root, followlinks=True):
        real = os.path.realpath(dirpath)
        if real in seen:
            dirnames[:] = []
            continue
        seen.add(real)
        parts = Path(dirpath).relative_to(root).parts
        px = next((int(m.group(1)) for x in reversed(parts) if (m := re.fullmatch(r"(\d+)(?:x\d+)?(?:@\d+x?)?", x))), 1)
        for fn in filenames:
            stem, ext = os.path.splitext(fn)
            if ext not in (".svg", ".png"):
                continue
            f = os.path.join(dirpath, fn)
            size = 10000 if ext == ".svg" else px
            if (stem not in best or size > best[stem][0]) and os.path.isfile(f):
                best[stem] = (size, f)
    return {k: v[1] for k, v in best.items()}


def icon_one_color(path: str) -> bool:
    """A one-color SVG that isn't named -symbolic: KDE's (Breeze's small icons draw in
    ColorScheme-Text) or a plain single gray. The shell tints these like symbolic ones,
    or they'd be dark on a dark bar."""
    if not path.endswith(".svg"):
        return False
    try:
        with open(path, "rb") as fh:
            svg = fh.read(200_000).decode("utf-8", errors="replace").lower()
    except OSError:
        return False
    if "<image" in svg or "gradient" in svg:
        return False
    colors = set(re.findall(r"#[0-9a-f]{6}\b|#[0-9a-f]{3}\b", svg))
    if ("colorscheme-" in svg or "currentcolor" in svg) and len(colors) <= 3:
        return True
    if len(colors) == 1:
        c = colors.pop().lstrip("#")
        c = "".join(ch * 2 for ch in c) if len(c) == 3 else c
        r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
        return max(r, g, b) - min(r, g, b) < 24
    return False


def ui_icon_map(theme: str) -> dict:
    # the theme and what it says it builds on; not Adwaita or hicolor behind its back,
    # so what a pack lacks stays Flamenco's instead of turning into another theme's
    chain = [p for p in icon_theme_chain(theme, fallbacks=False) if p.name != "hicolor"]
    if not chain:
        return {}
    # cached per theme until one of its folders changes
    stamp = max((max(p.stat().st_mtime, (p / "index.theme").stat().st_mtime if (p / "index.theme").exists() else 0) for p in chain), default=0)
    cache = UI_ICON_CACHE / (re.sub(r"[^\w.-]", "_", theme) + ".json")
    try:
        c = json.loads(cache.read_text())
        if c.get("stamp") == stamp and c.get("version") == 2 and c.get("chain") == [str(p) for p in chain]:
            return c["map"]
    except (OSError, ValueError, KeyError):
        pass
    indexes = [icon_index(r) for r in chain]
    out = {}
    for material, names in UI_ICON_MAP.items():
        hit = None
        # the theme's own first, then what it inherits; in each, the one-color (-symbolic)
        # version of a name before its full-color one
        for idx in indexes:
            for n in names:
                for want in (n + "-symbolic", n):
                    if want in idx:
                        p = idx[want]
                        hit = {"p": p, "s": want.endswith("-symbolic") or icon_one_color(p)}
                        break
                if hit:
                    break
            if hit:
                break
        if hit:
            out[material] = hit
    UI_ICON_CACHE.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps({"version": 2, "stamp": stamp, "chain": [str(p) for p in chain], "map": out}))
    return out


def cmd_icons(args: list[str]) -> int:
    if args[:1] == ["map"] and len(args) > 1:
        print(json.dumps(ui_icon_map(args[1])))
        return 0
    if args[:1] == ["names"]:
        print("\n".join(sorted(UI_ICON_MAP)))
        return 0
    die("usage: flamenco icons map THEME | names")


# ─────────────────────────────── installed themes ────────────────────────────

def data_dirs() -> list[Path]:
    dirs = [XDG_DATA] + [Path(d) for d in launch_data_dirs() if d]
    for extra in (Path("/usr/share"), Path("/usr/local/share")):
        if extra not in dirs:
            dirs.append(extra)
    return dirs


def read_index(path: Path) -> configparser.RawConfigParser:
    cp = configparser.RawConfigParser(strict=False, interpolation=None)
    cp.optionxform = str
    try:
        cp.read(path, encoding="utf-8")
    except (configparser.Error, UnicodeDecodeError):
        pass
    return cp


def icon_and_cursor_themes() -> tuple[list[dict], list[dict]]:
    icons: dict[str, dict] = {}
    cursors: dict[str, dict] = {}
    roots = [HOME / ".icons"] + [d / "icons" for d in data_dirs()]
    for root in roots:
        if not root.is_dir():
            continue
        for t in sorted(root.iterdir()):
            if not t.is_dir() or t.name in ("default", "hicolor", "locolor"):
                continue
            idx = read_index(t / "index.theme")
            label = idx.get("Icon Theme", "Name", fallback=t.name) if idx.has_section("Icon Theme") else t.name
            if (t / "cursors").is_dir() and t.name not in cursors:
                cursors[t.name] = {"value": t.name, "label": label}
            dirs = idx.get("Icon Theme", "Directories", fallback="") if idx.has_section("Icon Theme") else ""
            if dirs.strip() and t.name not in icons:
                icons[t.name] = {"value": t.name, "label": label}
    key = lambda d: d["label"].lower()
    return sorted(icons.values(), key=key), sorted(cursors.values(), key=key)


def gtk_themes() -> list[str]:
    names = {"Adwaita", "HighContrast"}  # built into GTK 3
    for root in [HOME / ".themes"] + [d / "themes" for d in data_dirs()]:
        if root.is_dir():
            for t in root.iterdir():
                g = t / "gtk-3.0"
                # skip keybinding-only themes (Default, Emacs) that ship just gtk-keys.css
                if any((g / f).exists() for f in ("gtk.css", "gtk-dark.css", "gtk.gresource")):
                    names.add(t.name)
    return sorted(names, key=str.lower)


def qt_styles() -> list[str]:
    styles = ["Fusion", "Windows"]
    plugin_dirs = []
    if shutil.which("qtpaths6"):
        r = subprocess.run(["qtpaths6", "--query", "QT_INSTALL_PLUGINS"], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            plugin_dirs.append(Path(r.stdout.strip()) / "styles")
    plugin_dirs += [Path("/usr/lib/qt6/plugins/styles"), Path("/usr/lib64/qt6/plugins/styles")]
    plugin_dirs.extend(Path("/usr/lib").glob("*-linux-gnu/qt6/plugins/styles"))
    known = {"breeze": "Breeze", "kvantum": "kvantum", "oxygen": "Oxygen", "darkly": "Darkly",
             "lightly": "Lightly", "klassy": "Klassy", "qt6ct-style": "qt6ct-style", "adwaita": "Adwaita"}
    for d in plugin_dirs:
        if not d.is_dir():
            continue
        for f in d.glob("*.so"):
            base = f.stem.lower().removeprefix("lib")
            name = next((v for k, v in known.items() if k in base), None)
            if name and name not in styles:
                styles.append(name)
    return styles


def kvantum_themes() -> list[str]:
    names = set()
    for root in [XDG_CONFIG / "Kvantum"] + [d / "Kvantum" for d in data_dirs()]:
        if root.is_dir():
            for t in root.iterdir():
                if t.is_dir() and any(t.glob("*.kvconfig")):
                    names.add(t.name)
    return sorted(names, key=str.lower)


def cmd_list_themes(args: list[str]) -> int:
    icons, cursors = icon_and_cursor_themes()
    out = {"icons": icons, "cursors": cursors, "gtk": gtk_themes(), "qtStyles": qt_styles(), "kvantum": kvantum_themes()}
    if "--json" in args:
        # the other apps Flamenco can theme, and whether they're here
        out["apps"] = {k: bool(shutil.which(b) or (k == "vesktop" and any((XDG_CONFIG / d).is_dir() for d in ("vesktop", "Vencord", "equibop")))
                               or (k == "vscode" and any((HOME / d).is_dir() for d in (".vscode", ".vscode-oss", ".cursor"))))
                       for k, b in EXTRA_APPS.items()}
    if "--json" in args:
        print(json.dumps(out))
    else:
        for k, v in out.items():
            names = [x["value"] if isinstance(x, dict) else x for x in v]
            print(f"{k}: {', '.join(names) or '(none)'}")
    return 0


# ─────────────────────────────── doctor ──────────────────────────────────────

def font_installed(name: str) -> bool:
    if not shutil.which("fc-list"):
        return False
    r = subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True)
    return name.lower() in r.stdout.lower()


def installed_power_provider() -> str:
    # Check unit files too: daemon executables can live outside PATH, and
    # replacing an installed but stopped provider would cause package conflicts.
    for name, command in (("tuned-ppd", "tuned-ppd"), ("tuned", "tuned-adm"),
                          ("power-profiles-daemon", "powerprofilesctl")):
        if shutil.which(command) or shutil.which(name) or any(
                (Path(folder) / (name + ".service")).exists()
                for folder in ("/usr/lib/systemd/system", "/lib/systemd/system", "/etc/systemd/system")):
            return name
    # Some distributions ship a D-Bus provider without the usual CLI or units.
    if shutil.which("busctl"):
        owners = run_out(["busctl", "--system", "--acquired", "--no-legend", "list"])
        backend = power_backend({line.split()[0] for line in owners.splitlines() if line.strip()})
        return "Power Profiles D-Bus service" if backend == "ppd" else backend
    return ""


def kvantum_selected() -> bool:
    try:
        apps = json.loads((CONFIG_DIR / "settings.json").read_text()).get("apps") or {}
        return apps.get("qt", True) and str(apps.get("qtStyle", "")).lower().startswith("kvantum")
    except (OSError, ValueError, AttributeError):
        return False


def doctor_checks() -> list[dict]:
    """Everything Flamenco uses, grouped, with the Arch package that provides it."""
    checks = []

    def add(category, name, purpose, ok, package="", required=False, aur=False, hint="", fix=""):
        # fix: a command that sets it right when a package alone doesn't (e.g. joining a group)
        checks.append({"category": category, "name": name, "purpose": purpose, "ok": bool(ok),
                       "package": package, "required": required, "aur": aur, "hint": hint, "fix": fix})

    have = lambda *bins: any(shutil.which(b) for b in bins)
    exists = lambda *paths: any(Path(p).exists() for p in paths)

    # ── core ──
    add("Core", "Quickshell", "Runs the shell", have("qs", "quickshell"), "quickshell", True)
    wm = wm_backend()
    if not session_socket():
        add("Core", "Compositor", "Umbriel (recommended), niri, Hyprland, Sway, Scroll, Mango or labwc",
            have("umbriel", "niri", "Hyprland", "sway", "scroll", "mango", "labwc"), "umbriel", True)
    elif not wm and compositor() == "niri":
        add("Core", "niri", "Compositor", have("niri"), "niri", True)
    add("Core", "Icon font", "Material Symbols (bundled)",
        (shell_dir() / "assets/fonts/MaterialSymbolsRounded.ttf").is_file() or font_installed("Material Symbols Rounded"), "", True)
    add("Core", "Google Sans Flex", "the default font (bundled; other apps need it installed, which the package does)",
        font_installed("Google Sans Flex"), "", False,
        hint="the package links it into /usr/share/fonts; from a git checkout: cp shell/assets/fonts/GoogleSans*.ttf ~/.local/share/fonts/")
    add("Core", "Terminal", "Mod+T, terminal apps, > commands in the launcher", have(*TERMINALS), "kitty", True)

    # ── session ──
    if compositor() == "hyprland":
        hcfg = (HYPR_LUA if hypr_lua() else HYPR_CONFIG).read_text() if (HYPR_LUA if hypr_lua() else HYPR_CONFIG).is_file() else ""
        add("Session", "Compositor", "Hyprland", True, "hyprland", True)
        add("Session", "Starts with Hyprland", "exec-once = flamenco run in hyprland.conf",
            bool(re.search(r"^\s*exec-once\s*=\s*flamenco run", hcfg, re.M)) or 'hl.exec_cmd("flamenco run")' in hcfg,
            "", True, hint="run `flamenco hyprland-config`")
        add("Session", "Flamenco settings files", "hyprland.conf sources the flamenco-*.conf files",
            "flamenco-binds.conf" in hcfg or 'flamenco("binds")' in hcfg, "", False, hint="run `flamenco hyprland-config`")
    if wm:
        add("Session", "Compositor", wm.label, True, "", True)
        add("Session", "Flamenco settings file", f"{wm.config} loads {wm.file.name}, which starts the shell",
            wm.linked() and wm.file.is_file(), "", True, hint=f"run `flamenco {wm.name}-config`")
        add("Session", "Compositor connection", f"{wm.label} answers", wm_answers(wm), "", True,
            hint=f"restart the shell from inside {wm.label}")
        if isinstance(wm, WlrRandr):
            add("Session", "wlr-randr", f"Settings → Displays on {wm.label}", have("wlr-randr"), "wlr-randr")
    cfg = NIRI_CONFIG.read_text() if NIRI_CONFIG.is_file() and compositor() == "niri" else ""
    if compositor() == "niri" and have("niri") and cfg:
        r = subprocess.run(["niri", "validate", "-c", str(NIRI_CONFIG)], capture_output=True, text=True)
        add("Session", "niri config", "~/.config/niri/config.kdl is valid", r.returncode == 0, "", True,
            hint="" if r.returncode == 0 else (r.stderr or r.stdout).strip().splitlines()[-1:][0] if (r.stderr or r.stdout).strip() else "run `niri validate`")
    starts = [cfg[a:b] for a, b in kdl_spawn_lines(cfg)]
    if compositor() == "niri":
        add("Session", "Starts with niri", "spawn-at-startup \"flamenco\" \"run\" in the niri config",
            any("flamenco" in l for l in starts), "", True, hint="run `flamenco niri-config`")
    try:
        st = json.loads((CONFIG_DIR / "settings.json").read_text())
    except (OSError, ValueError):
        st = {}
    notif_backend = (st.get("notifications") or {}).get("backend", "flamenco")
    # mako chosen in Settings → Notifications: Flamenco starts it itself, so it isn't a rival
    others = [x for x in ("dms", "waybar", "swaybg", "swww", "hyprpanel", "noctalia", "ags", "eww", "mako", "dunst", "swaync")
              if any(re.search(r'\b' + x + r'\b', l) for l in starts) and not (x == "mako" and notif_backend == "mako")]
    add("Session", "No other shell", "nothing else drawing a bar, wallpaper or notifications",
        not others, "", True, hint=("also started: " + ", ".join(others)) if others else "")
    if notif_backend == "mako":
        add("Features", "mako", "the notification daemon you picked (Settings → Notifications); Flamenco's shows them until it's installed",
            have("mako") and have("makoctl"), "mako")
    portals = {p["name"] for p in installed_portals()}
    portal_conf = effective_portals()
    required_capture = CAPTURE_PORTALS[compositor()]
    portal_package = PORTAL_PACKAGES[required_capture]
    add("Session", "Screen sharing portal", f"{portal_package} for {compositor()}",
        required_capture in portals, portal_package,
        hint=f"Settings → Screen sharing uses {required_capture} on this compositor")
    sc = portal_conf.get("ScreenCast", "")
    if sc and sc != required_capture:
        add("Session", "Screen sharing backend", f"portal config selects '{sc}', but {compositor()} uses {required_capture}",
            False, "", False, hint=f"choose {required_capture} in Settings → Screen sharing")
    if wm:
        add("Session", "XWayland", "X11 apps (Steam, older apps)", have("Xwayland"), "xorg-xwayland")
    else:
        add("Session", "XWayland", "X11 apps (Steam, older apps)", have("xwayland-satellite"), "xwayland-satellite")
    if compositor() == "niri" and have("xwayland-satellite"):
        add("Session", "XWayland DPI", "use the primary monitor's scale for X11 apps",
            have("xsettingsd") and have("xrandr") and have("xrdb"), "xsettingsd xorg-xrandr xorg-xrdb",
            hint="Flamenco follows the XWayland primary output; install xsettingsd, xrandr, and xrdb to enable it")
    drm = Path("/sys/class/drm")
    cards = sorted(drm.glob("card[0-9]")) + sorted(drm.glob("card[0-9][0-9]")) if drm.is_dir() else []
    vendors = []
    for card in cards:
        try:
            vendors.append((card / "device/vendor").read_text().strip())
        except OSError:
            pass
    add("Session", "GPU render node", "the compositor needs /dev/dri/renderD* to draw anything",
        any(Path("/dev/dri").glob("renderD*")) if Path("/dev/dri").is_dir() else False, "mesa", True)
    if "0x1af4" in vendors:   # Red Hat / virtio: a virtual machine GPU
        # virtio-gpu feature bit 0 is VIRTIO_GPU_F_VIRGL (3D); the sysfs file is one char per bit
        virgl = False
        for card in cards:
            for f in card.glob("device/virtio*/features"):
                try:
                    virgl = virgl or f.read_text().strip()[:1] == "1"
                except OSError:
                    pass
        add("Session", "VM 3D acceleration", "virtio GPU: the compositor needs 3D acceleration (virgl) to draw from the login screen",
            virgl, "", True,
            hint="enable 3D acceleration for the VM (QEMU/virt-manager: Video VirtIO + 'OpenGL' on the SPICE/egl-headless display; "
                 "VirtualBox: VMSVGA + 3D). Without it the compositor can show a black screen when started from the login manager.")

    # ── features ──
    add("Features", "NetworkManager", "Wi-Fi, Ethernet and VPN", have("nmcli"), "networkmanager")
    add("Features", "bluez-utils", "Bluetooth scanning and pairing (quick settings, Settings → Bluetooth)", have("bluetoothctl"), "bluez-utils")
    add("Features", "udisks2", "Open and Eject in the pop-ups for drives you plug in (Settings → Notifications → Devices)", have("udisksctl"), "udisks2")
    add("Features", "OpenVPN plugin", "import and connect .ovpn VPNs",
        exists("/usr/lib/NetworkManager/VPN/nm-openvpn-service.name"), "networkmanager-openvpn")
    add("Features", "WireGuard tools", "WireGuard VPNs", have("wg"), "wireguard-tools")
    add("Features", "PipeWire volume", "volume keys without the shell", have("wpctl"), "wireplumber")
    add("Features", "App mixer outputs", "move an app to another speaker or headset (pactl)", have("pactl"), "libpulse")
    add("Features", "brightnessctl", "screen brightness", have("brightnessctl"), "brightnessctl")
    add("Features", "playerctl", "media keys without the shell", have("playerctl"), "playerctl")
    provider = installed_power_provider()
    add("Features", "Power profiles", provider or "TuneD, tuned-ppd or power-profiles-daemon",
        bool(provider), "" if provider else "power-profiles-daemon")
    add("Features", "UPower", "battery status", have("upower"), "upower")
    add("Features", "Bluetooth", "Bluetooth devices", have("bluetoothctl"), "bluez-utils")
    add("Features", "CUPS", "printing", have("lpstat"), "cups")
    add("Features", "Clipboard history", "; mode in the launcher", have("cliphist"), "cliphist")
    add("Features", "wl-clipboard", "copying from the launcher", have("wl-copy"), "wl-clipboard")
    add("Features", "Night light", "gammastep", have("gammastep"), "gammastep")
    add("Features", "Screenshots", "README screenshots script", have("grim"), "grim")
    add("Features", "Notifications CLI", "notify-send", have("notify-send"), "libnotify")
    add("Features", "btop", "Open btop from the performance popout", have("btop"), "btop")
    add("Features", "Sounds", "event sounds (pw-play)", have("pw-play", "paplay"), "pipewire")
    add("Features", "Firewall", "Settings → Firewall", have("ufw", "firewall-cmd"), "ufw")
    add("Features", "Flatpak", "Settings → Flatpak permissions", have("flatpak"), "flatpak")
    add("Features", "pciutils", "the graphics card in Settings → About", have("lspci"), "pciutils")
    add("Features", "File chooser portal", "Browse buttons (wallpaper folder, images)",
        bool({p["name"] for p in installed_portals()} & ({"gtk", "gnome"} if compositor() == "niri" else {"gtk", "gnome", "kde"})),
        "xdg-desktop-portal-gtk")
    gi_ok = False
    try:
        import importlib.util
        gi_ok = importlib.util.find_spec("gi") is not None
    except Exception:
        pass
    add("Features", "python-gobject", "talks to the file chooser portal", gi_ok, "python-gobject")

    # ── extras ──
    add("Extras", "Screen recording", "record the screen or an area (or gpu-screen-recorder)", have("wf-recorder", "gpu-screen-recorder"), "wf-recorder")
    add("Extras", "Copy text from the screen", "flamenco screenshot text", have("tesseract") and have("grim") and have("slurp"), "tesseract tesseract-data-eng grim slurp")
    add("Extras", "slurp", "picking an area to record (and screenshots on Hyprland)", have("slurp"), "slurp")
    if compositor() == "hyprland":
        add("Extras", "hyprpicker", "the color picker on Hyprland", have("hyprpicker"), "hyprpicker")
        add("Extras", "jq", "window screenshots on Hyprland", have("jq"), "jq")
    if wm:
        add("Extras", "hyprpicker", f"the color picker on {wm.label}", have("hyprpicker"), "hyprpicker")
    add("Extras", "Emoji font", "emoji in the launcher (:) and everywhere else", font_installed("Noto Color Emoji"), "noto-fonts-emoji")
    add("Extras", "Package updates", "the updates widget (checkupdates, apt or dnf)", have("checkupdates") or pkg_manager() in ("apt", "dnf"), "pacman-contrib")
    add("Extras", "AUR helper", "AUR updates in the updates widget, and installing AUR packages here", have("paru", "yay"), "",
        hint="install paru or yay yourself: https://github.com/Morganamilo/paru#installation")
    add("Extras", "cava", "the audio visualizer in the bar", have("cava"), "cava")
    add("Extras", "Fingerprint reader", "enroll fingers and unlock with them", have("fprintd-list"), "fprintd")
    add("Extras", "git", "downloading color palettes in Get themes", have("git"), "git")
    add("Extras", "Login screen", "greetd, for Flamenco Greeter (Settings → Lock & Login)", have("greetd") or exists("/usr/bin/greetd"), "greetd")
    add("Extras", "CalDAV calendars", "vdirsyncer brings CalDAV calendars (Nextcloud, iCloud…) to a folder Flamenco reads", have("vdirsyncer"), "vdirsyncer")
    ddc = have("ddcutil")
    add("Extras", "ddcutil", "brightness of external monitors", ddc, "ddcutil")
    if ddc:
        import grp
        try:
            in_i2c = "i2c" in [grp.getgrgid(g).gr_name for g in os.getgroups()]
        except KeyError:
            in_i2c = False
        add("Extras", "i2c access", "ddcutil needs the i2c group and the i2c-dev module", in_i2c and exists("/dev/i2c-0", "/dev/i2c-1", "/dev/i2c-2"), "",
            hint="then log out and back in", fix='sudo usermod -aG i2c "$USER" && echo i2c-dev | sudo tee /etc/modules-load.d/i2c-dev.conf >/dev/null && sudo modprobe i2c-dev')
    # the Super-key tap reads keyboard events, so the input group is only suggested
    # while that action is enabled.
    try:
        ov = json.loads((CONFIG_DIR / "settings.json").read_text()).get("launcher", {}) or {}
    except Exception:
        ov = {}
    if ov.get("superKeyAction", "launcher") != "off" and not native_super_supported():
        import grp
        try:
            in_input = "input" in [grp.getgrgid(g).gr_name for g in os.getgroups()]
        except KeyError:
            in_input = False
        add("Extras", "Super key access", "tapping Super opens the launcher; that needs the input group", in_input, "",
            hint="then log out and back in", fix='sudo usermod -aG input "$USER"')

    # ── AI ──
    anth = False
    try:
        import importlib.util
        anth = importlib.util.find_spec("anthropic") is not None
    except Exception:
        pass
    add("AI", "Anthropic SDK", "Claude in the AI assistant", anth, "python-anthropic", aur=True)
    add("AI", "Keyring tool", "keeps AI API keys in your keyring (secret-tool)", have("secret-tool"), "libsecret")

    # ── theming ──
    # Native Qt styles can work without either qtct configuration utility.
    if kvantum_selected():
        add("Theming", "Kvantum", "selected Qt style", "kvantum" in qt_styles(), "kvantum")
    add("Theming", "gsettings", "GTK dark/light preference", have("gsettings"), "glib2")
    add("Theming", "adw-gtk3", "GTK 3 apps that match libadwaita", exists("/usr/share/themes/adw-gtk3", str(XDG_DATA / "themes/adw-gtk3")), "adw-gtk-theme")
    add("Theming", "WebP wallpapers", "qt6-imageformats", exists("/usr/lib/qt6/plugins/imageformats/libqwebp.so", "/usr/lib64/qt6/plugins/imageformats/libqwebp.so", *(str(x) for x in Path("/usr/lib").glob("*-linux-gnu/qt6/plugins/imageformats/libqwebp.so"))), "qt6-imageformats")
    qt_dirs = ["/usr/lib/qt6", "/usr/lib64/qt6", *(str(x) for x in Path("/usr/lib").glob("*-linux-gnu/qt6"))]
    add("Theming", "Live wallpapers", "play video wallpapers (Qt Multimedia and its FFmpeg backend)",
        exists(*(d + "/qml/QtMultimedia" for d in qt_dirs)) and exists(*(d + "/plugins/multimedia/" + lib for d in qt_dirs for lib in ("libffmpegmediaplugin.so", "libgstreamermediaplugin.so"))),
        "qt6-multimedia qt6-multimedia-ffmpeg")
    add("Theming", "ffmpeg", "stills of live wallpapers (thumbnails, transitions, colors)", have("ffmpeg"), "ffmpeg")
    add("Theming", "matugen", "colors from your wallpaper", have("matugen"), "matugen-bin", aur=True)
    # only for apps you have
    if have("firefox", "librewolf", "floorp"):
        add("Theming", "pywalfox", "Firefox in your palette (App Theming → Other apps)", have("pywalfox"), "python-pywalfox", aur=True)
    if have("spotify", "spotify-launcher"):
        add("Theming", "spicetify", "Spotify in your palette (App Theming → Other apps)", have("spicetify"), "spicetify-cli", aur=True)
    return checks


def kdl_spawn_lines(text: str) -> list[tuple[int, int]]:
    """Spans of top-level spawn-at-startup / spawn-sh-at-startup lines (comments ignored)."""
    masked = kdl_mask(text)
    return [(m.start(), m.end()) for m in re.finditer(r"(?m)^[ \t]*spawn(?:-sh)?-at-startup\b[^\n]*", masked)]


# ─────────────────────────── distros: package names ─────────────────────────
# Flamenco names packages the Arch way; on Debian/Ubuntu (apt) and Fedora (dnf)
# these are their names there. None = not in that distro's repositories.
DISTRO_PACKAGES = {
    "apt": {
        "adw-gtk-theme": None, "bluez-utils": "bluez", "glib2": "libglib2.0-bin", "kvantum": "qt-style-kvantum",
        "libnotify": "libnotify-bin", "libsecret": "libsecret-tools", "matugen-bin": None, "mesa": "libgl1-mesa-dri",
        "networkmanager": "network-manager", "networkmanager-openvpn": "network-manager-openvpn",
        "noto-fonts-emoji": "fonts-noto-color-emoji", "pacman-contrib": None, "pipewire": "pipewire-bin", "libpulse": "pulseaudio-utils", "mako": "mako-notifier",
        "python-anthropic": None, "python-gobject": "python3-gi", "qt6-imageformats": "qt6-image-formats-plugins",
        "quickshell": None, "xwayland-satellite": None, "hyprland": "hyprland",
        "qt6-multimedia": "qml6-module-qtmultimedia", "qt6-multimedia-ffmpeg": "libqt6multimedia6",
    },
    "dnf": {
        "adw-gtk-theme": "adw-gtk3-theme", "bluez-utils": "bluez", "glib2": "glib2", "libnotify": "libnotify",
        "matugen-bin": None, "mesa": "mesa-dri-drivers", "networkmanager": "NetworkManager",
        "networkmanager-openvpn": "NetworkManager-openvpn", "noto-fonts-emoji": "google-noto-color-emoji-fonts",
        "pacman-contrib": None, "pipewire": "pipewire-utils", "libpulse": "pulseaudio-utils", "python-anthropic": None, "python-gobject": "python3-gobject",
        "qt6-imageformats": "qt6-qtimageformats", "quickshell": None,
        "qt6-multimedia": "qt6-qtmultimedia", "qt6-multimedia-ffmpeg": "qt6-qtmultimedia",
    },
}
# where to get what a distro doesn't package
NOT_PACKAGED = {
    "quickshell": "Quickshell: https://quickshell.org/docs/guide/install-setup (Fedora: COPR errornointernet/quickshell)",
    "matugen-bin": "matugen: cargo install matugen",
    "python-anthropic": "the Anthropic SDK: pip install --user anthropic",
}


def pkg_manager() -> str:
    """pacman, apt or dnf: whichever this system has (pacman first)."""
    return next((m for m in ("pacman", "apt", "dnf") if shutil.which(m)), "")


def distro_pkg(name: str) -> str | None:
    """An Arch package name as this distro calls it (None: not in its repositories)."""
    mgr = pkg_manager()
    if mgr in ("", "pacman"):
        return name
    return DISTRO_PACKAGES[mgr].get(name, name)


def install_hint(*names: str) -> str:
    """The command that installs these packages on this system, for messages."""
    mgr = pkg_manager()
    pkgs = [p for p in (distro_pkg(n) for n in names) if p]
    if not pkgs:
        return "; ".join(NOT_PACKAGED.get(n, n) for n in names)
    if mgr == "apt":
        return "sudo apt install " + " ".join(pkgs)
    if mgr == "dnf":
        return "sudo dnf install " + " ".join(pkgs)
    return "sudo pacman -S " + " ".join(pkgs)


def install_command(checks: list[dict]) -> str:
    missing = [c for c in checks if not c["ok"] and c["package"]]
    # a check can name several packages ("qt6-multimedia qt6-multimedia-ffmpeg")
    repo = sorted({p for c in missing if not c["aur"] for p in c["package"].split()})
    aur = sorted({p for c in missing if c["aur"] for p in c["package"].split()})
    helper = next((h for h in ("paru", "yay") if shutil.which(h)), "")
    parts = []
    mgr = pkg_manager()
    if mgr in ("apt", "dnf"):
        # this distro's names; what it doesn't package is said, not installed
        want = sorted({distro_pkg(p) for p in repo + aur if distro_pkg(p)})
        gone = sorted({p for p in repo + aur if not distro_pkg(p)})
        if want:
            parts.append(("sudo apt install " if mgr == "apt" else "sudo dnf install ") + " ".join(want))
        if gone:
            parts.append("echo " + shlex.quote("Not in your distro's repositories: " + " · ".join(NOT_PACKAGED.get(p, p) for p in gone)))
        parts += [c["fix"] for c in checks if not c["ok"] and c.get("fix")]
        return " && ".join(parts) if parts else ""
    if repo:
        parts.append("sudo pacman -S --needed " + " ".join(repo))
    # AUR packages need a helper; without one they're listed but left out (see the "AUR helper" check)
    if aur and helper:
        parts.append(f"{helper} -S --needed " + " ".join(aur))
    # things a package doesn't fix (group membership…)
    parts += [c["fix"] for c in checks if not c["ok"] and c.get("fix")]
    return " && ".join(parts)


def cmd_doctor(args: list[str]) -> int:
    checks = doctor_checks()
    if "--json" in args:
        print(json.dumps({"checks": checks, "install": install_command(checks)}))
        return 0
    if "--install-command" in args:
        print(install_command(checks))
        return 0
    category = None
    for c in checks:
        if c["category"] != category:
            category = c["category"]
            print(f"\n {category}")
        mark = "\033[32m✓\033[0m" if c["ok"] else ("\033[31m✗\033[0m" if c["required"] else "\033[33m-\033[0m")
        pkg = f"  [{c['package']}{' (AUR)' if c['aur'] else ''}]" if not c["ok"] and c["package"] else ""
        print(f"  {mark} {c['name']:<24} {c['purpose']}{pkg}")
        if not c["ok"] and c["hint"]:
            print(f"      → {c['hint']}")
    cmd = install_command(checks)
    if cmd:
        print(f"\n Install what's missing:\n   {cmd}")
    print(f"\n shell dir: {shell_dir()}\n config:    {CONFIG_DIR}\n log:       {LOG_FILE}")
    return 0 if all(c["ok"] for c in checks if c["required"]) else 1


NIRI_SNIPPET = """\
// ── Flamenco Shell: part 1, top level of ~/.config/niri/config.kdl ──
// (remove any other shell's spawn-at-startup line, e.g. "dms run")
spawn-at-startup "flamenco" "run"

environment {
    QT_QPA_PLATFORMTHEME "qt6ct"
}

// blurred wallpaper copy behind niri's overview / between workspaces
layer-rule {
    match namespace="^flamenco-wallpaper$"
    place-within-backdrop true
}

// settings app floats by default
window-rule {
    match title="^Flamenco (Settings|Setup)$"
    open-floating true
}

// ── Flamenco Shell: part 2, paste INSIDE your existing `binds { }` block ──
// (niri allows only one binds block; drop any line whose key you already use)
    Mod+Space        hotkey-overlay-title="Launcher"       { spawn "flamenco" "launcher"; }
    Mod+A            hotkey-overlay-title="Control center" { spawn "flamenco" "control"; }
    Mod+N            hotkey-overlay-title="Notifications"  { spawn "flamenco" "notifications"; }
    Mod+Comma        hotkey-overlay-title="Settings"       { spawn "flamenco" "settings"; }
    Mod+W            hotkey-overlay-title="Wallpapers"     { spawn "flamenco" "wallpapers"; }
    Mod+Escape       hotkey-overlay-title="Power menu"     { spawn "flamenco" "power"; }
    Mod+L            hotkey-overlay-title="Lock"           { spawn "flamenco" "lock"; }
    Super+Alt+L      hotkey-overlay-title="Lock"           { spawn "flamenco" "lock"; }

// Optional: media keys through flamenco (only if you don't already bind them).
// Your existing wpctl/brightnessctl binds work fine; the OSD follows PipeWire either way.
//  XF86AudioRaiseVolume  allow-when-locked=true { spawn "flamenco" "volume" "up"; }
//  XF86AudioLowerVolume  allow-when-locked=true { spawn "flamenco" "volume" "down"; }
//  XF86AudioMute         allow-when-locked=true { spawn "flamenco" "volume" "mute"; }
//  XF86MonBrightnessUp   allow-when-locked=true { spawn "flamenco" "brightness" "up"; }
//  XF86MonBrightnessDown allow-when-locked=true { spawn "flamenco" "brightness" "down"; }
//  XF86KbdBrightnessUp   allow-when-locked=true { spawn "flamenco" "brightness" "kbd" "up"; }
//  XF86KbdBrightnessDown allow-when-locked=true { spawn "flamenco" "brightness" "kbd" "down"; }
"""


# ─────────────────────────────── dispatch ────────────────────────────────────

# ─────────────────────────────── flatpak permissions ─────────────────────────
# Per-app overrides live in ~/.local/share/flatpak/overrides/APP_ID (a keyfile,
# the same file `flatpak override --user` writes). Each permission is tri-state:
# "default" (whatever the app asks for), "allow", or "deny" ("!name").

FLATPAK_OVERRIDES = XDG_DATA / "flatpak/overrides"
FLATPAK_KEYS = ("shared", "sockets", "devices", "features", "filesystems")
FLATPAK_KNOWN = {
    "shared": ["network", "ipc"],
    "sockets": ["wayland", "x11", "fallback-x11", "pulseaudio", "session-bus", "system-bus", "ssh-auth", "pcsc", "cups", "gpg-agent"],
    "devices": ["dri", "input", "usb", "kvm", "shm", "all"],
    "features": ["bluetooth", "devel", "multiarch", "canbus", "per-app-dev-shm"],
    "filesystems": ["home", "host", "host-os", "host-etc", "xdg-data/fonts", "xdg-download", "xdg-documents", "xdg-pictures",
                    "xdg-music", "xdg-videos", "xdg-desktop", "xdg-config", "xdg-run/pipewire-0"],
}
FLATPAK_ID_RE = re.compile(r"^[A-Za-z0-9_.-]+$")


def flatpak_split(v: str) -> list[str]:
    return [x for x in (v or "").split(";") if x.strip()]


def flatpak_context(text: str) -> dict:
    """[Context] lists from a metadata / override keyfile."""
    cp = configparser.RawConfigParser(strict=False, interpolation=None)
    cp.optionxform = str
    try:
        cp.read_string(text)
    except configparser.Error:
        return {k: [] for k in FLATPAK_KEYS}
    return {k: flatpak_split(cp.get("Context", k, fallback="")) for k in FLATPAK_KEYS}


def flatpak_fs_name(entry: str) -> str:
    """'!home:ro' → 'home' (the path without negation or access suffix)."""
    e = entry.lstrip("!")
    return re.sub(r":(ro|rw|create)$", "", e)


def flatpak_list() -> list[dict]:
    out = run_out(["flatpak", "list", "--app", "--columns=application,name,version,installation"])
    apps = []
    for line in out.splitlines():
        f = line.split("\t")
        if not f or not FLATPAK_ID_RE.match(f[0].strip()):
            continue
        apps.append({"id": f[0].strip(), "name": (f[1] if len(f) > 1 else f[0]).strip() or f[0].strip(),
                     "version": f[2].strip() if len(f) > 2 else "", "installation": f[3].strip() if len(f) > 3 else ""})
    seen, uniq = set(), []
    for a in sorted(apps, key=lambda a: a["name"].lower()):
        if a["id"] not in seen:
            seen.add(a["id"])
            uniq.append(a)
    return uniq


def flatpak_info(app: str) -> dict:
    meta = flatpak_context(run_out(["flatpak", "info", "-m", app]))
    user = FLATPAK_OVERRIDES / app
    over = flatpak_context(user.read_text()) if user.is_file() else {k: [] for k in FLATPAK_KEYS}
    sysf = Path("/var/lib/flatpak/overrides") / app
    sysover = flatpak_context(sysf.read_text()) if sysf.is_file() else {k: [] for k in FLATPAK_KEYS}
    perms = {}
    for key in FLATPAK_KEYS:
        name = flatpak_fs_name if key == "filesystems" else (lambda e: e.lstrip("!"))
        names = list(FLATPAK_KNOWN[key])
        for e in meta[key] + over[key] + sysover[key]:
            if name(e) not in names:
                names.append(name(e))
        rows = []
        for n in names:
            asked = next((e for e in meta[key] if name(e) == n and not e.startswith("!")), None)
            sys_e = next((e for e in sysover[key] if name(e) == n), None)
            user_e = next((e for e in over[key] if name(e) == n), None)
            state = "default" if user_e is None else ("deny" if user_e.startswith("!") else "allow")
            base = asked is not None
            if sys_e is not None:
                base = not sys_e.startswith("!")
            effective = base if state == "default" else state == "allow"
            access = ""
            src = user_e or asked or ""
            m = re.search(r":(ro|rw|create)$", src)
            if key == "filesystems" and m:
                access = m.group(1)
            rows.append({"name": n, "requested": asked is not None, "state": state, "effective": effective,
                         "access": access, "known": n in FLATPAK_KNOWN[key]})
        perms[key] = rows
    cp = configparser.RawConfigParser(strict=False, interpolation=None)
    cp.optionxform = str
    try:
        cp.read_string(run_out(["flatpak", "info", "-m", app]))
    except configparser.Error:
        pass
    env = dict(cp.items("Environment")) if cp.has_section("Environment") else {}
    bus = dict(cp.items("Session Bus Policy")) if cp.has_section("Session Bus Policy") else {}
    return {"id": app, "permissions": perms, "environment": env, "sessionBus": bus,
            "hasOverrides": user.is_file(), "overridesFile": str(user)}


def flatpak_set(app: str, changes: dict) -> None:
    """changes: {key: {name: "allow"|"deny"|"default"|"ro"|"rw"}} written to the user override file."""
    path = FLATPAK_OVERRIDES / app
    cp = configparser.RawConfigParser(strict=False, interpolation=None)
    cp.optionxform = str
    if path.is_file():
        cp.read(path, encoding="utf-8")
    if not cp.has_section("Context"):
        cp.add_section("Context")
    for key, items in changes.items():
        if key not in FLATPAK_KEYS or not isinstance(items, dict):
            continue
        name = flatpak_fs_name if key == "filesystems" else (lambda e: e.lstrip("!"))
        cur = flatpak_split(cp.get("Context", key, fallback=""))
        for n, want in items.items():
            n = str(n).strip()
            if not n or ";" in n or "\n" in n:
                continue
            cur = [e for e in cur if name(e) != n]
            if want == "deny":
                cur.append("!" + n)
            elif want in ("allow", "rw", "ro", "create"):
                suffix = f":{want}" if key == "filesystems" and want in ("ro", "create") else ""
                cur.append(n + suffix)
        if cur:
            cp.set("Context", key, ";".join(cur) + ";")
        elif cp.has_option("Context", key):
            cp.remove_option("Context", key)
    if not cp.items("Context"):
        cp.remove_section("Context")
    path.parent.mkdir(parents=True, exist_ok=True)
    if not cp.sections():
        path.unlink(missing_ok=True)
        return
    with open(path, "w", encoding="utf-8") as f:
        cp.write(f, space_around_delimiters=False)


def cmd_flatpak(args: list[str]) -> int:
    sub = args[0] if args else "list"
    if not shutil.which("flatpak"):
        print(json.dumps({"available": False, "apps": []}) if sub == "list" else "flatpak is not installed")
        return 0 if sub == "list" else 1
    if sub == "list":
        print(json.dumps({"available": True, "apps": flatpak_list()}))
        return 0
    if len(args) < 2 or not FLATPAK_ID_RE.match(args[1]):
        die("usage: flamenco flatpak list | info APP | set APP --json CHANGES | reset APP")
    app = args[1]
    if sub == "info":
        print(json.dumps(flatpak_info(app)))
        return 0
    if sub == "set":
        if "--json" not in args or args.index("--json") + 1 >= len(args):
            die("usage: flamenco flatpak set APP --json CHANGES")
        flatpak_set(app, json.loads(args[args.index("--json") + 1]))
        print(f"flatpak: updated overrides for {app} (applies next time it starts)")
        return 0
    if sub == "reset":
        (FLATPAK_OVERRIDES / app).unlink(missing_ok=True)
        print(f"flatpak: {app} back to its own permissions")
        return 0
    die("usage: flamenco flatpak list | info APP | set APP --json CHANGES | reset APP")


# ─────────────────────────────── about this computer ─────────────────────────

def read_text(path: str) -> str:
    try:
        return Path(path).read_text(errors="replace")
    except OSError:
        return ""


def first_line(cmd: list[str]) -> str:
    out = run_out(cmd).strip().splitlines()
    return out[0].strip() if out else ""


def about_info() -> dict:
    import platform
    os_rel = {}
    for line in (read_text("/etc/os-release") or read_text("/usr/lib/os-release")).splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            os_rel[k] = v.strip().strip('"')
    cpu, cores = "", 0
    for line in read_text("/proc/cpuinfo").splitlines():
        if line.startswith("model name") and not cpu:
            cpu = line.split(":", 1)[1].strip()
        if line.startswith("processor"):
            cores += 1
    cpu = re.sub(r"\s+", " ", re.sub(r"\((R|TM|tm|r)\)", "", cpu)).replace(" CPU", "").strip()
    gpus = []
    if shutil.which("lspci"):
        for line in run_out(["lspci", "-mm"]).splitlines():
            if re.search(r'"(VGA compatible controller|3D controller|Display controller)"', line):
                f = re.findall(r'"([^"]*)"', line)
                if len(f) >= 3:
                    vendor = re.sub(r"\s*(Corporation|Corp\.|Inc\.|\[AMD/ATI\]|Advanced Micro Devices, Inc\.)\s*", " ", f[1]).strip()
                    name = re.sub(r".*\[(.*)\].*", r"\1", f[2]) if "[" in f[2] else f[2]
                    gpus.append(f"{vendor} {name}".strip())
    mem = {}
    for line in read_text("/proc/meminfo").splitlines():
        k, _, v = line.partition(":")
        if v.strip().split()[:1]:
            mem[k] = int(v.split()[0]) * 1024
    try:
        du = shutil.disk_usage("/")
        disk = {"total": du.total, "used": du.used}
    except OSError:
        disk = {"total": 0, "used": 0}
    try:
        uptime = int(float(read_text("/proc/uptime").split()[0]))
    except (IndexError, ValueError):
        uptime = 0
    comp = compositor()
    if comp == "hyprland":
        comp_ver = ""
        try:
            comp_ver = json.loads(run_out(["hyprctl", "version", "-j"]) or "{}").get("tag", "")
        except json.JSONDecodeError:
            pass
        comp_name = "Hyprland"
    elif wm := wm_backend():
        comp_name, comp_ver = wm.label, wm.version()
    else:
        comp_name, comp_ver = "niri", re.sub(r"^niri\s*", "", first_line(["niri", "--version"]))
    qs_exe = shutil.which("qs") or shutil.which("quickshell")
    qs_ver = re.sub(r"^quickshell\s*", "", first_line([qs_exe, "--version"]), flags=re.I) if qs_exe else ""
    pkgs = ""
    if shutil.which("pacman"):
        n = len(run_out(["pacman", "-Qq"]).splitlines())
        pkgs = f"{n} (pacman)" if n else ""
    elif shutil.which("dpkg-query"):
        n = len(run_out(["dpkg-query", "-f", ".\n", "-W"]).splitlines())
        pkgs = f"{n} (dpkg)" if n else ""
    elif shutil.which("rpm"):
        n = len(run_out(["rpm", "-qa"]).splitlines())
        pkgs = f"{n} (rpm)" if n else ""
    if shutil.which("flatpak"):
        n = len(run_out(["flatpak", "list", "--app", "--columns=application"]).splitlines())
        if n:
            pkgs = (pkgs + ", " if pkgs else "") + f"{n} (flatpak)"
    model = " ".join(x for x in (read_text("/sys/class/dmi/id/sys_vendor").strip(),
                                 read_text("/sys/class/dmi/id/product_name").strip()) if x and "O.E.M" not in x)
    return {
        "os": os_rel.get("PRETTY_NAME") or os_rel.get("NAME") or platform.system(),
        "osId": os_rel.get("ID", ""), "osUrl": os_rel.get("HOME_URL", ""), "logo": os_rel.get("LOGO", ""),
        "hostname": platform.node(), "model": model, "kernel": platform.release(), "arch": platform.machine(),
        "cpu": cpu, "cores": cores, "gpus": gpus,
        "memTotal": mem.get("MemTotal", 0), "memAvailable": mem.get("MemAvailable", 0),
        "diskTotal": disk["total"], "diskUsed": disk["used"], "uptime": uptime,
        "compositor": comp_name, "compositorVersion": comp_ver, "quickshell": qs_ver, "flamenco": VERSION,
        "packages": pkgs, "session": os.environ.get("XDG_SESSION_TYPE", ""), "user": os.environ.get("USER", ""),
    }


def cmd_about(args: list[str]) -> int:
    info = about_info()
    if "--json" in args:
        print(json.dumps(info))
        return 0
    gib = lambda b: f"{b / 2**30:.1f} GiB"
    rows = [("OS", info["os"]), ("Host", info["model"] or info["hostname"]), ("Kernel", info["kernel"]),
            ("CPU", f"{info['cpu']} ({info['cores']} threads)"), ("GPU", ", ".join(info["gpus"])),
            ("Memory", f"{gib(info['memTotal'] - info['memAvailable'])} / {gib(info['memTotal'])}"),
            ("Disk (/)", f"{gib(info['diskUsed'])} / {gib(info['diskTotal'])}"),
            ("Compositor", f"{info['compositor']} {info['compositorVersion']}".strip()),
            ("Quickshell", info["quickshell"]), ("Flamenco", info["flamenco"]), ("Packages", info["packages"])]
    for k, v in rows:
        if v:
            print(f"{k:<11} {v}")
    return 0


# ─────────────────────────────── autostart ───────────────────────────────────
# XDG autostart: ~/.config/autostart overrides /etc/xdg/autostart by file name.
# niri doesn't run these itself, so `flamenco run` starts them at login
# (unless systemd's xdg-desktop-autostart.target already does).

AUTOSTART_USER = XDG_CONFIG / "autostart"


def autostart_system_dirs() -> list[Path]:
    dirs = os.environ.get("XDG_CONFIG_DIRS", "/etc/xdg").split(":")
    return [Path(d) / "autostart" for d in dirs if d]


def desktop_names() -> list[str]:
    desk = os.environ.get("XDG_CURRENT_DESKTOP", "") or compositor()
    return [d.lower() for d in desk.split(":") if d]


def read_desktop(path: Path) -> dict:
    cp = configparser.RawConfigParser(strict=False, interpolation=None)
    cp.optionxform = str
    try:
        cp.read(path, encoding="utf-8")
    except (configparser.Error, UnicodeDecodeError):
        return {}
    return dict(cp.items("Desktop Entry")) if cp.has_section("Desktop Entry") else {}


def autostart_entries() -> list[dict]:
    found: dict[str, dict] = {}
    for d in reversed(autostart_system_dirs()):
        for f in sorted(d.glob("*.desktop")) if d.is_dir() else []:
            found[f.name] = {"system": f}
    if AUTOSTART_USER.is_dir():
        for f in sorted(AUTOSTART_USER.glob("*.desktop")):
            found.setdefault(f.name, {})["user"] = f
    names = desktop_names()
    out = []
    for fid, src in found.items():
        e = read_desktop(src.get("user") or src["system"])
        if not e:
            continue
        sys_e = read_desktop(src["system"]) if "system" in src else {}
        hidden = e.get("Hidden", "false").lower() == "true"
        gnome_off = e.get("X-GNOME-Autostart-enabled", "true").lower() == "false"
        only = [x.lower() for x in e.get("OnlyShowIn", "").split(";") if x]
        notin = [x.lower() for x in e.get("NotShowIn", "").split(";") if x]
        here = (not only or any(n in only for n in names)) and not any(n in notin for n in names)
        try_exec = e.get("TryExec", "")
        installed = not try_exec or bool(shutil.which(try_exec) or Path(try_exec).is_file())
        out.append({
            "id": fid, "name": e.get("Name") or sys_e.get("Name") or fid[:-8],
            "comment": e.get("Comment") or sys_e.get("Comment", ""), "icon": e.get("Icon") or sys_e.get("Icon", ""),
            "exec": e.get("Exec") or sys_e.get("Exec", ""), "enabled": not hidden and not gnome_off,
            "system": "system" in src, "user": "user" in src, "thisDesktop": here, "installed": installed,
            "onlyShowIn": e.get("OnlyShowIn", ""),
        })
    return sorted(out, key=lambda x: (not x["thisDesktop"], x["name"].lower()))


def autostart_write(path: Path, entry: dict):
    lines = ["[Desktop Entry]"] + [f"{k}={v}" for k, v in entry.items()]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n")


def autostart_set(fid: str, on: bool):
    user = AUTOSTART_USER / fid
    sysf = next((d / fid for d in autostart_system_dirs() if (d / fid).is_file()), None)
    if user.is_file():
        e = read_desktop(user)
    elif sysf:
        e = read_desktop(sysf)
    else:
        die(f"no autostart entry {fid!r}")
    e.pop("X-GNOME-Autostart-enabled", None)
    if on:
        e.pop("Hidden", None)
        # a user copy that only existed to hide a system entry isn't needed any more
        if sysf and read_desktop(sysf) == e:
            user.unlink(missing_ok=True)
            return
    else:
        e["Hidden"] = "true"
    autostart_write(user, e)


def autostart_should_run(e: dict) -> bool:
    if e.get("Hidden", "false").lower() == "true" or e.get("X-GNOME-Autostart-enabled", "true").lower() == "false":
        return False
    names = desktop_names()
    only = [x.lower() for x in e.get("OnlyShowIn", "").split(";") if x]
    notin = [x.lower() for x in e.get("NotShowIn", "").split(";") if x]
    if (only and not any(n in only for n in names)) or any(n in notin for n in names):
        return False
    te = e.get("TryExec", "")
    if te and not (shutil.which(te) or Path(te).is_file()):
        return False
    return bool(e.get("Exec"))


def autostart_run(delay: float = 0) -> int:
    import shlex
    import time
    if shutil.which("systemctl") and subprocess.run(
            ["systemctl", "--user", "-q", "is-active", "xdg-desktop-autostart.target"]).returncode == 0:
        return 0        # systemd already started them
    runtime = RUN_DIR
    session = session_socket() or os.environ.get("WAYLAND_DISPLAY", "")
    stamp = runtime / "flamenco-autostart"
    try:
        if stamp.read_text() == session:
            return 0    # already ran in this session
    except OSError:
        pass
    try:
        stamp.write_text(session)
    except OSError:
        pass
    if delay:
        time.sleep(delay)
    started = 0
    for item in autostart_entries():
        path = (AUTOSTART_USER / item["id"]) if item["user"] else next(
            d / item["id"] for d in autostart_system_dirs() if (d / item["id"]).is_file())
        e = read_desktop(path)
        if not autostart_should_run(e):
            continue
        try:
            argv = [a.replace("%%", "%") for a in shlex.split(e["Exec"]) if not re.fullmatch(r"%[fFuUdDnNickvm]", a)]
        except ValueError:
            continue
        if not argv:
            continue
        # skip things the compositor config already started (spawn-at-startup / exec-once)
        if shutil.which("pgrep") and subprocess.run(["pgrep", "-x", Path(argv[0]).name[:15]],
                                                    capture_output=True).returncode == 0:
            continue
        try:
            subprocess.Popen(argv, start_new_session=True, stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            started += 1
        except OSError:
            pass
    return 0


def autostart_enabled() -> bool:
    try:
        return bool(json.loads((CONFIG_DIR / "settings.json").read_text()).get("autostart", {}).get("runEntries", True))
    except Exception:
        return True


def cmd_autostart(args: list[str]) -> int:
    sub = args[0] if args else "list"
    if sub == "list":
        print(json.dumps(autostart_entries()))
        return 0
    if sub == "run":
        delay = float(args[args.index("--delay") + 1]) if "--delay" in args else 0
        return autostart_run(delay)
    if sub == "set" and len(args) == 3 and args[2] in ("on", "off"):
        autostart_set(Path(args[1]).name, args[2] == "on")
        print(f"autostart: {args[1]} {args[2]}")
        return 0
    if sub == "add" and len(args) == 2:
        src = find_desktop_entry(args[1])
        if src is None:
            die(f"no desktop entry for {args[1]!r}")
        e = read_desktop(src)
        e.pop("Hidden", None)
        e.pop("NoDisplay", None)
        e.pop("Actions", None)
        e.pop("X-GNOME-Autostart-enabled", None)
        autostart_write(AUTOSTART_USER / src.name, e)
        print(f"autostart: added {src.name}")
        return 0
    if sub == "add-command" and len(args) == 3:
        name, command = args[1].strip(), args[2].strip()
        if not name or not command or "\n" in name + command:
            die("usage: flamenco autostart add-command NAME COMMAND")
        slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "command"
        path = AUTOSTART_USER / f"flamenco-{slug}.desktop"
        i = 2
        while path.exists():
            path, i = AUTOSTART_USER / f"flamenco-{slug}-{i}.desktop", i + 1
        autostart_write(path, {"Type": "Application", "Name": name, "Exec": command,
                               "Comment": "Added in Flamenco Settings", "Icon": "utilities-terminal"})
        print(f"autostart: added {path.name}")
        return 0
    if sub == "remove" and len(args) == 2:
        fid = Path(args[1]).name
        if any((d / fid).is_file() for d in autostart_system_dirs()):
            autostart_set(fid, False)       # can't delete a system entry: hide it
        else:
            (AUTOSTART_USER / fid).unlink(missing_ok=True)
        print(f"autostart: removed {fid}")
        return 0
    die("usage: flamenco autostart list | set ID on|off | add DESKTOP_ID | add-command NAME CMD | remove ID | run")


# ─────────────────────────────── default applications ────────────────────────
# Writes [Default Applications] in ~/.config/mimeapps.list for every MIME type of
# a category. The terminal goes to xdg-terminals.list and the shell's own setting.

DEFAULT_CATEGORIES = [
    ("browser", "Web browser", "web", ["x-scheme-handler/http", "x-scheme-handler/https", "text/html",
                                       "application/xhtml+xml", "x-scheme-handler/about", "x-scheme-handler/unknown"]),
    ("files", "Files", "folder", ["inode/directory"]),
    ("email", "Email", "mail", ["x-scheme-handler/mailto"]),
    ("text", "Text editor", "edit_note", ["text/plain", "text/markdown", "application/x-shellscript", "text/x-python"]),
    ("images", "Images", "image", ["image/png", "image/jpeg", "image/gif", "image/webp", "image/bmp", "image/tiff",
                                   "image/svg+xml", "image/avif", "image/heic"]),
    ("video", "Video", "movie", ["video/mp4", "video/x-matroska", "video/webm", "video/mpeg", "video/quicktime",
                                 "video/x-msvideo", "video/ogg"]),
    ("music", "Music", "music_note", ["audio/mpeg", "audio/flac", "audio/ogg", "audio/x-wav", "audio/mp4", "audio/aac",
                                      "audio/x-vorbis+ogg", "audio/opus"]),
    ("pdf", "Documents (PDF)", "picture_as_pdf", ["application/pdf"]),
    ("archives", "Archives", "folder_zip", ["application/zip", "application/x-tar", "application/x-7z-compressed",
                                            "application/x-rar", "application/gzip", "application/x-compressed-tar"]),
]
MIMEAPPS = XDG_CONFIG / "mimeapps.list"


def background_apps(windows: list[dict]) -> list[dict]:
    """Match desktop launchers to user processes, excluding window owners and helpers."""
    procs = {}
    for path in Path("/proc").iterdir():
        if not path.name.isdigit():
            continue
        try:
            if path.stat().st_uid != os.getuid():
                continue
            fields = (path / "stat").read_text(errors="replace").rsplit(")", 1)[1].split()
            procs[int(path.name)] = (int(fields[1]), fields[19])
        except (OSError, IndexError, ValueError):
            continue

    def ancestors(pid):
        seen = set()
        while pid in procs and pid not in seen:
            seen.add(pid)
            pid = procs[pid][0]
        return seen

    visible = {str(w.get("app_id") or "").lower() for w in windows}
    protected = ancestors(os.getpid())
    for w in windows:
        protected.update(ancestors(w.get("pid")))

    native = {}
    names = {}
    for directory in data_dirs():
        for path in (directory / "applications").glob("*.desktop"):
            entry = read_desktop(path)
            if entry.get("Type") != "Application" or any(entry.get(k, "").lower() == "true" for k in ("Hidden", "NoDisplay")):
                continue
            names.setdefault(path.stem, entry.get("Name", path.stem))
            try:
                command = shlex.split(entry.get("Exec", ""))
            except ValueError:
                continue
            if not command or entry.get("X-Flatpak"):
                continue
            exe = shutil.which(command[0])
            if not exe:
                continue
            exe = os.path.realpath(exe)
            # Shared runtimes don't identify the app using them.
            if Path(exe).name.startswith(("python", "electron", "java", "node", "ruby", "perl")) or Path(exe).name in (
                    "env", "sh", "dash", "bash", "zsh", "flatpak", "qs", "quickshell", "niri", "Hyprland", "systemctl", "xdg-open"):
                continue
            native.setdefault(exe, (path.stem, entry.get("StartupWMClass", "")))

    candidates = {}
    if shutil.which("flatpak"):
        try:
            output = subprocess.run(["flatpak", "ps", "--columns=instance,application,child-pid"],
                                    capture_output=True, text=True, timeout=2).stdout
            for line in output.splitlines():
                row = line.split()
                if len(row) == 3 and row[0].isdigit() and row[2].isdigit():
                    candidates[int(row[2])] = (row[1], "", row[0])
        except (OSError, subprocess.TimeoutExpired):
            pass
    for pid in procs:
        try:
            exe = os.readlink(f"/proc/{pid}/exe")
            if exe in native and pid not in candidates:
                candidates[pid] = (*native[exe], "")
        except OSError:
            continue

    rows = []
    for pid, (app, wmclass, instance) in candidates.items():
        if pid not in procs or pid in protected or (ancestors(pid) - {pid}) & candidates.keys():
            continue
        if any(key and key.lower() in visible for key in (app, wmclass, app.split(".")[-1])):
            continue
        rows.append(dict(name=names.get(app, app), app=app, pid=pid, instance=instance,
                         token=f"{pid}:{procs[pid][1]}:{instance}:{app}"))
    return sorted(rows, key=lambda row: (row["name"].lower(), row["pid"]))


def cmd_background_apps(args: list[str]) -> int:
    windows = json.loads(args[0])
    rows = background_apps(windows)
    if len(args) == 1:
        print(json.dumps(rows))
        return 0
    for row in rows:
        if row["token"] != args[1]:
            continue
        if row["instance"]:
            return subprocess.call(["flatpak", "kill", row["instance"]])
        try:
            with os.fdopen(os.pidfd_open(row["pid"]), "rb") as handle:
                fields = Path(f'/proc/{row["pid"]}/stat').read_text(errors="replace").rsplit(")", 1)[1].split()
                if fields[19] != row["token"].split(":")[1]:
                    return 1
                signal.pidfd_send_signal(handle.fileno(), signal.SIGTERM)
            return 0
        except OSError:
            return 1
    return 1


def menu_sources() -> dict[str, list[Path]]:
    sources = {}
    for directory in dict.fromkeys(data_dirs()):
        root = directory / "applications"
        for path in sorted(root.rglob("*.desktop")):
            if path.is_file():
                fid = str(path.relative_to(root)).replace("/", "-")
                sources.setdefault(fid, []).append(path)
    return sources


def menu_entries(sources: dict) -> list[dict]:
    entries = []
    for fid, paths in sources.items():
        e = read_desktop(paths[0])
        if (e.get("Type") != "Application" or not e.get("Name")
                or e.get("Hidden", "").lower() == "true"):
            continue
        entries.append(dict(id=fid, name=e["Name"], command=e.get("Exec", ""),
                            icon=e.get("Icon", ""), terminal=e.get("Terminal", "").lower() == "true",
                            hidden=e.get("NoDisplay", "").lower() == "true",
                            local=paths[0].is_relative_to(XDG_DATA / "applications"),
                            override=len(paths) > 1))
    return sorted(entries, key=lambda item: item["name"].casefold())


def menu_save(sources: dict, draft: dict) -> str:
    import tempfile
    root = XDG_DATA / "applications"
    fid = draft["id"]
    source = sources[fid][0] if fid else None
    duplicate = draft.get("duplicate", False)
    name, command, icon = (draft[k].strip() for k in ("name", "command", "icon"))
    if not name or not command or any(c in name + command + icon for c in "\r\n\0"):
        raise ValueError("Enter a name and a single-line command.")
    original = read_desktop(source) if source else {}
    if source and original.get("Type") != "Application":
        raise ValueError("Application entry unavailable.")
    if not source or duplicate:
        slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:80] or "app"
        fid = f"flamenco-{slug}.desktop"
        i = 2
        while fid in sources or (root / fid).exists():
            fid = f"flamenco-{slug}-{i}.desktop"
            i += 1
    target = source if source and not duplicate and source.is_relative_to(root) else root / fid
    if target.is_symlink():
        raise ValueError("Cannot replace a linked launcher.")

    # Patch only the main group. Keep comments, vendor keys and separate desktop actions.
    content = source.read_text() if source else "[Desktop Entry]\nType=Application\n"
    lines = content.splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip() == "[Desktop Entry]") + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("[")), len(lines))
    updates = {"Name": name, "Exec": command, "Icon": icon,
               "Terminal": str(bool(draft["terminal"])).lower(),
               "NoDisplay": str(bool(draft["hidden"])).lower()}
    if duplicate or command != original.get("Exec"):
        updates.update(DBusActivatable="false", TryExec=None)
    if duplicate:
        updates["MimeType"] = None
    body = []
    for line in lines[start:end]:
        key = line.partition("=")[0].strip()
        if key in updates or (key.startswith("Name[") and name != original.get("Name")):
            continue
        body.append(line)
    body.extend(f"{k}={v}" for k, v in updates.items() if v is not None)
    lines[start:end] = body
    root.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False, mode="w", encoding="utf-8") as tmp:
        temp = Path(tmp.name)
        try:
            tmp.write("\n".join(lines) + "\n")
            tmp.close()
            if source == target:
                temp.chmod(target.stat().st_mode & 0o777)
                temp.replace(target)
            else:
                os.link(temp, target)
        finally:
            temp.unlink(missing_ok=True)
    return fid


def cmd_app_menu(args: list[str]) -> int:
    try:
        sources = menu_sources()
        selected = ""
        if len(args) == 2 and args[0] == "save":
            selected = menu_save(sources, json.loads(args[1]))
        elif len(args) == 2 and args[0] == "remove":
            path = sources[args[1]][0]
            if not path.is_relative_to(XDG_DATA / "applications"):
                raise ValueError("Only user entries can be removed.")
            path.unlink()
        elif args != ["list"]:
            raise ValueError("Expected list, save JSON or remove ID.")
        print(json.dumps(dict(entries=menu_entries(sources if args == ["list"] else menu_sources()),
                              selected=selected)))
        return 0
    except (OSError, ValueError, KeyError, TypeError, AttributeError, StopIteration) as exc:
        print(json.dumps(dict(error=str(exc) or "Invalid application entry.")))
        return 1


def desktop_apps() -> dict[str, dict]:
    """desktop id → {name, icon, mime[], categories[]} for every visible application."""
    apps: dict[str, dict] = {}
    for d in data_dirs():
        root = d / "applications"
        if not root.is_dir():
            continue
        for f in root.rglob("*.desktop"):
            fid = str(f.relative_to(root)).replace("/", "-")
            if fid in apps:
                continue
            e = read_desktop(f)
            if not e or e.get("Type", "Application") != "Application":
                apps[fid] = {}
                continue
            if e.get("Hidden", "false").lower() == "true":
                apps[fid] = {}
                continue
            apps[fid] = {"id": fid, "name": e.get("Name", fid[:-8]), "icon": e.get("Icon", ""),
                         "mime": [m for m in e.get("MimeType", "").split(";") if m],
                         "categories": [c for c in e.get("Categories", "").split(";") if c],
                         "noDisplay": e.get("NoDisplay", "false").lower() == "true"}
    return {k: v for k, v in apps.items() if v}


def mimeapps_default(mime: str) -> str:
    files = [MIMEAPPS] + [Path(d) / "mimeapps.list" for d in os.environ.get("XDG_CONFIG_DIRS", "/etc/xdg").split(":") if d]
    files += [d / "applications/mimeapps.list" for d in data_dirs()]
    for f in files:
        if not f.is_file():
            continue
        cp = configparser.RawConfigParser(strict=False, interpolation=None)
        cp.optionxform = str
        try:
            cp.read(f, encoding="utf-8")
        except (configparser.Error, UnicodeDecodeError):
            continue
        v = cp.get("Default Applications", mime, fallback="")
        first = next((x for x in v.split(";") if x), "")
        if first:
            return first
    return ""


def terminal_apps(apps: dict) -> list[dict]:
    return [a for a in apps.values() if "TerminalEmulator" in a["categories"]]


def defaults_state() -> dict:
    apps = desktop_apps()
    cats = []
    for cid, label, icon, mimes in DEFAULT_CATEGORIES:
        cands = [a for a in apps.values() if any(m in a["mime"] for m in mimes[:2])]
        if cid == "files":
            cands = [a for a in cands if "FileManager" in a["categories"] or "System" in a["categories"] or not a["noDisplay"]]
        cands = [a for a in cands if not a["noDisplay"] or cid == "email"]
        cur = mimeapps_default(mimes[0])
        cats.append({"id": cid, "label": label, "icon": icon, "current": cur,
                     "candidates": [{"id": a["id"], "name": a["name"], "icon": a["icon"]}
                                    for a in sorted(cands, key=lambda a: a["name"].lower())]})
    term = pick_terminal().split()[0]
    terms = terminal_apps(apps)
    cur_t = next((a["id"] for a in terms if a["id"][:-8].lower().split(".")[-1] == term.lower()
                  or a["id"][:-8].lower() == term.lower()), "")
    lst = XDG_CONFIG / "xdg-terminals.list"
    if lst.is_file():
        first = next((x.strip() for x in lst.read_text().splitlines() if x.strip() and not x.startswith("#")), "")
        cur_t = first or cur_t
    cats.append({"id": "terminal", "label": "Terminal", "icon": "terminal", "current": cur_t,
                 "candidates": [{"id": a["id"], "name": a["name"], "icon": a["icon"], "command": terminal_command(a["id"])}
                                for a in sorted(terms, key=lambda a: a["name"].lower())]})
    return {"categories": cats}


def terminal_command(desktop_id: str) -> str:
    e = read_desktop(find_desktop_entry(desktop_id) or Path("/nonexistent"))
    import shlex
    try:
        argv = shlex.split(e.get("Exec", ""))
    except ValueError:
        argv = []
    argv = [a for a in argv if not re.fullmatch(r"%[fFuUdDnNickvm]", a) and not a.startswith("--file-forwarding")]
    if argv and Path(argv[0]).name == "flatpak":
        return shlex.join(argv)             # flatpak run [--command=…] APP_ID
    exe = Path(argv[0]).name if argv else desktop_id[:-8].split(".")[-1].lower()
    return exe


def terminal_prefer(app: str) -> None:
    """Puts a desktop entry first in xdg-terminals.list, which other apps go by."""
    lst = XDG_CONFIG / "xdg-terminals.list"
    old = [x.strip() for x in lst.read_text().splitlines()] if lst.is_file() else []
    lst.parent.mkdir(parents=True, exist_ok=True)
    lst.write_text("\n".join([app] + [x for x in old if x and x != app]) + "\n")


def terminal_entry(command: str) -> str:
    """The desktop entry of a terminal command (options aside), or ""."""
    import shlex
    exe = Path(shlex.split(command)[0]).name
    ids = sorted(a["id"] for a in terminal_apps(desktop_apps()))
    return next((i for want in (command, exe) for i in ids if terminal_command(i) == want), "")


def terminal_rebind(command: str) -> list[str]:
    """Points the terminal keys (Mod+T / Mod+Return) of the compositor configs Flamenco
    wrote at `command`. Only the configs that exist are touched; gives back what changed."""
    import shlex
    argv = shlex.split(command)
    if not argv:
        return []
    done = []
    if NIRI_CONFIG.is_file():
        old = NIRI_CONFIG.read_text()
        spawn = "spawn " + " ".join(kdl_quote(a) for a in argv) + ";"
        new = re.sub(r'(hotkey-overlay-title="Terminal"\s*\{\s*)spawn\b[^;}]*;', lambda m: m.group(1) + spawn, old)
        if new != old:
            tmp = niri_tmp()
            tmp.write_text(new)
            if niri_validate(tmp):
                niri_commit(tmp)
                done.append(str(NIRI_CONFIG))
            else:
                tmp.unlink()
                print(f"note: niri rejected the new terminal keys; {NIRI_CONFIG} was not changed", file=sys.stderr)
    hypr = False
    if HYPR_CONFIG.is_file():
        old = HYPR_CONFIG.read_text()
        new = re.sub(r"(?m)^(\s*\$terminal\s*=).*$", lambda m: m.group(1) + " " + command, old)
        if new != old:
            HYPR_CONFIG.write_text(new)
            done.append(str(HYPR_CONFIG))
            hypr = True
    if HYPR_LUA.is_file():
        old = HYPR_LUA.read_text()
        new = re.sub(r'(?m)^(\s*local\s+terminal\s*=\s*)"(?:[^"\\]|\\.)*"', lambda m: m.group(1) + json.dumps(command), old)
        if new != old:
            HYPR_LUA.write_text(new)
            done.append(str(HYPR_LUA))
            hypr = True
    if hypr:
        hypr_reload()
    for cls in WMS.values():
        wm = cls()
        if not wm.linked() or wm.state().get("terminal") == command:
            continue
        try:
            wm.commit({**wm.state(), "terminal": command})
        except ValueError as e:
            print(f"note: {e}", file=sys.stderr)
            continue
        done.append(str(wm.file))
        if compositor() == wm.name:
            wm.reload()
    return done


def terminal_set(command: str, settings_too: bool = True) -> list[str]:
    import shlex
    try:
        argv = shlex.split(command)
    except ValueError as e:
        die(f"can't read that command: {e}")
    if not argv or not shutil.which(argv[0]):
        die(f"{argv[0] if argv else 'nothing'!r} isn't installed (not on PATH)")
    if settings_too:
        settings = CONFIG_DIR / "settings.json"
        try:
            data = json.loads(settings.read_text())
        except Exception:
            data = None
        if isinstance(data, dict):
            data.setdefault("general", {})["terminal"] = command
            settings.write_text(json.dumps(data, indent=4))
    entry = terminal_entry(command)
    if entry:
        terminal_prefer(entry)
    return terminal_rebind(command)


def cmd_terminal(args: list[str]) -> int:
    no_settings = "--no-settings" in args
    args = [a for a in args if a != "--no-settings"]
    sub = args[0] if args else "get"
    if sub == "get":
        print(pick_terminal())
        return 0
    if sub == "set" and len(args) >= 2:
        cmd = " ".join(args[1:]).strip()
        for f in terminal_set(cmd, not no_settings):
            print(f"terminal keys (Mod+T / Mod+Return) now open {cmd}: {f}")
        print(f"terminal: {cmd}")
        return 0
    die("usage: flamenco terminal get | set COMMAND… [--no-settings]   the terminal, and the keys that open it")


def defaults_set(cid: str, app: str, settings_too: bool = True) -> None:
    if cid == "terminal":
        terminal_prefer(app)
        for f in terminal_rebind(terminal_command(app)):
            print(f"terminal keys (Mod+T / Mod+Return) updated in {f}")
        settings = CONFIG_DIR / "settings.json"
        if not settings_too:        # the running shell sets general.terminal itself
            return
        try:
            data = json.loads(settings.read_text())
        except Exception:
            data = None
        if isinstance(data, dict):
            data.setdefault("general", {})["terminal"] = terminal_command(app)
            settings.write_text(json.dumps(data, indent=4))
        return
    cat = next((c for c in DEFAULT_CATEGORIES if c[0] == cid), None)
    if cat is None:
        die(f"unknown category {cid!r} (one of: " + ", ".join(c[0] for c in DEFAULT_CATEGORIES) + ", terminal)")
    cp = configparser.RawConfigParser(strict=False, interpolation=None, delimiters=("=",))
    cp.optionxform = str
    if MIMEAPPS.is_file():
        cp.read(MIMEAPPS, encoding="utf-8")
    for sec in ("Default Applications", "Added Associations"):
        if not cp.has_section(sec):
            cp.add_section(sec)
    for mime in cat[3]:
        cp.set("Default Applications", mime, app + ";")
        added = [x for x in cp.get("Added Associations", mime, fallback="").split(";") if x and x != app]
        cp.set("Added Associations", mime, ";".join([app] + added) + ";")
    MIMEAPPS.parent.mkdir(parents=True, exist_ok=True)
    with open(MIMEAPPS, "w", encoding="utf-8") as f:
        cp.write(f, space_around_delimiters=False)


def cmd_defaults(args: list[str]) -> int:
    sub = args[0] if args else "get"
    if sub == "get":
        print(json.dumps(defaults_state()))
        return 0
    no_settings = "--no-settings" in args
    args = [a for a in args if a != "--no-settings"]
    if sub == "set" and len(args) == 3:
        app = args[2] if args[2].endswith(".desktop") else args[2] + ".desktop"
        if find_desktop_entry(app) is None:
            die(f"no desktop entry {app!r}")
        defaults_set(args[1], app, not no_settings)
        print(f"defaults: {args[1]} → {app}")
        return 0
    die("usage: flamenco defaults get | set CATEGORY APP_ID [--no-settings]")


# ─────────────────────────────── windows, layout & workspaces ────────────────
# niri: edits layout { … }, cursor, input, hotkey-overlay, gestures and a marked
# region (window corner radius + named workspaces) in config.kdl.
# Hyprland: regenerates flamenco-layout.conf / flamenco/layout.lua.

SHOT_PATH = "~/Pictures/Screenshots/Screenshot from %Y-%m-%d %H-%M-%S.png"
WINDOW_DEFAULTS = {
    "gaps": 12, "struts": 0, "centerColumn": "never", "defaultWidth": 0.5,
    "focusRing": True, "focusRingWidth": 2, "border": False, "borderWidth": 2,
    "activeColor": "#ff5d73", "inactiveColor": "#46343a", "cornerRadius": 12, "shadows": True,
    # the border's own colors ("" = the focus ring's), and a gradient on the focused window
    "borderActiveColor": "", "borderInactiveColor": "", "gradient": False, "gradientTo": "", "gradientAngle": 45,
    "focusFollowsMouse": False, "focusOutputsOnly": False, "warpMouse": False, "hideCursorTyping": False, "hideCursorAfter": 0,
    "preferNoCsd": False, "hotCorners": True, "skipHotkeyOverlay": True, "screenshotPath": SHOT_PATH,
    "workspaceBackForth": False, "workspaces": [], "overviewCorners": ["top-left"],
    # window mode: every new window floats instead of tiling (Settings → Windows → Window mode)
    "floating": False,
    # blur behind the shell's see-through surfaces (Hyprland layer rules; Settings → Appearance → Transparency)
    "blur": False,
    # per-app rules (Settings → Windows → Window rules): [{app, title, floating, width, height, maximized,
    # fullscreen, output, workspace, opacity, noScreencast}]
    "windowRules": [],
}
WRULE_SIZE = re.compile(r"^\d{1,5}%?$")


def rx_escape(s: str) -> str:
    """Escapes regex metacharacters only (niri's Rust regex rejects escaped spaces or #)."""
    return re.sub(r"([\\.^$*+?()\[\]{}|])", r"\\\1", s)


def window_rules_norm(rules) -> list[dict]:
    out = []
    for r in rules if isinstance(rules, list) else []:
        if not isinstance(r, dict):
            continue
        clean = lambda v, n=200: re.sub(r"[\x00-\x1f\x7f]", "", str(v or "")).strip()[:n]
        app, title = clean(r.get("app")), clean(r.get("title"))
        if not app and not title:
            continue
        size = lambda v: (str(v).strip() if WRULE_SIZE.match(str(v or "").strip()) and str(v).strip() not in ("0", "0%") else "")
        try:
            opacity = max(0.1, min(1.0, float(r.get("opacity", 1) or 1)))
        except (TypeError, ValueError):
            opacity = 1.0
        out.append({"app": app, "title": title,
                    "floating": r.get("floating") if r.get("floating") in ("yes", "no") else "",
                    "width": size(r.get("width")), "height": size(r.get("height")),
                    "maximized": bool(r.get("maximized")), "fullscreen": bool(r.get("fullscreen")),
                    "output": clean(r.get("output"), 64) if re.fullmatch(r"[\w.:-]*", clean(r.get("output"), 64)) else "",
                    "workspace": clean(r.get("workspace"), 64), "opacity": round(opacity, 2),
                    "noScreencast": bool(r.get("noScreencast"))})
        if len(out) >= 100:
            break
    return out


def niri_window_rules(rules: list[dict]) -> list[str]:
    def amount(v: str, name: str) -> str:
        return f"{name} {{ proportion {int(v[:-1]) / 100:.4g}; }}" if v.endswith("%") else f"{name} {{ fixed {int(v)}; }}"
    out = []
    for r in rules:
        lines = ["window-rule {"]
        m = []
        if r["app"]:
            m.append(f"app-id={kdl_quote('(?i)^' + rx_escape(r['app']) + '$')}")
        if r["title"]:
            m.append(f"title={kdl_quote('(?i)' + rx_escape(r['title']))}")
        lines.append("    match " + " ".join(m))
        if r["floating"]:
            lines.append(f"    open-floating {'true' if r['floating'] == 'yes' else 'false'}")
        if r["width"]:
            lines.append("    " + amount(r["width"], "default-column-width"))
        if r["height"]:
            lines.append("    " + amount(r["height"], "default-window-height"))
        if r["maximized"]:
            lines.append("    open-maximized true")
        if r["fullscreen"]:
            lines.append("    open-fullscreen true")
        if r["output"]:
            lines.append(f"    open-on-output {kdl_quote(r['output'])}")
        if r["workspace"]:
            lines.append(f"    open-on-workspace {kdl_quote(r['workspace'])}")
        if r["opacity"] < 1:
            lines.append(f"    opacity {r['opacity']:g}")
        if r["noScreencast"]:
            lines.append('    block-out-from "screencast"')
        if len(lines) > 2:
            out += lines + ["}"]
    return out


def hypr_window_rules(rules: list[dict]) -> list[str]:
    out = []
    for r in rules:
        m = ", ".join(([f"class:(?i)^({rx_escape(r['app'])})$"] if r["app"] else []) + ([f"title:(?i)({rx_escape(r['title'])})"] if r["title"] else []))
        props = []
        if r["floating"]:
            props.append("float" if r["floating"] == "yes" else "tile")
        if r["width"] and r["height"]:
            props.append(f"size {r['width']} {r['height']}")
        if r["maximized"]:
            props.append("maximize")
        if r["fullscreen"]:
            props.append("fullscreen")
        if r["output"]:
            props.append(f"monitor {r['output']}")
        if r["workspace"]:
            props.append(f"workspace {r['workspace'] if r['workspace'].isdigit() else 'name:' + r['workspace'].replace(',', ' ')}")
        if r["opacity"] < 1:
            props.append(f"opacity {r['opacity']:g}")
        if r["noScreencast"]:
            props.append("noscreenshare")
        out += [f"windowrule = {p}, {m}" for p in props]
    return out
HOT_CORNERS = ("top-left", "top-right", "bottom-left", "bottom-right")
CENTER_MODES = ("never", "always", "on-overflow")
LAYOUT_BEGIN = "// ── flamenco: window corners & named workspaces (edit in Flamenco Settings) ──"
LAYOUT_END = "// ── end of flamenco window corners & workspaces ──"
HYPR_LAYOUT = HYPR_DIR / "flamenco-layout.conf"
HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}([0-9a-fA-F]{2})?$")


def window_norm(w: dict) -> dict:
    out = dict(WINDOW_DEFAULTS)
    for k, d in WINDOW_DEFAULTS.items():
        v = w.get(k, d)
        if isinstance(d, bool):
            out[k] = bool(v)
        elif isinstance(d, (int, float)) and not isinstance(d, bool):
            try:
                out[k] = type(d)(v) if not isinstance(d, int) else int(round(float(v)))
            except (TypeError, ValueError):
                out[k] = d
        elif isinstance(d, str):
            out[k] = str(v) if v is not None else d
        else:
            out[k] = list(v) if isinstance(v, list) else list(d)
    out["windowRules"] = window_rules_norm(w.get("windowRules", []))
    # which corners niri itself turns into overview corners (Settings → Screen edges);
    # specs from before that only had the top-left on/off switch
    if "overviewCorners" not in w:
        out["overviewCorners"] = ["top-left"] if out["hotCorners"] else []
    out["overviewCorners"] = [c for c in HOT_CORNERS if c in out["overviewCorners"]]
    out["hotCorners"] = bool(out["overviewCorners"])
    out["gaps"] = max(0, min(64, out["gaps"]))
    out["struts"] = max(0, min(400, out["struts"]))
    out["focusRingWidth"] = max(1, min(16, out["focusRingWidth"]))
    out["borderWidth"] = max(1, min(16, out["borderWidth"]))
    out["cornerRadius"] = max(0, min(40, out["cornerRadius"]))
    out["hideCursorAfter"] = max(0, min(600000, out["hideCursorAfter"]))
    out["defaultWidth"] = max(0.0, min(1.0, float(out["defaultWidth"])))
    if out["centerColumn"] not in CENTER_MODES:
        out["centerColumn"] = "never"
    for k in ("activeColor", "inactiveColor"):
        if not HEX_RE.match(out[k]):
            out[k] = WINDOW_DEFAULTS[k]
    for k in ("borderActiveColor", "borderInactiveColor", "gradientTo"):
        if out[k] and not HEX_RE.match(out[k]):
            out[k] = ""
    out["gradientAngle"] = max(0, min(360, out["gradientAngle"]))
    out["screenshotPath"] = re.sub(r"[\x00-\x1f\x7f]", "", out["screenshotPath"]).strip()
    ws = []
    for item in out["workspaces"]:
        if isinstance(item, dict) and str(item.get("name", "")).strip():
            # written into niri / Hyprland configs: no control characters (a line break would start
            # a new config line), and an output name is just an output name
            ws.append({"name": re.sub(r"[\x00-\x1f\x7f]", " ", str(item["name"])).strip()[:64],
                       "output": re.sub(r"[^A-Za-z0-9._-]", "", str(item.get("output", "")))[:64]})
    out["workspaces"] = ws
    return out


def kdl_top_nodes(text: str, name: str) -> list[tuple[int, int]]:
    """(start, end) of every top-level `name …` node, with or without a { } block."""
    masked = kdl_mask(text)
    head = re.compile(r"[ \t]*" + re.escape(name) + r"(?=[\s;{]|$)")
    spans, depth, i, n = [], 0, 0, len(masked)
    while i < n:
        if depth == 0 and (i == 0 or masked[i - 1] == "\n") and head.match(masked, i):
            eol = masked.find("\n", i)
            eol = n if eol < 0 else eol
            brace = masked.find("{", i, eol)
            end = eol
            if brace >= 0:
                d = 0
                for j in range(brace, n):
                    if masked[j] == "{":
                        d += 1
                    elif masked[j] == "}":
                        d -= 1
                        if d == 0:
                            end = j + 1
                            break
            spans.append((i, end))
            i = end
            continue
        ch = masked[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        i += 1
    return spans


def kdl_drop(text: str, spans) -> str:
    for a, b in sorted(spans, reverse=True):
        b = b + 1 if b < len(text) and text[b] == "\n" else b
        text = text[:a] + text[b:]
    return text


def kdl_ensure(text: str, path: list[str]):
    """Make sure `a { b { … } }` exists; returns (text, innermost block)."""
    if kdl_block(text, path[0]) is None:
        text = text.rstrip("\n") + f"\n\n{path[0]} {{\n}}\n"
    for depth in range(1, len(path)):
        parent = kdl_resolve(text, path[:depth])
        if kdl_child_block(text, parent, path[depth]) is None:
            pad = block_indent(text, parent)
            text = text[:parent[1] + 1] + f"\n{pad}{path[depth]} {{\n{pad}}}" + text[parent[1] + 1:]
    return text, kdl_resolve(text, path)


def kdl_resolve(text: str, path: list[str]):
    blk = kdl_block(text, path[0])
    for p in path[1:]:
        if blk is None:
            return None
        blk = kdl_child_block(text, blk, p)
    return blk


def kdl_replace_child(text: str, parent_path: list[str], name: str, line: str | None) -> str:
    """Swap a whole child block (`name { … }` or one-liner) for `line`, or drop it."""
    parent = kdl_resolve(text, parent_path)
    if parent is None:
        if line is None:
            return text
        text, parent = kdl_ensure(text, parent_path)
    c = kdl_child_block(text, parent, name)
    pad = block_indent(text, parent)
    if c is not None:
        a, b = c[0], c[2] + 1
        if line is None:
            a = text.rfind("\n", 0, a) + 1
            b = b + 1 if b < len(text) and text[b] == "\n" else b
            return text[:a] + text[b:]
        line_start = text.rfind("\n", 0, a) + 1
        return text[:line_start] + pad + line + text[b:]
    if line is None:
        return text
    return text[:parent[1] + 1] + f"\n{pad}{line}" + text[parent[1] + 1:]


def kdl_string_arg(line: str) -> str:
    q = re.search(r'"((?:[^"\\]|\\.)*)"', line or "")
    return kdl_unquote(q.group(1)) if q else ""


def kdl_num_arg(line: str, d):
    m = re.search(r"-?\d+(\.\d+)?", (line or "").split(None, 1)[1] if line and len(line.split(None, 1)) > 1 else "")
    return float(m.group()) if m else d


def niri_windows_get(text: str) -> dict:
    out = dict(WINDOW_DEFAULTS, workspaces=[])
    if not text:
        return out
    lay = kdl_block(text, "layout")
    if lay:
        v = block_line_values(text, lay, ("gaps", "center-focused-column"))
        out["gaps"] = int(kdl_num_arg(v.get("gaps", (0, 0, ""))[2], 16))
        if "center-focused-column" in v:
            out["centerColumn"] = kdl_string_arg(v["center-focused-column"][2]) or "never"
        st = kdl_child_block(text, lay, "struts")
        if st:
            m = re.search(r"\b(left|right)\s+(\d+)", text[st[1]:st[2]])
            out["struts"] = int(m.group(2)) if m else 0
        dw = kdl_child_block(text, lay, "default-column-width")
        if dw:
            m = re.search(r"proportion\s+([\d.]+)", text[dw[1]:dw[2]])
            out["defaultWidth"] = float(m.group(1)) if m else 0.0
        fr = kdl_child_block(text, lay, "focus-ring")
        if fr:
            fv = block_line_values(text, fr, ("off", "width", "active-color", "inactive-color"))
            out["focusRing"] = "off" not in fv
            out["focusRingWidth"] = int(kdl_num_arg(fv.get("width", (0, 0, ""))[2], 4))
            out["activeColor"] = kdl_string_arg(fv.get("active-color", (0, 0, ""))[2]) or out["activeColor"]
            out["inactiveColor"] = kdl_string_arg(fv.get("inactive-color", (0, 0, ""))[2]) or out["inactiveColor"]
        bd = kdl_child_block(text, lay, "border")
        if bd:
            bv = block_line_values(text, bd, ("off", "on", "width"))
            out["border"] = "off" not in bv or "on" in bv
            out["borderWidth"] = int(kdl_num_arg(bv.get("width", (0, 0, ""))[2], 4))
        else:
            out["border"] = False
        sh = kdl_child_block(text, lay, "shadow")
        out["shadows"] = bool(sh and "on" in block_line_values(text, sh, ("on",)))
    a = text.find(LAYOUT_BEGIN)
    m = re.search(r"(?m)^\s*geometry-corner-radius\s+([\d.]+)", text[a:] if a >= 0 else kdl_mask(text))
    out["cornerRadius"] = int(float(m.group(1))) if m else 0
    region = text[a:text.find(LAYOUT_END, a)] if a >= 0 else ""
    out["floating"] = bool(re.search(r"(?m)^\s*open-floating\s+true", region))
    out["preferNoCsd"] = bool(kdl_top_nodes(text, "prefer-no-csd"))
    ho = kdl_block(text, "hotkey-overlay")
    out["skipHotkeyOverlay"] = bool(ho and "skip-at-startup" in block_line_values(text, ho, ("skip-at-startup",)))
    sp = kdl_top_nodes(text, "screenshot-path")
    out["screenshotPath"] = kdl_string_arg(text[sp[0][0]:sp[0][1]]) if sp else SHOT_PATH
    cur = kdl_block(text, "cursor")
    if cur:
        cv = block_line_values(text, cur, ("hide-when-typing", "hide-after-inactive-ms"))
        out["hideCursorTyping"] = "hide-when-typing" in cv
        out["hideCursorAfter"] = int(kdl_num_arg(cv.get("hide-after-inactive-ms", (0, 0, ""))[2], 0))
    inp = kdl_block(text, "input")
    if inp:
        iv = block_line_values(text, inp, ("warp-mouse-to-focus", "workspace-auto-back-and-forth"))
        focus = setting_line(text, inp, "focus-follows-mouse")
        out["focusFollowsMouse"] = bool(focus)
        out["focusOutputsOnly"] = bool(re.search(r"\boutputs-only\s*=\s*true\b", kdl_mask(focus)))
        out["warpMouse"] = "warp-mouse-to-focus" in iv
        out["workspaceBackForth"] = "workspace-auto-back-and-forth" in iv
    out["overviewCorners"] = niri_hot_corners(text)
    out["hotCorners"] = bool(out["overviewCorners"])
    for a, b in ordinary_workspaces(text):
        node = text[a:b]
        name = kdl_string_arg(node.split("{", 1)[0])
        if name:
            om = re.search(r'open-on-output\s+("(?:[^"\\]|\\.)*")', node)
            out["workspaces"].append({"name": name, "output": kdl_string_arg(om.group(1)) if om else ""})
    return out


def niri_25_11_or_newer() -> bool:
    """Per-corner settings and maximize-to-edges rules arrived in niri 25.11."""
    m = re.search(r"(\d+)\.(\d+)", first_line(["niri", "--version"]) if shutil.which("niri") else "")
    return bool(m) and (int(m.group(1)), int(m.group(2))) >= (25, 11)


def niri_startup_gaps(text: str) -> str:
    """Keep initial maximize requests inside the gaps unless a later app rule overrides it."""
    rule = "window-rule { open-maximized-to-edges false; }"
    if rule in text.splitlines() or not niri_25_11_or_newer():
        return text
    return rule + "\n\n" + text


def niri_hot_corners(text: str) -> list[str]:
    """The corners where niri itself opens the overview."""
    hc = kdl_resolve(text, ["gestures", "hot-corners"])
    if not hc:
        return ["top-left"]                 # niri's default
    vals = block_line_values(text, hc, ("off",) + HOT_CORNERS)
    if "off" in vals:
        return []
    return [c for c in HOT_CORNERS if c in vals] or ["top-left"]


def niri_set_hot_corners(text: str, corners: list[str]) -> str:
    """Make niri's own hot corners exactly `corners`. Only writes when they differ,
    so a config that already matches (or an older niri) isn't touched."""
    if niri_hot_corners(text) == corners:
        return text
    per = niri_25_11_or_newer()
    if not per:
        # older niri: on (top-left) or off; other overview corners are done by the shell
        if ("top-left" in corners) == bool(niri_hot_corners(text)):
            return text
        corners = ["top-left"] if "top-left" in corners else []
    if corners == ["top-left"] and not per:
        return kdl_replace_child(text, ["gestures"], "hot-corners", None)
    text, hc = kdl_ensure(text, ["gestures", "hot-corners"])
    wanted = {"off": None if corners else "off"}
    wanted.update({c: c if per and c in corners else None for c in HOT_CORNERS})
    return set_block_lines(text, hc, wanted)


def niri_windows_apply(text: str, w: dict) -> str:
    w = window_norm(w)
    flag = lambda on, k: k if on else None
    text, lay = kdl_ensure(text, ["layout"])
    text = set_block_lines(text, lay, {
        "gaps": f"gaps {w['gaps']}",
        "center-focused-column": f"center-focused-column {kdl_quote(w['centerColumn'])}",
    })
    text = kdl_replace_child(text, ["layout"], "struts",
                             f"struts {{ left {w['struts']}; right {w['struts']}; }}" if w["struts"] else None)
    text = kdl_replace_child(text, ["layout"], "default-column-width",
                             f"default-column-width {{ proportion {w['defaultWidth']:.5g}; }}" if w["defaultWidth"] > 0
                             else "default-column-width {}")
    def grad(start: str):
        # niri draws the gradient instead of active-color when both are set
        if not (w["gradient"] and w["gradientTo"]):
            return None
        return f"active-gradient from={kdl_quote(start)} to={kdl_quote(w['gradientTo'])} angle={w['gradientAngle']}"
    bord_a = w["borderActiveColor"] or w["activeColor"]
    bord_i = w["borderInactiveColor"] or w["inactiveColor"]
    text, fr = kdl_ensure(text, ["layout", "focus-ring"])
    text = set_block_lines(text, fr, {"off": flag(not w["focusRing"], "off"), "on": None,
                                      "width": f"width {w['focusRingWidth']}",
                                      "active-color": f"active-color {kdl_quote(w['activeColor'])}",
                                      "inactive-color": f"inactive-color {kdl_quote(w['inactiveColor'])}",
                                      "active-gradient": grad(w["activeColor"]), "inactive-gradient": None})
    text, bd = kdl_ensure(text, ["layout", "border"])
    text = set_block_lines(text, bd, {"off": flag(not w["border"], "off"), "on": None,
                                      "width": f"width {w['borderWidth']}",
                                      "active-color": f"active-color {kdl_quote(bord_a)}",
                                      "inactive-color": f"inactive-color {kdl_quote(bord_i)}",
                                      "active-gradient": grad(bord_a), "inactive-gradient": None})
    text, sh = kdl_ensure(text, ["layout", "shadow"])
    text = set_block_lines(text, sh, {"on": flag(w["shadows"], "on"), "off": None})
    # top-level flags
    if w["preferNoCsd"] and not kdl_top_nodes(text, "prefer-no-csd"):
        text = text.rstrip("\n") + "\n\nprefer-no-csd\n"
    elif not w["preferNoCsd"]:
        text = kdl_drop(text, kdl_top_nodes(text, "prefer-no-csd"))
    sp = kdl_top_nodes(text, "screenshot-path")
    shot = f"screenshot-path {kdl_quote(w['screenshotPath'] or SHOT_PATH)}"
    if sp:
        text = kdl_drop(text, sp[1:])
        a = text.rfind("\n", 0, sp[0][0]) + 1
        text = text[:a] + shot + text[sp[0][1]:]
    else:
        text = text.rstrip("\n") + f"\n\n{shot}\n"
    if w["skipHotkeyOverlay"] or kdl_block(text, "hotkey-overlay"):
        text, ho = kdl_ensure(text, ["hotkey-overlay"])
        text = set_block_lines(text, ho, {"skip-at-startup": flag(w["skipHotkeyOverlay"], "skip-at-startup")})
    text, cur = kdl_ensure(text, ["cursor"])
    text = set_block_lines(text, cur, {
        "hide-when-typing": flag(w["hideCursorTyping"], "hide-when-typing"),
        "hide-after-inactive-ms": f"hide-after-inactive-ms {w['hideCursorAfter']}" if w["hideCursorAfter"] else None,
    })
    text, inp = kdl_ensure(text, ["input"])
    focus = "focus-follows-mouse outputs-only=true" if w["focusOutputsOnly"] else 'focus-follows-mouse max-scroll-amount="0%"'
    text = set_setting(text, inp, "focus-follows-mouse", flag(w["focusFollowsMouse"], focus))
    text = set_block_lines(text, kdl_block(text, "input"), {
        "warp-mouse-to-focus": flag(w["warpMouse"], "warp-mouse-to-focus"),
        "workspace-auto-back-and-forth": flag(w["workspaceBackForth"], "workspace-auto-back-and-forth"),
    })
    text = niri_set_hot_corners(text, w["overviewCorners"])
    # managed region: corner radius + named workspaces (all top-level workspaces move here)
    a, b = text.find(LAYOUT_BEGIN), text.find(LAYOUT_END)
    if a >= 0 and b > a:
        b = b + len(LAYOUT_END)
        b = b + 1 if b < len(text) and text[b] == "\n" else b
        text = text[:a].rstrip("\n") + "\n" + text[b:]
    text = kdl_drop(text, ordinary_workspaces(text))
    text = niri_startup_gaps(text)
    region = [LAYOUT_BEGIN, "window-rule {", f"    geometry-corner-radius {w['cornerRadius']}",
              f"    clip-to-geometry {'true' if w['cornerRadius'] else 'false'}", "}"]
    if w["floating"]:
        # window mode: floating (new windows open floating; Mod+V still tiles one)
        region += ["window-rule {", "    open-floating true", "}"]
    # per-app rules, after the window mode so theirs wins
    region += niri_window_rules(w["windowRules"])
    for ws in w["workspaces"]:
        inner = f" {{ open-on-output {kdl_quote(ws['output'])}; }}" if ws["output"] else ""
        region.append(f"workspace {kdl_quote(ws['name'])}{inner}")
    region.append(LAYOUT_END)
    return text.rstrip("\n") + "\n\n" + "\n".join(region) + "\n"


def hypr_rgb(c: str) -> str:
    c = c.lstrip("#")
    return f"rgba({c[:6]}{c[6:8] or 'ff'})"


def hypr_border_colors(w: dict) -> tuple[str, str]:
    """Hyprland has one border: the border's colors when it's on, else the ring's; a gradient as `a b 45deg`."""
    a = (w["borderActiveColor"] or w["activeColor"]) if w["border"] else w["activeColor"]
    i = (w["borderInactiveColor"] or w["inactiveColor"]) if w["border"] else w["inactiveColor"]
    active = hypr_rgb(a) + (f" {hypr_rgb(w['gradientTo'])} {w['gradientAngle']}deg" if w["gradient"] and w["gradientTo"] else "")
    return active, hypr_rgb(i)


def hypr_layout_lines(w: dict) -> list[str]:
    on = w["focusRing"] or w["border"]
    bw = max(w["focusRingWidth"] if w["focusRing"] else 0, w["borderWidth"] if w["border"] else 0)
    b = lambda v: "true" if v else "false"
    lines = ["general {", f"    gaps_in = {max(0, w['gaps'] // 2)}", f"    gaps_out = {w['gaps']}",
             f"    border_size = {bw if on else 0}", f"    col.active_border = {hypr_border_colors(w)[0]}",
             f"    col.inactive_border = {hypr_border_colors(w)[1]}", "}",
             "decoration {", f"    rounding = {w['cornerRadius']}", "    shadow {", f"        enabled = {b(w['shadows'])}",
             "    }", "}",
             "cursor {", f"    hide_on_key_press = {b(w['hideCursorTyping'])}",
             f"    inactive_timeout = {w['hideCursorAfter'] / 1000:g}", f"    no_warps = {b(not w['warpMouse'])}", "}",
             "input {", f"    follow_mouse = {1 if w['focusFollowsMouse'] else 0}", "}",
             "binds {", f"    workspace_back_and_forth = {b(w['workspaceBackForth'])}", "}"]
    lines += hypr_workspace_scroll_lines(w.get("workspaceScroll", {}))
    if w["floating"]:
        lines.append("windowrule = float, class:.*")
    lines += hypr_window_rules(w["windowRules"])
    if w["blur"]:
        # the shell's surfaces, not the wallpaper / desktop layers or the invisible ones
        lines += ["layerrule = blur, ^(flamenco-.*)$", "layerrule = ignorealpha 0.2, ^(flamenco-.*)$",
                  "layerrule = unset, ^(flamenco-(desktop|wallpaper|frame|frame-space|edge|identify))$"]
    for i, ws in enumerate(w["workspaces"], 1):
        rule = f"workspace = {i}, defaultName:{ws['name'].replace(',', ' ')}, persistent:true"
        if ws["output"]:
            rule += f", monitor:{ws['output']}"
        lines.append(rule)
    return lines


def lua_layout_lines(w: dict) -> list[str]:
    on = w["focusRing"] or w["border"]
    bw = max(w["focusRingWidth"] if w["focusRing"] else 0, w["borderWidth"] if w["border"] else 0)
    b = lambda v: "true" if v else "false"
    lines = ["hl.config({",
             "    general = {", f"        gaps_in = {max(0, w['gaps'] // 2)},", f"        gaps_out = {w['gaps']},",
             f"        border_size = {bw if on else 0},",
             f"        col = {{ active_border = {lua_str(hypr_border_colors(w)[0])}, inactive_border = {lua_str(hypr_border_colors(w)[1])} }},",
             "    },",
             "    decoration = {", f"        rounding = {w['cornerRadius']},", f"        shadow = {{ enabled = {b(w['shadows'])} }},", "    },",
             "    cursor = {", f"        hide_on_key_press = {b(w['hideCursorTyping'])},",
             f"        inactive_timeout = {w['hideCursorAfter'] / 1000:g},", f"        no_warps = {b(not w['warpMouse'])},", "    },",
             "    input = {", f"        follow_mouse = {1 if w['focusFollowsMouse'] else 0},", "    },",
             "    binds = {", f"        workspace_back_and_forth = {b(w['workspaceBackForth'])},", "    },",
             "})"]
    lines += lua_workspace_scroll_lines(w.get("workspaceScroll", {}))
    if w["blur"]:
        lines.append('if hl.layer_rule then pcall(hl.layer_rule, { name = "flamenco-blur", match = { namespace = "^flamenco-(bar|dock|osd|notifications|notification-shade|power|switcher|wallpapers|widgets|display-confirm|control|calendar|volume|launcher|clipboard|notepad|assistant|keys|performance|wallpaper-grid|thirdparty|power-menu)$" }, blur = true, ignore_alpha = 0.2 }) end')
    if w["floating"]:
        lines += ["hl.window_rule({", '    name  = "flamenco-window-mode-floating",', '    match = { class = ".*" },', "    float = true,", "})"]
    # per-app rules: one call per property, so a key this Hyprland doesn't know only skips that one
    for i, r in enumerate(w["windowRules"]):
        match = ", ".join(([f"class = {lua_str('(?i)^(' + rx_escape(r['app']) + ')$')}"] if r["app"] else [])
                          + ([f"title = {lua_str('(?i)(' + rx_escape(r['title']) + ')')}"] if r["title"] else []))
        props = ([f"float = {'true' if r['floating'] == 'yes' else 'false'}"] if r["floating"] else []) \
            + (["maximize = true"] if r["maximized"] else []) + (["fullscreen = true"] if r["fullscreen"] else []) \
            + ([f"monitor = {lua_str(r['output'])}"] if r["output"] else []) + ([f"workspace = {lua_str(r['workspace'])}"] if r["workspace"] else []) \
            + ([f"opacity = {r['opacity']:g}"] if r["opacity"] < 1 else []) + (["no_screen_share = true"] if r["noScreencast"] else [])
        for j, p in enumerate(props):
            lines.append(f'pcall(hl.window_rule, {{ name = "flamenco-rule-{i}-{j}", match = {{ {match} }}, {p} }})')
    for i, ws in enumerate(w["workspaces"], 1):
        fields = f"workspace = {lua_str(i)}, default_name = {lua_str(ws['name'])}, persistent = true"
        if ws["output"]:
            fields += f", monitor = {lua_str(ws['output'])}"
        lines.append(f"if hl.workspace_rule then pcall(hl.workspace_rule, {{ {fields} }}) end")
    return lines


def hypr_ensure_layout_loaded():
    """Configs written before 0.13 don't load the layout module yet: add it at the end."""
    if hypr_lua():
        if HYPR_LUA.is_file():
            old = HYPR_LUA.read_text()
            # Remove the old hard-coded sample bindings; workspace scroll now
            # lives in the generated layout module and can be switched in Settings.
            legacy = {
                'bind(mainMod .. " + mouse_down", hl.dsp.focus({ workspace = "e+1" }))',
                'bind(mainMod .. " + mouse_up",   hl.dsp.focus({ workspace = "e-1" }))',
            }
            new = "\n".join(line for line in old.splitlines() if line.strip() not in legacy) + "\n"
            if "flamenco.layout" not in new and 'flamenco("layout")' not in new:
                new += '\n-- window look & workspaces (Flamenco Settings → Windows)\npcall(require, "flamenco.layout")\n'
            if new != old:
                HYPR_LUA.write_text(new)
    elif HYPR_CONFIG.is_file() and "flamenco-layout.conf" not in HYPR_CONFIG.read_text():
        with open(HYPR_CONFIG, "a") as f:
            f.write("\n# window look & workspaces (Flamenco Settings → Windows)\nsource = ~/.config/hypr/flamenco-layout.conf\n")


def workspace_scroll_norm(data: dict | None) -> dict:
    data = data or {}
    return {"enabled": bool(data.get("enabled", data.get("modScrollSwitch", True))),
            "inverted": bool(data.get("inverted", data.get("modScrollInvert", False)))}


def repair_workspace_scroll():
    """Upgrade managed layouts that predate Super+wheel without resetting window rules."""
    lua = hypr_lua()
    path = HYPR_LUA_DIR / "layout.lua" if lua else HYPR_LAYOUT
    prefix = "--" if lua else "#"
    try:
        if not path.is_file():
            return
        text = path.read_text()
        if not text.startswith(f"{prefix} {MARKER}:") or "mouse_down" in text.lower() or "mouse_up" in text.lower():
            return
        meta = lua_read_json("layout") if lua else hypr_read_json(path)
        if "workspaceScroll" in meta:
            return
        settings = CONFIG_DIR / "settings.json"
        saved = json.loads(settings.read_text()) if settings.exists() else {}
        cfg = workspace_scroll_norm(saved.get("workspaces"))
        meta["workspaceScroll"] = cfg
        lines = text.splitlines()[1:]
        if lines and lines[0].startswith(f"{prefix} flamenco-json:"):
            lines.pop(0)
        if lua:
            lua_write("layout", lines + lua_workspace_scroll_lines(cfg), meta)
        else:
            hypr_write(path, lines + hypr_workspace_scroll_lines(cfg), meta)
        hypr_ensure_layout_loaded()
        hypr_reload()
    except (OSError, ValueError, AttributeError, TypeError) as exc:
        print(f"Could not upgrade workspace scrolling: {exc}", file=sys.stderr)


def hypr_workspace_scroll_lines(data: dict | None) -> list[str]:
    cfg = workspace_scroll_norm(data)
    # These run after the base config's defaults, replacing them or disabling them.
    lines = ["unbind = SUPER, mouse_down", "unbind = SUPER, mouse_up"]
    if cfg["enabled"]:
        down, up = ("e-1", "e+1") if cfg["inverted"] else ("e+1", "e-1")
        lines += [f"bind = SUPER, mouse_down, workspace, {down}", f"bind = SUPER, mouse_up, workspace, {up}"]
    return lines


def lua_workspace_scroll_lines(data: dict | None) -> list[str]:
    cfg = workspace_scroll_norm(data)
    lines = ['flamenco_taken = flamenco_taken or {}',
             'flamenco_taken["SUPER+MOUSE_DOWN"] = true', 'flamenco_taken["SUPER+MOUSE_UP"] = true']
    if cfg["enabled"]:
        down, up = ("e-1", "e+1") if cfg["inverted"] else ("e+1", "e-1")
        lines += [f'hl.bind("SUPER + mouse_down", hl.dsp.focus({{ workspace = "{down}" }}))',
                  f'hl.bind("SUPER + mouse_up", hl.dsp.focus({{ workspace = "{up}" }}))']
    return lines


def niri_recent_colors(text: str, accent: str, urgent: str) -> str:
    """Only update the native Meta+Tab highlight, retaining user binds and preview settings."""
    if not all(re.fullmatch(r"#[0-9a-fA-F]{6}", c) for c in (accent, urgent)):
        raise ValueError("expected #RRGGBB switcher colors")
    text, block = kdl_ensure(text, ["recent-windows", "highlight"])
    _, start, end = block
    body = text[start + 1:end]
    pad = block_indent(text, block)
    for key, color in (("active-color", accent), ("urgent-color", urgent)):
        # Only replace the quoted argument, preserving comments and adjacent KDL nodes.
        match = re.search(r"(?:^|[;\n])[ \t]*" + key + r"(?=\s)", kdl_mask(body))
        if match:
            arg = re.compile(r'[ \t]+"[^"\n]*"').match(body, match.end())
            if not arg:
                return text
            body = body[:arg.start()] + " " + kdl_quote(color) + body[arg.end():]
        else:
            body = "\n" + pad + key + " " + kdl_quote(color) + ("" if body.startswith("\n") else "\n") + body
    return text[:start + 1] + body + text[end:]


def cmd_compositor(args: list[str]) -> int:
    if wm := wm_backend():
        return 0 if args[:1] == ["recent-colors"] else wm_guard(lambda: wm_settings(wm, "compositor", args))
    sub = args[0] if args else "get"
    hypr = compositor() == "hyprland"
    if sub == "recent-colors" and len(args) == 3:
        if not hypr and NIRI_CONFIG.is_file() and niri_25_11_or_newer():
            text = NIRI_CONFIG.read_text()
            write_niri_config(niri_recent_colors(text, args[1], args[2]), text)
        return 0
    if sub == "get":
        if hypr:
            d = (lua_read_json("layout") if hypr_lua() else hypr_read_json(HYPR_LAYOUT)).get("windows")
            # first import: Hyprland's own defaults (focus follows the mouse, cursor warps)
            out = dict(window_norm(d or {"focusFollowsMouse": True, "warpMouse": True}), imported=bool(d))
        else:
            text = NIRI_CONFIG.read_text() if NIRI_CONFIG.is_file() else ""
            out = dict(window_norm(niri_windows_get(text)), imported=bool(text))
            out["outputsOnlySupported"] = niri_accepts("input { focus-follows-mouse outputs-only=true; }")
        out["compositor"] = "hyprland" if hypr else "niri"
        print(json.dumps(out))
        return 0
    if sub == "apply":
        if "--json" not in args or args.index("--json") + 1 >= len(args):
            die("usage: flamenco compositor apply --json SPEC")
        raw_spec = json.loads(args[args.index("--json") + 1])
        w = window_norm(raw_spec)
        w["workspaceScroll"] = workspace_scroll_norm(raw_spec.get("workspaceScroll"))
        if hypr:
            if hypr_lua():
                lua_write("layout", lua_layout_lines(w), {"windows": w, "workspaceScroll": w["workspaceScroll"]})
            else:
                hypr_write(HYPR_LAYOUT, hypr_layout_lines(w), {"windows": w, "workspaceScroll": w["workspaceScroll"]})
            hypr_ensure_layout_loaded()
            hypr_reload()
            print("compositor: Hyprland layout updated")
            return 0
        if not NIRI_CONFIG.is_file():
            die(f"{NIRI_CONFIG} not found (run `flamenco niri-config` first)")
        text = NIRI_CONFIG.read_text()
        new = niri_windows_apply(text, w)
        write_niri_config(new, text)
        print("compositor: niri config updated" if new != text else "compositor: already up to date")
        return 0
    die("usage: flamenco compositor get | apply --json SPEC")


# ─────────────────────────────── screenshots ─────────────────────────────────
# niri: its own screenshot actions (region picker UI, screen, window), which copy
# to the clipboard and save to screenshot-path. Everywhere else: grim + slurp.

def shot_settings() -> dict:
    try:
        s = json.loads((CONFIG_DIR / "settings.json").read_text()).get("screenshot", {})
    except Exception:
        s = {}
    return {"showPointer": bool(s.get("showPointer", False)), "saveToDisk": bool(s.get("saveToDisk", True)),
            "delay": max(0, min(30, int(s.get("delay", 0) or 0))), "path": str(s.get("path") or SHOT_PATH)}


def hypr_screenshot(mode: str, s: dict) -> int:
    import time
    if not shutil.which("grim"):
        die("grim is not installed")
    geo = None
    cmd = ["grim"] + (["-c"] if s["showPointer"] else [])
    if mode == "region":
        if not shutil.which("slurp"):
            die("slurp is not installed")
        r = subprocess.run(["slurp"], capture_output=True, text=True)
        if r.returncode != 0:
            return 1        # cancelled
        geo = r.stdout.strip()
    elif mode == "window" and (wm := wm_backend()):
        try:
            geo = wm.focused_window_geometry()
        except WMError as e:
            die(str(e))
    elif mode == "window":
        try:
            win = json.loads(run_out(["hyprctl", "activewindow", "-j"]) or "{}")
            geo = f"{win['at'][0]},{win['at'][1]} {win['size'][0]}x{win['size'][1]}"
        except (json.JSONDecodeError, KeyError, IndexError):
            die("no focused window")
    elif compositor() == "hyprland":
        try:
            mon = next(m for m in json.loads(run_out(["hyprctl", "monitors", "-j"]) or "[]") if m.get("focused"))
            cmd += ["-o", mon["name"]]
        except (StopIteration, json.JSONDecodeError, KeyError):
            pass
    if mode == "screen" and wm_backend() and (output := focused_output()):
        cmd += ["-o", output]
    if geo:
        cmd += ["-g", geo]
    path = Path(os.path.expanduser(time.strftime(s["path"])))
    if not s["saveToDisk"]:
        path = RUN_DIR / "flamenco-screenshot.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    if subprocess.run(cmd + [str(path)]).returncode != 0:
        return 1
    if shutil.which("wl-copy"):
        with open(path, "rb") as f:
            subprocess.Popen(["wl-copy", "-t", "image/png"], stdin=f, start_new_session=True)
    if shutil.which("notify-send"):
        subprocess.Popen(["notify-send", "-a", "Screenshot", "-i", str(path), "Screenshot taken",
                          "Copied to the clipboard" + (f" and saved to {path}" if s["saveToDisk"] else "")])
    return 0


# tesseract's names for the languages people are likely to have it for
OCR_LANGS = {"ar": "ara", "cs": "ces", "da": "dan", "de": "deu", "el": "ell", "en": "eng", "es": "spa", "fi": "fin", "fr": "fra",
             "he": "heb", "hu": "hun", "it": "ita", "ja": "jpn", "ko": "kor", "nb": "nor", "nl": "nld", "pl": "pol", "pt": "por",
             "ro": "ron", "ru": "rus", "sv": "swe", "tr": "tur", "uk": "ukr", "zh": "chi_sim"}


def screenshot_text() -> int:
    """Read the words in an area of the screen: copied to the clipboard (and printed)."""
    def say(title, body=""):
        if shutil.which("notify-send"):
            subprocess.Popen(["notify-send", "-a", "Screenshot", "-i", "edit-copy", title, body])
    missing = [p for p in ("grim", "slurp", "tesseract", "wl-copy") if not shutil.which(p)]
    if missing:
        say("Can't read text yet", "Install " + ", ".join(missing).replace("wl-copy", "wl-clipboard"))
        die("copying text needs " + ", ".join(missing))
    area = subprocess.run(["slurp"], capture_output=True, text=True)
    if area.returncode != 0:
        return 1                    # cancelled
    # twice the size: screen text is small for tesseract
    shot = subprocess.run(["grim", "-s", "2", "-g", area.stdout.strip(), "-t", "png", "-"], capture_output=True)
    if shot.returncode != 0:
        say("Couldn't capture that area")
        return 1
    have = run_out(["tesseract", "--list-langs"]).split("\n")[1:]
    want = [OCR_LANGS.get((os.environ.get("LC_ALL") or os.environ.get("LC_MESSAGES") or os.environ.get("LANG") or "en")[:2], "eng"), "eng"]
    langs = [x for i, x in enumerate(want) if x in have and x not in want[:i]] or [x for x in have if x and x != "osd"][:1]
    if not langs:
        say("Can't read text yet", "Install a language for tesseract, like tesseract-data-eng")
        die("tesseract has no languages installed (tesseract-data-eng)")
    text = ""
    for layout in ("3", "6"):       # a page of text, else one block (a short line)
        r = subprocess.run(["tesseract", "stdin", "stdout", "-l", "+".join(langs), "--psm", layout], input=shot.stdout, capture_output=True)
        text = r.stdout.decode(errors="replace").replace("\f", "").strip()
        if text:
            break
    if not text:
        say("No text found there")
        return 1
    subprocess.run(["wl-copy"], input=text.encode())
    print(text)
    say("Text copied", text if len(text) <= 200 else text[:200] + "…")
    return 0


def cmd_screenshot(args: list[str]) -> int:
    import time
    mode = args[0] if args and not args[0].startswith("-") else "region"
    if mode == "text":
        return screenshot_text()
    if mode not in ("region", "screen", "window"):
        die("usage: flamenco screenshot [region|screen|window|text] [--delay N] [--no-save] [--pointer|--no-pointer]")
    s = shot_settings()
    if "--delay" in args and args.index("--delay") + 1 < len(args):
        s["delay"] = max(0, min(30, int(args[args.index("--delay") + 1])))
    if "--no-save" in args:
        s["saveToDisk"] = False
    if "--pointer" in args or "--no-pointer" in args:
        s["showPointer"] = "--pointer" in args
    if s["delay"]:
        time.sleep(s["delay"])
    if compositor() != "niri":
        return hypr_screenshot(mode, s)
    b = lambda v: "true" if v else "false"
    action = {"region": "screenshot", "screen": "screenshot-screen", "window": "screenshot-window"}[mode]
    flags = {"region": ["--show-pointer", b(s["showPointer"])],
             "screen": ["--show-pointer", b(s["showPointer"]), "--write-to-disk", b(s["saveToDisk"])],
             "window": ["--write-to-disk", b(s["saveToDisk"])]}[mode]
    r = subprocess.run(["niri", "msg", "action", action, *flags], capture_output=True, text=True)
    if r.returncode != 0:
        # older niri without these flags
        r = subprocess.run(["niri", "msg", "action", action])
    return r.returncode


PANELS = {"launcher": "launcher", "control": "control", "notifications": "notifications",
          "calendar": "calendar", "wallpapers": "wallpapers", "power": "power", "widgets": "widgets",
          "assistant": "assistant", "notepad": "notepad", "clipboard": "clipboard", "activities": "activities"}


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]
    # the shell's own allocator setting, not for what gets started from here
    if os.environ.get("MALLOC_CONF") == SHELL_MALLOC:
        del os.environ["MALLOC_CONF"]

    if cmd in ("-v", "--version", "version"):
        print(f"flamenco {VERSION}")
        return 0
    if cmd == "run":
        return cmd_run(rest)
    if cmd == "xwayland-dpi":
        return cmd_xwayland_dpi(rest)
    if cmd == "kill":
        return cmd_kill()
    if cmd == "restart":
        cmd_kill()
        return cmd_run([*rest, "--no-intro"])
    if cmd == "ipc":
        if len(rest) < 2:
            die("usage: flamenco ipc TARGET FUNCTION [ARGS...]")
        return ipc(*rest)
    if cmd == "power" and rest and rest[0] in ("logind", "profiles"):
        return cmd_power(rest)          # `flamenco power` alone still opens the power menu
    if cmd == "calendar" and rest[:1] == ["events"]:
        return cmd_calendar(rest)
    if cmd == "bar":
        sub = rest[0] if rest else "toggle"
        if sub == "mode" and len(rest) > 1 and rest[1] in ("never", "auto", "windows"):
            return ipc("bar", "mode", rest[1])
        if sub not in ("toggle", "show", "hide"):
            die("usage: flamenco bar toggle|show|hide | mode never|auto|windows")
        return ipc("bar", sub)
    if cmd == "switcher":
        return ipc("switcher", rest[0] if rest and rest[0] in ("next", "prev", "go", "cancel") else "next")
    if cmd in PANELS:
        return ipc(PANELS[cmd], *(rest or ["toggle"]))
    if cmd == "setup":
        ensure_running()
        return ipc("setup", "open")
    if cmd == "settings":
        # launched from a desktop entry: start the shell first if needed
        ensure_running()
        return ipc("settings", "open", rest[0] if rest else "")
    if cmd == "lock":
        return ipc("lock", "lock")
    if cmd in ("volume", "brightness"):
        if not rest:
            die(f"usage: flamenco {cmd} up|down|set N" + ("|mute|mic-mute" if cmd == "volume" else ""))
        if cmd == "brightness" and rest[0] == "kbd":
            # keyboard backlight: up|down|set N|toggle, no argument prints it
            sub = rest[1] if len(rest) > 1 else "get"
            if sub not in ("up", "down", "set", "toggle", "get"):
                die("usage: flamenco brightness kbd up|down|set N|toggle")
            return ipc("brightness", "kbd" + sub.capitalize(), *rest[2:])
        action = {"mic-mute": "micMute"}.get(rest[0], rest[0])
        return ipc(cmd, action, *rest[1:])
    if cmd == "media":
        return ipc("media", rest[0] if rest else "toggle")
    if cmd == "wallpaper":
        # --screen NAME: just that screen (turns on per-screen wallpapers in Settings to take effect)
        screen = ""
        if "--screen" in rest:
            i = rest.index("--screen")
            screen = rest[i + 1] if i + 1 < len(rest) else ""
            rest = rest[:i] + rest[i + 2:]
        if not rest:
            return ipc("wallpaper", "getFor", screen) if screen else ipc("wallpaper", "get")
        if rest[0] == "set" and len(rest) > 1:
            path = str(Path(rest[1]).expanduser().resolve())
            return ipc("wallpaper", "setFor", screen, path) if screen else ipc("wallpaper", "set", path)
        return ipc("wallpaper", rest[0])
    if cmd == "theme":
        if not rest:
            die("usage: flamenco theme PALETTE | dark | light | toggle | list | apply-apps")
        a = rest[0]
        if a in ("dark", "light"):
            return ipc("theme", "mode", a)
        if a == "toggle":
            return ipc("theme", "toggleMode")
        if a == "list":
            return ipc("theme", "list")
        if a == "apply-apps":
            return ipc("theme", "applyApps")
        return ipc("theme", "palette", a)
    if cmd == "apps-theme":
        return cmd_apps_theme(rest)
    if cmd == "hypr-dispatch":
        return cmd_hypr_dispatch(rest)
    if cmd == "hyprland-config":
        return cmd_hyprland_config(rest)
    if cmd == "wm":
        return cmd_wm(rest)
    if cmd.endswith("-config") and cmd.removesuffix("-config") in WMS:
        return cmd_wm_config(cmd.removesuffix("-config"), rest)
    if cmd == "keyring":
        return cmd_keyring(rest)
    if cmd == "firewall":
        return cmd_firewall(rest)
    if cmd == "fonts":
        return cmd_fonts(rest)
    if cmd == "background-apps" and rest:
        return cmd_background_apps(rest)
    if cmd == "sound":
        return cmd_sound(rest)
    if cmd == "portals":
        return cmd_portals(rest)
    if cmd == "pick":
        return cmd_pick(rest)
    if cmd == "greeter":
        return cmd_greeter(rest)
    if cmd == "fingerprint":
        return cmd_fingerprint(rest)
    if cmd == "net":
        return cmd_net(rest)
    if cmd == "ai":
        return cmd_ai(rest)
    if cmd == "settings-index":
        return cmd_settings_index(rest)
    if cmd == "antivirus":
        return cmd_antivirus(rest)
    if cmd == "privacy":
        return cmd_privacy(rest)
    if cmd == "super-watch":
        return cmd_super_watch(rest)
    if cmd == "record":
        return cmd_record(rest)
    if cmd == "ddc":
        return cmd_ddc(rest)
    if cmd == "keys":
        return cmd_keys(rest)
    if cmd == "wallhaven":
        return cmd_wallhaven(rest)
    if cmd == "live":
        return cmd_live(rest)
    if cmd == "get":
        return cmd_get(rest)
    if cmd == "devices":
        return cmd_devices(rest)
    if cmd == "bluetooth":
        return cmd_bluetooth(rest)
    if cmd == "lockkeys":
        return cmd_lockkeys(rest)
    if cmd == "files":
        return cmd_files(rest)
    if cmd == "region":
        return cmd_region(rest)
    if cmd in ("open-url", "open-with", "browser-picker"):
        return cmd_browser(rest, cmd)
    if cmd == "qr":
        return cmd_qr(rest)
    if cmd == "procs":
        return cmd_procs(rest)
    if cmd == "mux":
        return cmd_mux(rest)
    if cmd == "users":
        return cmd_users(rest)
    if cmd == "accounts":
        return cmd_accounts(rest)
    if cmd == "datetime":
        return cmd_datetime(rest)
    if cmd == "icons":
        return cmd_icons(rest)
    if cmd == "updates":
        return cmd_updates(rest)
    if cmd == "emoji":
        return cmd_emoji(rest)
    if cmd == "pick-color":
        return cmd_pick_color(rest)
    if cmd == "remote-play":
        return cmd_remote_play(rest)
    if cmd == "game":
        return cmd_game(rest)
    if cmd == "controllers":
        return cmd_controllers(rest)
    if cmd == "pointer":
        return cmd_pointer(rest)
    if cmd == "flatpak":
        return cmd_flatpak(rest)
    if cmd == "about":
        return cmd_about(rest)
    if cmd == "app-menu":
        return cmd_app_menu(rest)
    if cmd == "autostart":
        return cmd_autostart(rest)
    if cmd == "defaults":
        return cmd_defaults(rest)
    if cmd == "terminal":
        return cmd_terminal(rest)
    if cmd == "plymouth":
        return cmd_plymouth(rest)
    if cmd == "compositor":
        return cmd_compositor(rest)
    if cmd == "screenshot":
        return cmd_screenshot(rest)
    if cmd == "keyboard":
        return cmd_keyboard(rest)
    if cmd == "launch":
        return cmd_launch(rest)
    if cmd == "printers":
        return cmd_printers(rest)
    if cmd == "display":
        return cmd_display(rest)
    if cmd == "list-themes":
        return cmd_list_themes(rest)
    if cmd == "doctor":
        return cmd_doctor(rest)
    if cmd == "biri":
        return cmd_biri(rest)
    if cmd == "niri-config":
        if NIRI_CONFIG == BIRI_CONFIG:
            die("Use flamenco biri for this profile")
        return cmd_niri_config(rest)
    if cmd == "logs":
        return cmd_logs(rest)
    die(f"unknown command '{cmd}' (see `flamenco --help`)")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
