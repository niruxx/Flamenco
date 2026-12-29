pragma Singleton

import QtQuick
import Quickshell
import Quickshell.Io

Singleton {
    id: root

    readonly property string home: Quickshell.env("HOME") || ""
    readonly property string user: Quickshell.env("USER") || "user"
    readonly property string configDir: (Quickshell.env("XDG_CONFIG_HOME") || home + "/.config") + "/flamenco"
    readonly property string cacheDir: (Quickshell.env("XDG_CACHE_HOME") || home + "/.cache") + "/flamenco"
    // runtime files: the session's private folder; without one, a private folder of ours
    // (the CLI makes it 0700), never a guessable name in the shared /tmp
    readonly property string runDir: Quickshell.env("XDG_RUNTIME_DIR") || cacheDir + "/run"
    readonly property string stateDir: (Quickshell.env("XDG_STATE_HOME") || home + "/.local/state") + "/flamenco"

    // Path to the `flamenco` CLI, exported by `flamenco run`.
    readonly property string bin: Quickshell.env("FLAMENCO_BIN") || "flamenco"

    // Keep the shell and its layer surfaces on the host. Only new GUI
    // launches inherit the shared compositor's client environment.
    property var remotePlay: ({})
    readonly property bool remoteActive: remotePlay.active === true
    function refreshRemotePlay() { remoteFile.reload(); }
    FileView {
        id: remoteFile
        path: root.runDir + "/flamenco-remote-play.json"
        printErrors: false
        watchChanges: true
        onFileChanged: reload()
        onLoaded: {
            try { root.remotePlay = JSON.parse(text()); }
            catch (e) { root.remotePlay = {}; }
        }
        onLoadFailed: root.remotePlay = {}
    }
    function sessionCommand(argv) {
        if (!remoteActive)
            return argv;
        const env = remotePlay.env;
        return ["env", "--"].concat(Object.keys(env).map(k => k + "=" + env[k]), Array.from(argv));
    }
    // start a program of the user's: `flamenco run` tunes the shell's memory allocator
    // through the environment, which isn't meant for anything else
    readonly property bool ownMalloc: Quickshell.env("MALLOC_CONF") === "narenas:4"
    function start(argv, folder) {
        const context = { command: Array.from(argv) };
        if (ownMalloc)
            context.environment = { MALLOC_CONF: null };
        if (folder)
            context.workingDirectory = folder;
        Quickshell.execDetached(context);
    }
    function openUrl(url) {
        if (remoteActive)
            Quickshell.execDetached(sessionCommand(["xdg-open", String(url)]));
        else
            Qt.openUrlExternally(url);
    }

    function expand(path) {
        if (!path)
            return "";
        return String(path).replace(/^~(?=\/|$)/, home);
    }

    // Turn a path typed by a person into an absolute path: ~, $HOME, relative
    // to home, stray whitespace and trailing slashes.
    function normalize(path) {
        let p = String(path ?? "").trim();
        if (p.startsWith("file://"))
            p = decodeURIComponent(p.slice(7));
        if (!p)
            return "";
        p = p.replace(/^\$HOME(?=\/|$)/, home).replace(/^~(?=\/|$)/, home);
        if (!p.startsWith("/"))
            p = home + "/" + p;
        p = p.replace(/\/{2,}/g, "/");
        return p.length > 1 ? p.replace(/\/+$/, "") : p;
    }

    // Live wallpapers: videos play on the desktop (Background's LiveVideo), GIFs
    // animate. A video's still (its "poster", one frame, made by Wallpapers with
    // ffmpeg) stands in for it everywhere a picture is needed: thumbnails, the
    // transitions, the lock screen and colors from wallpaper.
    readonly property var videoExts: ["mp4", "webm", "mkv", "mov", "m4v", "avi"]
    function ext(path) {
        const m = String(path ?? "").toLowerCase().match(/\.([a-z0-9]+)$/);
        return m ? m[1] : "";
    }
    function isVideo(path) {
        return videoExts.includes(ext(path));
    }
    function isAnimated(path) {
        return isVideo(path) || ext(path) === "gif";
    }
    // where a video's poster goes (`flamenco` computes the same name: md5 of the path)
    function poster(path) {
        return cacheDir + "/live/" + Qt.md5(expand(path)) + ".jpg";
    }

    // Quickshell also hands out icon provider URLs for names absent from
    // the theme. Decode the name for a checked lookup, never as a file path.
    function themeIconName(url) {
        const match = String(url).match(/^image:\/\/icon\/([^?#]+)/);
        if (!match)
            return "";
        try {
            const name = decodeURIComponent(match[1]);
            return /[\/\\:\x00]/.test(name) ? "" : name;
        } catch (e) {
            return "";
        }
    }

    function checkedIconUrl(url) {
        const src = String(url || "");
        if (!src.startsWith("image://icon/"))
            return src;
        const name = themeIconName(src);
        return name && Quickshell.iconPath(name, true) ? src : "";
    }

    // file:// URL for a path. Each segment is percent-encoded, so names with
    // spaces, #, % or ? still load.
    function toUrl(path) {
        if (!path)
            return "";
        const s = String(path);
        if (s.startsWith("file://") || s.startsWith("image://") || s.startsWith("qrc:"))
            return s;
        return "file://" + expand(s).split("/").map(encodeURIComponent).join("/");
    }

    // Command line that runs `args` in the user's terminal. Terminals disagree
    // on how to pass a command (kitty/foot take it directly, wezterm wants
    // `start --`, gnome-terminal `--`, most others `-e`).
    function term(args) {
        const t = (Settings.data.general.terminal || "kitty").trim().split(/\s+/);
        const name = t[0].split("/").pop();
        const terminal = sessionCommand(t);
        if (!args || args.length === 0)
            return terminal;
        if (name === "kitty" || name === "foot")
            return terminal.concat(args);
        if (name === "wezterm")
            return terminal.concat(["start", "--"], args);
        if (name === "gnome-terminal" || name === "kgx" || name === "ptyxis")
            return terminal.concat(["--"], args);
        return terminal.concat(["-e"], args);
    }

    // Run a shell command in a terminal and keep the window open afterwards,
    // e.g. for sudo prompts.
    function termHold(shellCommand) {
        return term(["sh", "-c", shellCommand + "; echo; printf 'Press Enter to close'; read _"]);
    }

    // Quote a string for sh -c: wrap in single quotes, escaping embedded ones.
    function shellQuote(str) {
        return "'" + String(str).split("'").join("'\\''") + "'";
    }

    function fileName(path) {
        return String(path).split("/").pop();
    }
}
