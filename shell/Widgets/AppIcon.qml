import QtQuick
import Quickshell
import Quickshell.Widgets
import qs.Commons

// Themed application icon with a sane fallback. When neither the icon nor the
// fallback is available, show the application initial or a question mark.
IconImage {
    id: root
    property string name: ""
    property string fallbackLabel: ""
    property string fallback: fallbackLabel ? "" : "application-x-executable"
    readonly property bool missing: String(source) === "" || backer.status === Image.Error

    implicitSize: 32
    // On the main thread: theme icons are looked up through Qt's icon theme, which
    // isn't safe on the background image thread ("Cannot create children for a parent
    // that is in a different thread" in the log). Lookups there could jam that thread,
    // and every image loading in the background (wallpapers, covers) waited forever.
    // Icons are small and cached, so this costs little.
    asynchronous: false
    source: {
        if (name.startsWith("/") || name.startsWith("file:"))
            return name.startsWith("/") ? "file://" + name : name;
        const src = name.startsWith("image:") ? Paths.checkedIconUrl(name)
            : name ? Quickshell.iconPath(name, true) : "";
        return src || (fallback ? Quickshell.iconPath(fallback, true) : "");
    }

    Rectangle {
        visible: root.missing
        anchors.fill: parent
        radius: width * 0.28
        color: root.fallbackLabel ? Theme.accentContainer : Theme.alpha(Theme.text, 0.1)
        FText {
            visible: !!root.fallbackLabel
            anchors.centerIn: parent
            text: (Array.from(root.fallbackLabel.trim())[0] || "?").toUpperCase()
            color: Theme.onAccentContainer
            font.pixelSize: Math.max(8, Math.round(parent.width / 2))
            font.weight: Font.DemiBold
        }
        FIcon {
            visible: !root.fallbackLabel
            anchors.centerIn: parent
            icon: "question_mark"
            size: Math.max(10, Math.round(parent.width * 0.62))
            color: Theme.textDim
        }
    }
}
