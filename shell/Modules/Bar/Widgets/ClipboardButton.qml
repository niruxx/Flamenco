import QtQuick
import qs.Commons
import qs.Services
import qs.Widgets

// Bar widget "clipboard": opens the clipboard history.
FIconButton {
    id: root
    property string screenName
    property bool barVisible: Settings.data.clipboard.showBarIcon
    accessibleName: I18n.tr("Clipboard history")
    icon: "content_paste"
    size: Theme.barItem
    active: Panels.current === "clipboard" && Panels.screen === screenName
    onClicked: Panels.toggle("clipboard", screenName, root)
}
