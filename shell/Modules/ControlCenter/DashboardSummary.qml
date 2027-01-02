import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Services
import qs.Widgets

ColumnLayout {
    id: summary
    readonly property string device: Settings.data.control.monitorDevice
    readonly property bool thermal: Settings.data.control.monitorMetric === "temperature"
    readonly property string deviceLabel: device === "gpu" ? I18n.tr("GPU") : device === "memory" ? I18n.tr("Memory") : I18n.tr("CPU")
    readonly property real reading: device === "gpu" ? (thermal ? SystemStats.gpuTemp : SystemStats.gpuBusy)
        : device === "memory" ? (thermal ? SystemStats.memTemp : SystemStats.mem)
        : (thermal ? SystemStats.temp : SystemStats.cpu)
    readonly property bool available: thermal ? reading > 0 : reading >= 0
    readonly property var history: !available ? [] : device === "gpu" ? (thermal ? SystemStats.gpuTempHistory : SystemStats.gpuHistory)
        : device === "memory" ? (thermal ? SystemStats.memTempHistory : SystemStats.memHistory)
        : (thermal ? SystemStats.tempHistory : SystemStats.cpuHistory)

    readonly property StatsUse gpuUse: StatsUse { what: "gpuUsers"; active: summary.visible && summary.device === "gpu" }
    readonly property StatsUse tempUse: StatsUse { what: "tempUsers"; active: summary.visible && summary.thermal && summary.device !== "gpu" }

    spacing: Theme.sp3

    RowLayout {
        Layout.fillWidth: true
        Rectangle {
            implicitWidth: Theme.controlHeight
            implicitHeight: implicitWidth
            radius: Theme.rXl
            color: Theme.accentContainer
            FIcon { anchors.centerIn: parent; icon: "calendar_today"; color: Theme.onAccentContainer }
            TapHandler { onTapped: Panels.swap("calendar") }
            HoverHandler { cursorShape: Qt.PointingHandCursor }
        }
        FText {
            Layout.fillWidth: true
            text: Time.date
            font.pixelSize: Theme.fsLg
            activeFocusOnTab: true
            Accessible.role: Accessible.Button
            Accessible.name: I18n.tr("Calendar") + " · " + text
            function openCalendar() { Panels.swap("calendar"); }
            Accessible.onPressAction: openCalendar()
            Keys.onReturnPressed: openCalendar()
            Keys.onSpacePressed: openCalendar()
            FocusRing { anchors.margins: -Theme.sp1 }
            HoverHandler { id: dateHover; cursorShape: Qt.PointingHandCursor }
            TapHandler { onTapped: parent.openCalendar() }
            color: dateHover.hovered ? Theme.accent : Theme.text
            font.weight: Font.DemiBold
            elide: Text.ElideRight
        }
        FIconButton {
            icon: "music_note"
            accessibleName: I18n.tr("Media")
            onClicked: Panels.controlDetail = "media"
        }
        FText {
            text: Time.shortTime
            font.pixelSize: Theme.fsXl
            font.weight: Font.DemiBold
        }
    }

    component Summary: Rectangle {
        id: tile
        required property string section
        required property string title
        required property string value
        required property string symbol
        property var samples: []
        property real graphMax: 1
        Layout.fillWidth: true
        Layout.preferredWidth: 1
        implicitHeight: Math.round(108 * Theme.scale)
        radius: Theme.rXxl
        topLeftRadius: section === "system" ? radius : Theme.rLg
        bottomLeftRadius: topLeftRadius
        topRightRadius: section === "wellbeing" ? radius : Theme.rLg
        bottomRightRadius: topRightRadius
        readonly property color tint: section === "weather" ? Theme.accent2 : section === "wellbeing" ? Theme.accent3 : Theme.accent
        color: Theme.mix(Theme.surfaceHigh, tint, Theme.dark ? 0.18 : 0.13)
        activeFocusOnTab: true
        Accessible.role: Accessible.Button
        Accessible.name: title + " " + value
        function activate() {
            if (section === "wellbeing" && !Wellbeing.enabled)
                Panels.openSettings("wellbeing");
            else if (section === "system")
                Panels.swap("performance");
            else
                Panels.controlDetail = section;
        }
        Accessible.onPressAction: activate()
        Keys.onReturnPressed: activate()
        Keys.onSpacePressed: activate()
        FocusRing {}
        ColumnLayout {
            anchors.fill: parent
            anchors.margins: Theme.sp3
            spacing: 3
            Item {
                Layout.fillWidth: true
                Layout.fillHeight: true
                FLineGraph {
                    id: chart
                    anchors.fill: parent
                    visible: tile.section === "system" && tile.samples.length >= 2
                    values: visible ? tile.samples : []
                    max: tile.graphMax
                }
                FIcon {
                    anchors.centerIn: parent
                    visible: !chart.visible
                    icon: tile.symbol
                    color: tile.tint
                    size: Math.round(24 * Theme.scale)
                }
            }
            FText {
                Layout.fillWidth: true
                horizontalAlignment: Text.AlignHCenter
                font.pixelSize: Theme.fsSm
                font.weight: Font.DemiBold
                text: tile.title
                elide: Text.ElideRight
            }
            FText {
                Layout.fillWidth: true
                horizontalAlignment: Text.AlignHCenter
                font.pixelSize: Theme.fsXs
                text: tile.value
                dim: true
                elide: Text.ElideRight
            }
        }
        StateLayer {
            acceptedButtons: tile.section === "system" ? Qt.LeftButton | Qt.RightButton : Qt.LeftButton
            onClicked: mouse => {
                if (mouse.button === Qt.RightButton)
                    Panels.openSettings("quicksettings");
                else
                    tile.activate();
            }
        }
    }

    RowLayout {
        Layout.fillWidth: true
        spacing: Theme.sp1
        Summary {
            section: "system"
            samples: summary.history
            graphMax: summary.thermal ? 120 : 1
            title: I18n.tr("System")
            symbol: "monitoring"
            value: summary.deviceLabel + " " + (!summary.available ? "—" : summary.thermal
                ? Math.round(summary.reading) + " °C" : Math.round(summary.reading * 100) + "%")
        }
        Summary {
            section: "weather"
            title: I18n.tr("Weather")
            symbol: Weather.ready ? Weather.icon : "partly_cloudy_day"
            value: Weather.ready ? Math.round(Weather.temp) + Weather.unit : I18n.tr("Set up")
        }
        Summary {
            section: "wellbeing"
            title: I18n.tr("Wellbeing")
            symbol: "self_improvement"
            value: Wellbeing.enabled ? Wellbeing.fmt(Wellbeing.todayTotal) : I18n.tr("Off")
        }
    }
}
