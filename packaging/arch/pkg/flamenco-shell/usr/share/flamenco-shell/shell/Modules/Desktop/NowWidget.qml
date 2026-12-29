import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Services
import qs.Widgets

// Just the weather now: the icon, the temperature and what it's like.
Item {
    id: root
    property real k: 1
    property var spec
    property bool editing: false
    readonly property bool on: Settings.data.weather.enabled && Weather.ready
    implicitWidth: Math.round(216 * k * Theme.scale)
    implicitHeight: Math.round(72 * k * Theme.scale)

    RowLayout {
        anchors.fill: parent
        spacing: Math.round(Theme.sp4 * root.k)
        FIcon { Layout.preferredWidth: size; icon: root.on ? Weather.icon : "partly_cloudy_day"; size: Math.round(52 * root.k * Theme.scale); color: root.on ? Theme.text : Theme.textDim }
        ColumnLayout {
            Layout.fillWidth: true
            spacing: 0
            FText { visible: root.on; text: Math.round(Weather.temp) + Weather.unit; font.pixelSize: Math.round(36 * root.k * Theme.scale); font.weight: Font.Bold }
            FText {
                Layout.fillWidth: true
                text: root.on ? Weather.description : Settings.data.weather.enabled ? I18n.tr("Getting the weather…") : I18n.tr("Weather is off")
                dim: !root.on
                wrapMode: root.on ? Text.NoWrap : Text.Wrap
                elide: Text.ElideRight
                font.pixelSize: Math.round(Theme.fsLg * root.k)
            }
        }
    }
    TapHandler {
        enabled: !root.on && !root.editing && !Settings.data.weather.enabled
        onTapped: Panels.openSettings("clock")
    }
}
