pragma Singleton

import QtQuick
import Quickshell
import qs.Commons

// Which popout is open, and on which screen.
Singleton {
    id: root

    property string current: ""
    property var activeWindowMenu: null
    property string screen: ""
    property bool settingsOpen: false
    property bool setupOpen: false
    property string settingsPage: "appearance"
    property bool whatsNew: false
    property string performanceTab: "overview" // the performance panel: overview | processes
    property string browserUrl: ""            // a link waiting for "which browser?" (Modules/Extras/BrowserPicker)
    property string qr: ""                    // the QR window: "@wifi", or text (Modules/Extras/QrPanel)             // the "What's new" window (Modules/Extras/WhatsNew)
    // Settings search: the row or section to scroll to and flash on the page
    // just opened (matched by its title); findSeq makes the same one re-trigger
    property string settingsFind: ""
    property int findSeq: 0

    // Settings shows its fine-tuning too: always (the switch at the end of a page), or
    // while looking at something that was searched for
    property bool advancedOnce: false
    readonly property bool advanced: Settings.data.general.advancedSettings || advancedOnce
    function setAdvanced(on) {
        advancedOnce = false;
        Settings.data.general.advancedSettings = on;
    }

    function findSetting(page, title) {
        advancedOnce = true;
        settingsPage = page;
        settingsFind = title;
        findSeq++;
        findClear.restart();
    }

    Timer {
        id: findClear
        interval: 3000
        onTriggered: root.settingsFind = ""
    }

    // control-center sub page: "" (main) | wifi | bluetooth | audio | mic
    property string controlDetail: ""
    // the bar hidden by hand (`flamenco bar toggle`, a shortcut); until shown again or a restart
    property bool barHidden: false
    // desktop widget editing (sidebar + arranging), on Panels.screen
    property bool widgetsEdit: false
    // text the launcher opens with (`flamenco launcher openWith ":"`)
    property string launcherQuery: ""

    function editWidgets(s) {
        close();
        screen = targetScreen(s);
        build("widgets", screen);
        widgetsEdit = true;
    }

    function targetScreen(s) {
        return s || Niri.focusedOutput || Quickshell.screens.find(screen => screen.name === Settings.data.displays.primary)?.name
            || (Quickshell.screens[0]?.name ?? "");
    }

    // Where the open panel came from: the bar section of the widget that opened
    // it (start | center | end, "" = the panel's usual spot), and that widget's
    // center along the bar, so a panel opens on the same side as its widget.
    property string side: ""
    property real anchor: -1

    // the bar keeps its space on its edge (Modules/Frame leaves drawing that side to it)
    readonly property bool barHolds: Settings.data.bar.position !== "free"
        && ((Settings.data.bar.hide || "never") === "never" && !barHidden || Settings.data.bar.hideKeepSpace)

    // The notch bar style: where each screen's notches are, along the bar in screen
    // pixels ({ name: [{ side, from, to, atStart, atEnd }] }), and the card of the panel
    // hanging from one, which the bar widens that notch to (Widgets/OverlayPanel).
    property var notches: ({})
    property Item neck: null
    property string neckScreen: ""
    // the panel dimming the screen; its window stops at the bar, which dims the gaps between notches
    property var veil: null

    function setNotches(name, spans) {
        const all = Object.assign({}, notches);
        all[name] = spans;
        notches = all;
    }

    // Panels are built on a screen the first time they open there, and kept after. Building
    // all of them on every monitor up front took most of the shell's memory.
    property var built: ({})                  // panel name → [screen names]
    function screensFor(name) {
        const on = built[name] ?? [];
        return Quickshell.screens.filter(s => on.includes(s.name));
    }
    function build(name, s) {
        const on = built[name] ?? [];
        if (name && !on.includes(s))
            built = Object.assign({}, built, { [name]: on.concat([s]) });
    }

    // a panel was opened, or asked for again from another widget while open: it moves there
    signal placed

    // the calendar and the notifications share the clock's panel
    readonly property string calendarPanel: "today"

    function noteOrigin(from) {
        side = "";
        anchor = -1;
        if (!from)
            return;
        let p = from;
        while (p && p.barSide === undefined)
            p = p.parent;
        if (!p || !p.barSide)
            return;
        side = p.barSide;
        const c = from.mapToItem(null, from.width / 2, from.height / 2);
        anchor = Theme.barVertical ? c.y : c.x;
    }

    function open(name, s, from) {
        if (name === "calendar")
            name = calendarPanel;
        widgetsEdit = false;
        noteOrigin(from);
        screen = targetScreen(s);
        build(name, screen);
        current = name;
        placed();
    }

    function close() {
        current = "";
    }

    function toggle(name, s, from) {
        if (name === "calendar")
            name = calendarPanel;
        const sc = targetScreen(s);
        if (current === name && screen === sc) {
            close();
        } else {
            if (name === "control")
                controlDetail = "";
            open(name, sc, from);
        }
    }

    // from one panel to another, in the same place
    function swap(name) {
        if (name === "calendar")
            name = calendarPanel;
        build(name, screen);
        current = name;
        placed();
    }

    // the performance panel on its process list (what was the task manager)
    function openTasks(s, from) {
        performanceTab = "processes";
        open("performance", s, from);
    }
    function toggleTasks(s, from) {
        if (current === "performance" && performanceTab === "processes")
            close();
        else
            openTasks(s, from);
    }

    // Keep bar, dock and edge shortcuts pointed at the same Quick Settings pages.
    function openDashboard(tab, s, from) {
        if (!tab || ["home", "overview"].includes(tab))
            openControl("", s, from);
        else if (tab === "wellbeing" && !Wellbeing.enabled)
            openSettings("wellbeing");
        else
            openControl(tab, s, from);
    }

    // Open the control center straight on a sub page (or toggle it shut if
    // that exact page is already showing).
    function openControl(detail, s, from) {
        // the calendar and the system have panels of their own
        if (detail === "calendar" || detail === "system") {
            toggle(detail === "system" ? "performance" : detail, s, from);
            return;
        }
        const sc = targetScreen(s);
        if (current === "control" && screen === sc && controlDetail === detail) {
            close();
            return;
        }
        controlDetail = detail;
        open("control", sc, from);
    }

    // Settings → Application Menu, on this app
    property string launcherToEdit: ""
    function editLauncher(id) {
        launcherToEdit = id;
        openSettings("app-menu");
    }

    function openSettings(page) {
        if (page === "controllers")
            findSetting("gaming", "Game controllers");
        else if (page)
            settingsPage = page;
        settingsOpen = true;
        close();
    }
}
