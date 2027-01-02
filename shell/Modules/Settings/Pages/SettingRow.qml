import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Services
import qs.Widgets
import "PageContext.js" as PageContext

// Label + description on the left, control on the right.
Item {
    id: root
    readonly property var settingsHost: PageContext.owner(root)
    readonly property bool dense: settingsHost?.compactSettings ?? false
    property string title
    property string subtitle
    property string icon
    default property alias control: slot.data
    readonly property bool isSettingRow: true
    // a hairline above every row but the first shown in its list (GNOME's boxed list)
    readonly property bool firstInList: {
        const kids = parent ? parent.children : [];
        for (let i = 0; i < kids.length; i++) {
            const k = kids[i];
            if (k === root)
                return true;
            if (k.isSettingRow && k.visible)
                return false;
        }
        return true;
    }
    Layout.fillWidth: true
    readonly property int inset: dense ? Theme.sp3 : Theme.sp4
    implicitHeight: Math.max(Math.round((dense ? 46 : 56) * Theme.scale), lay.implicitHeight + (dense ? Theme.sp2 : Theme.sp3) * 2)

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

    Rectangle {
        id: hl
        anchors.fill: parent
        radius: Theme.rMd
        color: Theme.accent
        opacity: 0
        SequentialAnimation {
            id: flash
            loops: 2
            NumberAnimation { target: hl; property: "opacity"; to: 0.22; duration: Theme.motionDuration("fade", "panels") }
            NumberAnimation { target: hl; property: "opacity"; to: 0; duration: Theme.motionDuration("enter", "panels") }
        }
    }

    // Rows inside a group share the card surface. Standalone rows keep their own.
    readonly property bool grouped: parent?.groupedRows ?? false
    Rectangle {
        visible: !root.grouped
        z: -1
        anchors.fill: parent
        radius: Theme.cardRadius
        color: Theme.alpha(Theme.surface, Theme.settingsOp)
    }
    Rectangle {
        visible: root.grouped && !root.parent?.separateColumns && !root.firstInList
        x: root.inset
        width: Math.max(0, parent.width - 2 * x)
        height: 1
        color: Theme.alpha(Theme.text, 0.08)
    }

    // controls too wide to leave the text room (big buttons, high scaling) go under it
    readonly property real iconW: root.icon !== "" ? Theme.iconSize + inset : 0
    readonly property real controlWidth: Math.max(0, width - inset * 2 - iconW)
    // Keep small switches beside their labels even in narrow, scaled windows.
    readonly property real labelSpace: controlWidth - slot.childrenRect.width - inset
    readonly property real minimumLabelWidth: !dense ? 240 : slot.childrenRect.width <= 72 * Theme.scale ? 138 : 192
    readonly property bool stacked: slot.childrenRect.width > 0 && labelSpace < minimumLabelWidth * Theme.scale

    ColumnLayout {
        id: lay
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.verticalCenter: parent.verticalCenter
        anchors.leftMargin: root.inset
        anchors.rightMargin: root.inset
        spacing: root.dense ? Theme.sp2 : Theme.sp3

        RowLayout {
            Layout.fillWidth: true
            spacing: root.inset

            FIcon {
                visible: root.icon !== ""
                Layout.alignment: root.stacked ? Qt.AlignTop : Qt.AlignVCenter
                icon: root.icon
                color: Theme.textDim
            }
            // the title and description, measured at their real width so wrapped lines
            // make the row taller instead of spilling over the next one
            Item {
                Layout.fillWidth: true
                implicitHeight: texts.implicitHeight
                Column {
                    id: texts
                    width: parent.width
                    spacing: 1
                    FText { width: parent.width; text: root.title; font.weight: Font.Medium; wrapMode: Text.Wrap }
                    FText { width: parent.width; visible: text !== ""; text: root.subtitle; dim: true; font.pixelSize: Theme.fsSm; wrapMode: Text.Wrap }
                }
            }
            Item {
                id: inlineHolder
                visible: !root.stacked
                Layout.preferredWidth: root.stacked ? 0 : slot.childrenRect.width
                Layout.preferredHeight: root.stacked ? 0 : slot.childrenRect.height
            }
        }
        // under the text, lined up with it
        Item {
            id: belowHolder
            visible: root.stacked
            Layout.fillWidth: true
            Layout.leftMargin: root.iconW
            Layout.preferredHeight: root.stacked ? slot.childrenRect.height : 0
        }
    }

    Item {
        id: slot
        parent: root.stacked ? belowHolder : inlineHolder
        width: childrenRect.width
        height: childrenRect.height
    }
}
