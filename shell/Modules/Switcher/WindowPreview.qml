import QtQuick
import Quickshell.Wayland
import qs.Services

Item {
    id: preview
    required property var windowInfo
    required property bool capturing
    readonly property bool ready: Niri.hyprland ? !!hypr.item?.hasContent : image.presented
    readonly property string windowKey: capturing && visible && windowInfo?.id != null ? String(windowInfo.id) : ""
    property string frame: ""
    // Titles can change while Alt+Tab is held. Rank identical titles so
    // multiple windows from the same app don't all display the first one.
    readonly property var request: {
        if (!windowKey)
            return null;
        const current = Niri.windows.find(w => w.id === windowInfo.id);
        if (!current?.app_id) return null;
        const matches = Niri.windows.filter(w => w.app_id === current.app_id && w.title === current.title);
        return [String(current.id), current.app_id, current.title ?? "", matches.findIndex(w => w.id === current.id)];
    }
    onRequestChanged: {
        if (!Niri.hyprland) NiriPreviews.refresh(preview);
    }
    Component.onDestruction: if (!Niri.hyprland) NiriPreviews.remove(preview)
    Image {
        id: image
        anchors.fill: parent
        fillMode: Image.PreserveAspectFit
        // Image.status cycles through Loading on every JPEG. Keep the last
        // successful frame and its ownership until a replacement is ready.
        property string presentedKey: ""
        readonly property bool presented: !!presentedKey && presentedKey === preview.windowKey
        visible: presented
        cache: false
        retainWhileLoading: true
        onStatusChanged: {
            if (status === Image.Ready) presentedKey = preview.windowKey;
            else if (status === Image.Null || status === Image.Error) presentedKey = "";
        }
        source: preview.frame
    }
    Loader {
        id: hypr
        anchors.fill: parent
        readonly property var target: Niri.hyprland && preview.request
            ? ToplevelManager.toplevels.values.filter(t => t.appId === preview.request[1] && t.title === preview.request[2])[preview.request[3]] ?? null : null
        active: !!target
        sourceComponent: ScreencopyView {
            captureSource: hypr.target
            live: true
        }
    }
}
