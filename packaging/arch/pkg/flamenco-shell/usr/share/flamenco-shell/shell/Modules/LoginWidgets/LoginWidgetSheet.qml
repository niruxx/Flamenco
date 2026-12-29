import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Services
import qs.Widgets

// Shown while editing: every widget that can be added, and Done.
Rectangle {
    id: root

    property bool open: false
    property int sizeIndex: 0
    property bool expanded: true
    onOpenChanged: if (open) expanded = true
    signal done

    implicitWidth: col.implicitWidth + Theme.sp5 * 2
    implicitHeight: col.implicitHeight + Theme.sp4 * 2
    radius: Theme.rXl
    color: Theme.surface
    border.width: 1
    border.color: Theme.alpha(Theme.border, 0.6)

    visible: opacity > 0
    opacity: open ? 1 : 0
    transform: Translate { y: root.open ? 0 : 40; Behavior on y { Anim { easing.bezierCurve: Theme.curves.emphasizedDecel } } }
    Behavior on opacity { Anim { duration: Theme.durShort } }

    ColumnLayout {
        id: col
        anchors.centerIn: parent
        spacing: Theme.sp3

        RowLayout {
            Layout.preferredWidth: 616
            spacing: Theme.sp3
            ColumnLayout {
                spacing: 0
                FText {
                    text: I18n.tr("Clock & widgets")
                    font.pixelSize: Theme.fsXl
                    font.weight: Font.Bold
                }
                FText {
                    text: LoginLayout.failed ? I18n.tr("Could not save the layout") : I18n.tr("Visible to everyone on login and lock screens")
                    dim: true
                    font.pixelSize: Theme.fsSm
                }
            }
            Item { Layout.fillWidth: true }
            FButton {
                text: root.expanded ? I18n.tr("Collapse") : I18n.tr("Expand")
                icon: root.expanded ? "expand_more" : "expand_less"
                onClicked: root.expanded = !root.expanded
            }
            FButton {
                text: I18n.tr("Done")
                icon: "check"
                onClicked: root.done()
            }
        }

        RowLayout {
            visible: root.expanded
            spacing: Theme.sp2
            FText { text: I18n.tr("Clock style"); font.weight: Font.Medium }
            Repeater {
                model: ["Google Sans", "Rounded", "Bold", "Thin"]
                Rectangle {
                    id: choice
                    required property string modelData
                    readonly property bool selected: LoginLayout.clockStyle === modelData
                    implicitWidth: modelData === "Google Sans" ? 112 : 76
                    implicitHeight: 38
                    radius: 19
                    color: selected ? Theme.accent : Theme.surfaceHigh
                    FText {
                        anchors.centerIn: parent
                        text: choice.modelData === "Rounded" ? I18n.tr("Rounded") : choice.modelData === "Bold" ? I18n.tr("Bold") : choice.modelData === "Thin" ? I18n.tr("Thin") : choice.modelData
                        color: choice.selected ? Theme.onAccent : Theme.text
                    }
                    StateLayer { onClicked: LoginLayout.styleClock(choice.modelData) }
                }
            }
            Item { Layout.fillWidth: true }
            FButton {
                text: I18n.tr("Reset position")
                icon: "restart_alt"
                onClicked: LoginLayout.moveClock(0.5, -1)
            }
        }

        RowLayout {
            visible: root.expanded
            spacing: Theme.sp2
            FText { text: I18n.tr("Widget size"); font.weight: Font.Medium }
            Repeater {
                model: LoginLayout.sizes
                Rectangle {
                    id: option
                    required property int index
                    required property string modelData
                    readonly property bool selected: root.sizeIndex === index
                    implicitWidth: caption.implicitWidth + 32
                    implicitHeight: 36
                    radius: selected ? 18 : 12
                    color: selected ? Theme.accent : Theme.surfaceHigh
                    FText {
                        id: caption
                        anchors.centerIn: parent
                        text: option.modelData
                        color: option.selected ? Theme.onAccent : Theme.text
                    }
                    StateLayer { onClicked: root.sizeIndex = option.index }
                }
            }
        }

        GridLayout {
            columns: 5
            columnSpacing: Theme.sp2
            rowSpacing: Theme.sp2
            id: tiles
            visible: root.expanded

            Repeater {
                model: LoginLayout.catalog

                Rectangle {
                    id: tile
                    required property var modelData
                    readonly property bool available: LoginLayout.widgets.length < 64 && !(modelData.single && LoginLayout.has(modelData.type))
                                                      && (modelData.type !== "battery" || Power.hasBattery)

                    Layout.fillWidth: true
                    implicitWidth: 112
                    implicitHeight: 74
                    radius: Theme.rMd
                    color: Theme.alpha(Theme.surfaceHigh, available ? 1 : 0.5)
                    opacity: available ? 1 : 0.45

                    ColumnLayout {
                        anchors.centerIn: parent
                        spacing: Theme.sp1
                        FIcon {
                            Layout.alignment: Qt.AlignHCenter
                            icon: tile.modelData.icon
                            size: 28
                            fill: 1
                            color: Theme.accent
                        }
                        FText {
                            Layout.alignment: Qt.AlignHCenter
                            text: tile.modelData.name
                            font.pixelSize: Theme.fsSm
                        }
                    }

                    StateLayer {
                        disabled: !tile.available
                        onClicked: LoginLayout.add(tile.modelData.type, { size: root.sizeIndex })
                    }
                }
            }
        }
    }
}
