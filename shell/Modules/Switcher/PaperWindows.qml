import QtQuick
import qs.Commons
import qs.Services
import qs.Widgets

PathView {
    id: view
    required property var sw
    readonly property real cardHeight: Math.min(height * 0.89, width * 0.54)
    readonly property real cardWidth: cardHeight * 0.58
    model: sw.shown || sw.p > 0.01 ? Switcher.list : []
    pathItemCount: Math.max(1, Math.min(count, 7))
    preferredHighlightBegin: 0.5
    preferredHighlightEnd: 0.5
    highlightRangeMode: PathView.StrictlyEnforceRange
    highlightMoveDuration: Theme.spatialMotion("panels") ? Theme.motionDuration("move", "panels") : 0
    currentIndex: Switcher.index
    interactive: false
    path: PaperPath {
        cx: view.width / 2
        cy: view.height / 2
        cardWidth: view.cardWidth
        cardCount: view.pathItemCount
        stacked: false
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
        stacked: false
        outlineColor: view.sw.itemBorder(index === Switcher.index)
        outlineWidth: view.sw.itemBorderW(index === Switcher.index)
        distance: PathView.distance ?? 0
        visible: PathView.onPath
        WindowPreview {
            id: preview
            anchors.fill: parent
            windowInfo: card.modelData
            capturing: view.sw.shown && view.sw.previews
        }
        AppIcon {
            anchors.centerIn: parent
            visible: !preview.ready
            implicitSize: Math.min(96, card.width * 0.42)
            name: Apps.iconFor(card.modelData.app_id)
        }
        Rectangle {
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
}
