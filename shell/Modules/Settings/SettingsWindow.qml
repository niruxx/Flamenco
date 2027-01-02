import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Services
import qs.Widgets
import "Pages"

// The Flamenco Settings app: a regular toplevel window (app-id org.quickshell,
// title "Flamenco Settings") so niri can tile/float it like any other app.
//
// Wide windows show navigation and the current page side by side.
// Narrow windows switch between them with the menu button.
LazyLoader {
    active: Panels.settingsOpen

    component Badge: Rectangle {
        id: badge
        property color tint: Theme.accent
        property string glyph
        property int size: Math.round(26 * Theme.scale)
        implicitWidth: size
        implicitHeight: size
        radius: Theme.buttonRadius(width, height)
        color: Theme.alpha(tint, Theme.dark ? 0.18 : 0.13)
        FIcon {
            anchors.centerIn: parent
            icon: badge.glyph
            size: Math.round(badge.size * 0.65)
            fill: 1
            color: Theme.mix(badge.tint, Theme.text, Theme.dark ? 0.44 : 0.48)
        }
    }

    component MoveButtons: Row {
        id: buttons
        required property int position
        required property int count
        signal move(int delta)
        FIconButton {
            size: Math.round(26 * Theme.scale)
            icon: "arrow_upward"
            accessibleName: I18n.tr("Move up")
            disabled: buttons.position === 0
            onClicked: buttons.move(-1)
        }
        FIconButton {
            size: Math.round(26 * Theme.scale)
            icon: "arrow_downward"
            accessibleName: I18n.tr("Move down")
            disabled: buttons.position >= buttons.count - 1
            onClicked: buttons.move(1)
        }
    }

    FloatingWindow {
        id: win

        title: I18n.tr("Flamenco Settings")
        implicitWidth: 1080
        implicitHeight: 780
        color: Theme.alpha(Theme.bg, Theme.settingsOp)
        visible: true
        onVisibleChanged: if (!visible) {
            Panels.settingsOpen = false;
            Panels.advancedOnce = false;
        }

        readonly property var pages: [
            { id: "network", icon: "wifi", label: I18n.tr("Wi-Fi & Network"), comp: networkC },
            { id: "bluetooth", icon: "bluetooth", label: I18n.tr("Bluetooth"), comp: bluetoothC },
            { id: "displays", icon: "monitor", label: I18n.tr("Display & Theme"), comp: displaysC },
            { id: "sound", icon: "volume_up", label: I18n.tr("Sound"), comp: soundC },
            { id: "power", icon: "battery_charging_full", label: I18n.tr("Power"), comp: powerC },
            { id: "effects", icon: "auto_awesome", label: I18n.tr("Effects"), comp: effectsC },
            { id: "appearance", icon: "palette", label: I18n.tr("Appearance"), comp: appearanceC },
            { id: "accessibility", icon: "accessibility_new", label: I18n.tr("Accessibility"), comp: accessC },
            { id: "wallpaper", icon: "wallpaper", label: I18n.tr("Wallpaper"), comp: wallpaperC },
            { id: "notifications", icon: "notifications", label: I18n.tr("Notifications"), comp: notifC },
            { id: "apps", icon: "format_paint", label: I18n.tr("App Theming"), comp: appsC },
            { id: "get", icon: "download", label: I18n.tr("Get themes"), comp: getC },
            { id: "bar", icon: "toolbar", label: I18n.tr("Bar"), comp: barC },
            { id: "dock", icon: "dock_to_bottom", label: I18n.tr("Dock"), comp: dockC },
            { id: "quicksettings", icon: "tune", label: I18n.tr("Quick settings"), comp: quickC },
            { id: "launcher", icon: "apps", label: I18n.tr("Launcher"), comp: launcherC },
            { id: "desktop", icon: "widgets", label: I18n.tr("Desktop widgets"), comp: desktopC },
            { id: "app-switcher", icon: "select_window", label: I18n.tr("App switcher"), comp: appSwitcherC },
            { id: "edges", icon: "select_all", label: I18n.tr("Screen edges"), comp: edgesC },
            { id: "clock", icon: "schedule", label: I18n.tr("Clock & Weather"), comp: clockC },
            { id: "keyboard", icon: "keyboard", label: I18n.tr("Keyboard"), comp: keyboardC },
            { id: "gaming", icon: "videogame_asset", label: I18n.tr("Gaming"), comp: gamingC },
            { id: "pointer", icon: "mouse", label: I18n.tr("Mouse & Touchpad"), comp: pointerC },
            { id: "night", icon: "nightlight", label: I18n.tr("Night light"), comp: nightC },
            { id: "printers", icon: "print", label: I18n.tr("Printers"), comp: printersC },
            { id: "screenshots", icon: "screenshot_monitor", label: I18n.tr("Screenshots"), comp: screenshotC },
            { id: "windows", icon: "select_window", label: I18n.tr("Windows & Layout"), comp: windowsC },
            { id: "workspaces", icon: "view_carousel", label: I18n.tr("Workspaces"), comp: workspacesC },
            { id: "users", icon: "manage_accounts", label: I18n.tr("Users"), comp: usersC },
            { id: "accounts", icon: "cloud_sync", label: I18n.tr("Online Accounts"), comp: accountsC },
            { id: "sharing", icon: "screen_share", label: I18n.tr("Screen sharing & files"), comp: sharingC },
            { id: "datetime", icon: "more_time", label: I18n.tr("Date & Time"), comp: datetimeC },
            { id: "region", icon: "language", label: I18n.tr("Region & Language"), comp: regionC },
            { id: "wellbeing", icon: "self_improvement", label: I18n.tr("Digital wellbeing"), comp: wellbeingC },
            { id: "lock", icon: "lock", label: I18n.tr("Lock & Login"), comp: lockC },
            { id: "boot", icon: "rocket", label: I18n.tr("Boot splash"), comp: bootC },
            { id: "defaults", icon: "open_in_new", label: I18n.tr("Default apps"), comp: defaultsC },
            { id: "app-menu", icon: "apps", label: I18n.tr("Application Menu"), comp: appMenuC },
            { id: "autostart", icon: "rocket_launch", label: I18n.tr("Auto-start"), comp: autostartC },
            { id: "flatpak", icon: "inventory_2", label: I18n.tr("Flatpak permissions"), comp: flatpakC },
            { id: "ai", icon: "auto_awesome", label: I18n.tr("AI"), comp: aiC },
            { id: "security", icon: "security", label: I18n.tr("Security"), comp: securityC },
            { id: "reset", icon: "restart_alt", label: I18n.tr("Reset"), comp: resetC },
            { id: "antivirus", icon: "shield", label: I18n.tr("Antivirus"), comp: antivirusC },
            { id: "firewall", icon: "shield", label: I18n.tr("Firewall"), comp: firewallC },
            { id: "keyring", icon: "key", label: I18n.tr("Keyring"), comp: keyringC },
            { id: "tools", icon: "handyman", label: I18n.tr("System tools"), comp: toolsC },
            { id: "system", icon: "health_and_safety", label: I18n.tr("System check"), comp: systemC },
            { id: "about", icon: "info", label: I18n.tr("System & About"), comp: aboutC }
        ].concat(Biri.available ? [{ id: "biri", icon: "view_carousel", label: "Biri", comp: biriC }] : [])
        readonly property int index: Math.max(0, pages.findIndex(p => p.id === (Panels.settingsPage === "overview" ? "app-switcher" : Panels.settingsPage)))
        readonly property var page: pages[index]

        // the sidebar: sections of pages, and each page's badge color. The most used come
        // first (connections and hardware, then the look, the desktop…), About last
        readonly property var defaultSections: [
            { key: "connections", label: I18n.tr("Connections & hardware"), tint: "#6fb6ff", ids: ["network", "bluetooth", "displays", "sound", "power"] },
            { key: "personalization", label: I18n.tr("Personalization"), tint: "#a993ff", ids: ["appearance", "effects", "wallpaper", "notifications", "accessibility", "apps", "get"] },
            { key: "desktop", label: I18n.tr("Desktop"), tint: "#8fa6ff", ids: ["bar", "dock", "quicksettings", "launcher", "desktop", "app-switcher", "edges", "clock"] },
            { key: "input", label: I18n.tr("Input & tools"), tint: "#ff9d6e", ids: ["keyboard", "pointer", "gaming", "night", "printers", "screenshots"] },
            { key: "windows", label: I18n.tr("Windows"), tint: "#5fc9c2", ids: ["windows", "workspaces"].concat(Biri.available ? ["biri"] : []) },
            { key: "accounts", label: I18n.tr("Accounts & session"), tint: "#6fcf8f", ids: ["users", "accounts", "sharing", "datetime", "region", "wellbeing", "lock"] },
            { key: "applications", label: I18n.tr("Applications"), tint: "#e98fd0", ids: ["defaults", "app-menu", "autostart", "ai"] },
            { key: "security", label: I18n.tr("Security & system"), tint: "#b8bcc8", ids: ["security", "tools", "system", "about"] }
        ]
        // rarely needed: listed on the System tools page instead of the sidebar
        readonly property var toolPages: ["firewall", "antivirus", "keyring", "flatpak", "boot"]
        // Search results keep a short description for each page.
        readonly property var descs: ({
                appearance: I18n.tr("Theme, palette, dark mode"), effects: I18n.tr("Animations, timing, visualizer effects"), wallpaper: I18n.tr("Pictures, live wallpapers, transitions"), apps: I18n.tr("Qt and GTK apps, color scheme"), bluetooth: I18n.tr("Devices, pairing"), region: I18n.tr("Language and formats"), get: I18n.tr("Icons, cursors, GTK themes, fonts online"), lock: I18n.tr("Lock screen, login, session"), boot: I18n.tr("Plymouth themes at startup"),
                bar: I18n.tr("Style, layout, widgets"), dock: I18n.tr("Position, pinned apps, style"), launcher: I18n.tr("Grid of apps and instant search"), quicksettings: I18n.tr("Tiles, sliders, layout"),
                desktop: I18n.tr("Clocks, photos, monitors"), "app-switcher": I18n.tr("Alt+Tab windows"), edges: I18n.tr("Hot corners and edges"), clock: I18n.tr("Clock, weather, calendars"),
                notifications: I18n.tr("Popups, do not disturb, mako"), wellbeing: I18n.tr("Screen time and app limits"), sound: I18n.tr("Devices, sounds, app volumes"), screenshots: I18n.tr("Capture, save, copy"),
                displays: I18n.tr("Layout, scale, refresh rate"), night: I18n.tr("Warmth and schedule"), keyboard: I18n.tr("Layouts and shortcuts"), pointer: I18n.tr("Speed, scrolling, gestures"),
                gaming: I18n.tr("Resolution, Steam, game controllers"), power: I18n.tr("Profiles, sleep, laptop lid"), printers: I18n.tr("Printers and print jobs"),
                windows: I18n.tr("Tiling or floating, gaps, borders"), workspaces: I18n.tr("Names and behaviour"),
                network: I18n.tr("Wi-Fi, wired, VPN"), accounts: I18n.tr("Calendars from the web"), sharing: I18n.tr("Screen sharing and the file picker"),
                "app-menu": I18n.tr("Edit launch commands and duplicate applications"),
                defaults: I18n.tr("Browser, files, terminal"), autostart: I18n.tr("Apps at login"), flatpak: I18n.tr("Flatpak permissions"), ai: I18n.tr("The AI assistant"),
                security: I18n.tr("Theme scripts, session locking and privacy"), reset: I18n.tr("Restore defaults"),
                accessibility: I18n.tr("Text size, contrast, motion"),
                tools: I18n.tr("Firewall, antivirus, keyring, Flatpak permissions, boot splash"),
                antivirus: I18n.tr("ClamAV download scanning"),
                users: I18n.tr("Your account and others"), datetime: I18n.tr("Time zone and clock sync"), firewall: I18n.tr("ufw or firewalld"), keyring: I18n.tr("Passwords and secrets"),
                system: I18n.tr("What's installed and working"), about: I18n.tr("This computer and Flamenco")
            })
        readonly property var tints: {
            const m = {};
            for (const sec of sections)
                for (const id of sec.ids)
                    m[id] = sec.tint;
            for (const id of toolPages)
                m[id] = m.tools;
            return m;
        }
        function tint(id) {
            return tints[id] ?? Theme.accent;
        }
        function pageOf(id) {
            return pages.find(p => p.id === id) ?? null;
        }

        // Hidden pages stay searchable and can still be opened by a direct link.
        readonly property var hiddenPages: Array.isArray(Settings.data.general.hiddenSettingsPages) ? Settings.data.general.hiddenSettingsPages : []
        property var sidebarDraft: null
        property var orderDraft: null
        readonly property bool editingSidebar: sidebarDraft !== null
        readonly property var excluded: sidebarDraft ?? hiddenPages
        readonly property var sidebarOrder: orderDraft ?? Settings.data.general.settingsSidebarOrder ?? ({})

        // Store stable IDs only. Newly available pages follow the saved entries.
        function ordered(ids, key) {
            const saved = sidebarOrder[key];
            if (!Array.isArray(saved))
                return ids;
            const known = saved.filter((id, i) => ids.includes(id) && saved.indexOf(id) === i);
            return known.concat(ids.filter(id => !known.includes(id)));
        }
        readonly property var sections: ordered(defaultSections.map(s => s.key), "groups").map(key => {
            const group = defaultSections.find(s => s.key === key);
            return Object.assign({}, group, { ids: ordered(group.ids, key) });
        })
        readonly property var firstVisible: {
            for (const group of sections)
                for (const id of group.ids)
                    if (!excluded.includes(id) && pageOf(id))
                        return pageOf(id);
            return null;
        }

        function beginSidebarEdit() {
            if (!editingSidebar)
                sidebarDraft = hiddenPages.slice();
        }
        function cancelSidebarEdit() {
            sidebarDraft = null;
            orderDraft = null;
        }
        function moveSidebar(key, index, delta) {
            if (!editingSidebar)
                return;
            const ids = key === "groups" ? sections.map(s => s.key) : sections.find(s => s.key === key).ids.slice();
            const to = index + delta;
            if (to < 0 || to >= ids.length)
                return;
            ids.splice(to, 0, ids.splice(index, 1)[0]);
            const next = Object.assign({}, sidebarOrder);
            next[key] = ids;
            orderDraft = next;
        }
        function editSidebar(ids) {
            if (!editingSidebar)
                return;
            const current = excluded;
            const restore = ids.every(id => current.includes(id));
            sidebarDraft = restore ? current.filter(id => !ids.includes(id))
                                   : current.concat(ids.filter(id => !current.includes(id)));
        }
        function saveSidebar() {
            if (!editingSidebar)
                return;
            if (sidebarDraft.includes(page.id))
                Panels.settingsPage = firstVisible?.id ?? "reset";
            Settings.data.general.hiddenSettingsPages = sidebarDraft.slice();
            if (orderDraft)
                Settings.data.general.settingsSidebarOrder = orderDraft;
            Qt.callLater(Settings.flushChanges);
            cancelSidebarEdit();
            if (compact)
                listOpen = true;
        }

        // back / forward through the pages you've visited
        property var history: []
        property int histPos: -1
        property bool navigating: false
        function remember(id) {
            if (navigating || history[histPos] === id)
                return;
            history = history.slice(0, histPos + 1).concat([id]).slice(-50);
            histPos = history.length - 1;
        }
        function step(d) {
            const i = histPos + d;
            if (i < 0 || i >= history.length)
                return;
            navigating = true;
            histPos = i;
            Panels.settingsPage = history[i];
            navigating = false;
        }
        Connections {
            target: Panels
            function onSettingsPageChanged() {
                win.remember(win.page.id);
                win.listOpen = win.editingSidebar;
            }
        }
        Component.onCompleted: remember(page.id)

        readonly property int railWidth: Math.round(250 * Theme.scale)
        readonly property color railColor: Theme.alpha(Theme.surface, Theme.settingsOp)
        readonly property string sectionLabel: sections.find(s => s.ids.includes(toolPages.includes(page.id) ? "tools" : page.id))?.label ?? I18n.tr("Settings")

        // narrow: the sidebar and the page take turns
        readonly property bool compact: width < Math.round(758 * Theme.scale)
        property bool listOpen: false
        readonly property bool showList: !compact || listOpen
        readonly property bool showPage: !compact || !listOpen

        // ── search: every page, section and setting (`flamenco settings-index`) ──
        property var searchIndex: []
        property string query: ""
        readonly property var results: {
            const q = query.trim().toLowerCase();
            if (q === "")
                return [];
            const words = q.split(/\s+/);
            const order = pages.map(p => p.id);
            const hits = [];
            for (const e of searchIndex) {
                // the English and the translated words both find it
                const t = (e.title + " " + I18n.tr(e.title)).toLowerCase();
                const hay = t + " " + (e.subtitle + " " + I18n.tr(e.subtitle) + " " + e.group + " " + I18n.tr(e.group) + " " + e.label + " " + I18n.tr(e.label)).toLowerCase();
                if (!words.every(w => hay.includes(w)))
                    continue;
                // titles that start with it first, then titles containing it, then the rest
                const score = (t.startsWith(q) ? 0 : t.includes(q) ? 1 : words.every(w => t.includes(w)) ? 2 : 3) + (e.kind === "page" ? -0.5 : e.kind === "group" ? -0.2 : 0);
                hits.push({ e, score, page: order.indexOf(e.page) });
            }
            hits.sort((a, b) => a.score - b.score || a.page - b.page);
            return hits.slice(0, 60).map(h => h.e);
        }

        function go(e) {
            if (!e)
                return;
            if (e.kind === "page") {
                Panels.advancedOnce = false;
                Panels.settingsPage = e.page;
            } else
                Panels.findSetting(e.page, e.title);
            listOpen = false;
        }

        Process {
            running: true
            command: [Paths.bin, "settings-index", "--json"]
            stdout: StdioCollector {
                onStreamFinished: {
                    try {
                        win.searchIndex = JSON.parse(text);
                    } catch (e) {}
                }
            }
        }

        Shortcut {
            sequence: "Escape"
            enabled: win.editingSidebar
            onActivated: win.cancelSidebarEdit()
        }
        Shortcut {
            sequences: [StandardKey.Find, "Ctrl+K"]
            enabled: !win.editingSidebar
            onActivated: {
                win.listOpen = true;
                search.input.forceActiveFocus();
            }
        }
        Shortcut { sequences: [StandardKey.Back, "Alt+Left"]; onActivated: win.step(-1) }
        Shortcut { sequences: [StandardKey.Forward, "Alt+Right"]; onActivated: win.step(1) }

        Component { id: biriC; BiriPage {} }
        Component { id: effectsC; EffectsPage {} }
        Component { id: appearanceC; AppearancePage {} }
        Component { id: appsC; AppThemingPage {} }
        Component { id: getC; GetPage {} }
        Component { id: bluetoothC; BluetoothSettingsPage {} }
        Component { id: regionC; RegionPage {} }
        Component { id: barC; BarPage {} }
        Component { id: dockC; DockPage {} }
        Component { id: quickC; QuickSettingsPage {} }
        Component { id: desktopC; DesktopPage {} }
        Component { id: displaysC; DisplaysPage {} }
        Component { id: nightC; NightLightPage {} }
        Component { id: keyboardC; KeyboardPage {} }
        Component { id: gamingC; GamingPage {} }
        Component { id: pointerC; PointerPage {} }
        Component { id: networkC; NetworkPage {} }
        Component { id: aiC; AiPage {} }
        Component { id: securityC; SecurityPage {} }
        Component { id: resetC; ResetPage {} }
        Component { id: antivirusC; AntivirusPage {} }
        Component { id: sharingC; ScreenSharingPage {} }
        Component { id: soundC; SoundPage {} }
        Component { id: firewallC; FirewallPage {} }
        Component { id: keyringC; KeyringPage {} }
        Component { id: powerC; PowerSettingsPage {} }
        Component { id: printersC; PrintersPage {} }
        Component { id: accessC; AccessibilityPage {} }
        Component { id: toolsC; ToolsPage {} }
        Component { id: systemC; SystemCheckPage {} }
        Component { id: usersC; UsersPage {} }
        Component { id: wellbeingC; WellbeingPage {} }
        Component { id: datetimeC; DateTimePage {} }
        Component { id: accountsC; AccountsPage {} }
        Component { id: wallpaperC; WallpaperPage {} }
        Component { id: notifC; NotificationsPage {} }
        Component { id: launcherC; LauncherPage {} }
        Component { id: appSwitcherC; AppSwitcherPage {} }
        Component { id: lockC; LockPage {} }
        Component { id: bootC; BootSplashPage {} }
        Component { id: clockC; ClockPage {} }
        Component { id: aboutC; AboutPage {} }
        Component { id: windowsC; WindowsPage {} }
        Component { id: workspacesC; WorkspacesPage {} }
        Component { id: edgesC; EdgesPage {} }
        Component { id: screenshotC; ScreenshotPage {} }
        Component { id: defaultsC; DefaultAppsPage {} }
        Component { id: appMenuC; AppMenuPage {} }
        Component { id: autostartC; AutostartPage {} }
        Component { id: flatpakC; FlatpakPage {} }

        ColumnLayout {
            anchors.fill: parent
            spacing: 0

            // ── the title bar: navigation and breadcrumb, maximize and close; drag it to move ──
            Item {
                id: titleBar
                // Only Settings draws a custom title bar. Keep Qt decorations for other windows.
                Window.onWindowChanged: {
                    if (Window.window)
                        Window.window.flags |= Qt.FramelessWindowHint;
                }
                Layout.fillWidth: true
                Layout.preferredHeight: Math.max(Math.round(44 * Theme.scale), Theme.controlHeight + Theme.sp1)
                DragHandler {
                    target: null
                    onActiveChanged: {
                        const w = titleBar.Window.window;
                        if (active && w && typeof w.startSystemMove === "function")
                            w.startSystemMove();
                    }
                }
                Rectangle {
                    visible: !win.compact || win.listOpen
                    width: win.compact ? parent.width : win.railWidth
                    height: parent.height
                    color: win.railColor
                    RowLayout {
                        visible: !win.compact
                        anchors.left: parent.left
                        anchors.leftMargin: Theme.sp4
                        anchors.verticalCenter: parent.verticalCenter
                        spacing: Theme.sp2
                        FIcon { icon: "settings"; size: Math.round(28 * Theme.scale); color: Theme.accent }
                        FText { text: I18n.tr("Settings"); font.pixelSize: Theme.fsLg; font.weight: Font.DemiBold }
                    }
                }
                RowLayout {
                    id: historyButtons
                    anchors.left: parent.left
                    anchors.leftMargin: (win.compact ? 0 : win.railWidth) + Theme.sp2
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: Math.round(2 * Theme.scale)
                    FIconButton {
                        visible: win.compact
                        icon: "menu"
                        onClicked: win.listOpen = !win.listOpen
                    }
                    FIconButton { icon: "chevron_left"; iconSize: Math.round(22 * Theme.scale); disabled: win.histPos <= 0; opacity: disabled ? 0.3 : 1; onClicked: win.step(-1) }
                    FIconButton { icon: "chevron_right"; iconSize: Math.round(22 * Theme.scale); disabled: win.histPos >= win.history.length - 1; opacity: disabled ? 0.3 : 1; onClicked: win.step(1) }
                }
                FText {
                    anchors.left: historyButtons.right
                    anchors.leftMargin: Theme.sp2
                    anchors.right: windowButtons.left
                    anchors.rightMargin: Theme.sp2
                    anchors.verticalCenter: parent.verticalCenter
                    text: win.compact ? I18n.tr("Settings") : win.sectionLabel + "   ›   " + win.page.label
                    elide: Text.ElideRight
                    dim: true
                    font.pixelSize: Theme.fsSm
                }
                RowLayout {
                    id: windowButtons
                    anchors.right: parent.right
                    anchors.rightMargin: Theme.sp3
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: Math.round(6 * Theme.scale)
                    // maximize: the compositor's own (niri: the column, Hyprland: the window)
                    FIconButton {
                        icon: "fullscreen"
                        iconSize: Math.round(18 * Theme.scale)
                        onClicked: Niri.action(!Niri.hasColumns ? "fullscreen-window" : "maximize-column")
                    }
                    FIconButton {
                        icon: "close"
                        iconSize: Math.round(18 * Theme.scale)
                        flat: false
                        iconColor: hovered ? Theme.onAccent : Theme.text
                        activeColor: Theme.error
                        active: hovered
                        onClicked: Panels.settingsOpen = false
                    }
                }
            }

            RowLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                spacing: 0

                // ───────────────────────────── sidebar ─────────────────────────────
                Rectangle {
                    id: sidebar
                    visible: win.showList
                    Layout.fillHeight: true
                    Layout.fillWidth: win.compact
                    Layout.preferredWidth: win.compact ? -1 : win.railWidth
                    color: win.railColor

                    ColumnLayout {
                        anchors.fill: parent
                        anchors.margins: Theme.sp2
                        spacing: Theme.sp3

                        FText {
                            Layout.fillWidth: true
                            visible: win.editingSidebar || (!win.firstVisible && !win.query.trim())
                            wrapMode: Text.Wrap
                            text: win.editingSidebar ? I18n.tr("Select pages or groups to show or hide them. Use the arrows to reorder.") : I18n.tr("All pages are hidden. Press and hold here to edit.")
                            color: Theme.textDim
                            font.pixelSize: Theme.fsSm
                            TapHandler {
                                enabled: !win.editingSidebar
                                onLongPressed: win.beginSidebarEdit()
                            }
                        }
                        // search, with you at its end (your account)
                        Rectangle {
                            Layout.fillWidth: true
                            visible: !win.editingSidebar
                            implicitHeight: Theme.searchHeight
                            radius: Math.min(height / 2, Theme.rXxl + Theme.rSm)
                            color: Theme.alpha(search.input.activeFocus ? Theme.mix(Theme.surfaceHigh, Theme.accent, 0.10) : Theme.surfaceHigh, Theme.settingsOp)
                            Behavior on color { CAnim {} }
                            border.width: search.input.activeFocus || Theme.a.highContrast ? 2 : 0
                            border.color: search.input.activeFocus ? Theme.accent : Theme.border
                            Behavior on border.color { CAnim {} }
                            RowLayout {
                                anchors.fill: parent
                                anchors.leftMargin: Math.round(6 * Theme.scale)
                                anchors.rightMargin: Theme.sp2
                                spacing: Theme.sp1
                                FTextField {
                                    id: search
                                    Layout.fillWidth: true
                                    Layout.minimumWidth: 0
                                    Layout.fillHeight: true
                                    color: "transparent"
                                    border.width: 0
                                    icon: "search"
                                    placeholder: I18n.tr("Search settings")
                                    onTextChanged: win.query = text
                                    onAccepted: win.go(win.results[0])
                                    Keys.onEscapePressed: text = ""
                                }
                                FIconButton {
                                    visible: search.text.length > 0
                                    icon: "close"
                                    accessibleName: I18n.tr("Clear search")
                                    size: Theme.sp6
                                    onClicked: {
                                        search.input.clear();
                                        search.focusInput();
                                    }
                                }
                                Avatar {
                                    size: Theme.controlHeight
                                    path: Settings.data.general.avatar ? Paths.expand(Settings.data.general.avatar) : (Users.self?.avatar ?? "")
                                    name: Users.fullName
                                    TapHandler { onTapped: win.go({ kind: "page", page: "users" }) }
                                    HoverHandler { cursorShape: Qt.PointingHandCursor }
                                }
                            }
                        }

                        // ── search results, in place of the list while there's a query ──
                        FScroll {
                            id: resultScroll
                            visible: win.query.trim() !== ""
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            contentHeight: resultCol.implicitHeight

                            Column {
                                id: resultCol
                                width: resultScroll.width - resultScroll.gutter
                                spacing: 3

                                FText {
                                    visible: win.results.length === 0
                                    width: parent.width
                                    leftPadding: 12
                                    topPadding: 8
                                    text: win.searchIndex.length ? I18n.tr("Nothing matches “") + win.query.trim() + "”" : I18n.tr("Loading…")
                                    dim: true
                                    wrapMode: Text.Wrap
                                }

                                Repeater {
                                    model: win.results
                                    Rectangle {
                                        id: hit
                                        required property var modelData
                                        required property int index
                                        width: resultCol.width
                                        height: hitRow.implicitHeight + Theme.sp4
                                        radius: Theme.rMd
                                        color: hit.index === 0 ? Theme.alpha(Theme.accent, 0.18) : Theme.alpha(Theme.surfaceHigh, Theme.settingsOp)
                                        RowLayout {
                                            id: hitRow
                                            anchors.fill: parent
                                            anchors.leftMargin: Theme.sp3
                                            anchors.rightMargin: Math.round(10 * Theme.scale)
                                            spacing: Theme.sp3
                                            Badge {
                                                tint: Theme.charcoal ? Theme.accent : win.tint(hit.modelData.page)
                                                glyph: hit.modelData.kind === "page" ? hit.modelData.icon : win.pageOf(hit.modelData.page)?.icon ?? "settings"
                                                size: Math.round(30 * Theme.scale)
                                            }
                                            ColumnLayout {
                                                Layout.fillWidth: true
                                                spacing: 0
                                                FText { Layout.fillWidth: true; text: I18n.tr(hit.modelData.title); font.weight: hit.modelData.kind === "row" ? Font.Normal : Font.DemiBold; elide: Text.ElideRight }
                                                FText {
                                                    Layout.fillWidth: true
                                                    text: hit.modelData.kind === "page" ? I18n.tr(win.descs[hit.modelData.page] ?? "") : I18n.tr(hit.modelData.label) + (hit.modelData.group && hit.modelData.kind === "row" ? " › " + I18n.tr(hit.modelData.group) : "")
                                                    dim: true
                                                    font.pixelSize: Theme.fsXs
                                                    elide: Text.ElideRight
                                                }
                                            }
                                        }
                                        StateLayer { radius: Theme.rMd; onClicked: win.go(hit.modelData) }
                                    }
                                }
                            }
                        }

                        FScroll {
                            id: navScroll
                            visible: win.query.trim() === ""
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            contentHeight: nav.implicitHeight + Theme.sp1
                            TapHandler {
                                enabled: !win.editingSidebar
                                onLongPressed: win.beginSidebarEdit()
                            }

                            Column {
                                id: nav
                                width: navScroll.width - navScroll.gutter
                                spacing: Theme.sp3
                                Repeater {
                                    model: win.sections
                                    Column {
                                        id: category
                                        required property int index
                                        required property var modelData
                                        width: nav.width
                                        readonly property bool allHidden: modelData.ids.every(id => win.excluded.includes(id))
                                        property bool folded: false
                                        readonly property bool currentSection: modelData.ids.includes(win.toolPages.includes(win.page.id) ? "tools" : win.page.id)
                                        onCurrentSectionChanged: if (currentSection) folded = false
                                        visible: win.editingSidebar || !allHidden
                                        spacing: 2
                                        Rectangle {
                                            visible: category.index > 0
                                            x: Theme.sp2
                                            width: parent.width - 2 * x
                                            height: 1
                                            color: Theme.alpha(Theme.text, 0.15)
                                        }
                                        RowLayout {
                                            width: parent.width
                                            spacing: 0
                                            FText {
                                                Layout.fillWidth: true
                                                topPadding: category.index > 0 ? Theme.sp2 : 0
                                                leftPadding: Theme.sp2
                                                bottomPadding: Theme.sp1
                                                text: category.modelData.label
                                                opacity: category.allHidden ? 0.5 : 1
                                                function toggle() {
                                                    if (win.editingSidebar)
                                                        win.editSidebar(category.modelData.ids);
                                                    else
                                                        category.folded = !category.folded;
                                                }
                                                activeFocusOnTab: true
                                                Accessible.role: Accessible.Button
                                                Accessible.name: text
                                                Accessible.onPressAction: toggle()
                                                Keys.onSpacePressed: toggle()
                                                Keys.onReturnPressed: toggle()
                                                FocusRing {}
                                                TapHandler { onTapped: parent.toggle() }
                                                dim: true
                                                font.pixelSize: Theme.fsSm
                                                font.weight: Font.DemiBold
                                                elide: Text.ElideRight
                                            }
                                            FIconButton {
                                                visible: !win.editingSidebar
                                                icon: category.folded ? "chevron_right" : "expand_more"
                                                accessibleName: category.modelData.label
                                                size: Math.round(26 * Theme.scale)
                                                onClicked: category.folded = !category.folded
                                            }
                                            MoveButtons {
                                                visible: win.editingSidebar
                                                position: category.index
                                                count: win.sections.length
                                                onMove: delta => win.moveSidebar("groups", category.index, delta)
                                            }
                                        }
                                        Repeater {
                                            model: category.modelData.ids.map(id => win.pageOf(id)).filter(p => p)
                                            Rectangle {
                                                id: item
                                                required property int index
                                                required property var modelData
                                                readonly property bool excluded: win.excluded.includes(modelData.id)
                                                visible: win.editingSidebar || (!excluded && !category.folded)
                                                opacity: excluded ? 0.45 : 1
                                                readonly property bool sel: !win.editingSidebar && (win.page.id === modelData.id || modelData.id === "tools" && win.toolPages.includes(win.page.id))
                                                width: category.width
                                                height: Math.max(Math.round(34 * Theme.scale), Theme.controlHeight)
                                                radius: Theme.rSm
                                                color: sel ? Theme.accentContainer : "transparent"
                                                Behavior on color { CAnim {} }
                                                activeFocusOnTab: true
                                                Accessible.role: Accessible.Button
                                                Accessible.name: modelData.label
                                                Accessible.checkable: win.editingSidebar
                                                Accessible.checked: win.editingSidebar && !item.excluded
                                                Accessible.onPressAction: openPage()
                                                Keys.onReturnPressed: openPage()
                                                Keys.onSpacePressed: openPage()
                                                function openPage() {
                                                    if (win.editingSidebar) {
                                                        win.editSidebar([modelData.id]);
                                                        return;
                                                    }
                                                    win.go({ kind: "page", page: modelData.id });
                                                }
                                                function ensureVisible() {
                                                    if (!sel || !navScroll.visible || navScroll.height <= 0)
                                                        return;
                                                    const y = mapToItem(nav, 0, 0).y;
                                                    if (y < navScroll.contentY)
                                                        navScroll.contentY = Math.max(0, y - Theme.sp2);
                                                    else if (y + height > navScroll.contentY + navScroll.height)
                                                        navScroll.contentY = Math.min(navScroll.maxY, y + height - navScroll.height + Theme.sp2);
                                                }
                                                onSelChanged: if (sel) Qt.callLater(ensureVisible)
                                                onVisibleChanged: if (visible && sel) Qt.callLater(ensureVisible)
                                                Component.onCompleted: if (sel) Qt.callLater(ensureVisible)
                                                RowLayout {
                                                    anchors.fill: parent
                                                    anchors.leftMargin: Theme.sp2
                                                    anchors.rightMargin: movePage.visible ? movePage.width + Theme.sp1 : Theme.sp2
                                                    spacing: Theme.sp2
                                                    FIcon {
                                                        visible: !win.editingSidebar
                                                        icon: item.modelData.icon
                                                        size: Math.round(18 * Theme.scale)
                                                        fill: item.sel ? 1 : 0
                                                        color: Theme.textDim
                                                    }
                                                    FText {
                                                        Layout.fillWidth: true
                                                        text: item.modelData.label
                                                        elide: Text.ElideRight
                                                        font.weight: item.sel ? Font.DemiBold : Font.Medium
                                                        color: Theme.text
                                                    }
                                                    FIcon {
                                                        visible: win.editingSidebar || win.compact
                                                        icon: win.editingSidebar ? (item.excluded ? "visibility_off" : "check") : "chevron_right"
                                                        size: Theme.fsLg
                                                        color: item.excluded ? Theme.textDim : Theme.accent
                                                    }
                                                }
                                                StateLayer {
                                                    anchors.rightMargin: movePage.visible ? movePage.width : 0
                                                    onClicked: item.openPage()
                                                    onPressAndHold: win.beginSidebarEdit()
                                                }
                                                MoveButtons {
                                                    id: movePage
                                                    anchors.right: parent.right
                                                    anchors.verticalCenter: parent.verticalCenter
                                                    visible: win.editingSidebar
                                                    position: item.index
                                                    count: category.modelData.ids.length
                                                    onMove: delta => win.moveSidebar(category.modelData.key, item.index, delta)
                                                }
                                                FocusRing {}
                                            }
                                        }
                                    }
                                }
                            }
                        }
                        RowLayout {
                            visible: win.editingSidebar
                            Layout.fillWidth: true
                            spacing: Theme.sp1
                            FButton {
                                Layout.fillWidth: true
                                variant: "text"
                                text: I18n.tr("Reset")
                                onClicked: {
                                    win.cancelSidebarEdit();
                                    win.go({ kind: "page", page: "reset" });
                                }
                            }
                            FButton {
                                Layout.fillWidth: true
                                text: I18n.tr("Save")
                                onClicked: win.saveSidebar()
                            }
                        }
                    }
                }

                Item {
                    visible: win.showPage
                    Layout.fillWidth: true
                    Layout.fillHeight: true

                    clip: true

                    Loader {
                        id: loader
                        anchors.fill: parent
                        sourceComponent: win.page.comp
                        property real enter: 1
                        opacity: enter
                        transform: Translate { y: Theme.pageSlide ? (1 - loader.enter) * Theme.travel(Theme.sp4) : 0 }
                        onSourceComponentChanged: {
                            enter = 0;
                            enterAnim.restart();
                        }
                        NumberAnimation {
                            id: enterAnim
                            target: loader
                            property: "enter"
                            to: 1
                            duration: Theme.pageDuration()
                            easing.type: Easing.BezierSpline
                            easing.bezierCurve: Theme.curves.emphasizedDecel
                        }
                    }
                }
            }
        }
    }
}
