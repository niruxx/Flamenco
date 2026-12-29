import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Services
import qs.Widgets

// Current weather and the next three days, from Flamenco Shell's Weather
// service (Open-Meteo). The city is set on the widget itself while editing,
// so it belongs to the login screen rather than to anyone's synced settings.
LoginWidgetCard {
    id: root

    required property var widget
    property bool editing: false

    readonly property string city: widget?.config?.city ?? ""
    readonly property bool fahrenheit: widget?.config?.fahrenheit ?? false

    onCityChanged: if (!cityInput.activeFocus) cityInput.text = city

    // The public widget must never change the signed-in user's forecast.
    WeatherSource {
        id: forecast
        cfg: QtObject {
            readonly property string city: root.city
            readonly property bool fahrenheit: root.fahrenheit
            readonly property bool enabled: city !== ""
            readonly property int forecastDays: 4
        }
    }

    ColumnLayout {
        width: 250
        spacing: Theme.sp2

        // set up while editing
        RowLayout {
            visible: root.editing
            Layout.fillWidth: true
            spacing: Theme.sp2

            Rectangle {
                Layout.fillWidth: true
                implicitHeight: 36
                radius: 18
                color: Theme.alpha(Theme.surfaceHigh, 0.9)
                border.width: 1
                border.color: cityInput.activeFocus ? Theme.accent : Theme.alpha(Theme.border, 0.6)

                TextInput {
                    id: cityInput
                    cursorDelegate: Component { Caret {} }
                    anchors.fill: parent
                    anchors.leftMargin: 14
                    anchors.rightMargin: 14
                    verticalAlignment: TextInput.AlignVCenter
                    color: Theme.text
                    font.family: Theme.fontFamily
                    font.pixelSize: Theme.fsMd
                    Component.onCompleted: text = root.city
                    onEditingFinished: LoginLayout.configure(root.widget.id, "city", text.trim())
                }
                FText {
                    anchors.verticalCenter: parent.verticalCenter
                    x: 14
                    visible: cityInput.text === ""
                    text: I18n.tr("City")
                    dim: true
                }
            }
            FIconButton {
                icon: "device_thermostat"
                size: 36
                flat: false
                onClicked: LoginLayout.configure(root.widget.id, "fahrenheit", !root.fahrenheit)
            }
            FText {
                text: root.fahrenheit ? "°F" : "°C"
                dim: true
            }
        }

        RowLayout {
            visible: forecast.ready && root.city !== ""
            spacing: Theme.sp3
            FIcon {
                icon: forecast.icon
                size: 48
                fill: 1
                color: Theme.accent
            }
            ColumnLayout {
                spacing: 0
                FText {
                    text: Math.round(forecast.temp) + forecast.unit
                    font.pixelSize: Theme.fsXxl
                    font.weight: Font.Bold
                }
                FText {
                    text: forecast.description + (forecast.place ? " · " + forecast.place : "")
                    dim: true
                    Layout.maximumWidth: 170
                    elide: Text.ElideRight
                }
            }
        }

        RowLayout {
            visible: forecast.ready && root.city !== "" && forecast.daily.length > 1
            Layout.fillWidth: true
            spacing: 0
            Repeater {
                model: forecast.daily.slice(1, 4)
                ColumnLayout {
                    required property var modelData
                    Layout.fillWidth: true
                    spacing: 2
                    FText {
                        Layout.alignment: Qt.AlignHCenter
                        text: I18n.locale.toString(new Date(modelData.date), "ddd")
                        dim: true
                        font.pixelSize: Theme.fsSm
                    }
                    FIcon {
                        Layout.alignment: Qt.AlignHCenter
                        icon: forecast.iconFor(modelData.code, true)
                    }
                    FText {
                        Layout.alignment: Qt.AlignHCenter
                        text: Math.round(modelData.max) + "° " + Math.round(modelData.min) + "°"
                        font.pixelSize: Theme.fsSm
                    }
                }
            }
        }

        RowLayout {
            visible: !forecast.ready || root.city === ""
            spacing: Theme.sp2
            FIcon {
                icon: root.city === "" ? "location_off" : "cloud_off"
                color: Theme.textDim
            }
            FText {
                text: root.city === "" ? (root.editing ? I18n.tr("Type a city above") : I18n.tr("No city set")) : I18n.tr("Weather unavailable")
                dim: true
            }
        }
    }
}
