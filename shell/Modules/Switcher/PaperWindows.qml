import QtQuick
import qs.Commons
import qs.Services
import qs.Widgets

PathView {
    id: view
    required property var sw
    readonly property bool profiles: sw.layout === "profiles"
    readonly property bool stacked: profiles || sw.layout === "stacked"
    readonly property real cardHeight: profiles ? height * 250 / 432 : Math.min(height * 0.89, width * (stacked ? 0.37 : 0.54))
    readonly property real cardWidth: profiles ? width * 444 / 832 : cardHeight * (stacked ? 1.2 : 0.58)
    model: sw.shown || sw.p > 0.01 ? Switcher.list : []
    pathItemCount: Math.max(1, Math.min(count, profiles ? 3 : stacked ? 9 : 7))
    preferredHighlightBegin: 0.5
    preferredHighlightEnd: 0.5
    highlightRangeMode: PathView.StrictlyEnforceRange
    highlightMoveDuration: Theme.motionDuration("move", "panels")
    currentIndex: Switcher.index
    interactive: false
    path: PaperPath {
        cx: view.width / 2
        cy: view.profiles ? view.height * 197 / 432 : view.height / 2
        cardWidth: view.profiles ? view.cardWidth * 0.9 : view.cardWidth
        cardCount: view.pathItemCount
        stacked: view.stacked
    }
    WheelSteps { id: steps; sideways: true }
    WheelHandler {
        onWheel: event => {
            const n = steps.take(event);
            if (n) Switcher.step(-Math.sign(n));
        }
    }
    delegate: PaperCard {
        id: card
        required property var modelData
        required property int index
        width: view.cardWidth
        height: view.cardHeight
        stacked: view.stacked
        profiles: view.profiles
        distance: PathView.distance ?? 0
        opacity: profiles ? Math.min(1, Math.max(0, 3 - 2 * Math.abs(distance))) : 1
        visible: PathView.onPath
        Rectangle {
            anchors.fill: parent
            visible: card.profiles
            gradient: Gradient {
                orientation: Gradient.Horizontal
                GradientStop { position: 0; color: Qt.tint("#aa90e2", Qt.rgba(0.03, 0.46, 0.39, Math.max(0, -card.distance))) }
                GradientStop { position: 0.48; color: "#21143f" }
                GradientStop { position: 1; color: Qt.tint("#5538a6", Qt.rgba(0.19, 0.35, 0.69, Math.max(0, card.distance))) }
            }
        }
        WindowPreview {
            id: preview
            anchors.fill: parent
            windowInfo: card.modelData
            capturing: view.sw.shown && view.sw.previews
        }
        AppIcon {
            anchors.centerIn: parent
            anchors.horizontalCenterOffset: card.profiles ? card.width * 0.29 * Math.max(-1, Math.min(1, card.distance)) : 0
            visible: !preview.ready
            implicitSize: Math.min(96, card.width * (card.profiles ? 0.22 : 0.42))
            name: Apps.iconFor(card.modelData.app_id)
        }
        Rectangle {
            visible: !card.profiles
            anchors.bottom: parent.bottom
            width: parent.width
            height: caption.implicitHeight + 24
            gradient: Gradient {
                GradientStop { position: 0; color: "transparent" }
                GradientStop { position: 0.55; color: "#cd09090c" }
            }
        }
        Column {
            id: caption
            visible: !card.profiles
            anchors.bottom: parent.bottom
            width: parent.width
            padding: 14
            FText {
                width: parent.width - 28
                text: view.sw.appName(card.modelData)
                color: "white"
                font.bold: true
                elide: Text.ElideRight
            }
            FText {
                width: parent.width - 28
                text: card.modelData.title ?? ""
                elide: Text.ElideRight
                color: "#ccffffff"
            }
        }
        MouseArea {
            anchors.fill: parent
            cursorShape: Qt.PointingHandCursor
            onClicked: view.sw.pick(card.index)
        }
    }

    Row {
        id: label
        visible: view.profiles && !!Switcher.selected
        anchors.horizontalCenter: parent.horizontalCenter
        y: view.height * 335 / 432
        spacing: 9 * unit
        readonly property real unit: Math.max(0.65, view.width / 832)
        FText {
            anchors.verticalCenter: parent.verticalCenter
            text: Switcher.selected ? view.sw.appName(Switcher.selected) || Switcher.selected.title || "" : ""
            width: Math.min(implicitWidth, view.width * 0.75 - (badge.visible ? badge.width + label.spacing : 0))
            elide: Text.ElideRight
            font.pixelSize: Math.round(20 * label.unit)
            font.weight: Font.Medium
            color: "#d3bcff"
        }
        Rectangle {
            id: badge
            visible: !!Switcher.selected && Switcher.selected.id === Niri.focusedWindowId
            anchors.verticalCenter: parent.verticalCenter
            width: status.implicitWidth + 16 * label.unit
            height: 24 * label.unit
            radius: 8 * label.unit
            color: "#645f6c"
            FText {
                id: status
                anchors.centerIn: parent
                text: "✓ " + I18n.tr("Active")
                font.pixelSize: Math.round(12 * label.unit)
                color: "#ffffff"
            }
        }
    }
}
