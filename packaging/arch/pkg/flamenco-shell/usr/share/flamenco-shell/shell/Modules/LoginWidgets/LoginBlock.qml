import QtQuick
import qs.Commons
import qs.Services

// Store fractions of the free space so widgets stay on screen on other outputs.
Item {
    id: block
    required property string keyName
    required property point home
    property bool editing: parent.editing
    readonly property var positions: LoginLayout.ready ? LoginLayout.positions : Settings.data.lock.widgetPositions
    readonly property var saved: positions[keyName] ?? home
    readonly property real roomX: Math.max(0, parent.width - width)
    readonly property real roomY: Math.max(0, parent.height - height)
    x: handle.dragging ? handle.next.x : roomX * saved.x
    y: handle.dragging ? handle.next.y : roomY * saved.y

    Rectangle {
        anchors.fill: parent
        visible: block.editing && (!LoginLayout.shared || (LoginLayout.ready && !LoginLayout.locked))
        color: "transparent"
        radius: 24
        border.color: "#c8b8ff"
        border.width: 5
        z: 100
        MouseArea {
            id: handle
            anchors.fill: parent
            preventStealing: true
            cursorShape: pressed ? Qt.ClosedHandCursor : Qt.OpenHandCursor
            property point offset
            property bool dragging: false
            onCanceled: dragging = false
            property point next: Qt.point(block.roomX * block.saved.x, block.roomY * block.saved.y)
            onPressed: mouse => {
                offset = Qt.point(mouse.x, mouse.y);
                next = Qt.point(block.roomX * block.saved.x, block.roomY * block.saved.y);
                dragging = true;
            }
            onPositionChanged: mouse => {
                if (!pressed) return;
                const pos = mapToItem(block.parent, mouse.x, mouse.y);
                next = Qt.point(Math.max(0, Math.min(block.roomX, pos.x - offset.x)),
                                Math.max(0, Math.min(block.roomY, pos.y - offset.y)));
            }
            onReleased: {
                const x = next.x / Math.max(1, block.roomX);
                const y = next.y / Math.max(1, block.roomY);
                if (LoginLayout.ready)
                    LoginLayout.moveBlock(block.keyName, x, y);
                else
                    Settings.data.lock.widgetPositions = Object.assign({}, block.positions, { [block.keyName]: { x, y } });
                dragging = false;
            }
        }
    }
}
