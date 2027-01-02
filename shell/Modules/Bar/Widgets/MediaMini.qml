import QtQuick
import Quickshell.Widgets
import qs.Commons
import qs.Services
import qs.Widgets

BarChip {
    id: root
    property string screenName
    property int barLevel: 0
    property bool barVisible: barLevel < 3 && (Activities.count > 0 || SystemStats.hostname !== "")
    readonly property bool showMedia: Activities.primary === "media"
    readonly property bool showActivity: Activities.count > 0 && !showMedia
    readonly property real length: showMedia ? (vertical ? controls.implicitHeight + 12 : controls.implicitWidth + padding * 2)
        : showActivity ? activity.implicitWidth + 20 : hostLength
    readonly property int side: Math.max(12, cross - 6)
    readonly property bool showTrack: !vertical && barLevel < 1
    readonly property bool showProgress: showTrack && cross >= 26 && Media.length > 0
    readonly property real hostLength: Math.min(180, hostname.implicitWidth) + 24
    implicitWidth: vertical ? cross : length
    implicitHeight: !vertical ? cross : length
    Behavior on implicitHeight { enabled: root.vertical; Anim { area: "bar" } }
    Accessible.role: Accessible.Button
    Accessible.name: I18n.tr("Live activities") + (Activities.count ? " · " + Activities.title + " " + Activities.time : " · " + I18n.tr("Calendar"))
    Accessible.onPressAction: clicked()
    padding: 4
    radius: Theme.buttonRadius(width, height)
    interactiveContent: true
    // notches have the player drop out of this one; the activity panel opens from the side
    readonly property string opens: Theme.barNotch && Media.active && !showActivity ? "media" : "activities"
    highlighted: Panels.current === opens && Panels.screen === screenName
    color: Theme.alpha(Theme.accent, highlighted ? 0.26 : 0.13)
    onClicked: Panels.toggle(opens, screenName, root)
    onMiddleClicked: {
        if (ActivityClock.active) ActivityClock.toggle();
        else if (Media.active) Media.toggle();
    }
    onRightClicked: {
        if (showMedia) Media.next();
        else Panels.toggle("activities", screenName, root);
    }

    Item {
        width: root.width
        height: root.height
        clip: true

        FText {
            id: hostname
            anchors.centerIn: parent
            width: root.hostLength - 24
            rotation: root.vertical ? -90 : 0
            text: SystemStats.hostname
            horizontalAlignment: Text.AlignHCenter
            elide: Text.ElideRight
            font.weight: Font.DemiBold
            font.pixelSize: Theme.fsSm
            opacity: Activities.count > 0 ? 0 : 1
            scale: 0.9 + 0.1 * opacity
            Behavior on opacity { Anim { area: "bar"; motionRole: "feedback" } }
        }

        Row {
            id: activity
            anchors.centerIn: parent
            rotation: root.vertical ? -90 : 0
            visible: root.showActivity
            spacing: Theme.sp2
            FIcon {
                anchors.verticalCenter: parent.verticalCenter
                icon: Activities.icon
                size: Math.min(Theme.barIconSm, root.side)
                fill: 1
                color: Activities.primary === "record" ? Theme.error : Theme.accent
            }
            FText {
                anchors.verticalCenter: parent.verticalCenter
                visible: root.barLevel < 2 && (!Activities.time || root.showTrack)
                text: Activities.title
                width: Math.min(implicitWidth, 128 * Theme.scale)
                elide: Text.ElideRight
                font.pixelSize: Theme.fsSm
                font.weight: Font.DemiBold
            }
            FText {
                anchors.verticalCenter: parent.verticalCenter
                visible: !!Activities.time
                text: Activities.time
                font.pixelSize: Theme.fsSm
                mono: true
            }
            FIconButton {
                visible: ActivityClock.active && !ActivityClock.finished && root.showTrack
                size: root.side
                icon: ActivityClock.running ? "pause" : "play_arrow"
                accessibleName: ActivityClock.running ? I18n.tr("Pause") : I18n.tr("Resume")
                active: true
                onClicked: ActivityClock.toggle()
            }
            FText {
                anchors.verticalCenter: parent.verticalCenter
                visible: Activities.count > 1 && root.barLevel < 2
                text: "+" + (Activities.count - 1)
                color: Theme.accent
                font.pixelSize: Theme.fsXs
            }
        }
        Rectangle {
            visible: ActivityClock.countdown
            anchors.bottom: parent.bottom
            height: 2
            radius: 1
            x: 10
            width: Math.max(0, parent.width - 20) * ActivityClock.progress
            color: Theme.accent
        }

        BarFlow {
            id: controls
            anchors.centerIn: parent
            opacity: root.showMedia ? 1 : 0
            visible: opacity > 0
            scale: 0.9 + 0.1 * opacity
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
                    radius: Theme.rSm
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
                active: root.showMedia && root.barVisible && root.visible && root.barLevel < 1 && Cava.available && Settings.data.visualizer.enabled && Media.playing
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

            FText {
                visible: Activities.count > 1 && root.barLevel < 2
                text: "+" + (Activities.count - 1)
                color: Theme.accent
                font.pixelSize: Theme.fsXs
            }
            FIconButton {
                size: root.side
                icon: Media.playing ? "pause" : "play_arrow"
                accessibleName: Media.playing ? I18n.tr("Pause") : I18n.tr("Play")
                active: true
                onClicked: Media.toggle()
                onMiddleClicked: Media.toggle()
                onRightClicked: Media.next()
            }
        }
    }
}
