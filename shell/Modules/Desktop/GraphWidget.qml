import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Services
import qs.Widgets

// The processor's load and temperature over the last two minutes, as two lines.
Item {
    id: root
    property real k: 1
    property var spec
    property bool editing: false
    readonly property bool warm: SystemStats.temp > 0
    readonly property StatsUse temps: StatsUse { what: "tempUsers" }
    implicitWidth: Math.round(216 * k * Theme.scale)
    implicitHeight: Math.round(120 * k * Theme.scale)

    component Reading: Row {
        id: reading
        property real k: 1
        property string icon
        property string value
        property color tint
        spacing: Math.round(Theme.sp2 * k)
        FIcon { anchors.verticalCenter: parent.verticalCenter; icon: reading.icon; size: Math.round(18 * reading.k * Theme.scale); color: reading.tint }
        FText { anchors.verticalCenter: parent.verticalCenter; text: reading.value; color: reading.tint; font.pixelSize: Math.round(Theme.fsLg * reading.k); font.weight: Font.DemiBold }
    }

    ColumnLayout {
        anchors.fill: parent
        spacing: Math.round(Theme.sp1 * root.k)
        FLineGraph {
            visible: root.warm
            Layout.fillWidth: true
            Layout.fillHeight: true
            values: SystemStats.tempHistory
            max: 100
            color: Theme.accent2
        }
        FLineGraph {
            Layout.fillWidth: true
            Layout.fillHeight: true
            values: SystemStats.cpuHistory
            max: 1
            color: Theme.accent
        }
        Row {
            Layout.alignment: Qt.AlignHCenter
            spacing: Math.round(Theme.sp4 * root.k)
            Reading { k: root.k; icon: "speed"; value: Math.round(SystemStats.cpu * 100) + "%"; tint: Theme.accent }
            Reading { k: root.k; visible: root.warm; icon: "device_thermostat"; value: Math.round(SystemStats.temp) + "°C"; tint: Theme.accent2 }
        }
    }
}
