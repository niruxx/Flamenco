import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Services
import qs.Widgets

Item {
    id: root
    required property var sw
    readonly property int count: Switcher.list.length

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
        readonly property real ratio: Math.min(1, root.height / height, root.width / 360)
        width: root.width / ratio
        height: 350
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
                y: 164 - height / 2
                radius: Theme.rLg
                color: hover.hovered && !selected ? Theme.alpha(Theme.accent, 0.08) : root.sw.itemBg(selected)
                border.width: root.sw.itemBorderW(selected)
                border.color: root.sw.itemBorder(selected)
                z: selected ? 1 : 0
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
                        text: I18n.tr("Alt + Tab\n↵ Switch")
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
                    color: Theme.surfaceHigh
                    WindowPreview {
                        id: shot
                        anchors.fill: parent
                        windowInfo: card.modelData
                        capturing: root.sw.shown && root.sw.previews
                    }
                    AppIcon {
                        visible: !shot.ready
                        anchors.centerIn: parent
                        implicitSize: card.selected ? 64 : 44
                        name: Apps.iconFor(card.modelData.app_id)
                    }
                }
                Pill {
                    x: card.pad
                    y: card.height - 37
                    width: Math.min(implicitWidth, memory.visible ? memory.x - x - 5 : card.width - 2 * x)
                    text: (card.selected ? I18n.tr("Active • ") : "") + (card.workspace?.name || I18n.tr("Workspace ") + (card.workspace?.idx ?? "—"))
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
            y: 326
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
    }
}
