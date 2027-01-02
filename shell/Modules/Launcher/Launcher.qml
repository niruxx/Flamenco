import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Services
import qs.Widgets

// App launcher. Prefixes:  =  calculator   >  run command   ;  clipboard (cliphist)
//                          :  emoji        #  colors (and the screen color picker)   /  files
// Searching apps also finds open windows, Flamenco's settings, session actions (lock,
// log out…) and offers a web search (Settings → Launcher). Alt+P pins
// the app under the cursor; pinned apps come first. The grid view shows apps by category until you type.
Variants {
    id: launchers
    property var dockWindows: []
    model: Panels.screensFor("launcher")

    OverlayPanel {
        id: panel
        name: "launcher"
        placement: lc.placement || "bottom"
        // the start menu: a card of its own, search on top, the session below
        readonly property bool startMenu: lc.startMenu
        readonly property bool searchTop: topLeftDrawer || startMenu
        bottomDrawer: !startMenu && (placement === "bottom" || placement === "bottom-left")

        // Fractional scaling can round the frame and drawer onto different pixels.
        margins.bottom: bottomDrawer && Theme.barPos !== "bottom" && Theme.barBg.a === 1
            ? -Math.min(2, Theme.frameInset) : 0

        topLeftDrawer: !startMenu && placement === "top-left" && Settings.data.dock.enabled && Settings.data.dock.style === "unity"
        drawerColor: Theme.alpha(Theme.unitySurface, Theme.panelOp)

        // A fixed Unity dock reserves its own column beside the drawer.
        // Only coordinate windows on the same output and edge. Keep keyboard
        // focus while waiting so typing immediately after Super still works.
        readonly property var sharedDock: launchers.dockWindows.find(w =>
            w.modelData === modelData && w.hasItems &&
            !(topLeftDrawer && w.unity && w.edge === "left" && !w.cfg.autoHide) &&
            (w.edge === card.edge || place.endsWith("-" + w.edge))) ?? null
        entranceReady: !sharedDock || sharedDock.withdrawn
        Binding {
            target: panel.sharedDock
            property: "launcherBusy"
            value: panel.shouldShow || panel.progress > 0
            when: !!panel.sharedDock
        }

        // Require a fresh approach to the edge. Opening from the dock itself
        // leaves the pointer there and must not immediately undo the click.
        HoverHandler {
            parent: panel.contentItem
            enabled: !!panel.sharedDock && panel.shouldShow && panel.progress >= 1
            property bool armed: false
            onEnabledChanged: armed = false
            onPointChanged: {
                const d = panel.sharedDock;
                if (!enabled || !d || !hovered || folderDrag.moving)
                    return;
                const pos = point.position;
                const distance = d.atTop ? pos.y : d.edge === "bottom" ? panel.height - pos.y
                    : d.edge === "right" ? panel.width - pos.x : pos.x;
                if (distance > d.revealStrip + 8)
                    armed = true;
                else if (armed && distance <= d.revealStrip) {
                    d.requestReveal();
                    Panels.close();
                }
            }
        }
        cardPadding: Theme.sp5
        readonly property color insetColor: topLeftDrawer ? Theme.alpha(Theme.text, 0.065) : Theme.surfaceHigh
        readonly property int labelSize: Theme.fsMd
        hAlign: "center"
        exclusiveKeyboard: true
        cardWidth: placement === "bottom-left"
            ? Math.min(Math.round(lc.width * Theme.scale), Math.max(0, width - 2 * card.inset))
            : Math.round(lc.width * Theme.scale)

        property string query: ""
        readonly property var lc: Settings.data.launcher
        property string tab: "all"
        readonly property var tabs: [
            {value: "all", icon: "search", label: I18n.tr("All")},
            {value: "apps", icon: "apps", label: I18n.tr("Apps")},
            {value: "files", icon: "folder_open", label: I18n.tr("Files")}
        ].filter(t => t.value !== "files" || lc.files)
        function switchTab(value) {
            actionApp = null;
            folderId = "";
            tab = value;
            resetGrid();
            field.focusInput();
        }
        readonly property string mode: tab !== "all" ? tab : query.startsWith("=") && lc.calculator ? "calc" : query.startsWith(">") ? "run" : query.startsWith(";") && lc.clipboard ? "clip"
            : query.startsWith(":") && lc.emoji ? "emoji" : query.startsWith("#") && lc.colors ? "color" : query.startsWith("/") && (lc.files ?? true) ? "files" : query.startsWith("@") ? "mux"
            : "apps"
        property var emojis: []                // [[glyph, name], …] from `flamenco emoji`
        readonly property string term: tab !== "all" || mode === "apps" ? query : query.slice(1).trim()
        onTermChanged: {
            if (mode === "files") {
                files = [];
                fileTimer.restart();
            }
        }
        property var clips: []
        property var files: []
        property var mux: ({ sessions: [], tools: [] })
        property string category: "all"
        property string folderId: ""
        readonly property var folder: lc.folders.find(f => f.id === folderId) ?? null
        readonly property bool pinnedOnly: category === "pinned"
        readonly property bool browsing: mode === "apps" && !query && !actionApp
        function openFolder(id) {
            folderId = id;
            resetGrid();
            field.focusInput();
        }
        function resetGrid() {
            list.currentIndex = list.count ? 0 : -1;
            list.positionViewAtBeginning();
            gridWheel.halt();
            appGrid.currentIndex = appGrid.count ? 0 : -1;
            appGrid.positionViewAtBeginning();
        }
        // Ignore hover caused by the drawer moving under a stationary pointer.
        function pointerMoved(area, mouse) {
            const pos = area.mapToItem(panel.contentItem, mouse.x, mouse.y);
            // QML point references follow property writes, so compare before updating.
            const moved = lastPointer.x >= 0 && (Math.abs(pos.x - lastPointer.x) >= 1
                || Math.abs(pos.y - lastPointer.y) >= 1);
            lastPointer = pos;
            return area.containsMouse && moved;
        }
        readonly property bool grid: (lc.view || "list") === "grid" && browsing
        readonly property var pinned: lc.pinned || []

        // Settings → Launcher → Web search engine
        readonly property string webUrl: ({ duckduckgo: "https://duckduckgo.com/?q=%s", google: "https://www.google.com/search?q=%s",
                bing: "https://www.bing.com/search?q=%s", brave: "https://search.brave.com/search?q=%s",
                startpage: "https://www.startpage.com/do/search?q=%s", ecosia: "https://www.ecosia.org/search?q=%s" })[lc.webEngine || "duckduckgo"]
            ?? (/^https:\/\/.*%s/.test(lc.webEngine || "") ? lc.webEngine : "https://duckduckgo.com/?q=%s")
        readonly property var sessionActions: [
            { id: "lock", title: I18n.tr("Lock the screen"), keys: ["lock"], icon: "lock" },
            { id: "text", title: I18n.tr("Copy text from the screen"), keys: ["copy text", "text", "ocr"], icon: "text_select_start" },
            { id: "tasks", title: I18n.tr("Task manager"), keys: ["task manager", "processes", "kill"], icon: "monitoring" },
            { id: "suspend", title: I18n.tr("Suspend"), keys: ["suspend", "sleep"], icon: "bedtime" },
            { id: "hibernate", title: I18n.tr("Hibernate"), keys: ["hibernate"], icon: "sleep" },
            { id: "logout", title: I18n.tr("Log out"), keys: ["log out", "logout", "sign out"], icon: "logout" },
            { id: "reboot", title: I18n.tr("Restart"), keys: ["restart", "reboot"], icon: "restart_alt" },
            { id: "shutdown", title: I18n.tr("Shut down"), keys: ["shut down", "shutdown", "power off", "poweroff"], icon: "power_settings_new" }
        ]
        // the app grid's categories (freedesktop's main ones, folded together)
        readonly property var categories: [
            { id: "all", label: I18n.tr("All"), cats: [] }, { id: "internet", label: I18n.tr("Internet"), cats: ["Network", "WebBrowser", "Email", "Chat"] },
            { id: "office", label: I18n.tr("Office"), cats: ["Office"] }, { id: "media", label: I18n.tr("Media"), cats: ["AudioVideo", "Audio", "Video"] },
            { id: "graphics", label: I18n.tr("Graphics"), cats: ["Graphics"] }, { id: "dev", label: I18n.tr("Development"), cats: ["Development"] },
            { id: "games", label: I18n.tr("Games"), cats: ["Game"] }, { id: "system", label: I18n.tr("System"), cats: ["System", "Settings"] },
            { id: "utility", label: I18n.tr("Utilities"), cats: ["Utility", "Accessories"] }, { id: "learn", label: I18n.tr("Learning"), cats: ["Education", "Science"] }
        ]
        function inCategory(e, id) {
            const c = categories.find(x => x.id === id);
            if (!c || id === "all")
                return true;
            const mine = e.categories ?? [];
            return c.cats.some(x => mine.includes(x));
        }
        readonly property var gridApps: {
            if (!browsing) return [];
            const order = lc.sortOrder;
            const frequent = order === "usage" || (order === "default" && grid);
            const all = frequent ? Apps.search("") : Apps.all.slice();
            if (order === "desc") all.reverse();
            const pins = pinned.map(id => all.find(e => e.id === id)).filter(Boolean);
            const ordered = order === "default" ? pins.concat(all.filter(e => !pinned.includes(e.id))) : all;
            if (folder) return ordered.filter(e => folder.apps.includes(e.id));
            if (pinnedOnly) return order === "default" ? pins : ordered.filter(e => pinned.includes(e.id));
            if (category !== "all") return ordered.filter(e => inCategory(e, category));
            const grouped = new Set();
            const byId = new Map(all.map(e => [e.id, e]));
            const groups = lc.folders.map(f => {
                const entries = f.apps.map(id => byId.get(id)).filter(Boolean);
                entries.forEach(e => grouped.add(e.id));
                return {isFolder: true, id: f.id, name: f.name, entries};
            }).filter(f => f.entries.length);
            if (order === "asc" || order === "desc")
                groups.sort((a,b) => a.name.localeCompare(b.name) * (order === "asc" ? 1 : -1));
            return groups.concat(ordered.filter(e => !grouped.has(e.id)));
        }
        function togglePin(e) {
            if (!e || e.isFolder)
                return;
            lc.pinned = pinned.includes(e.id) ? pinned.filter(x => x !== e.id) : [e.id].concat(pinned);
        }
        function appItem(e) {
            if (e.isFolder)
                return {kind: "folder", entry: e, title: e.name, subtitle: String(e.entries.length), icon: "folder"};
            return { kind: "app", entry: e, title: e.name, subtitle: e.genericName || e.comment || "", icon: e.icon, pinned: pinned.includes(e.id) };
        }

        property var actionApp: null
        property int returnIndex: 0
        property point lastPointer: Qt.point(-1, -1)
        function showActions(entry) {
            returnIndex = list.currentIndex;
            actionApp = entry;
            list.currentIndex = 0;
            field.focusInput();
        }
        function backToApps() {
            actionApp = null;
            list.currentIndex = Math.min(returnIndex, list.count - 1);
        }
        readonly property var results: {
            if (actionApp)
                return [{kind: "back", title: actionApp.name, icon: "arrow_back"}].concat(
                    Array.from(actionApp.actions, action => ({kind: "desktopAction", title: action.name,
                        action, icon: action.icon || actionApp.icon})));
            if (mode === "calc") {
                const r = calc(term);
                return r === null ? [] : [{ kind: "calc", title: String(r), subtitle: I18n.tr("Enter to copy · ") + term, icon: "calculate" }];
            }
            if (mode === "run")
                return term ? [{ kind: "run", title: term, subtitle: I18n.tr("Run in shell"), icon: "terminal" }, { kind: "runterm", title: term, subtitle: I18n.tr("Run in ") + Settings.data.general.terminal, icon: "terminal" }] : [];
            if (mode === "emoji") {
                const words = term.toLowerCase().split(/\s+/).filter(Boolean);
                const hits = words.length ? emojis.filter(e => words.every(w => e[1].includes(w)))
                    : (lc.recentEmoji || []).map(g => emojis.find(e => e[0] === g)).filter(Boolean).concat(emojis.filter(e => !(lc.recentEmoji || []).includes(e[0])));
                return hits.slice(0, 80).map(e => ({ kind: "emoji", glyph: e[0], title: e[1].charAt(0).toUpperCase() + e[1].slice(1), subtitle: I18n.tr("Enter to copy"), icon: "" }));
            }
            if (mode === "color") {
                const out = [{ kind: "pickcolor", title: I18n.tr("Pick a color on screen"), subtitle: I18n.tr("Copies its hex code"), icon: "colorize" }];
                const c = parseColor(term);
                if (c) {
                    const hex = "#" + [c.r, c.g, c.b].map(v => v.toString(16).padStart(2, "0")).join("");
                    const hsl = toHsl(c);
                    for (const t of [hex, "rgb(" + c.r + ", " + c.g + ", " + c.b + ")", "hsl(" + hsl.h + ", " + hsl.s + "%, " + hsl.l + "%)"])
                        out.push({ kind: "copy", title: t, subtitle: I18n.tr("Enter to copy"), icon: "palette", swatch: hex });
                }
                return out;
            }
            if (mode === "clip") {
                const q = term.toLowerCase();
                return clips.filter(c => c.toLowerCase().includes(q)).slice(0, 50).map(c => ({ kind: "clip", line: c, title: c.split("\t").slice(1).join(" ").trim(), subtitle: I18n.tr("Clipboard"), icon: "content_paste" }));
            }
            if (mode === "files") {
                if (!term)
                    return [{ kind: "hint", title: I18n.tr("Search your files"), subtitle: tab === "files" ? I18n.tr("Type a file name") : I18n.tr("Type a name after /"), icon: "folder_open" }];
                return files.map(f => ({ kind: "file", path: f.path, title: f.name, subtitle: f.dir, icon: f.folder ? "folder" : "description" }));
            }
            if (mode === "mux") {
                const q = term.toLowerCase();
                const out = mux.sessions.filter(m => m.name.toLowerCase().includes(q))
                    .map(m => ({ kind: "mux", tool: m.tool, name: m.name, title: m.name, subtitle: m.tool + (m.detail ? " · " + m.detail : ""), icon: "terminal" }));
                for (const t of mux.tools)
                    out.push({ kind: "mux", tool: t, name: term, fresh: true, title: I18n.tr("New %1 session").arg(t) + (term ? " “" + term + "”" : ""), subtitle: I18n.tr("In ") + (Settings.data.general.terminal || "kitty"), icon: "add" });
                return out.length ? out : [{ kind: "hint", title: I18n.tr("No tmux or zellij"), subtitle: I18n.tr("Install one to keep terminal sessions running"), icon: "terminal" }];
            }
            if (term === "")
                return grid ? [] : gridApps.map(e => appItem(e));
            if (tab === "apps")
                return Apps.search(term).slice(0, 40).map(e => appItem(e));
            // The search hint also accepts arithmetic without an explicit "=" prefix.
            if (lc.calculator && /[0-9)]\s*[-+*/%^]/.test(term)) {
                const value = calc(term);
                if (value !== null)
                    return [{kind: "calc", title: String(value), subtitle: I18n.tr("Enter to copy · ") + term, icon: "calculate"}];
            }
            if (/^qr\s+\S/i.test(term))
                return [{ kind: "qr", title: I18n.tr("QR code of “") + term.slice(3).trim() + "”", subtitle: I18n.tr("Shows it, to scan with a phone"), icon: "qr_code_2" }];
            const q = term.toLowerCase();
            const out = Apps.search(term).slice(0, 40).map(e => appItem(e));
            // open windows
            if (lc.searchWindows ?? true)
                for (const w of Niri.windows.filter(w => String(w.title).toLowerCase().includes(q) || String(w.app_id).toLowerCase().includes(q)).slice(0, 6)) {
                    const app = Apps.lookup(w.app_id);
                    out.push({ kind: "window", win: w, title: w.title || w.app_id, subtitle: I18n.tr("Open window · ") + (app?.name ?? w.app_id), icon: app?.icon ?? w.app_id });
                }
            // lock, log out, restart…
            if ((lc.searchSession ?? true) && q.length >= 2)
                for (const a of sessionActions.filter(a => a.keys.some(k => k.startsWith(q))))
                    out.push({ kind: "session", action: a.id, title: a.title, subtitle: ["logout", "reboot", "shutdown"].includes(a.id) ? I18n.tr("Opens the power menu to confirm") : I18n.tr("Session"), icon: a.icon });
            // Flamenco's settings
            if (searchingSettings && q.length >= 2) {
                const words = q.split(/\s+/);
                const hits = SettingsIndex.entries.filter(e => words.every(w => (e.title + " " + e.label + " " + e.group).toLowerCase().includes(w)))
                    .sort((a, b) => (a.title.toLowerCase().startsWith(q) ? 0 : 1) - (b.title.toLowerCase().startsWith(q) ? 0 : 1) || (a.kind === "page" ? -1 : 0) - (b.kind === "page" ? -1 : 0));
                for (const e of hits.slice(0, 4))
                    out.push({ kind: "setting", entry: e, title: e.title, subtitle: I18n.tr("Settings · ") + e.label + (e.group && e.group !== e.title ? " › " + e.group : ""), icon: e.icon || "settings" });
            }
            if (lc.webSearch ?? true)
                out.push({ kind: "web", title: I18n.tr("Search the web for “") + term + "”", subtitle: (lc.webEngine || "duckduckgo").replace(/^https?:\/\/([^/]+).*/, "$1"), icon: "travel_explore" });
            return out;
        }

        // "#abc", "abc", "#aabbcc", "aabbcc(ff)"
        function parseColor(t) {
            const h = t.replace(/^#/, "").trim();
            if (!/^([0-9a-f]{3}|[0-9a-f]{6}|[0-9a-f]{8})$/i.test(h))
                return null;
            const full = h.length === 3 ? h.split("").map(x => x + x).join("") : h.slice(0, 6);
            return { r: parseInt(full.slice(0, 2), 16), g: parseInt(full.slice(2, 4), 16), b: parseInt(full.slice(4, 6), 16) };
        }
        function toHsl(c) {
            const r = c.r / 255, g = c.g / 255, b = c.b / 255;
            const mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2;
            let h = 0, s = 0;
            if (mx !== mn) {
                const d = mx - mn;
                s = l > 0.5 ? d / (2 - mx - mn) : d / (mx + mn);
                h = mx === r ? (g - b) / d + (g < b ? 6 : 0) : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
                h /= 6;
            }
            return { h: Math.round(h * 360), s: Math.round(s * 100), l: Math.round(l * 100) };
        }

        function calc(expr) {
            if (!expr || !/^[0-9+\-*/().,%^\s]+$/.test(expr))
                return null;
            try {
                const v = Function('"use strict"; return (' + expr.replace(/\^/g, "**").replace(/,/g, ".") + ")")();
                return typeof v === "number" && isFinite(v) ? Math.round(v * 1e10) / 1e10 : null;
            } catch (e) {
                return null;
            }
        }

        function activate(item) {
            if (!item)
                return;
            if (item.kind === "folder") {
                openFolder(item.entry.id);
                return;
            }
            if (item.kind === "back") {
                backToApps();
                return;
            }
            if (item.kind === "desktopAction") {
                Paths.start(Paths.sessionCommand(item.action.command));
            } else if (item.kind === "app")
                Apps.launch(item.entry);
            else if (item.kind === "window")
                Niri.focusWindow(item.win.id);
            else if (item.kind === "mux") {
                const args = item.tool === "tmux" ? (item.fresh ? ["tmux", "new-session"].concat(item.name ? ["-s", item.name] : []) : ["tmux", "attach-session", "-t", item.name])
                    : (item.fresh ? ["zellij"].concat(item.name ? ["--session", item.name] : []) : ["zellij", "attach", item.name]);
                Paths.start(Paths.term(args));
            } else if (item.kind === "qr") {
                Panels.qr = term.slice(3).trim();
            } else if (item.kind === "file")
                Paths.openUrl(item.path);
            else if (item.kind === "web")
                Paths.openUrl(webUrl.replace("%s", encodeURIComponent(term)));
            else if (item.kind === "setting") {
                if (item.entry.kind === "page")
                    Panels.settingsPage = item.entry.page;
                else
                    Panels.findSetting(item.entry.page, item.entry.title);
                Panels.settingsOpen = true;
            } else if (item.kind === "session") {
                // the ones that end the session go through the power menu, to confirm
                if (["logout", "reboot", "shutdown"].includes(item.action)) {
                    Panels.open("power", "");
                    return;
                }
                if (item.action === "tasks")
                    Qt.callLater(Panels.openTasks, "", null);
                else if (item.action === "text")
                    Screenshot.fromSettings("text");
                else if (item.action === "lock")
                    Quickshell.execDetached([Paths.bin, "lock"]);
                else if (item.action === "suspend")
                    Power.suspend();
                else if (item.action === "hibernate")
                    Power.hibernate();
            }
            else if (item.kind === "calc")
                Quickshell.execDetached(["wl-copy", item.title]);
            else if (item.kind === "run")
                Paths.start(Paths.sessionCommand(["sh", "-c", item.title]));
            else if (item.kind === "runterm")
                Paths.start(Paths.termHold(item.title));
            else if (item.kind === "clip")
                Quickshell.execDetached(["sh", "-c", 'printf "%s" "$1" | cliphist decode | wl-copy', "sh", item.line]);
            else if (item.kind === "hint")
                return;
            else if (item.kind === "emoji") {
                Quickshell.execDetached(["wl-copy", item.glyph]);
                lc.recentEmoji = [item.glyph].concat((lc.recentEmoji || []).filter(g => g !== item.glyph)).slice(0, 24);
            } else if (item.kind === "copy")
                Quickshell.execDetached(["wl-copy", item.title]);
            else if (item.kind === "pickcolor")
                // after the launcher has closed, so it isn't what gets picked
                Quickshell.execDetached(["sh", "-c", 'sleep 0.35; exec "$1" pick-color', "sh", Paths.bin]);
            Panels.close();
        }

        onModeChanged: {
            if (mode === "clip")
                clipProc.running = true;
            if (mode === "files")
                fileTimer.restart();
            else {
                fileTimer.stop();
                fileProc.running = false;
                files = [];
            }
            if (mode === "mux" && !muxProc.running)
                muxProc.running = true;
            else if (mode === "emoji" && emojis.length === 0 && !emojiProc.running)
                emojiProc.running = true;
        }
        onOpened: {
            // opened for a mode (e.g. ":" from the emoji shortcut)
            actionApp = null;
            lastPointer = Qt.point(-1, -1);
            query = Panels.launcherQuery;
            field.text = Panels.launcherQuery;
            Panels.launcherQuery = "";
            list.currentIndex = 0;
            list.positionViewAtBeginning();
            category = "all";
            tab = "all";
            folderId = "";
            resetGrid();
            field.focusInput();
        }
        readonly property bool searchingSettings: tab === "all" && mode === "apps" && term.length >= 2 && (lc.searchSettings ?? true)
        onSearchingSettingsChanged: {
            if (searchingSettings)
                SettingsIndex.ensureLoaded();
        }

        Process {
            id: emojiProc
            command: [Paths.bin, "emoji"]
            stdout: StdioCollector {
                onStreamFinished: {
                    try {
                        panel.emojis = JSON.parse(text);
                    } catch (e) {}
                }
            }
        }

        // "/": files, a moment after the typing stops
        Timer {
            id: fileTimer
            interval: 220
            onTriggered: {
                if (panel.mode !== "files" || !panel.term)
                    return;
                if (fileProc.running) {
                    restart();
                    return;
                }
                fileProc.request = panel.term;
                fileProc.command = [Paths.bin, "files", panel.term];
                fileProc.running = true;
            }
        }
        Process {
            id: fileProc
            property string request
            stdout: StdioCollector {
                onStreamFinished: {
                    try {
                        if (panel.mode === "files" && panel.term === fileProc.request)
                            panel.files = JSON.parse(text);
                    } catch (e) {
                        panel.files = [];
                    }
                }
            }
        }
        Process {
            id: muxProc
            command: [Paths.bin, "mux"]
            stdout: StdioCollector {
                onStreamFinished: {
                    try {
                        panel.mux = JSON.parse(text);
                    } catch (e) {}
                }
            }
        }
        Process {
            id: clipProc
            command: ["cliphist", "list"]
            stdout: StdioCollector {
                onStreamFinished: panel.clips = text.split("\n").filter(Boolean)
            }
        }

        FolderEditor {
            id: editor
            parent: panel.card
            config: panel.lc
            onClosed: {
                if (!panel.folder) panel.folderId = "";
                panel.resetGrid();
                field.focusInput();
            }
            Connections {
                target: panel
                function onShouldShowChanged() { if (!panel.shouldShow) editor.close(); }
            }
        }

        AppMenu {
            id: appMenu
            parent: panel.contentItem
            config: panel.lc
            onLaunched: e => panel.activate(panel.appItem(e))
            onRan: a => panel.activate({ kind: "desktopAction", action: a })
            onPinToggled: e => panel.togglePin(e)
            onOrganized: e => editor.edit(e)
            onFolderOpened: id => panel.openFolder(id)
            onClosed: if (!editor.visible && panel.shouldShow) field.focusInput()
            Connections {
                target: panel
                function onShouldShowChanged() { if (!panel.shouldShow) appMenu.close(); }
            }
        }

        ColumnLayout {
            id: contentColumn
            width: parent.width
            spacing: Theme.sp4

            Item {
                id: topSearch
                visible: panel.searchTop
                Layout.fillWidth: true
                implicitHeight: field.implicitHeight
            }

            RowLayout {
                id: gridHeader
                visible: panel.browsing
                Layout.fillWidth: true
                spacing: Theme.sp2
                FIconButton {
                    visible: !!panel.folder
                    icon: "arrow_back"
                    accessibleName: I18n.tr("Back")
                    onClicked: panel.openFolder("")
                }
                FText {
                    visible: !!panel.folder
                    text: panel.folder?.name ?? ""
                    Layout.fillWidth: true
                    elide: Text.ElideRight
                    font.bold: true
                }
                FDropdown {
                    visible: !panel.folder
                    Layout.preferredWidth: Math.min(contentColumn.width * 0.4, 180 * Theme.scale)
                    Layout.minimumWidth: 0
                    current: panel.category
                    radius: Theme.buttonRadius(width, height)
                    searchable: false
                    options: [{value: "all", label: I18n.tr("All")}, {value: "pinned", label: I18n.tr("Pinned")}]
                        .concat(panel.categories.slice(1).filter(c => Apps.all.some(e => panel.inCategory(e, c.id)))
                        .map(c => ({value: c.id, label: c.label})))
                    onSelected: value => {
                        panel.category = value;
                        panel.resetGrid();
                        Qt.callLater(field.focusInput);
                    }
                }
                Item { Layout.fillWidth: true; visible: !panel.folder }
                FIcon { icon: "sort"; visible: contentColumn.width > 420 * Theme.scale; color: Theme.textDim }
                FDropdown {
                    Layout.preferredWidth: Math.min(contentColumn.width * 0.39, 170 * Theme.scale)
                    Layout.minimumWidth: 0
                    radius: Theme.buttonRadius(width, height)
                    current: panel.lc.sortOrder
                    options: [
                        {value: "default", label: I18n.tr("Default")},
                        {value: "asc", label: I18n.tr("Name A–Z")},
                        {value: "desc", label: I18n.tr("Name Z–A")},
                        {value: "usage", label: I18n.tr("Most used")}
                    ]
                    onSelected: value => {
                        panel.lc.sortOrder = value;
                        panel.resetGrid();
                        Qt.callLater(field.focusInput);
                    }
                }
                FIconButton {
                    icon: panel.grid ? "view_list" : "grid_view"
                    accessibleName: panel.grid ? I18n.tr("List") : I18n.tr("Grid")
                    onClicked: {
                        panel.lc.view = panel.grid ? "list" : "grid";
                        panel.resetGrid();
                        field.focusInput();
                    }
                }
            }

            ListView {
                id: list
                Layout.fillWidth: true
                readonly property int rowHeight: Math.max(Theme.searchHeight, Theme.fsMd + Theme.fsSm + Theme.sp5)
                spacing: Theme.sp1
                // Keep the search field visible on short screens.
                readonly property int available: Math.max(rowHeight, panel.height - 2 * (Theme.edge + panel.cardPadding) - field.implicitHeight - tabsBar.implicitHeight - Math.round((panel.startMenu ? 102 : 32) * Theme.scale) - (gridHeader.visible ? gridHeader.implicitHeight + Theme.sp4 : 0))
                readonly property int visibleRows: Math.min(count, panel.lc.maxResults, Math.floor((available + spacing) / (rowHeight + spacing)))
                implicitHeight: Math.max(0, visibleRows * (rowHeight + spacing) - spacing)
                clip: true
                model: panel.results
                keyNavigationWraps: true
                boundsBehavior: Flickable.StopAtBounds
                SmoothWheel { view: list }
                highlightMoveDuration: Theme.spatialMotion("launcher") ? Theme.motionDuration("feedback", "launcher") : 0
                highlightResizeDuration: 0
                visible: count > 0 && !panel.grid
                highlight: Rectangle {
                    radius: Theme.rXxl
                    color: Theme.accentContainer
                }

                delegate: Item {
                    id: row
                    opacity: folderDrag.moving && folderDrag.sourceApp === modelData.entry ? 0.38 : 1
                    Behavior on opacity { Anim { area: "launcher"; motionRole: "feedback" } }
                    required property var modelData
                    required property int index
                    readonly property bool selected: ListView.isCurrentItem
                    readonly property bool appIcon: ["app", "window", "desktopAction"].includes(modelData.kind)
                    readonly property bool hasActions: modelData.kind === "app" && modelData.entry.actions.length > 0
                    width: list.width
                    height: list.rowHeight

                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: Math.round(16 * Theme.scale)
                        anchors.rightMargin: Math.round(16 * Theme.scale)
                        spacing: Math.round(12 * Theme.scale)

                        Rectangle {
                            Layout.preferredWidth: Theme.controlHeight
                            Layout.preferredHeight: Layout.preferredWidth
                            radius: row.selected ? Theme.rXl : Theme.buttonRadius(width, height)
                            color: row.appIcon && entryIcon.missing ? "transparent"
                                : row.selected ? Theme.alpha(Theme.onAccentContainer, 0.08) : Theme.surfaceHigh
                            Behavior on color { CAnim { area: "launcher" } }
                            AppIcon {
                                id: entryIcon
                                anchors.centerIn: parent
                                visible: row.appIcon
                                fallbackLabel: row.appIcon ? row.modelData.title : ""
                                implicitSize: missing ? Theme.controlHeight : Math.round(28 * Theme.scale)
                                name: row.appIcon ? row.modelData.icon : ""
                            }
                            FIcon {
                                anchors.centerIn: parent
                                visible: !row.appIcon && row.modelData.kind !== "emoji" && !row.modelData.swatch
                                icon: row.appIcon ? "" : row.modelData.icon
                                size: Math.round(22 * Theme.scale)
                                color: Theme.accent
                            }
                            Text {
                                anchors.centerIn: parent
                                visible: row.modelData.kind === "emoji"
                                text: row.modelData.glyph ?? ""
                                font.pixelSize: 27
                            }
                            Rectangle {
                                anchors.centerIn: parent
                                visible: !!row.modelData.swatch
                                width: 28
                                height: 28
                                radius: Theme.rMd
                                color: row.modelData.swatch ?? "transparent"
                                border.width: 1
                                border.color: Theme.border
                            }
                        }

                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 2
                            FText {
                                Layout.fillWidth: true
                                text: row.modelData.title
                                color: row.selected ? Theme.onAccentContainer : Theme.text
                                font.weight: row.selected ? Font.DemiBold : Font.Medium
                                font.pixelSize: row.modelData.kind === "calc" ? Theme.fsXl : panel.labelSize
                                elide: Text.ElideRight
                            }
                            FText {
                                Layout.fillWidth: true
                                visible: row.modelData.kind !== "app" && text !== ""
                                text: row.modelData.subtitle ?? ""
                                color: row.selected ? Theme.onAccentContainer : Theme.textDim
                                font.pixelSize: Theme.fsSm
                                elide: Text.ElideRight
                            }
                        }

                        FIcon {
                            visible: !!row.modelData.pinned
                            icon: "keep"
                            size: 16
                            color: Theme.accent
                        }
                        FIcon {
                            visible: row.hasActions
                            icon: "chevron_right"
                            size: Math.round(16 * Theme.scale)
                            color: Theme.alpha(Theme.text, 0.44)
                        }
                    }

                    MouseArea {
                        id: listMouse
                        anchors.fill: parent
                        hoverEnabled: true
                        acceptedButtons: Qt.LeftButton | Qt.RightButton
                        cursorShape: Qt.PointingHandCursor
                        onPositionChanged: mouse => {
                            if (panel.pointerMoved(listMouse, mouse))
                                list.currentIndex = row.index;
                        }
                        onPressAndHold: mouse => {
                            if (mouse.button === Qt.LeftButton && ["app", "folder"].includes(row.modelData.kind))
                                editor.edit(row.modelData.entry);
                            else mouse.accepted = false;
                        }
                        onClicked: mouse => {
                            if (mouse.button === Qt.RightButton) {
                                list.currentIndex = row.index;
                                if (["app", "folder"].includes(row.modelData.kind))
                                    appMenu.show(row.modelData.entry, listMouse.mapToItem(panel.contentItem, mouse.x, mouse.y));
                            } else if (row.hasActions && mouse.x >= width - Math.round(48 * Theme.scale)) {
                                list.currentIndex = row.index;
                                panel.showActions(row.modelData.entry);
                            } else {
                                panel.activate(row.modelData);
                            }
                        }
                    }
                }
            }

            GridView {
                id: appGrid
                visible: panel.grid
                Layout.fillWidth: true
                readonly property int cols: Math.max(2, Math.floor((width - Theme.sp2) / (104 * Theme.scale)))
                readonly property int rows: Math.max(1, Math.min(4, Math.floor(list.available / cellHeight)))
                cellWidth: Math.max(1, Math.floor((width - Theme.sp2) / cols))
                cellHeight: Math.max(Math.round(120 * Theme.scale), 88 * Theme.scale + 2 * Theme.fsMd)
                Layout.preferredHeight: rows * cellHeight
                clip: true
                model: panel.grid ? panel.gridApps : []
                keyNavigationWraps: true
                boundsBehavior: Flickable.StopAtBounds
                highlightMoveDuration: Theme.spatialMotion("launcher") ? Theme.motionDuration("feedback", "launcher") : 0
                QQC.ScrollBar.vertical: QQC.ScrollBar {
                    policy: appGrid.contentHeight > appGrid.height ? QQC.ScrollBar.AlwaysOn : QQC.ScrollBar.AlwaysOff
                    width: Theme.sp2
                    padding: 2
                    contentItem: Rectangle {
                        color: Theme.alpha(Theme.accent, parent.pressed ? 1 : 0.55)
                        radius: 2
                    }
                }
                SmoothWheel { id: gridWheel; view: appGrid; step: appGrid.cellHeight }
                FText {
                    anchors.centerIn: parent
                    width: parent.width - Theme.sp4
                    horizontalAlignment: Text.AlignHCenter
                    wrapMode: Text.Wrap
                    visible: appGrid.count === 0
                    dim: true
                    text: panel.pinnedOnly ? I18n.tr("Right-click an app in All to pin it here.") : I18n.tr("No results")
                }
                delegate: Item {
                    id: cell
                    opacity: folderDrag.moving && folderDrag.sourceApp === modelData ? 0.38 : 1
                    Behavior on opacity { Anim { area: "launcher"; motionRole: "feedback" } }
                    required property var modelData
                    required property int index
                    readonly property bool group: !!modelData.isFolder
                    readonly property bool pin: panel.pinned.includes(modelData.id)
                    readonly property bool selected: GridView.isCurrentItem
                    width: appGrid.cellWidth
                    height: appGrid.cellHeight
                    Accessible.role: Accessible.Button
                    Accessible.name: modelData.name
                    Accessible.onPressAction: panel.activate(panel.appItem(modelData))
                    Rectangle {
                        anchors.fill: parent
                        anchors.margins: Theme.sp1
                        radius: cell.selected ? Theme.rXxl : Theme.cardRadius
                        Behavior on radius { Anim { area: "launcher"; motionRole: "feedback" } }
                        color: cell.selected ? Theme.accentContainer : panel.startMenu ? "transparent" : panel.insetColor
                        border.width: cell.selected ? 2 : 0
                        border.color: cell.selected ? Theme.accent : Theme.alpha(Theme.text, 0.05)
                        Behavior on color { CAnim { area: "launcher" } }
                        Item {
                            anchors.horizontalCenter: parent.horizontalCenter
                            anchors.top: parent.top
                            anchors.topMargin: Theme.sp3
                            width: Math.round(46 * Theme.scale)
                            height: width
                            scale: cell.selected && Theme.hoverZoom ? 1.06 : 1
                            Behavior on scale { Anim { area: "launcher"; motionRole: "feedback" } }
                            AppIcon {
                                id: gridIcon
                                anchors.fill: parent
                                implicitSize: parent.width
                                name: cell.modelData.icon || ""
                                fallback: ""
                                visible: !cell.group && !missing
                            }
                            Rectangle {
                                visible: cell.group
                                anchors.fill: parent
                                radius: width / 2
                                color: Theme.surfaceHighest
                                Grid {
                                    anchors.centerIn: parent
                                    columns: 2
                                    spacing: 2
                                    Repeater {
                                        model: cell.group ? cell.modelData.entries.slice(0, 4) : []
                                        AppIcon {
                                            required property var modelData
                                            name: modelData.icon || ""
                                            implicitSize: Math.round(17 * Theme.scale)
                                        }
                                    }
                                }
                            }
                            Rectangle {
                                visible: !cell.group && gridIcon.missing
                                anchors.fill: parent
                                radius: Theme.rXl
                                readonly property color tint: Qt.hsla(((cell.modelData.id || "a").split("")
                                    .reduce((hash, ch) => (hash * 31 + ch.charCodeAt(0)) % 360, 0)) / 360, 0.65, Theme.dark ? 0.74 : 0.35, 1)
                                color: Theme.mix(Theme.surfaceHigh, tint, 0.18)
                                FText {
                                    anchors.centerIn: parent
                                    text: cell.modelData.name.charAt(0).toUpperCase()
                                    color: parent.tint
                                    font.pixelSize: Math.round(23 * Theme.scale)
                                    font.weight: Font.Bold
                                }
                            }
                        }
                        FText {
                            anchors.horizontalCenter: parent.horizontalCenter
                            anchors.top: parent.top
                            anchors.topMargin: Math.round(64 * Theme.scale)
                            width: parent.width - Theme.sp2
                            text: cell.modelData.name
                            color: cell.selected ? Theme.onAccentContainer : Theme.text
                            horizontalAlignment: Text.AlignHCenter
                            font.pixelSize: panel.labelSize
                            font.weight: Font.Medium
                            elide: Text.ElideRight
                            maximumLineCount: 2
                            wrapMode: Text.WordWrap
                        }
                        FIcon {
                            visible: cell.pin
                            anchors.right: parent.right
                            anchors.top: parent.top
                            anchors.margins: Theme.sp1
                            icon: "keep"
                            size: Math.round(15 * Theme.scale)
                            fill: 1
                            color: Theme.accent
                        }
                    }
                    MouseArea {
                        id: gridMouse
                        anchors.fill: parent
                        hoverEnabled: true
                        acceptedButtons: Qt.LeftButton | Qt.RightButton
                        cursorShape: Qt.PointingHandCursor
                        onPositionChanged: mouse => {
                            if (panel.pointerMoved(gridMouse, mouse))
                                appGrid.currentIndex = cell.index;
                        }
                        onPressAndHold: mouse => {
                            if (mouse.button === Qt.LeftButton) editor.edit(cell.modelData);
                            else mouse.accepted = false;
                        }
                        onClicked: mouse => {
                            if (mouse.button === Qt.RightButton) {
                                appGrid.currentIndex = cell.index;
                                appMenu.show(cell.modelData, gridMouse.mapToItem(panel.contentItem, mouse.x, mouse.y));
                            } else panel.activate(panel.appItem(cell.modelData));
                        }
                    }
                }
            }

            FText {
                visible: !panel.grid && list.count === 0
                Layout.alignment: Qt.AlignHCenter
                Layout.margins: Theme.sp4
                text: I18n.tr("No results")
                dim: true
            }

            FSegmented {
                id: tabsBar
                implicitHeight: Theme.controlHeight + Theme.sp2
                radius: Theme.rXxl
                segmentRadius: Theme.rXxl
                segmentGap: Theme.sp1
                Layout.fillWidth: true
                options: panel.tabs
                current: panel.tab
                onSelected: value => panel.switchTab(value)
            }

            Rectangle {
                visible: panel.startMenu
                Layout.fillWidth: true
                implicitHeight: 1
                color: Theme.alpha(Theme.text, 0.08)
            }
            RowLayout {
                visible: panel.startMenu
                Layout.fillWidth: true
                spacing: Theme.sp1
                Item {
                    Layout.fillWidth: true
                    implicitHeight: Math.round(40 * Theme.scale)
                    Rectangle {
                        width: Math.min(parent.width, who.implicitWidth + Theme.sp4)
                        height: parent.height
                        radius: Theme.rMd
                        color: "transparent"
                        RowLayout {
                            id: who
                            anchors.fill: parent
                            anchors.leftMargin: Theme.sp1
                            anchors.rightMargin: Theme.sp3
                            spacing: Theme.sp2
                            Avatar {
                                size: Math.round(30 * Theme.scale)
                                path: Settings.data.general.avatar ? Paths.expand(Settings.data.general.avatar) : (Users.self?.avatar ?? "")
                                name: Users.fullName
                            }
                            FText { Layout.fillWidth: true; text: Users.fullName; font.weight: Font.DemiBold; elide: Text.ElideRight }
                        }
                        StateLayer { radius: parent.radius; onClicked: Panels.openSettings("users") }
                    }
                }
                FIconButton { icon: "folder_open"; accessibleName: I18n.tr("Files"); onClicked: { Panels.close(); Paths.openUrl(Paths.home); } }
                FIconButton { icon: "settings"; accessibleName: I18n.tr("Settings"); onClicked: Panels.openSettings("") }
                FIconButton { icon: "lock"; accessibleName: I18n.tr("Lock the screen"); onClicked: { Panels.close(); Quickshell.execDetached([Paths.bin, "lock"]); } }
                FIconButton { icon: "power_settings_new"; accessibleName: I18n.tr("Power menu"); onClicked: Panels.open("power", panel.modelData.name) }
            }

            Item {
                id: bottomSearch
                visible: !panel.searchTop
                Layout.fillWidth: true
                implicitHeight: field.implicitHeight
            }
            FTextField {
                id: field
                parent: panel.searchTop ? topSearch : bottomSearch
                anchors.fill: parent
                implicitHeight: Theme.searchHeight
                color: input.activeFocus ? Theme.mix(Theme.surfaceHigh, Theme.accent, 0.10) : Theme.surfaceHigh
                Behavior on color { CAnim { area: "launcher" } }
                border.width: input.activeFocus || Theme.a.highContrast ? 2 : 0
                radius: Math.min(height / 2, Theme.panelRadius)
                icon: panel.mode === "calc" ? "calculate" : panel.mode === "run" ? "terminal" : panel.mode === "clip" ? "content_paste" : panel.mode === "emoji" ? "mood" : panel.mode === "color" ? "palette" : panel.mode === "files" ? "folder_open" : "search"
                placeholder: panel.tab === "apps" ? I18n.tr("Search apps…")
                    : panel.tab === "files" ? I18n.tr("Search files…")
                    : I18n.tr("Search apps, > commands or math...")
                fontSize: panel.labelSize
                onEdited: t => {
                    panel.actionApp = null;
                    panel.query = t;
                    list.currentIndex = 0;
                }
                onAccepted: panel.grid ? panel.activate(panel.gridApps[appGrid.currentIndex] ? panel.appItem(panel.gridApps[appGrid.currentIndex]) : null) : panel.activate(panel.results[list.currentIndex])
                onKeyPressed: event => {
                    if (folderDrag.sourceApp) {
                        if (event.key === Qt.Key_Escape) folderDrag.cancel();
                        event.accepted = true;
                        return;
                    }
                    const selected = panel.results[list.currentIndex];
                    if (event.key === Qt.Key_Escape && panel.folder && panel.browsing) {
                        panel.openFolder("");
                        event.accepted = true;
                        return;
                    }
                    if (event.key === Qt.Key_Tab || event.key === Qt.Key_Backtab) {
                        const step = event.key === Qt.Key_Backtab || (event.modifiers & Qt.ShiftModifier) ? -1 : 1;
                        tabsBar.selectAt(tabsBar.index + step);
                        event.accepted = true;
                        return;
                    }
                    if (event.key === Qt.Key_Menu || event.key === Qt.Key_F10 && event.modifiers & Qt.ShiftModifier) {
                        const view = panel.grid ? appGrid : list, item = view.currentItem;
                        const entry = panel.grid ? panel.gridApps[appGrid.currentIndex]
                            : ["app", "folder"].includes(selected?.kind) ? selected.entry : null;
                        if (entry && item) {
                            appMenu.show(entry, item.mapToItem(panel.contentItem, item.width / 2, item.height / 2));
                            appMenu.step(1);
                        }
                        event.accepted = true;
                        return;
                    }
                    if (event.key === Qt.Key_F2) {
                        const entry = panel.grid ? panel.gridApps[appGrid.currentIndex]
                            : ["app", "folder"].includes(selected?.kind) ? selected.entry : null;
                        if (entry) editor.edit(entry);
                        event.accepted = true;
                        return;
                    }
                    if (panel.actionApp && (event.key === Qt.Key_Escape || event.key === Qt.Key_Left)) {
                        panel.backToApps();
                        event.accepted = true;
                        return;
                    }
                    if (!panel.grid && event.key === Qt.Key_Right && field.input.cursorPosition === field.text.length
                            && selected?.kind === "app" && selected.entry.actions.length > 0) {
                        panel.showActions(selected.entry);
                        event.accepted = true;
                        return;
                    }
                    // Alt+P: pin or unpin the app under the cursor (Ctrl+P / Ctrl+N move, as in Emacs)
                    if (event.key === Qt.Key_P && event.modifiers & Qt.AltModifier) {
                        const e = panel.grid ? panel.gridApps[appGrid.currentIndex] : selected?.kind === "app" ? selected.entry : null;
                        if (e)
                            panel.togglePin(e);
                        event.accepted = true;
                        return;
                    }
                    // the grid: arrows move around it
                    if (panel.grid && [Qt.Key_Left, Qt.Key_Right, Qt.Key_Up, Qt.Key_Down].includes(event.key)) {
                        if (event.key === Qt.Key_Left) appGrid.moveCurrentIndexLeft();
                        else if (event.key === Qt.Key_Right) appGrid.moveCurrentIndexRight();
                        else if (event.key === Qt.Key_Up) appGrid.moveCurrentIndexUp();
                        else appGrid.moveCurrentIndexDown();
                        event.accepted = true;
                        return;
                    }
                    if (event.key === Qt.Key_Down || (event.key === Qt.Key_N && event.modifiers & Qt.ControlModifier)) {
                        list.incrementCurrentIndex();
                        event.accepted = true;
                    } else if (event.key === Qt.Key_Up || (event.key === Qt.Key_P && event.modifiers & Qt.ControlModifier)) {
                        list.decrementCurrentIndex();
                        event.accepted = true;
                    } else if (event.key === Qt.Key_Escape) {
                        Panels.close();
                        event.accepted = true;
                    }
                }
            }
        }

        FolderDrag {
            id: folderDrag
            view: panel.grid ? appGrid : list
            grid: panel.grid
            entries: panel.gridApps
            enabled: panel.shouldShow && panel.browsing && !panel.folder && panel.category === "all" && !editor.visible && !appMenu.visible
            x: contentColumn.x + view.x
            y: contentColumn.y + view.y
            onLaunch: app => panel.activate(panel.appItem(app))
            onOrganize: app => editor.edit(app)
            onDropped: (app, onto) => editor.dropApp(app, onto)
        }
    }
}
