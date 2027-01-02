import QtQuick
import qs.Commons
import qs.Services
import qs.Widgets

Rectangle {
    id: root
    readonly property real rowHeight: Math.round(38 * Theme.scale)
    readonly property bool seekable: !!Media.player?.canSeek && Media.length > 0
    implicitHeight: Lyrics.lines.length ? rowHeight * 3 + 12 : 52
    radius: Theme.rLg
    color: Theme.alpha(Theme.accent, 0.10)

    Component.onCompleted: Lyrics.users++
    Component.onDestruction: Lyrics.users = Math.max(0, Lyrics.users - 1)

    FText {
        anchors.centerIn: parent
        visible: !Lyrics.lines.length
        text: Lyrics.status === "loading" ? I18n.tr("Finding synced lyrics…") : I18n.tr("Synced lyrics unavailable")
        dim: true
        font.pixelSize: Theme.fsSm
    }

    ListView {
        id: lyrics
        anchors.fill: parent
        anchors.margins: 6
        clip: true
        model: Lyrics.lines
        currentIndex: Math.max(0, Lyrics.currentIndex)
        preferredHighlightBegin: root.rowHeight
        preferredHighlightEnd: root.rowHeight * 2
        highlightRangeMode: ListView.StrictlyEnforceRange
        highlightMoveDuration: Theme.spatialMotion("control") ? Theme.motionDuration("move", "control") : 0
        highlightMoveVelocity: -1
        interactive: false
        delegate: FText {
            id: verse
            required property int index
            required property var modelData
            readonly property bool current: index === Lyrics.currentIndex
            width: lyrics.width
            height: root.rowHeight
            horizontalAlignment: Text.AlignHCenter
            text: modelData.text || "♪"
            color: current ? Theme.accent : Theme.textDim
            font.weight: current ? Font.Bold : Font.Medium
            font.pixelSize: current ? Theme.fsLg : Theme.fsSm
            wrapMode: Text.Wrap
            maximumLineCount: 2
            elide: Text.ElideRight
            MouseArea {
                anchors.fill: parent
                enabled: root.seekable
                cursorShape: Qt.PointingHandCursor
                onClicked: Media.seek(Math.min(1, verse.modelData.t / Media.length))
            }
        }
    }
}
