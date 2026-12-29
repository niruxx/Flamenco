import QtQuick
import QtQuick.Layouts
import Quickshell.Widgets
import qs.Commons
import qs.Services
import qs.Widgets

// What's playing, compact: the cover, the track, and the buttons at the bottom right.
Item {
    id: root
    property real k: 1
    property var spec
    property bool editing: false
    implicitWidth: Math.round(216 * k * Theme.scale)
    implicitHeight: Math.round(72 * k * Theme.scale)

    RowLayout {
        anchors.fill: parent
        spacing: Math.round(Theme.sp3 * root.k)
        ClippingRectangle {
            Layout.fillHeight: true
            Layout.preferredWidth: height
            radius: Theme.rLg
            color: Theme.alpha(Theme.accent, 0.2)
            FIcon { anchors.centerIn: parent; visible: art.status !== Image.Ready; icon: Media.active ? "music_note" : "music_off"; size: Math.round(30 * root.k * Theme.scale); color: Theme.accent }
            Image { id: art; anchors.fill: parent; source: Media.art; sourceSize: Qt.size(256, 256); fillMode: Image.PreserveAspectCrop; asynchronous: true }
        }
        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 0
            FText { Layout.fillWidth: true; text: Media.active ? Media.title : I18n.tr("Nothing playing"); font.weight: Font.DemiBold; font.pixelSize: Math.round(Theme.fsMd * root.k); elide: Text.ElideRight }
            FText { Layout.fillWidth: true; visible: Media.active && text !== ""; text: Media.artist; dim: true; font.pixelSize: Math.round(Theme.fsXs * root.k); elide: Text.ElideRight }
            Item { Layout.fillHeight: true }
            Row {
                Layout.alignment: Qt.AlignRight
                visible: Media.active
                enabled: !root.editing
                spacing: 2
                readonly property int size: Math.round(30 * root.k * Theme.scale)
                FIconButton { icon: "skip_previous"; accessibleName: I18n.tr("Previous track"); size: parent.size; onClicked: Media.previous() }
                FIconButton { icon: Media.playing ? "pause" : "play_arrow"; accessibleName: Media.playing ? I18n.tr("Pause") : I18n.tr("Play"); size: parent.size; active: true; onClicked: Media.toggle() }
                FIconButton { icon: "skip_next"; accessibleName: I18n.tr("Next track"); size: parent.size; onClicked: Media.next() }
            }
        }
    }
}
