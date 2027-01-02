import QtQuick
import QtQuick.Effects
import QtQuick.Layouts
import Quickshell
import Quickshell.Wayland
import Quickshell.Widgets
import qs.Commons
import qs.Services
import qs.Widgets

// The app switcher (Switcher service): the open windows, most recent first, on
// a raised sheet. Keep Alt held and press Tab to move along (Shift+Tab back); let
// go of Alt to switch. Arrows, Enter, a click and Esc work too.
Variants {
    model: Quickshell.screens

    PanelWindow {
        id: win

        required property ShellScreen modelData
        readonly property bool shown: Switcher.open && Panels.screen === modelData.name
        readonly property real p: pAnim.v
        readonly property int n: Switcher.list.length
        readonly property var cfg: Settings.data.switcher
        readonly property string layout: Settings.switcherLayouts.includes(cfg.layout) ? cfg.layout : "cards"
        // Never capture previews in a nested niri, whose old dmabuf
        // version makes capturing drop the whole shell
        readonly property bool previews: (cfg.previews ?? true) && !Quickshell.screens.some(s => s.name === "winit")
        readonly property var picked: Switcher.list[Switcher.index] ?? null

        property string query: ""
        readonly property int spaces: new Set(Switcher.list.map(w => w.workspace_id)).size
        Connections {
            target: Switcher
            function onOpenChanged() { win.query = ""; }
        }

        function search(event) {
            if (event.key === Qt.Key_Backspace)
                query = query.slice(0, -1);
            else if (event.text.length === 1 && event.text >= " ")
                query += event.text;
            else
                return false;
            if (query) {
                const match = Switcher.list.findIndex(w =>
                    (appName(w) + " " + (w.title ?? "")).toLowerCase().includes(query.toLowerCase()));
                if (match >= 0)
                    Switcher.index = match;
            }
            return true;
        }

        function itemBg(sel) {
            return sel ? Theme.accentContainer : Theme.surfaceHigh;
        }
        function itemDim(sel) {
            return sel ? Theme.accent : Theme.textDim;
        }
        function itemBorderW(sel) {
            return sel ? 2 : 1;
        }
        function itemBorder(sel) {
            return sel ? Theme.accent : Theme.surfaceStroke;
        }
        function appName(w) {
            return Apps.lookup(w?.app_id)?.name ?? w?.app_id ?? "";
        }
        function wsOf(w) {
            return Niri.workspaces.find(x => x.id === w?.workspace_id) ?? null;
        }
        function pick(i) {
            Switcher.index = i;
            Switcher.activate();
        }

        screen: modelData
        // Other outputs just catch dismissal while the keyboard is grabbed.
        readonly property bool backdropOnly: Switcher.open && !shown
        visible: Switcher.open || p > 0.01
        mask: Region { item: hitArea }
        Item {
            id: hitArea
            width: Switcher.open ? win.width : 0
            height: Switcher.open ? win.height : 0
        }
        color: "transparent"
        anchors { top: true; bottom: true; left: true; right: true }
        exclusionMode: ExclusionMode.Ignore
        WlrLayershell.layer: WlrLayer.Overlay
        WlrLayershell.namespace: backdropOnly ? "flamenco-dismiss" : "flamenco-switcher"
        WlrLayershell.keyboardFocus: shown ? WlrKeyboardFocus.Exclusive : WlrKeyboardFocus.None

        onShownChanged: if (shown) keys.forceActiveFocus()

        // animated value lives on an Item: Behaviors on the window itself crash Qt 6.12
        RevealProgress { id: pAnim; shown: win.shown; area: "panels" }

        // the scrim
        Rectangle {
            anchors.fill: parent
            color: Theme.alpha(Theme.shadow, 0.38)
            opacity: win.p
            MouseArea {
                anchors.fill: parent
                acceptedButtons: Qt.AllButtons
                onPressed: mouse => {
                    if (win.backdropOnly || mouse.button !== Qt.LeftButton || !sheet.contains(mapToItem(sheet, mouse.x, mouse.y)))
                        Switcher.cancel();
                }
                // Let card TapHandlers finish before dismissing empty space.
                onClicked: if (win.shown) Qt.callLater(Switcher.cancel)
            }
        }

        Item {
            id: keys
            focus: true
            onActiveFocusChanged: if (win.shown && !activeFocus) Switcher.cancel()
            Keys.onPressed: event => {
                if (!win.shown)
                    return;
                Switcher.activity();
                const k = event.key;
                if (k === Qt.Key_Escape)
                    Switcher.cancel();
                else if (k === Qt.Key_Backtab || (k === Qt.Key_Tab && event.modifiers & Qt.ShiftModifier) || k === Qt.Key_Left || k === Qt.Key_Up)
                    Switcher.step(-1);
                else if (k === Qt.Key_Tab || k === Qt.Key_Right || k === Qt.Key_Down)
                    Switcher.step(1);
                else if (k === Qt.Key_Return || k === Qt.Key_Enter || k === Qt.Key_Space)
                    Switcher.activate();
                else if (sheet.carousel && win.search(event))
                    event.accepted = true;
                else if (k === Qt.Key_Delete && win.picked)
                    Niri.closeWindow(win.picked.id);
                else
                    return;
                event.accepted = true;
            }
            // letting go of the switcher's modifier switches
            Keys.onReleased: event => {
                if (!win.shown || event.isAutoRepeat)
                    return;
                if (event.key === Qt.Key_Alt || event.key === Qt.Key_Meta || event.key === Qt.Key_Super_L || event.key === Qt.Key_Super_R) {
                    Switcher.activate();
                    event.accepted = true;
                }
            }
        }

        // Keep the keyboard on the switcher while typing to find a window.
        Item {
            id: tools
            anchors.fill: parent
            visible: sheet.carousel && !win.backdropOnly && win.n > 0
            opacity: win.p
            readonly property real gap: (height - sheet.height) / 2

            SwitcherSurface { controls: summary }
            SwitcherSurface { controls: navigation }

            RowLayout {
                id: summary
                z: 2
                anchors.horizontalCenter: parent.horizontalCenter
                y: (tools.gap - height) / 2
                scale: Math.min(1, (tools.width - 32) / (implicitWidth + 2 * Theme.sp3),
                                tools.gap * 0.85 / (implicitHeight + 2 * Theme.sp3))
                spacing: Theme.sp3
                FIcon { icon: "select_window"; color: Theme.accent; size: Theme.sp5 }
                ColumnLayout {
                    spacing: 2
                    FText { text: I18n.tr("Switch windows"); color: Theme.text; font.weight: Font.Bold }
                    FText {
                        text: win.n + (win.n === 1 ? I18n.tr(" window") : I18n.tr(" windows"))
                            + I18n.tr(" across ") + win.spaces + (win.spaces === 1 ? I18n.tr(" workspace") : I18n.tr(" workspaces"))
                        color: Theme.textDim
                        font.pixelSize: Theme.fsXs
                    }
                }
                Rectangle { implicitWidth: 1; implicitHeight: 28; color: Theme.surfaceStroke }
                FIcon { icon: "search"; color: Theme.textDim; size: Theme.iconSize }
                FText {
                    Layout.preferredWidth: 180 * Theme.scale
                    text: win.query || I18n.tr("Search: …")
                    color: win.query ? Theme.text : Theme.textDim
                    elide: Text.ElideLeft
                    maximumLineCount: 1
                }
            }

            RowLayout {
                id: navigation
                z: 2
                anchors.horizontalCenter: parent.horizontalCenter
                y: tools.height - (tools.gap + height) / 2
                scale: Math.min(1, (tools.width - 32) / (implicitWidth + 2 * Theme.sp3),
                                tools.gap * 0.85 / (implicitHeight + 2 * Theme.sp3))
                spacing: Theme.sp3
                FIconButton {
                    icon: "chevron_left"
                    flat: false
                    accessibleName: I18n.tr("back")
                    onClicked: Switcher.step(-1)
                }
                ColumnLayout {
                    spacing: 3
                    FText {
                        Layout.alignment: Qt.AlignHCenter
                        Layout.maximumWidth: 440 * Theme.scale
                        text: (Switcher.index + 1) + " / " + win.n + "   ·   " + (win.picked?.title || win.appName(win.picked))
                        color: Theme.text
                        font.weight: Font.Bold
                        maximumLineCount: 1
                        elide: Text.ElideRight
                    }
                    FText {
                        Layout.alignment: Qt.AlignHCenter
                        text: I18n.tr("⇥  Tab to navigate    │    ↵  Select    │    Esc Cancel")
                        color: Theme.textDim
                        font.pixelSize: Theme.fsXs
                    }
                }
                FIconButton {
                    icon: "chevron_right"
                    flat: false
                    accessibleName: I18n.tr("next")
                    onClicked: Switcher.step(1)
                }
            }
        }

        // the sheet's shadow
        RectangularShadow {
            anchors.fill: sheet
            radius: sheet.radius
            blur: 36
            spread: 2
            offset: Qt.vector2d(0, 10)
            color: Theme.alpha(Theme.shadow, 0.35)
            opacity: win.p
            scale: sheet.scale
        }

        // ── the sheet ──
        Rectangle {
            id: sheet
            visible: !win.backdropOnly
            HoverHandler { onPointChanged: if (win.shown) Switcher.activity() }
            readonly property bool paper: win.layout === "cardpaper"
            readonly property bool carousel: paper || win.layout === "cards"
            readonly property bool slim: win.layout === "compact"
            anchors.centerIn: parent
            // Show complete cards. Allow a little scaling before dropping
            // the outer pair of neighbors on a narrow screen.
            readonly property int cardCount: Math.min(win.n, (parent.width - Theme.sp5) / Theme.scale >= 1016 ? 5 : 3)
            readonly property real deckWidth: (344 + Math.max(0, cardCount - 1) * 196) * Theme.scale
            width: paper ? parent.width : carousel ? Math.min(deckWidth, parent.width - Theme.sp5) : Math.min(parent.width - 80, Math.max(body.implicitWidth, slim ? 0 : header.implicitWidth) + (slim ? 20 : 48))
            height: paper ? parent.height * 0.6 : carousel ? Math.min(350 * Theme.scale, parent.height * 0.6) : (slim ? 0 : header.height + 24) + body.implicitHeight + (slim ? 20 : 48)
            radius: paper ? 0 : Theme.panelRadius
            color: Theme.switcherBg
            border.width: 1
            border.color: Theme.surfaceStroke
            opacity: win.p
            scale: Theme.revealScale(win.p, 0.045)
            // header: what this is, how many, and the keys as chips
            RowLayout {
                id: header
                visible: win.layout === "list"
                readonly property int m: 24
                x: m
                y: 20
                width: sheet.width - m * 2
                spacing: 10

                Rectangle {
                    Layout.preferredWidth: 40
                    Layout.preferredHeight: 40
                    radius: Theme.rLg
                    color: Theme.alpha(Theme.accent, 0.2)
                    Rectangle {
                        anchors.centerIn: parent
                        width: 27
                        height: 27
                        radius: 9
                        rotation: -8
                        color: Theme.alpha(Theme.accent2, 0.26)
                    }
                    FIcon { anchors.centerIn: parent; icon: "select_window"; size: 22; fill: 1; color: Theme.accent }
                }
                ColumnLayout {
                    spacing: 0
                    FText { text: I18n.tr("Switch windows"); font.pixelSize: Theme.fsLg; font.weight: Font.Bold }
                    FText { text: win.n + (win.n === 1 ? I18n.tr(" window open") : I18n.tr(" windows open")); dim: true; font.pixelSize: Theme.fsXs }
                }
                Item { Layout.fillWidth: true }
                Repeater {
                    model: [{ k: I18n.tr("Tab"), t: I18n.tr("next") }, { k: "⇧ Tab", t: I18n.tr("back") }, { k: I18n.tr("Alt"), t: I18n.tr("release to switch") }]
                    Rectangle {
                        required property var modelData
                        implicitWidth: chip.implicitWidth + 20
                        implicitHeight: 30
                        radius: Theme.rMd
                        color: modelData.k === "Alt" ? Theme.alpha(Theme.accent, 0.12) : Theme.alpha(Theme.surfaceHigh, 0.7)
                        border.width: 1
                        border.color: Theme.alpha(modelData.k === "Alt" ? Theme.accent : Theme.text, 0.18)
                        Row {
                            id: chip
                            anchors.centerIn: parent
                            spacing: 6
                            Rectangle {
                                anchors.verticalCenter: parent.verticalCenter
                                width: kt.implicitWidth + 10
                                height: 20
                                radius: 8
                                color: Theme.alpha(modelData.k === "Alt" ? Theme.accent : Theme.text, 0.13)
                                FText { id: kt; anchors.centerIn: parent; text: modelData.k; mono: true; font.pixelSize: Theme.fsXs; font.weight: Font.Bold }
                            }
                            FText { anchors.verticalCenter: parent.verticalCenter; text: modelData.t; dim: true; font.pixelSize: Theme.fsXs }
                        }
                    }
                }
            }

            Loader {
                id: body
                width: sheet.carousel ? sheet.width : implicitWidth
                height: sheet.carousel ? sheet.height : implicitHeight
                x: (sheet.width - width) / 2
                y: sheet.carousel ? 0 : sheet.height - height - (sheet.slim ? 10 : 24)
                sourceComponent: ({ cardpaper: paperC, cards: cardsC, list: listC, compact: compactC })[win.layout]
            }
        }

        Component { id: paperC; PaperWindows { sw: win } }
        Component {
            id: cardsC
            WindowCarousel { sw: win; cardCount: sheet.cardCount; deckWidth: sheet.deckWidth }
        }

        // ── list: one window per line ──
        Component {
            id: listC
            ListView {
                id: list
                spacing: 4
                implicitWidth: Math.min(560, win.width - 120)
                implicitHeight: Math.min(contentHeight, 8 * Theme.searchHeight + 7 * spacing, win.height * 0.7)
                width: implicitWidth
                height: implicitHeight
                interactive: contentHeight > height
                model: Switcher.list
                currentIndex: Switcher.index
                highlightMoveDuration: Theme.spatialMotion("panels") ? Theme.motionDuration("fade", "panels") : 0
                clip: true
                delegate: Rectangle {
                    id: lrow
                    required property var modelData
                    required property int index
                    readonly property bool sel: index === Switcher.index
                    readonly property var ws: win.wsOf(modelData)
                    width: list.width
                    height: Theme.searchHeight
                    radius: Theme.cardRadius
                    color: win.itemBg(sel)
                    border.width: win.itemBorderW(sel)
                    border.color: win.itemBorder(sel)
                    Behavior on color { CAnim {} }
                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 12
                        anchors.rightMargin: 12
                        spacing: 12
                        AppIcon { implicitSize: 32; name: Apps.iconFor(lrow.modelData.app_id) }
                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 0
                            FText { Layout.fillWidth: true; text: lrow.modelData.title || win.appName(lrow.modelData); font.weight: Font.DemiBold; elide: Text.ElideRight; color: Theme.text }
                            FText { Layout.fillWidth: true; text: win.appName(lrow.modelData); font.pixelSize: Theme.fsXs; elide: Text.ElideRight; color: win.itemDim(lrow.sel) }
                        }
                        Rectangle {
                            visible: !!lrow.ws
                            implicitWidth: lws.implicitWidth + 16
                            implicitHeight: 24
                            radius: 12
                            color: Theme.alpha(Theme.text, 0.08)
                            FText { id: lws; anchors.centerIn: parent; text: lrow.ws ? (lrow.ws.name || I18n.tr("Workspace ") + lrow.ws.idx) : ""; font.pixelSize: Theme.fsXs; color: Theme.text }
                        }
                    }
                    TapHandler { onTapped: win.pick(lrow.index) }
                    HoverHandler { cursorShape: Qt.PointingHandCursor }
                }
            }
        }

        // ── compact: a slim pill of icons, the picked one opening up with its title ──
        Component {
            id: compactC
            Row {
                spacing: 6
                Repeater {
                    model: Switcher.list
                    Rectangle {
                        id: chipW
                        required property var modelData
                        required property int index
                        readonly property bool sel: index === Switcher.index
                        width: sel ? Math.min(320, 52 + ttl.implicitWidth + 16) : 52
                        height: 52
                        radius: Theme.buttonRadius(width, height)
                        color: win.itemBg(sel)
                        border.width: win.itemBorderW(sel)
                        border.color: win.itemBorder(sel)
                        clip: true
                        Behavior on width { enabled: Theme.spatialMotion("panels"); Anim { area: "panels"; motionRole: "shape"; easing.bezierCurve: Theme.curves.emphasizedDecel } }
                        Behavior on color { CAnim {} }
                        AppIcon {
                            x: 10
                            anchors.verticalCenter: parent.verticalCenter
                            implicitSize: 32
                            name: Apps.iconFor(chipW.modelData.app_id)
                        }
                        FText {
                            id: ttl
                            x: 50
                            anchors.verticalCenter: parent.verticalCenter
                            width: Math.min(implicitWidth, 250)
                            opacity: chipW.sel ? 1 : 0
                            text: chipW.modelData.title || win.appName(chipW.modelData)
                            font.weight: Font.DemiBold
                            elide: Text.ElideRight
                            color: Theme.text
                            Behavior on opacity { Anim { duration: Theme.durShort } }
                        }
                        TapHandler { onTapped: win.pick(chipW.index) }
                        HoverHandler { cursorShape: Qt.PointingHandCursor }
                    }
                }
            }
        }
    }
}
