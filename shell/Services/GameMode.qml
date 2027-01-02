pragma Singleton

import QtQuick
import Quickshell
import qs.Commons

Singleton {
    readonly property var cfg: Settings.data.gaming
    // Only observe app changes when automatic activation is enabled. The shell's
    // own panels can take keyboard focus without changing the active window.
    readonly property string appId: cfg.autoGameMode ? (Niri.activeWindow?.app_id ?? "") : ""
    readonly property bool detected: {
        if (!appId)
            return false;
        const id = appId.toLowerCase();
        if (/^steam_app_\d+$/.test(id) || cfg.extraGameIds.toLowerCase().split(/[,\s]+/).includes(id))
            return true;
        if (id === "gamescope")
            return !Paths.remoteActive;
        if (["steam", "steamwebhelper", "com.valvesoftware.steam", "lutris", "net.lutris.lutris",
             "heroic", "com.heroicgameslauncher.hgl", "bottles", "com.usebottles.bottles"].includes(id))
            return false;
        const categories = Apps.lookup(appId)?.categories ?? [];
        return categories.includes("Game") && !categories.includes("Utility");
    }

    // Manual activation lasts for this shell session. Turning off an automatic
    // activation lasts until the player switches away from the game.
    property bool manual: false
    property bool dismissed: false
    onAppIdChanged: dismissed = false
    readonly property bool active: manual || (detected && !dismissed)
    readonly property string status: !active ? I18n.tr("Off") : manual ? I18n.tr("On") : I18n.tr("Automatic")
    readonly property bool quiet: active && cfg.quietNotifications
    readonly property bool keepAwake: active && cfg.keepAwake
    readonly property bool pauseWallpaper: active && cfg.pauseWallpaper
    readonly property bool hideOsd: active && cfg.hideOsd

    function toggle() {
        const enable = !active;
        dismissed = !enable && detected;
        manual = enable && !detected;
    }
}
