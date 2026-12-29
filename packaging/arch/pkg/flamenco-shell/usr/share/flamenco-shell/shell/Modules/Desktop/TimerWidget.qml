import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Services
import qs.Widgets

// A countdown. It's the timer of the activity panel (ActivityClock), so either one starts,
// pauses and ends it; a stopwatch running there shows here too.
Item {
    id: root
    property real k: 1
    property var spec
    property bool editing: false
    property int length: 300                  // what Start counts down, in seconds
    readonly property bool active: ActivityClock.active
    readonly property bool stopwatch: active && !ActivityClock.countdown
    implicitWidth: Math.round(216 * k * Theme.scale)
    implicitHeight: Math.round(136 * k * Theme.scale)

    function adjust(seconds) {
        if (active)
            ActivityClock.extend(seconds);
        else
            length = Math.max(60, Math.min(5999 * 60, length + seconds));
    }

    ColumnLayout {
        anchors.fill: parent
        enabled: !root.editing
        spacing: Math.round(Theme.sp1 * root.k)

        FText {
            Layout.alignment: Qt.AlignHCenter
            text: root.active ? ActivityClock.display : ActivityClock.format(root.length)
            color: ActivityClock.finished ? Theme.error : Theme.accent
            font.pixelSize: Math.round(36 * root.k * Theme.scale)
            font.weight: Font.Bold
            font.features: { "tnum": 1 }
        }
        Rectangle {
            Layout.fillWidth: true
            Layout.leftMargin: Math.round(Theme.sp5 * root.k)
            Layout.rightMargin: Math.round(Theme.sp5 * root.k)
            implicitHeight: Math.round(5 * root.k * Theme.scale)
            radius: height / 2
            color: Theme.alpha(Theme.text, 0.12)
            Rectangle {
                width: parent.width * ActivityClock.progress
                height: parent.height
                radius: height / 2
                color: ActivityClock.finished ? Theme.error : Theme.accent
            }
        }
        RowLayout {
            Layout.fillWidth: true
            enabled: !root.stopwatch
            opacity: enabled ? 1 : 0.4
            spacing: 0
            Repeater {
                model: [{ by: -60, label: "-1m" }, { by: 60, label: "+1m" }, { by: 300, label: "+5m" }]
                FButton {
                    required property var modelData
                    Layout.fillWidth: true
                    Layout.preferredWidth: 1
                    implicitHeight: Math.round(30 * root.k * Theme.scale)
                    text: modelData.label
                    variant: "text"
                    onClicked: root.adjust(modelData.by)
                }
            }
        }
        RowLayout {
            Layout.alignment: Qt.AlignHCenter
            spacing: Math.round(Theme.sp2 * root.k)
            FButton {
                implicitHeight: Math.round(34 * root.k * Theme.scale)
                text: I18n.tr("Reset")
                variant: "tonal"
                disabled: !root.active && root.length === 300
                onClicked: {
                    if (root.active)
                        ActivityClock.cancel();
                    else
                        root.length = 300;
                }
            }
            FButton {
                implicitHeight: Math.round(34 * root.k * Theme.scale)
                text: ActivityClock.running ? I18n.tr("Pause") : root.active ? I18n.tr("Resume") : I18n.tr("Start")
                variant: "filled"
                disabled: ActivityClock.finished
                onClicked: root.active ? ActivityClock.toggle() : ActivityClock.start(root.length, "")
            }
        }
    }
}
