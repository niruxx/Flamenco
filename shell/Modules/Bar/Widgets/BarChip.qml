import QtQuick
import qs.Commons
import qs.Widgets

// Shared rounded button for either bar orientation.
Rectangle {
    id: root

    default property alias content: holder.data
    // matches the inset of the bar's icon buttons ((size - icon) / 2), so every
    // widget sits the same distance from its neighbours
    property int padding: Math.round(7 * Theme.scale)
    property bool interactiveContent: false
    property bool highlighted: false
    readonly property bool vertical: Theme.barVertical
    readonly property int cross: Theme.barItem
    signal clicked
    signal rightClicked
    signal middleClicked
    signal wheel(var event)

    implicitWidth: vertical ? cross : holder.width + padding * 2
    implicitHeight: vertical ? holder.height + Theme.sp3 : cross
    radius: Theme.buttonRadius(width, height)
    color: highlighted ? Theme.alpha(Theme.accent, 0.18) : "transparent"

    Behavior on color { CAnim {} }
    Behavior on implicitWidth { enabled: !root.vertical; Anim { easing.bezierCurve: Theme.curves.emphasizedDecel } }

    Item {
        id: holder
        anchors.alignWhenCentered: false
        z: root.interactiveContent ? 1 : 0
        anchors.centerIn: parent
        width: childrenRect.width
        height: childrenRect.height
    }

    StateLayer {
        acceptedButtons: Qt.LeftButton | Qt.RightButton | Qt.MiddleButton
        onClicked: mouse => mouse.button === Qt.RightButton ? root.rightClicked() : mouse.button === Qt.MiddleButton ? root.middleClicked() : root.clicked()
        onWheel: event => root.wheel(event)
    }
}
