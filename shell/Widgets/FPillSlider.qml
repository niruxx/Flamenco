import QtQuick
import qs.Commons

// A framed slider for Quick Settings and the dashboard.
Rectangle {
    id: root
    property alias accessibleName: slider.accessibleName
    property alias valueText: slider.valueText
    property alias value: slider.value
    property alias icon: slider.icon
    property color from: Theme.accent
    property color to: Theme.accent2
    property bool muted: false
    signal moved(real v)
    signal iconClicked

    implicitHeight: Theme.controlHeight
    radius: Theme.rMd
    color: Theme.controlSurface

    FSlider {
        id: slider
        anchors.fill: parent
        anchors.leftMargin: Theme.sp1
        anchors.rightMargin: Theme.sp2
        accent: root.from
        endAccent: root.to
        muted: root.muted
        showValue: true
        valueText: muted ? I18n.tr("Muted") : Math.round(value * 100) + "%"
        onMoved: v => root.moved(v)
        onIconClicked: root.iconClicked()
    }
}
