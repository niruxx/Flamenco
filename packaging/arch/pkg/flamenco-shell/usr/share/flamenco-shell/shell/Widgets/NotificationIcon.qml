import QtQuick
import qs.Commons

// System alerts carry status names, not desktop application IDs. Use the
// shell's symbols so even a minimal desktop icon theme can show the state.
Item {
    id: root
    property string name: ""
    property int implicitSize: 18
    property color tint: Theme.accent
    implicitWidth: implicitSize
    implicitHeight: implicitSize

    readonly property string symbol: {
        const key = (name.startsWith("image://icon/") ? Paths.themeIconName(name) : name).replace(/-symbolic$/, "");
        if (/^battery-(?:.*-)?charging$/.test(key))
            return "battery_charging_full";
        const level = key.match(/^battery-level-(100|[0-9]{1,2})$/);
        if (level) {
            const percent = Number(level[1]);
            if (percent <= 10)
                return "battery_0_bar";
            return percent >= 95 ? "battery_full" : "battery_" + Math.round(percent * 0.06) + "_bar";
        }
        switch (key) {
        case "battery-caution":
        case "battery-low": return "battery_alert";
        case "battery-empty": return "battery_0_bar";
        case "battery": return "battery_full";
        case "battery-good": return "battery_4_bar";
        case "battery-full": return "battery_full";
        case "dialog-warning": return "warning";
        case "dialog-error": return "error";
        case "dialog-information": return "info";
        case "hourglass": return "hourglass_bottom";
        case "self-care": return "self_improvement";
        case "alarm": return "alarm";
        case "video-x-generic": return "videocam";
        case "color-select": return "colorize";
        default: return "";
        }
    }

    AppIcon {
        id: app
        anchors.fill: parent
        implicitSize: root.implicitSize
        name: root.symbol ? "" : root.name
        fallback: ""
        visible: !missing
    }
    FIcon {
        anchors.centerIn: parent
        visible: app.missing
        icon: root.symbol || "notifications"
        size: root.implicitSize
        color: root.tint
    }
}
