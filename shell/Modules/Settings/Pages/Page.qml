import QtQuick
import QtQuick.Layouts
import qs.Commons
import qs.Services
import qs.Widgets

// A centered settings page with a prominent title and a
// line on what it's for, then its groups of rounded rows.
FScroll {
    id: root
    property bool compactSettings: false
    property string title
    property string subtitle
    default property alias body: col.data

    readonly property real pageInset: Math.min(Theme.sp5, width / 12)
    readonly property int verticalInset: compactSettings ? Theme.sp4 : Theme.sp6
    contentHeight: col.implicitHeight + verticalInset * 2 + (more.visible ? more.height + col.spacing : 0)

    // which panes have fine-tuning that's hidden until asked for ("": the page itself)
    property var advancedPanes: []
    property bool hasAdvanced: advancedPanes.length > 0
    FButton {
        id: more
        visible: root.hasAdvanced
        x: col.x + (col.width - width) / 2
        y: col.y + col.height + col.spacing
        variant: "text"
        icon: Panels.advanced ? "expand_less" : "tune"
        text: Panels.advanced ? I18n.tr("Show fewer options") : I18n.tr("Show advanced options")
        onClicked: Panels.setAdvanced(!Panels.advanced)
    }

    ColumnLayout {
        id: col
        width: Math.max(0, Math.min(Theme.pageMaxWidth, root.width - root.gutter - root.pageInset * 2))
        x: (root.width - root.gutter - width) / 2
        y: root.verticalInset
        spacing: root.compactSettings ? Theme.sp3 : Theme.sp4

        // hero
        RowLayout {
            Layout.fillWidth: true
            Layout.bottomMargin: root.compactSettings ? 0 : Theme.sp2
            spacing: 16
            ColumnLayout {
                Layout.fillWidth: true
                spacing: root.compactSettings ? Theme.sp1 : Theme.sp2
                FText {
                    Layout.fillWidth: true
                    wrapMode: Text.Wrap
                    text: root.title
                    font.pixelSize: root.compactSettings ? Math.round(24 * Theme.scale) : Math.round(Theme.fsXxl * 1.1)
                    font.weight: Font.DemiBold
                }
                FText {
                    Layout.fillWidth: true
                    visible: text !== ""
                    font.pixelSize: root.compactSettings ? Theme.fsSm : Theme.fsMd
                    text: root.subtitle
                    dim: true
                    wrapMode: Text.Wrap
                }
            }
        }
    }
}
