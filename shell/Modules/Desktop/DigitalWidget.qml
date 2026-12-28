import QtQuick
import Quickshell
import qs.Commons
import qs.Services
import qs.Widgets

// The time with its seconds, on one compact line.
Item {
    id: root
    property real k: 1
    property var spec
    property bool editing: false
    implicitWidth: Math.round(216 * k * Theme.scale)
    implicitHeight: Math.round(56 * k * Theme.scale)

    SystemClock { id: clock; precision: SystemClock.Seconds }
    // digits of one width, so the line doesn't shift as it counts
    FText {
        anchors.centerIn: parent
        width: parent.width
        horizontalAlignment: Text.AlignHCenter
        text: I18n.locale.toString(clock.date, Time.use24h ? "HH:mm:ss" : "h:mm:ss AP").replace(/ .*$/, "")
        font.pixelSize: Math.round(52 * root.k * Theme.scale)
        font.weight: Font.Bold
        font.features: { "tnum": 1 }
        fontSizeMode: Text.HorizontalFit
        minimumPixelSize: 12
    }
}
