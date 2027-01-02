import QtQuick
import qs.Commons

// A tonal segmented picker. Arrow keys move selection; Tab visits the group.
// options: [{ value, label, icon? }]
Rectangle {
    id: root

    property var options: []
    property var current
    signal selected(var value)

    property bool underline: false
    property real segmentGap: 0
    property real segmentRadius: underline ? Theme.rSm : Theme.rXl
    readonly property real actualGap: Math.min(Math.max(0, segmentGap), Math.max(0, width - inset * 2) / Math.max(1, options.length * 2))
    readonly property int index: options.findIndex(o => o.value === current)
    readonly property real inset: Theme.sp1
    readonly property real segWidth: Math.max(0, width - inset * 2 - actualGap * Math.max(0, options.length - 1)) / Math.max(1, options.length)

    implicitHeight: Theme.controlHeight
    implicitWidth: options.length * Math.round(110 * Theme.scale)
    radius: Theme.cardRadius
    color: underline ? "transparent" : Theme.charcoal ? Theme.surfaceHigh : Theme.surfaceHighest
    activeFocusOnTab: options.length > 0
    // Keep arrow navigation after a click without outlining the whole strip.
    property bool pointerFocus: false
    onActiveFocusChanged: if (!activeFocus) pointerFocus = false
    Accessible.role: Accessible.Grouping
    Accessible.name: index >= 0 ? options[index].label : ""

    function selectAt(i) {
        if (options.length)
            selected(options[(i + options.length) % options.length].value);
    }

    Keys.onPressed: event => {
        if (!options.length)
            return;
        if (event.key === Qt.Key_Right || event.key === Qt.Key_Down)
            selectAt(index < 0 ? 0 : index + 1);
        else if (event.key === Qt.Key_Left || event.key === Qt.Key_Up)
            selectAt(index < 0 ? options.length - 1 : index - 1);
        else if (event.key === Qt.Key_Home)
            selectAt(0);
        else if (event.key === Qt.Key_End)
            selectAt(options.length - 1);
        else if (event.key === Qt.Key_Space || event.key === Qt.Key_Return || event.key === Qt.Key_Enter) {
            if (!event.isAutoRepeat)
                selectAt(Math.max(0, index));
        } else
            return;
        pointerFocus = false;
        event.accepted = true;
    }

    Rectangle {
        visible: root.underline
        anchors.bottom: parent.bottom
        width: parent.width
        height: 1
        color: Theme.alpha(Theme.text, 0.12)
    }

    Rectangle {
        visible: root.index >= 0
        y: root.underline ? root.height - height : root.inset
        x: root.inset + Math.max(0, root.index) * (root.segWidth + root.actualGap)
        width: root.segWidth
        height: root.underline ? Math.max(2, Math.round(2 * Theme.scale)) : Math.max(0, parent.height - root.inset * 2)
        radius: root.segmentRadius
        color: root.underline ? Theme.accent : Theme.accentContainer
        border.width: Theme.charcoal && !root.underline ? 1 : 0
        border.color: Theme.alpha(Theme.accent, 0.8)

        Behavior on x { enabled: Theme.spatialMotion(); Anim { motionRole: "shape"; easing.bezierCurve: Theme.curves.emphasizedDecel } }
        Behavior on width { enabled: Theme.spatialMotion(); Anim { motionRole: "shape" } }
    }

    Row {
        spacing: root.actualGap
        x: root.inset
        y: root.inset
        Repeater {
            model: root.options
            delegate: Item {
                id: segment
                required property var modelData
                required property int index
                width: root.segWidth
                height: Math.max(0, root.height - root.inset * 2)
                property real radius: root.segmentRadius
                Accessible.role: Accessible.RadioButton
                Accessible.name: modelData.label
                Accessible.checkable: true
                Accessible.checked: index === root.index
                Accessible.onPressAction: root.selected(modelData.value)

                Row {
                    anchors.centerIn: parent
                    height: parent.height
                    spacing: Theme.sp1
                    readonly property real availableWidth: Math.max(0, segment.width - Theme.sp2 * 2)
                    FIcon {
                        id: segmentIcon
                        visible: !!segment.modelData.icon && parent.availableWidth >= size + Theme.fsSm * 3
                        anchors.verticalCenter: parent.verticalCenter
                        icon: segment.modelData.icon ?? ""
                        size: Math.round(18 * Theme.scale)
                        color: segment.index === root.index ? (root.underline ? Theme.accent : Theme.onAccentContainer) : Theme.textDim
                    }
                    FText {
                        anchors.verticalCenter: parent.verticalCenter
                        width: Math.max(0, Math.min(implicitWidth, parent.availableWidth - (segmentIcon.visible ? segmentIcon.width + parent.spacing : 0)))
                        text: segment.modelData.label
                        elide: Text.ElideRight
                        font.pixelSize: Theme.fsSm
                        font.weight: Font.DemiBold
                        color: segment.index === root.index ? (root.underline ? Theme.accent : Theme.onAccentContainer) : Theme.text
                    }
                }

                StateLayer {
                    tint: Theme.text
                    onClicked: {
                        root.forceActiveFocus(Qt.MouseFocusReason);
                        root.pointerFocus = true;
                        root.selected(segment.modelData.value);
                    }
                }
            }
        }
    }

    FocusRing { visible: root.activeFocus && !root.pointerFocus }
}
