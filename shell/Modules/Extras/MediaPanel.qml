import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Services.Mpris
import Quickshell.Widgets
import qs.Commons
import qs.Services
import qs.Widgets

// The player that drops out of the bar's media notch (the notch bar style): the
// cover on the left, the track, the visualizer and the controls beside it.
Variants {
    model: Panels.screensFor("media")

    OverlayPanel {
        id: panel
        name: "media"
        hAlign: "center"
        cardWidth: Math.round(460 * Theme.scale)
        cardPadding: Theme.sp3
        readonly property var p: Media.player

        RowLayout {
            width: parent.width
            spacing: Theme.sp4

            Item {
                id: artwork
                clip: true
                Layout.preferredWidth: Math.round(164 * Theme.scale)
                Layout.preferredHeight: Layout.preferredWidth
                Layout.alignment: Qt.AlignVCenter
                // The rounded shader mask is unavailable on Qt's software backend.
                ClippingRectangle {
                    id: mask
                    anchors.fill: parent
                    visible: GraphicsInfo.api !== GraphicsInfo.Software
                    radius: Theme.rXl
                    color: Theme.accentContainer
                }
                Image {
                    id: cover
                    parent: mask.visible ? mask.contentItem : artwork
                    anchors.fill: parent
                    source: Media.art
                    fillMode: Image.PreserveAspectCrop
                    sourceSize: Qt.size(400, 400)
                    asynchronous: true
                }
                FIcon {
                    anchors.centerIn: parent
                    visible: cover.status !== Image.Ready
                    icon: "album"
                    size: Math.round(64 * Theme.scale)
                    color: Theme.onAccentContainer
                }
            }

            ColumnLayout {
                Layout.fillWidth: true
                Layout.minimumWidth: 0
                spacing: Theme.sp1

                // the player; a click goes to the next one when several are open
                RowLayout {
                    Layout.fillWidth: true
                    visible: Media.active
                    spacing: Theme.sp1
                    FIcon { icon: "music_note"; size: Theme.fsMd; color: Theme.accent }
                    FText {
                        Layout.fillWidth: true
                        text: Media.nameOf(panel.p)
                        dim: true
                        font.pixelSize: Theme.fsXs
                        elide: Text.ElideRight
                    }
                    FIconButton {
                        visible: Media.players.length > 1
                        size: Math.round(24 * Theme.scale)
                        icon: "swap_horiz"
                        accessibleName: I18n.tr("Next player")
                        onClicked: Media.cycle()
                    }
                }
                FText {
                    Layout.fillWidth: true
                    text: Media.active ? Media.title : I18n.tr("Nothing playing")
                    font.pixelSize: Theme.fsLg
                    font.weight: Font.Bold
                    elide: Text.ElideRight
                }
                FText {
                    Layout.fillWidth: true
                    text: Media.active ? Media.artist : I18n.tr("Start something in any MPRIS-capable player")
                    wrapMode: Media.active ? Text.NoWrap : Text.Wrap
                    dim: true
                    font.pixelSize: Theme.fsSm
                    elide: Text.ElideRight
                }

                Loader {
                    Layout.fillWidth: true
                    Layout.preferredHeight: Math.round(26 * Theme.scale)
                    active: panel.visible && Media.active && Cava.available && Settings.data.visualizer.enabled
                    visible: active
                    sourceComponent: Spectrum {
                        count: Math.max(12, Math.floor(width / 7))
                        style: "mirror"
                        Component.onCompleted: Cava.users++
                        Component.onDestruction: Cava.users = Math.max(0, Cava.users - 1)
                    }
                }
                FSeekBar {
                    Layout.fillWidth: true
                    visible: Media.active && Media.length > 0
                    playing: Media.playing
                    position: Media.position
                    length: Media.length
                    seekable: panel.p?.canSeek ?? false
                    onSeek: f => Media.seek(f)
                }
                RowLayout {
                    Layout.fillWidth: true
                    visible: Media.active && Media.length > 0
                    FText { text: Media.fmt(Media.position); mono: true; dim: true; font.pixelSize: Theme.fsXs }
                    Item { Layout.fillWidth: true }
                    FText { text: Media.fmt(Media.length); mono: true; dim: true; font.pixelSize: Theme.fsXs }
                }

                RowLayout {
                    visible: Media.active
                    Layout.alignment: Qt.AlignHCenter
                    spacing: Theme.sp2
                    FIconButton {
                        visible: panel.p?.shuffleSupported ?? false
                        icon: "shuffle"
                        accessibleName: I18n.tr("Shuffle")
                        iconColor: panel.p?.shuffle ? Theme.accent : Theme.textDim
                        onClicked: panel.p.shuffle = !panel.p.shuffle
                    }
                    FIconButton {
                        icon: "skip_previous"
                        accessibleName: I18n.tr("Previous track")
                        disabled: !panel.p?.canGoPrevious
                        onClicked: Media.previous()
                    }
                    FIconButton {
                        icon: Media.playing ? "pause" : "play_arrow"
                        accessibleName: Media.playing ? I18n.tr("Pause") : I18n.tr("Play")
                        size: Math.round(40 * Theme.scale)
                        radius: height / 2
                        active: true
                        disabled: !panel.p?.canTogglePlaying
                        onClicked: Media.toggle()
                    }
                    FIconButton {
                        icon: "skip_next"
                        accessibleName: I18n.tr("Next track")
                        disabled: !panel.p?.canGoNext
                        onClicked: Media.next()
                    }
                    FIconButton {
                        visible: panel.p?.loopSupported ?? false
                        icon: panel.p?.loopState === MprisLoopState.Track ? "repeat_one" : "repeat"
                        accessibleName: I18n.tr("Repeat")
                        iconColor: (panel.p?.loopState ?? MprisLoopState.None) !== MprisLoopState.None ? Theme.accent : Theme.textDim
                        onClicked: panel.p.loopState = panel.p.loopState === MprisLoopState.None ? MprisLoopState.Playlist : panel.p.loopState === MprisLoopState.Playlist ? MprisLoopState.Track : MprisLoopState.None
                    }
                }
            }
        }
    }
}
