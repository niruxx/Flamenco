import QtQuick
import qs.Commons
import qs.Services
import qs.Widgets

Item {
    id: clock
    required property bool editing
    required property color ink
    required property rect card
    property bool avoidCard: true
    width: 374
    height: 158
    readonly property real travelX: Math.max(1, parent.width - width - 48)
    readonly property real travelY: Math.max(1, parent.height - height - 94)
    readonly property point position: {
        const x = 24 + travelX * LoginLayout.clockX
        let y = LoginLayout.clockY < 0 ? parent.height / 2 - 137 : 24 + travelY * LoginLayout.clockY
        if (clock.avoidCard && x < clock.card.x + clock.card.width && x + width > clock.card.x && y + height > clock.card.y && y < clock.card.y + clock.card.height)
            y = clock.card.y - height - 12
        return Qt.point(x, y)
    }
    x: position.x
    y: position.y
    Rectangle {
        anchors.fill: parent
        anchors.margins: -10
        radius: 24
        color: Theme.alpha(Theme.surface, 0.65)
        border.color: Theme.accent
        visible: clock.editing
    }
    FText {
        anchors.horizontalCenter: parent.horizontalCenter
        height: 24
        text: I18n.locale.toString(Time.now, "dddd, MMMM d")
        renderType: Text.CurveRendering
        font.pixelSize: 17
        color: clock.ink
    }
    FText {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.horizontalCenterOffset: -4
        y: 24
        height: 134
        text: (Time.hours.length < 2 ? "0" : "") + Time.hourMinute
        renderType: Text.CurveRendering
        font.pixelSize: 125
        font.weight: LoginLayout.clockStyle === "Thin" ? Font.Light : LoginLayout.clockStyle === "Bold" ? Font.Bold : Font.Medium
        font.variableAxes: ({ "wdth": 65, "ROND": LoginLayout.clockStyle === "Rounded" ? 100 : 0 })
        font.letterSpacing: -8
        color: clock.ink
    }
    MouseArea {
        enabled: clock.editing
        anchors.fill: parent
        cursorShape: pressed ? Qt.ClosedHandCursor : Qt.OpenHandCursor
        drag.target: clock
        drag.minimumX: 24
        drag.maximumX: 24 + clock.travelX
        drag.minimumY: 24
        drag.maximumY: 24 + clock.travelY
        onReleased: {
            LoginLayout.moveClock((clock.x - 24) / clock.travelX, (clock.y - 24) / clock.travelY)
            clock.x = Qt.binding(() => clock.position.x)
            clock.y = Qt.binding(() => clock.position.y)
        }
    }
}
