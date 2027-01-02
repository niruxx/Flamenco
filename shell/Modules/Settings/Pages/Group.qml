import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Services
import qs.Widgets
import "PageContext.js" as PageContext

// A titled card holding rows.
Rectangle {
    id: root
    readonly property var settingsHost: PageContext.owner(root)
    readonly property bool dense: settingsHost?.compactSettings ?? false
    property string pane: ""
    property bool eligible: true
    visible: eligible && (!pane || settingsHost?.activePane === pane)
    property string title
    default property alias rows: card.data

    Layout.fillWidth: true
    implicitHeight: content.implicitHeight
    radius: Theme.cardRadius
    color: Theme.alpha(Theme.surface, Theme.settingsOp)
    border.color: Theme.alpha(Theme.text, 0.06)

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

    ColumnLayout {
        id: content
        width: parent.width
        spacing: Theme.sp1

        FText {
            id: heading
            visible: root.title !== ""
            Layout.fillWidth: true
            Layout.rightMargin: Theme.sp3
            wrapMode: Text.Wrap
            text: root.title
            color: Theme.text
            font.pixelSize: Theme.fsMd
            font.weight: Font.DemiBold
            Layout.leftMargin: root.dense ? Theme.sp3 : Theme.sp4
            Layout.topMargin: Theme.sp3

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

        ColumnLayout {
            id: card
            Layout.fillWidth: true
            readonly property bool groupedRows: true
            spacing: 0
        }
    }
}
