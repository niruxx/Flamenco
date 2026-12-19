import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import qs.Commons
import qs.Services
import qs.Widgets

Item {
    id: root
    required property var sw
    property string query: ""
    readonly property int count: Switcher.list.length
    readonly property int spaces: new Set(Switcher.list.map(w => w.workspace_id)).size
    Connections {
        target: Switcher
        function onOpenChanged() { root.query = ""; }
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
                (sw.appName(w) + " " + w.title).toLowerCase().includes(query.toLowerCase()));
            if (match >= 0)
                Switcher.index = match;
        }
        return true;
    }

    component Label: FText {
        color: Theme.text
        font.pixelSize: 12
        elide: Text.ElideRight
        maximumLineCount: 1
    }

    component Pill: Rectangle {
        property alias text: label.text
        property string symbol: ""
        implicitWidth: label.implicitWidth + 16 + (symbol ? 18 : 0)
        implicitHeight: 23
        radius: Theme.rMd
        color: Theme.alpha(Theme.accent, 0.13)
        FIcon {
            visible: !!parent.symbol
            x: 8
            anchors.verticalCenter: parent.verticalCenter
            icon: parent.symbol
            color: Theme.text
            size: 13
        }
        Label {
            id: label
            x: parent.symbol ? 26 : 8
            width: parent.width - x - 8
            height: parent.height
            font.pixelSize: 11
        }
    }

    Item {
        id: frame
        anchors.centerIn: parent
        readonly property real ratio: Math.min(1, root.height / 482, root.width / 360)
        width: root.width / ratio
        height: 482
        scale: ratio
        clip: true

        Rectangle {
            anchors.fill: parent
            anchors.margins: 1
            radius: 17
            gradient: Gradient {
                orientation: Gradient.Horizontal
                GradientStop { position: 0; color: "transparent" }
                GradientStop { position: 0.48; color: Theme.alpha(Theme.accent, 0.10) }
                GradientStop { position: 1; color: "transparent" }
            }
        }
        Pill {
            x: 18
            y: 22
            height: 28
            symbol: "select_window"
            width: 29
        }
        Label {
            anchors.horizontalCenter: parent.horizontalCenter
            y: 17
            font.pixelSize: 17
            text: I18n.tr("Switch Windows")
        }
        Pill {
            anchors.horizontalCenter: parent.horizontalCenter
            y: 37
            color: "transparent"
            symbol: "keyboard"
            text: "Alt + Tab"
            opacity: 0.75
        }
        Row {
            anchors.right: parent.right
            anchors.rightMargin: 18
            y: 22
            spacing: 10
            Pill {
                visible: frame.width >= 800
                height: 28
                symbol: "grid_view"
                text: I18n.tr("Grid View • All Workspaces")
            }
            Pill {
                height: 28
                width: root.query && frame.width >= 920 ? 158 : 90
                symbol: "search"
                text: root.query || I18n.tr("Search: …")
            }
        }

        Repeater {
            id: parentRepeater
            // Show at most three neighbors per side. With six windows the
            // opposite window peeks in at both edges of the strip.
            model: root.sw.shown || root.sw.p > 0.01 ? (root.count === 6 ? 7 : Math.min(root.count, 7)) : 0
            Rectangle {
                id: card
                required property int index
                readonly property int offset: index - Math.floor((parentRepeater.count - 1) / 2)
                readonly property int windowIndex: (Switcher.index + offset + root.count) % Math.max(1, root.count)
                readonly property var modelData: Switcher.list[windowIndex] ?? ({})
                readonly property bool selected: offset === 0
                readonly property var workspace: root.sw.wsOf(modelData)
                readonly property int pad: selected ? 16 : 14
                width: selected ? 284 : 180
                height: selected ? 294 : 220
                x: frame.width / 2 - width / 2 + offset * 194 + Math.sign(offset) * 54
                y: 240 - height / 2
                radius: Theme.rLg
                color: selected ? Theme.alpha(Theme.accent, 0.30) : hover.hovered ? Theme.alpha(Theme.accent, 0.19) : Theme.alpha(Theme.text, 0.07)
                border.width: selected ? 2 : 1
                border.color: selected ? Theme.accent : Theme.alpha(Theme.accent, 0.24)
                z: selected ? 1 : 0
                Rectangle {
                    visible: card.selected
                    anchors.fill: parent
                    anchors.margins: -5
                    radius: parent.radius + 5
                    color: "transparent"
                    border.width: 5
                    border.color: Theme.alpha(Theme.accent, 0.17)
                }
                AppIcon {
                    x: card.pad
                    y: 15
                    implicitSize: card.selected ? 36 : 24
                    name: Apps.iconFor(card.modelData.app_id)
                }
                Label {
                    x: card.selected ? 60 : 46
                    y: card.selected ? 17 : 19
                    width: card.width - x - (card.selected ? 82 : 12)
                    font.pixelSize: card.selected ? 15 : 12
                    text: root.sw.appName(card.modelData)
                }
                Label {
                    visible: card.selected
                    x: 60
                    y: 37
                    font.pixelSize: 11
                    opacity: 0.8
                    text: card.modelData.xwayland ? "XWayland" : "Wayland"
                }
                Rectangle {
                    visible: card.selected
                    x: 210
                    y: 16
                    width: 58
                    height: 40
                    radius: 8
                    color: Theme.alpha(Theme.text, 0.10)
                    Label {
                        anchors.centerIn: parent
                        font.pixelSize: 11
                        maximumLineCount: 2
                        horizontalAlignment: Text.AlignHCenter
                        text: "Alt + Tab\n↵ Switch"
                    }
                }
                Label {
                    x: card.pad
                    y: card.selected ? 65 : 159
                    width: card.width - 2 * x
                    font.pixelSize: card.selected ? 14 : 12
                    text: card.modelData.title || root.sw.appName(card.modelData)
                }
                Rectangle {
                    clip: true
                    x: card.pad
                    y: card.selected ? 95 : 51
                    width: card.width - 2 * x
                    height: card.selected ? 147 : 99
                    radius: 5
                    color: "#09090d"
                    Loader {
                        id: shot
                        anchors.fill: parent
                        readonly property var sourceWindow: card.visible && root.sw.shown && root.sw.previews
                            ? ToplevelManager.toplevels.values.find(t => t.appId === card.modelData.app_id && t.title === card.modelData.title) ?? null : null
                        active: !!sourceWindow
                        sourceComponent: ScreencopyView {
                            captureSource: shot.sourceWindow
                            live: false
                        }
                    }
                    AppIcon {
                        visible: !shot.item?.hasContent
                        anchors.centerIn: parent
                        implicitSize: card.selected ? 64 : 44
                        name: Apps.iconFor(card.modelData.app_id)
                    }
                }
                Pill {
                    x: card.pad
                    y: card.height - 37
                    width: Math.min(implicitWidth, memory.visible ? memory.x - x - 5 : card.width - 2 * x)
                    text: (card.selected ? "Active • " : "") + (card.workspace?.name || "Workspace " + (card.workspace?.idx ?? "—"))
                }
                FileView {
                    id: status
                    path: card.selected && card.modelData.pid > 0 ? "/proc/" + card.modelData.pid + "/status" : ""
                    printErrors: false
                    onPathChanged: memory.text = ""
                    onLoaded: {
                        const kb = Number(/VmRSS:\s+(\d+)/.exec(text())?.[1] ?? 0);
                        memory.text = kb >= 1048576 ? (kb / 1048576).toFixed(1) + " GB" : kb ? Math.round(kb / 1024) + " MB" : "";
                    }
                }
                Pill {
                    id: memory
                    visible: card.selected && !!text
                    symbol: "memory"
                    x: card.width - width - 44
                    y: card.height - 37
                }
                Pill {
                    visible: card.selected
                    x: card.width - 39
                    y: card.height - 37
                    width: 25
                    FIcon { anchors.centerIn: parent; icon: "select_window"; size: 13; color: Theme.text }
                }
                HoverHandler { id: hover; cursorShape: Qt.PointingHandCursor }
                TapHandler { onTapped: root.sw.pick(card.windowIndex) }
            }
        }

        Row {
            anchors.horizontalCenter: parent.horizontalCenter
            y: 411
            spacing: 7
            Repeater {
                model: Math.min(root.count, 12)
                Rectangle {
                    required property int index
                    readonly property bool current: index === Math.min(Switcher.index, 11)
                    width: current ? 30 : 12
                    height: 8
                    radius: 4
                    color: current ? Theme.accent : Theme.alpha(Theme.text, 0.32)
                }
            }
        }
        Label {
            x: 18
            y: 448
            visible: frame.width > 520
            opacity: 0.76
            font.pixelSize: 11
            text: root.count + (root.count === 1 ? " window" : " windows") + " across " + root.spaces + (root.spaces === 1 ? " workspace" : " workspaces")
        }
        Pill {
            anchors.right: parent.right
            anchors.rightMargin: 18
            y: 441
            height: 28
            text: I18n.tr("⇥  Tab to navigate    │    ↵  Select    │    Esc Cancel")
        }
    }
}
