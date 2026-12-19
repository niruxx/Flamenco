import QtQuick
import Quickshell.Widgets
import qs.Commons
import qs.Services
import qs.Widgets

BarChip {
    id: root
    property string screenName
    property int barLevel: 0
    property bool barVisible: Media.active && barLevel < 3
    readonly property int side: Math.max(12, cross - 6)
    readonly property bool showTrack: !vertical && barLevel < 1
    readonly property bool showProgress: showTrack && cross >= 26 && Media.length > 0
    padding: 4
    radius: Math.min(width, height) / 2
    interactiveContent: true
    highlighted: Panels.current === "control" && Panels.controlDetail === "media"
    color: Theme.alpha(Theme.accent, highlighted ? 0.26 : 0.13)
    onClicked: Panels.openDashboard("media", screenName, root)
    onMiddleClicked: Media.toggle()
    onRightClicked: Media.next()

    BarFlow {
        spacing: root.vertical ? 3 : 8
        Item {
            id: artwork
            width: root.side
            height: width
            clip: true
            // The rounded shader mask is unavailable on Qt's software backend.
            ClippingRectangle {
                id: mask
                anchors.fill: parent
                visible: GraphicsInfo.api !== GraphicsInfo.Software
                radius: width * 0.36
                color: Theme.accentContainer
            }
            Image {
                id: cover
                parent: mask.visible ? mask.contentItem : artwork
                anchors.fill: parent
                source: Media.art
                fillMode: Image.PreserveAspectCrop
                asynchronous: true
                sourceSize: Qt.size(96, 96)
            }
            FIcon {
                anchors.centerIn: parent
                visible: cover.status !== Image.Ready
                icon: "music_note"
                color: Theme.onAccentContainer
                size: Math.round(root.side * 0.6)
            }
        }

        Item {
            visible: root.showTrack
            width: Math.max(132, Math.min(214, track.implicitWidth))
            height: root.cross - 2
            FText {
                id: track
                width: parent.width
                height: parent.height - (root.showProgress ? progress.height : 0)
                text: Media.title + (Media.artist ? "  ·  " + Media.artist : "")
                elide: Text.ElideRight
                font.weight: Font.DemiBold
                font.pixelSize: Math.min(Theme.fsSm, Math.max(10, height - 3))
            }
            FSeekBar {
                id: progress
                visible: root.showProgress
                anchors.bottom: parent.bottom
                width: parent.width
                height: Math.min(12, Math.round(parent.height * 0.36))
                hitMargin: 1
                motionArea: "bar"
                playing: Media.playing
                position: Media.position
                length: Media.length
                seekable: Media.player?.canSeek ?? false
                onSeek: f => Media.seek(f)
            }
        }

        Loader {
            active: root.barVisible && root.visible && root.barLevel < 1 && Cava.available && Settings.data.visualizer.enabled && Media.playing
            visible: active
            width: root.vertical ? root.side : 36
            height: root.vertical ? 36 : root.side - 4
            sourceComponent: Spectrum {
                count: 9
                style: "mirror"
                vertical: root.vertical
                Component.onCompleted: Cava.users++
                Component.onDestruction: Cava.users = Math.max(0, Cava.users - 1)
            }
        }

        FIconButton {
            size: root.side
            icon: Media.playing ? "pause" : "play_arrow"
            accessibleName: Media.playing ? I18n.tr("Pause") : I18n.tr("Play")
            active: true
            radius: size * (Media.playing ? 0.34 : 0.5)
            Behavior on radius { Anim { area: "bar"; motionRole: "feedback" } }
            onClicked: Media.toggle()
            onMiddleClicked: Media.toggle()
            onRightClicked: Media.next()
        }
    }
}
