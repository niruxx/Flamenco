import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Services
import qs.Widgets
import "PageContext.js" as PageContext

// A titled card holding rows.
ColumnLayout {
    id: root
    readonly property var settingsHost: PageContext.owner(root)
    readonly property bool dense: settingsHost?.compactSettings ?? false
    property string pane: ""
    property bool eligible: true
    visible: eligible && (!pane || settingsHost?.activePane === pane)
    property string title
    default property alias rows: card.data

    Layout.fillWidth: true
    spacing: dense ? Theme.sp1 : Theme.sp2

    // fine-tuning: only shown with "Show advanced options" on (or when searched for)
    property bool advanced: false
    Component {
        id: hider
        Binding {
            target: root
            property: "visible"
            value: false
            when: !Panels.advanced
        }
    }

    // Settings search: scroll here and flash when this is what was searched for
    readonly property bool found: Panels.settingsFind !== "" && (Panels.settingsFind === root.title || I18n.tr(Panels.settingsFind) === root.title)
    function reveal() {
        let f = root.parent;
        while (f && !(f.contentY !== undefined && f.contentItem !== undefined))
            f = f.parent;
        if (f) {
            const y = root.mapToItem(f.contentItem, 0, 0).y;
            f.contentY = Math.max(0, Math.min(f.contentHeight - f.height, y - f.height / 3));
        }
        flash.restart();
    }
    Component.onCompleted: {
        if (found)
            revealSoon.restart();
        if (advanced) {
            hider.createObject(root);
            PageContext.noteAdvanced(root);
        }
    }
    Connections {
        target: Panels
        function onFindSeqChanged() {
            if (root.found)
                revealSoon.restart();
        }
    }
    // once the page has laid out
    Timer {
        id: revealSoon
        interval: 250
        onRunningChanged: if (running) PageContext.revealPane(root, root.settingsHost)
        onTriggered: if (!root.dense || root.visible) root.reveal()
    }

    FText {
        id: heading
        visible: root.title !== ""
        // GNOME / macOS: a quiet title over a rounded list
        text: root.title
        color: Theme.accent
        font.pixelSize: Theme.fsMd
        font.weight: Font.Medium
        Layout.leftMargin: root.dense ? Theme.sp3 : 8
        Layout.topMargin: root.dense ? Theme.sp1 : Theme.sp2

        Rectangle {
            id: hl
            anchors.fill: parent
            anchors.margins: -4
            radius: Theme.rSm
            color: Theme.accent
            opacity: 0
            z: -1
            SequentialAnimation {
                id: flash
                loops: 2
                NumberAnimation { target: hl; property: "opacity"; to: 0.25; duration: Theme.motionDuration("fade", "panels") }
                NumberAnimation { target: hl; property: "opacity"; to: 0; duration: Theme.motionDuration("enter", "panels") }
            }
        }
    }

    Rectangle {
        Layout.fillWidth: true
        // the rows draw themselves (rounded at the ends of the list, 2 px apart);
        // anything else in a group sits on this faint backing
        implicitHeight: card.implicitHeight
        radius: Theme.rLg
        color: Theme.alpha(Theme.text, 0.02)

        ColumnLayout {
            id: card
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            spacing: 2
        }
    }
}
