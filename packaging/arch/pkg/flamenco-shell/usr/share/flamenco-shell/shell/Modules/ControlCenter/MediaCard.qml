import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Services
import qs.Widgets

// One toggle row, outside the editable grid so it stays below every control.
Rectangle {
    id: root
    signal openPlayer()
    implicitHeight: Math.round(56 * Theme.scale)
    radius: Theme.rLg
    color: Theme.alpha(Theme.accent, 0.12)

    RowLayout {
        anchors.fill: parent
        anchors.margins: Math.round(6 * Theme.scale)
        spacing: Theme.sp2

        Rectangle {
            clip: true
            Layout.preferredWidth: parent.height
            Layout.preferredHeight: parent.height
            radius: Theme.rMd
            color: Theme.accentContainer
            Image {
                id: art
                anchors.fill: parent
                source: Media.art
                sourceSize: Qt.size(128, 128)
                asynchronous: true
                fillMode: Image.PreserveAspectCrop
            }
            FIcon {
                anchors.centerIn: parent
                visible: art.status !== Image.Ready
                icon: "music_note"
                color: Theme.onAccentContainer
            }
            StateLayer { onClicked: root.openPlayer() }
        }

        ColumnLayout {
            Layout.fillWidth: true
            Layout.minimumWidth: 0
            spacing: 0
            FText {
                Layout.fillWidth: true
                text: Media.active ? Media.title : I18n.tr("Nothing playing")
                font.weight: Font.DemiBold
                font.pixelSize: Theme.fsSm
                elide: Text.ElideRight
            }
            FText {
                Layout.fillWidth: true
                text: Media.artist || I18n.tr("Media")
                font.pixelSize: Theme.fsXs
                dim: true
                elide: Text.ElideRight
            }
            FSeekBar {
                Layout.fillWidth: true
                Layout.minimumWidth: 0
                Layout.preferredHeight: 12
                visible: Media.length > 0
                playing: Media.playing
                position: Media.position
                length: Media.length
                seekable: Media.player?.canSeek ?? false
                onSeek: f => Media.seek(f)
            }
        }

        Row {
            FIconButton {
                icon: "skip_previous"
                accessibleName: I18n.tr("Previous track")
                disabled: !Media.player?.canGoPrevious
                onClicked: Media.previous()
            }
            FIconButton {
                icon: Media.playing ? "pause" : "play_arrow"
                accessibleName: Media.playing ? I18n.tr("Pause") : I18n.tr("Play")
                active: true
                disabled: !Media.player?.canTogglePlaying
                onClicked: Media.toggle()
            }
            FIconButton {
                icon: "skip_next"
                accessibleName: I18n.tr("Next track")
                disabled: !Media.player?.canGoNext
                onClicked: Media.next()
            }
        }
    }
}
