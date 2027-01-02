import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Services
import qs.Widgets

Item {
    id: root
    required property var sw
    required property int cardCount
    required property real deckWidth
    readonly property int count: Switcher.list.length

    // Move the strip, keeping each preview on its card until it wraps past
    // the edge. An unbounded position makes last → first a single step.
    property real position: 0
    readonly property bool showing: sw.shown
    function align(animate) {
        glide.stop();
        let distance = count ? (Switcher.index - position) % count : 0;
        if (Math.abs(distance) > count / 2)
            distance -= Math.sign(distance) * count;
        if (!animate || count < 2 || !Theme.spatialMotion("panels") || glide.duration === 0 || Math.abs(distance) > 2) {
            position = Switcher.index;
            return;
        }
        glide.to = Math.round(position + distance);
        glide.start();
    }
    Component.onCompleted: align(false)
    onCountChanged: align(false)
    onShowingChanged: if (showing) align(false)
    Connections {
        target: Switcher
        function onIndexChanged() { root.align(root.showing); }
    }
    Anim {
        id: glide
        target: root
        property: "position"
        area: "panels"
        motionRole: "shape"
        easing.bezierCurve: Theme.curves.emphasizedDecel
    }

    component Badge: Rectangle {
        property alias text: label.text
        property string symbol: ""
        implicitWidth: Math.ceil(label.implicitWidth) + 2 * Theme.sp2 + (symbol ? Theme.iconSize : 0)
        implicitHeight: Theme.fsXs + Theme.sp3
        radius: Theme.buttonRadius(width, height)
        color: Theme.alpha(Theme.text, 0.08)
        FIcon {
            visible: !!parent.symbol
            x: Theme.sp2
            anchors.verticalCenter: parent.verticalCenter
            icon: parent.symbol
            size: Theme.fsMd
        }
        FText {
            id: label
            x: Theme.sp2 + (parent.symbol ? Theme.iconSize : 0)
            width: Math.max(0, parent.width - x - Theme.sp2)
            height: parent.height
            font.pixelSize: Theme.fsXs
            elide: Text.ElideRight
        }
    }

    Item {
        id: frame
        anchors.centerIn: parent
        readonly property real ratio: Math.max(0.01, Math.min(1, root.height / height, root.width / root.deckWidth))
        width: root.width / ratio
        height: 350 * Theme.scale
        scale: ratio
        clip: true

        // Keep the selected window centered when the whole strip won't fit.
        // With an even number of cards there is one more neighbor on the right.
        readonly property real stride: 196 * Theme.scale
        readonly property real center: width / 2 - (root.cardCount % 2 === 0 ? stride / 2 : 0)
        Repeater {
            id: cards
            model: root.sw.shown || root.sw.p > 0.01 ? root.cardCount : 0
            Rectangle {
                id: card
                required property int index
                readonly property int middle: Math.floor((root.cardCount - 1) / 2)
                readonly property int span: Math.max(1, root.cardCount)
                readonly property int slot: index - middle - span * Math.floor((index - root.position + 0.5) / span)
                readonly property real offset: slot - root.position
                readonly property real emphasis: Math.max(0, 1 - Math.abs(offset))
                readonly property int windowIndex: root.count ? ((slot % root.count) + root.count) % root.count : 0
                readonly property var modelData: Switcher.list[windowIndex] ?? ({})
                readonly property bool selected: windowIndex === Switcher.index
                readonly property var workspace: root.sw.wsOf(modelData)
                readonly property string app: root.sw.appName(modelData) || modelData.title || ""
                readonly property string icon: Apps.iconFor(modelData.app_id) || ""
                // Fade only the outer half slot where the delegate changes windows.
                readonly property real edgeDistance: Math.min(offset + middle, span - 1 - middle - offset)
                opacity: Math.max(0, Math.min(1, 1 + 2 * edgeDistance))
                enabled: opacity > 0
                width: (184 + 112 * emphasis) * Theme.scale
                height: (234 + 60 * emphasis) * Theme.scale
                x: frame.center - width / 2 + offset * frame.stride + Math.max(-1, Math.min(1, offset)) * 56 * Theme.scale
                y: 164 * Theme.scale - height / 2
                radius: Theme.cardRadius + emphasis * (Theme.rXxl - Theme.cardRadius)
                color: hover.hovered && !selected ? Theme.surfaceHighest : root.sw.itemBg(selected)
                border.width: root.sw.itemBorderW(selected)
                border.color: root.sw.itemBorder(selected)
                Behavior on color { CAnim {} }
                Accessible.role: Accessible.Button
                Accessible.name: app + " " + (modelData.title || "")
                Accessible.onPressAction: root.sw.pick(windowIndex)
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: card.selected ? Theme.sp4 : Theme.sp3
                    spacing: Theme.sp2
                    RowLayout {
                        Layout.fillWidth: true
                        spacing: Theme.sp2
                        AppIcon {
                            visible: shot.ready
                            implicitSize: card.selected ? Theme.sp6 : Theme.sp5
                            name: card.icon
                            fallbackLabel: card.app
                        }
                        FText {
                            Layout.fillWidth: true
                            text: card.app
                            font.weight: Font.DemiBold
                            font.pixelSize: card.selected ? Theme.fsLg : Theme.fsMd
                            color: card.selected ? Theme.onAccentContainer : Theme.text
                            elide: Text.ElideRight
                        }
                        FText {
                            visible: card.selected
                            text: card.modelData.xwayland ? "XWayland" : "Wayland"
                            font.pixelSize: Theme.fsXs
                            dim: true
                        }
                        FIcon {
                            visible: card.selected
                            icon: "check_circle"
                            fill: 1
                            color: Theme.accent
                        }
                    }
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true
                        radius: card.selected ? Theme.cardRadius : Theme.rXl
                        color: Theme.surface
                        WindowPreview {
                            id: shot
                            anchors.fill: parent
                            anchors.margins: Math.ceil(parent.radius / 3)
                            windowInfo: card.modelData
                            capturing: root.sw.shown && root.sw.previews
                        }
                        AppIcon {
                            visible: !shot.ready
                            anchors.centerIn: parent
                            implicitSize: Math.min(parent.height, (card.selected ? 72 : 48) * Theme.scale)
                            name: card.icon
                            fallbackLabel: card.app
                        }
                    }
                    FText {
                        Layout.fillWidth: true
                        text: card.modelData.title || card.app
                        font.pixelSize: card.selected ? Theme.fsMd : Theme.fsSm
                        color: card.selected ? Theme.onAccentContainer : Theme.text
                        elide: Text.ElideRight
                    }
                    RowLayout {
                        Layout.fillWidth: true
                        spacing: Theme.sp1
                        Badge {
                            Layout.minimumWidth: 0
                            Layout.maximumWidth: implicitWidth
                            Layout.fillWidth: true
                            text: card.workspace?.name || I18n.tr("Workspace ") + (card.workspace?.idx ?? "—")
                        }
                        Item { Layout.fillWidth: true; Layout.preferredWidth: 0 }
                        Badge {
                            id: memory
                            visible: card.selected && !!text
                            symbol: "memory"
                        }
                    }
                }
                FileView {
                    path: card.selected && card.modelData.pid > 0 ? "/proc/" + card.modelData.pid + "/status" : ""
                    printErrors: false
                    onPathChanged: memory.text = ""
                    onLoaded: {
                        const kb = Number(/VmRSS:\s+(\d+)/.exec(text())?.[1] ?? 0);
                        memory.text = kb >= 1048576 ? (kb / 1048576).toFixed(1) + " GB" : kb ? Math.round(kb / 1024) + " MB" : "";
                    }
                }
                HoverHandler { id: hover; cursorShape: Qt.PointingHandCursor }
                TapHandler { onTapped: root.sw.pick(card.windowIndex) }
            }
        }

        Row {
            anchors.horizontalCenter: parent.horizontalCenter
            y: 326 * Theme.scale
            spacing: Theme.sp2
            Repeater {
                model: Math.min(root.count, 12)
                Rectangle {
                    required property int index
                    readonly property bool current: index === Math.min(Switcher.index, 11)
                    width: current ? Theme.sp6 : Theme.sp2
                    height: Theme.sp2
                    radius: Theme.buttonRadius(width, height)
                    color: current ? Theme.accent : Theme.alpha(Theme.text, 0.32)
                    Behavior on width { enabled: Theme.spatialMotion("panels"); Anim { area: "panels"; motionRole: "feedback" } }
                }
            }
        }
    }
}
