import QtQuick
import qs.Commons
import qs.Widgets

// An opacity slider for one part of the UI (Appearance → Transparency). With
// `follows` set, -1 means "the same as the panels": the slider shows the panels'
// value. The link button toggles between matching and independent values.
SettingRow {
    id: root
    property var target
    property string key
    property bool follows: false
    property real from: 0.3
    readonly property real raw: target[key] ?? -1
    readonly property bool own: !follows || raw >= 0
    readonly property real shown: own ? raw : Settings.data.appearance.panelOpacity
    signal edited

    Row {
        spacing: Theme.sp2
        FSlider {
            anchors.verticalCenter: parent.verticalCenter
            width: Math.max(0, Math.min(root.controlWidth, Math.round(288 * Theme.scale)) - link.size - parent.spacing)
            accessibleName: root.title
            from: root.from
            to: 1
            stepSize: 0.01
            value: root.shown
            showValue: true
            valueText: Math.round(value * 100) + "%"
            onMoved: v => {
                root.target[root.key] = v;
                root.edited();
            }
        }
        FIconButton {
            id: link
            opacity: root.follows ? 1 : 0
            disabled: !root.follows
            activeFocusOnTab: root.follows
            Accessible.ignored: !root.follows
            active: !root.own
            accessibleName: root.own ? I18n.tr("Match panel opacity") : I18n.tr("Unlink from panel opacity")
            anchors.verticalCenter: parent.verticalCenter
            icon: root.own ? "link_off" : "link"
            size: Math.round(30 * Theme.scale)
            iconSize: 16
            onClicked: {
                root.target[root.key] = root.own ? -1 : root.shown;
                root.edited();
            }
        }
    }
}
