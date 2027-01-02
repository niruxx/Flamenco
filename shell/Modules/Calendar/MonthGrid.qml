import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Services
import qs.Widgets

// Month calendar with sliding month changes.
ColumnLayout {
    id: root

    property int monthOffset: 0
    // the day clicked (events for it show under the grid); today by default
    property date selected: Time.now
    property int slideDir: 0
    readonly property real spacingScale: Math.max(1, Math.min(1.6, Settings.data.dashboard.panelSpacing ?? 1))
    property int cellHeight: Math.round(44 * Theme.scale * spacingScale)
    readonly property int navSize: Math.min(cellHeight, Theme.controlHeight)
    readonly property date shown: {
        const n = Time.now;
        return new Date(n.getFullYear(), n.getMonth() + monthOffset, 1);
    }

    function go(d) {
        slideDir = d;
        monthOffset += d;
        gridAnim.restart();
    }

    spacing: Theme.sp3

    RowLayout {
        Layout.fillWidth: true
        FText {
            Layout.fillWidth: true
            text: I18n.locale.toString(root.shown, "MMMM yyyy")
            font.pixelSize: Theme.fsXl
            elide: Text.ElideRight
            font.weight: Font.Bold
        }
        FIconButton {
            icon: "today"
            size: root.navSize
            visible: root.monthOffset !== 0 || root.selected.toDateString() !== Time.now.toDateString()
            onClicked: {
                root.selected = Time.now;
                if (root.monthOffset) root.go(-root.monthOffset);
            }
        }
        FIconButton { icon: "chevron_left"; size: root.navSize; flat: false; onClicked: root.go(-1) }
        FIconButton { icon: "chevron_right"; size: root.navSize; flat: false; onClicked: root.go(1) }
    }

    GridLayout {
        id: grid
        Layout.fillWidth: true
        columns: 7
        uniformCellWidths: true
        rowSpacing: Math.round(Theme.sp1 * root.spacingScale)
        columnSpacing: Math.round(Theme.sp1 * root.spacingScale)

        ParallelAnimation {
            id: gridAnim
            NumberAnimation { target: grid; property: "opacity"; from: 0; to: 1; duration: Theme.pageDuration("calendar") }
            NumberAnimation { target: gridShift; property: "x"; from: Theme.pageSlide ? Theme.travel(root.slideDir * 24, "calendar") : 0; to: 0; duration: Theme.pageDuration("calendar"); easing.type: Easing.BezierSpline; easing.bezierCurve: Theme.curves.emphasizedDecel }
        }
        transform: Translate { id: gridShift }

        Repeater {
            model: Time.weekdays("")
            FText {
                required property string modelData
                Layout.fillWidth: true
                horizontalAlignment: Text.AlignHCenter
                text: modelData
                Layout.bottomMargin: Theme.sp1
                color: Theme.mix(Theme.accent, Theme.text, 0.4)
                font.pixelSize: Theme.fsSm
                font.weight: Font.Bold
            }
        }

        Repeater {
            model: 42
            Rectangle {
                id: cell
                required property int index
                readonly property int lead: Time.lead(root.shown)
                readonly property date day: new Date(root.shown.getFullYear(), root.shown.getMonth(), index - lead + 1)
                readonly property bool inMonth: day.getMonth() === root.shown.getMonth()
                readonly property bool today: day.toDateString() === Time.now.toDateString()
                readonly property bool picked: day.toDateString() === root.selected.toDateString()
                readonly property bool busy: !!Events.busyDays[Events.key(day)]

                Layout.fillWidth: true
                Layout.preferredHeight: root.cellHeight
                radius: picked ? Theme.rXl : Math.min(width, height) / 2
                color: picked ? Theme.accent : hover.hovered ? Theme.surfaceHighest : "transparent"
                border.width: today && !picked ? 2 : 0
                border.color: Theme.accent
                Behavior on radius { Anim { area: "calendar"; motionRole: "feedback" } }

                Behavior on color { CAnim { duration: Theme.durShort } }

                FText {
                    anchors.centerIn: parent
                    text: cell.day.getDate()
                    color: cell.picked ? Theme.onAccent : cell.inMonth ? Theme.text : Theme.textDim
                    opacity: cell.inMonth || cell.today || cell.picked ? 1 : 0.55
                    font.weight: cell.today || cell.picked ? Font.Bold : Font.Normal
                    font.pixelSize: Theme.fsMd
                }
                // a dot under days with events
                Rectangle {
                    visible: cell.busy
                    anchors.horizontalCenter: parent.horizontalCenter
                    anchors.bottom: parent.bottom
                    anchors.bottomMargin: 3
                    width: 4
                    height: 4
                    radius: 2
                    color: cell.picked ? Theme.onAccent : Theme.accent
                }
                HoverHandler { id: hover; cursorShape: Qt.PointingHandCursor }
                TapHandler { onTapped: root.selected = cell.day }
            }
        }
    }
}
