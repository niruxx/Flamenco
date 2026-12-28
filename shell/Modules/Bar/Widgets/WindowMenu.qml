import QtQuick
import QtQuick.Layouts
import Quickshell
import qs.Commons
import qs.Services
import qs.Widgets

// Menu for a window, opened from the bar's window title or by right-clicking an
// app in the dock: move it to another workspace or monitor, float / fullscreen
// it, open a new window of the app, pin it to the dock, switch to another
// window, close or force quit it. For a pinned app with no window, just Open
// and Unpin.
PopupWindow {
    id: root

    required property var window
    property var win: null                     // snapshot of the window it was opened for
    property string appId: ""                  // the app, when opened for one without a window (dock)
    // the edge it opens away from: the bar's, or the dock's
    property string side: Theme.barPos
    readonly property bool sideVertical: side === "left" || side === "right"
    property Item submenuRow: null
    readonly property string page: submenuRow?.submenu ?? ""
    property bool armed: false                 // force quit asks for a second click
    property real closedAt: 0
    property rect at: Qt.rect(0, 0, 1, 1)

    // the live copy, so floating / workspace changes show while the menu is open
    readonly property var live: win ? (Niri.windows.find(w => w.id === win.id) ?? null) : null
    readonly property string app: live?.app_id ?? appId
    readonly property var entry: app ? Apps.lookup(app) : null
    readonly property int appWindows: app ? Niri.windows.filter(w => String(w.app_id).toLowerCase() === app.toLowerCase()).length : 0
    readonly property var outputs: {
        const out = [];
        for (const w of Niri.workspaces)
            if (w.output && !out.includes(w.output))
                out.push(w.output);
        return out;
    }
    readonly property string winOutput: Niri.workspaces.find(w => w.id === live?.workspace_id)?.output ?? ""
    readonly property bool pinned: !!app && Settings.data.dock.pinned.some(p => p.toLowerCase() === app.toLowerCase())

    // w: a window, or null with appId for an app that isn't running
    function open(w, rect, appId) {
        // the click that closed the menu (focus grab) shouldn't reopen it
        if (root.appId === (appId ?? "") && Date.now() - closedAt < 250)
            return;
        if (Panels.activeWindowMenu && Panels.activeWindowMenu !== root)
            Panels.activeWindowMenu.close();
        Panels.activeWindowMenu = root;
        win = w;
        root.appId = appId ?? "";
        submenuRow = null;
        armed = false;
        at = rect;
        scroller.contentY = 0;
        visible = true;
        openAnim.restart();
    }

    function close() {
        visible = false;
    }

    function run(f) {
        if (live)
            f(live);
        close();
    }

    // app actions that don't need a window
    function runApp(f) {
        f();
        close();
    }

    function wsLabel(ws) {
        const name = ws.name ? ws.name : I18n.tr("Workspace ") + ws.idx;
        return outputs.length > 1 ? name + "  ·  " + ws.output : name;
    }

    // closes itself if its window goes away
    onLiveChanged: if (visible && win && !live) close()
    onVisibleChanged: if (!visible) {
        submenuRow = null;
        if (Panels.activeWindowMenu === root)
            Panels.activeWindowMenu = null;
        closedAt = Date.now();
        armed = false;
    }

    readonly property int gap: 8
    // only a real window (a QML window object), never a plain value
    anchor.window: window && window.contentItem !== undefined ? window : null
    anchor.rect.x: side === "right" ? at.x - gap : side === "left" ? at.x + at.width + gap : at.x + at.width / 2
    anchor.rect.y: side === "bottom" ? at.y - gap : sideVertical ? at.y : at.y + at.height + gap
    anchor.rect.width: 1
    anchor.rect.height: 1
    anchor.edges: side === "bottom" ? Edges.Top : side === "left" ? Edges.Right : side === "right" ? Edges.Left : Edges.Bottom
    anchor.gravity: side === "bottom" ? Edges.Top : side === "left" ? Edges.Right : side === "right" ? Edges.Left : Edges.Bottom
    grabFocus: true
    color: "transparent"
    visible: false

    implicitWidth: 300
    implicitHeight: Math.min(list.implicitHeight + 12, (window?.screen?.height ?? 900) * 0.7)

    Rectangle {
        id: body
        anchors.fill: parent
        radius: Theme.rLg
        color: Theme.popupBg
        border.width: 1
        border.color: Theme.alpha(Theme.border, 0.7)

        property real p: 1
        Anim {
            id: openAnim
            target: body
            property: "p"
            from: 0
            to: 1
            duration: Theme.durMed
            easing.bezierCurve: Theme.curves.emphasizedDecel
        }
        opacity: p
        scale: 0.94 + 0.06 * p

        FScroll {
            id: scroller
            anchors.fill: parent
            anchors.margins: 6
            contentHeight: list.implicitHeight

            ColumnLayout {
                id: list
                width: scroller.width - scroller.gutter
                spacing: 0

                // ── header: the app and its title ──
                RowLayout {
                    Layout.fillWidth: true
                    Layout.margins: 8
                    spacing: 12

                    AppIcon {
                        implicitSize: 32
                        name: root.entry?.icon ?? Apps.iconFor(root.app)
                    }
                    ColumnLayout {
                        Layout.fillWidth: true
                        spacing: 1
                        FText {
                            Layout.fillWidth: true
                            text: root.entry?.name ?? root.app
                            font.weight: Font.DemiBold
                            elide: Text.ElideRight
                        }
                        FText {
                            Layout.fillWidth: true
                            text: root.live?.title ?? (root.appWindows > 0 ? "" : I18n.tr("Not running"))
                            color: Theme.textDim
                            font.pixelSize: Theme.fsSm
                            elide: Text.ElideRight
                        }
                    }
                }

                Sep { visible: true }

                // ── main page ──
                MenuRow {
                    visible: !!root.live && Niri.canPlace
                    label: I18n.tr("Move to workspace")
                    leadIcon: "move_group"
                    id: workspacesRow
                    submenu: "workspaces"
                    selected: root.submenuRow === workspacesRow
                    onActivated: root.submenuRow = workspacesRow
                }
                MenuRow {
                    visible: !!root.live && Niri.canPlace && root.outputs.length > 1
                    label: I18n.tr("Move to monitor")
                    leadIcon: "monitor"
                    id: monitorsRow
                    submenu: "monitors"
                    selected: root.submenuRow === monitorsRow
                    onActivated: root.submenuRow = monitorsRow
                }
                MenuRow {
                    visible: !!root.live && Niri.canPlace
                    label: root.live?.is_floating ? I18n.tr("Tile window") : I18n.tr("Float window")
                    leadIcon: root.live?.is_floating ? "view_column" : "picture_in_picture"
                    onActivated: root.run(w => Niri.toggleFloating(w))
                }
                MenuRow {
                    visible: Biri.available && !!root.live?.is_floating
                    label: root.live?.is_sticky ? I18n.tr("Only this workspace") : I18n.tr("Keep on all workspaces")
                    leadIcon: "push_pin"
                    onActivated: root.run(w => Niri.action("toggle-window-sticky", "--id", String(w.id)))
                }
                MenuRow {
                    visible: Biri.profile && !!root.app
                    label: I18n.tr("Biri effects and rules")
                    leadIcon: "auto_awesome"
                    onActivated: root.runApp(() => Biri.open("apps", root.app))
                }
                MenuRow {
                    visible: !!root.live && Niri.canPlace
                    label: I18n.tr("Resize…")
                    leadIcon: "open_in_full"
                    onActivated: root.run(w => Resize.open(w.id, ""))
                }
                MenuRow {
                    visible: !!root.live
                    label: I18n.tr("Fullscreen")
                    leadIcon: "fullscreen"
                    onActivated: root.run(w => Niri.toggleFullscreen(w))
                }
                MenuRow {
                    visible: !!root.live && Niri.hasColumns && !root.live?.is_floating
                    label: I18n.tr("Maximize column")
                    leadIcon: "width_full"
                    onActivated: root.run(w => Niri.action("maximize-column"))
                }
                MenuRow {
                    visible: !!root.live && Niri.hasColumns && Niri.compositor !== "mango" && !root.live?.is_floating
                    label: I18n.tr("Center column")
                    leadIcon: "align_horizontal_center"
                    onActivated: root.run(w => Niri.action("center-column"))
                }

                Sep { visible: !!root.live }

                MenuRow {
                    visible: root.entry !== null
                    label: root.appWindows > 0 ? I18n.tr("New window") : I18n.tr("Open")
                    leadIcon: root.appWindows > 0 ? "add" : "open_in_new"
                    onActivated: root.runApp(() => Apps.launch(root.entry))
                }
                MenuRow {
                    visible: root.app !== ""
                    label: root.pinned ? I18n.tr("Unpin from dock") : I18n.tr("Pin to dock")
                    leadIcon: root.pinned ? "keep_off" : "keep"
                    onActivated: root.runApp(() => {
                        const id = root.app;
                        const cfg = Settings.data.dock;
                        const have = cfg.pinned.find(p => p.toLowerCase() === id.toLowerCase());
                        if (have !== undefined)
                            Settings.listRemove(cfg, "pinned", have);
                        else
                            Settings.listAdd(cfg, "pinned", id);
                    })
                }
                MenuRow {
                    visible: Niri.windows.length > 1
                    label: I18n.tr("Open windows")
                    leadIcon: "select_window"
                    id: windowsRow
                    submenu: "windows"
                    selected: root.submenuRow === windowsRow
                    onActivated: root.submenuRow = windowsRow
                }

                Sep { visible: !!root.live }

                MenuRow {
                    visible: !!root.live
                    label: I18n.tr("Close window")
                    leadIcon: "close"
                    onActivated: root.run(w => Niri.closeWindow(w.id))
                }
                MenuRow {
                    visible: root.appWindows > 1
                    label: I18n.tr("Close all ") + root.appWindows + I18n.tr(" windows")
                    leadIcon: "close_fullscreen"
                    onActivated: root.runApp(() => {
                        for (const w of Niri.windows.filter(x => String(x.app_id).toLowerCase() === root.app.toLowerCase()))
                            Niri.closeWindow(w.id);
                    })
                }
                MenuRow {
                    visible: !!root.live && (root.live?.pid ?? 0) > 0
                    label: root.armed ? I18n.tr("Click again to force quit") : I18n.tr("Force quit")
                    leadIcon: "dangerous"
                    danger: true
                    bold: root.armed
                    onActivated: {
                        if (!root.armed) {
                            root.armed = true;
                            disarm.restart();
                        } else {
                            root.run(w => Niri.forceQuit(w));
                        }
                    }
                }

            }
        }
    }

    // Allow the pointer to cross the padding between the row and its flyout.
    Timer {
        interval: 300
        running: root.submenuRow !== null && !root.submenuRow.hovered && !overFlyout.hovered
        onTriggered: root.submenuRow = null
    }

    PopupWindow {
        id: flyout
        anchor.item: root.submenuRow
        anchor.edges: Edges.Right | Edges.Top
        anchor.gravity: Edges.Right | Edges.Bottom
        visible: root.visible && !!root.submenuRow?.visible
        color: "transparent"
        implicitWidth: root.implicitWidth
        implicitHeight: Math.min(choices.implicitHeight + 12, (root.window?.screen?.height ?? 900) * 0.7)

        Rectangle {
            anchors.fill: parent
            radius: Theme.rLg
            color: Theme.popupBg
            border.color: Theme.border
            HoverHandler { id: overFlyout }
            FScroll {
                id: choiceScroll
                anchors.fill: parent
                anchors.margins: 6
                contentHeight: choices.implicitHeight
                ColumnLayout {
                    id: choices
                    width: choiceScroll.width - choiceScroll.gutter
                    spacing: 0

                    Repeater {
                        model: root.page === "workspaces" ? Biri.pads.filter(n => !Niri.workspaces.some(w => w.name === n)) : []
                        delegate: MenuRow {
                            required property string modelData
                            label: I18n.tr("Scratchpad") + " · " + modelData
                            leadIcon: "inventory_2"
                            onActivated: root.run(w => Niri.action("move-window-to-workspace", "--window-id", String(w.id), "--focus", "false", modelData))
                        }
                    }
                    // ── workspaces page ──
                    Repeater {
                        model: root.page === "workspaces" ? Niri.workspaces : []
                        delegate: MenuRow {
                            required property var modelData
                            readonly property bool here: modelData.id === root.live?.workspace_id
                            label: root.wsLabel(modelData)
                            leadIcon: here ? "radio_button_checked" : "radio_button_unchecked"
                            accent: here
                            enabled: !here
                            onActivated: root.run(w => Niri.moveWindowToWorkspace(w, modelData))
                        }
                    }

                    // ── monitors page ──
                    Repeater {
                        model: root.page === "monitors" ? root.outputs : []
                        delegate: MenuRow {
                            required property string modelData
                            readonly property bool here: modelData === root.winOutput
                            label: modelData
                            leadIcon: here ? "radio_button_checked" : "radio_button_unchecked"
                            accent: here
                            enabled: !here
                            onActivated: root.run(w => Niri.moveWindowToMonitor(w, modelData))
                        }
                    }

                    // ── open windows page: switch to any of them ──
                    Repeater {
                        model: root.page === "windows" ? Niri.windows : []
                        delegate: MenuRow {
                            required property var modelData
                            label: modelData.title || modelData.app_id
                            appIcon: Apps.iconFor(modelData.app_id)
                            accent: modelData.id === root.live?.id
                            onActivated: {
                                Niri.focusWindow(modelData.id);
                                root.close();
                            }
                        }
                    }
                }
            }
        }

    }

    Timer {
        id: disarm
        interval: 3000
        onTriggered: root.armed = false
    }

    component Sep: Rectangle {
        Layout.fillWidth: true
        Layout.topMargin: 4
        Layout.bottomMargin: 4
        implicitHeight: 1
        color: Theme.border
        opacity: 0.6
    }

    component MenuRow: Rectangle {
        id: mr
        property string label
        property string leadIcon: ""
        property string appIcon: ""
        property string submenu: ""
        property bool selected: false
        readonly property bool hovered: layer.containsMouse
        Timer {
            interval: 170
            running: mr.submenu !== "" && mr.hovered && !mr.selected
            onTriggered: mr.activated()
        }
        property bool bold: false
        property bool danger: false
        property bool accent: false
        signal activated

        Layout.fillWidth: true
        implicitHeight: 34
        radius: Theme.rSm
        color: selected ? Theme.alpha(Theme.accent, 0.16) : "transparent"
        opacity: enabled || accent ? 1 : 0.45

        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: 10
            anchors.rightMargin: 10
            spacing: 12

            FIcon {
                visible: mr.leadIcon !== "" && mr.appIcon === ""
                icon: mr.leadIcon
                size: 18
                fill: mr.accent ? 1 : 0
                color: mr.danger ? Theme.error : mr.accent ? Theme.accent : Theme.text
            }
            AppIcon {
                visible: mr.appIcon !== ""
                implicitSize: 18
                name: mr.appIcon
            }
            FText {
                Layout.fillWidth: true
                text: mr.label
                color: mr.danger ? Theme.error : mr.accent ? Theme.accent : Theme.text
                font.weight: mr.bold || mr.accent ? Font.DemiBold : Font.Normal
                elide: Text.ElideRight
            }
            FIcon {
                visible: mr.submenu !== ""
                icon: "chevron_right"
                size: 18
                color: Theme.textDim
            }
        }

        StateLayer {
            id: layer
            disabled: !mr.enabled
            onClicked: mr.activated()
        }
    }
}
