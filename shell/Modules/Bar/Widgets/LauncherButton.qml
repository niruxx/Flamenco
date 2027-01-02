import QtQuick
import QtQuick.Effects
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Services
import qs.Widgets

// The start button (bar widget "launcher"). Settings → Bar → Start button sets
// its icon (the apps grid, your distro's logo, Flamenco's flame or your own),
// and an optional label.
BarChip {
    id: root
    property string screenName
    readonly property var b: Settings.data.bar
    readonly property string kind: b.startIcon || "apps"
    readonly property string label: Theme.barVertical ? "" : (b.startLabel || "")
    // an image to show instead of a Material Symbols icon: the distro logo (from
    // os-release, through the icon theme), the flame, or a custom picture
    readonly property string image: {
        if (kind === "distro")
            return logo ? Quickshell.iconPath(logo, true) : "";
        if (kind === "flamenco")
            return Qt.resolvedUrl("../../../assets/flame.svg");
        if (kind === "custom" && /^(\/|~\/|file:)/.test(b.startCustom || ""))
            return Paths.toUrl(b.startCustom);
        return "";
    }
    readonly property string symbol: kind === "custom" && !image && b.startCustom ? b.startCustom : "apps"
    property string logo: ""

    // A tonal launcher button on the attached bar and in start menu mode.
    readonly property bool filled: Settings.data.launcher.startMenu || Theme.barStyle === "attached"
    readonly property color ink: filled && highlighted ? Theme.accentText : Theme.accent
    radius: highlighted ? Theme.rLg : Theme.buttonRadius(width, height)
    color: filled ? (highlighted ? Theme.accent : Theme.accentContainer) : highlighted ? Theme.alpha(Theme.accent, 0.18) : "transparent"
    padding: label ? (filled ? 13 : 10) : (cross - glyph.width) / 2
    highlighted: Panels.current === "launcher" && Panels.screen === screenName
    onClicked: Panels.toggle("launcher", screenName, root)

    Row {
        spacing: 7
        Item {
            id: glyph
            width: Math.min(root.cross, Theme.barIcon)
            height: width
            anchors.verticalCenter: parent.verticalCenter

            FIcon {
                anchors.centerIn: parent
                visible: !root.image || pic.status === Image.Error
                icon: root.symbol
                size: Math.round(root.cross * 0.6)
                color: root.ink
                fill: root.highlighted ? 1 : 0
            }
            Image {
                id: pic
                anchors.fill: parent
                visible: !!root.image && root.kind !== "flamenco"
                source: root.image
                sourceSize: Qt.size(width * 2, height * 2)
                fillMode: Image.PreserveAspectFit
                smooth: true
                asynchronous: true
            }
            // the flame takes the accent color
            Image {
                id: flame
                anchors.fill: parent
                visible: false
                source: root.kind === "flamenco" ? root.image : ""
                sourceSize: Qt.size(width * 2, height * 2)
                fillMode: Image.PreserveAspectFit
            }
            MultiEffect {
                anchors.fill: parent
                visible: root.kind === "flamenco"
                source: flame
                colorization: 1
                colorizationColor: root.ink
            }
        }
        FText {
            visible: root.label !== ""
            anchors.verticalCenter: parent.verticalCenter
            text: root.label
            font.weight: Font.DemiBold
            color: root.filled && root.highlighted ? Theme.accentText : root.highlighted ? Theme.accent : Theme.text
        }
    }

    // LOGO= in os-release names the distro's logo icon (e.g. archlinux-logo)
    FileView {
        path: root.kind === "distro" ? "/etc/os-release" : ""
        onLoaded: {
            const line = text().split("\n").find(l => l.startsWith("LOGO="));
            // without its quotes
            root.logo = line ? line.slice(5).replace(/^\W+|\W+$/g, "") : "";
        }
    }
}
