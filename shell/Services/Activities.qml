pragma Singleton

import QtQuick
import Quickshell
import Quickshell.Services.Pipewire
import qs.Commons

Singleton {
    id: root
    // A stream may stay open indefinitely while the app is paused. Follow
    // active links, skipping short UI sounds and the current MPRIS player.
    readonly property var links: Pipewire.links.values.filter(l => l.source?.isStream || l.target?.isStream)
    PwObjectTracker { objects: root.links }
    readonly property var activeLinks: links.filter(l => l.state === PwLinkState.Active)
    readonly property var microphones: Audio.recorders.filter(n => activeLinks.some(l => l.target === n))
    readonly property bool mic: microphones.length > 0
    readonly property string micUsers: [...new Set(microphones.map(n => Audio.streamName(n)))].join(", ")
    readonly property var playback: {
        const sources = new Set(activeLinks.map(l => l.source));
        const player = Media.playing ? Media.nameOf(Media.player).toLowerCase() : "";
        return Audio.groupsOf(Audio.streams.filter(n => {
            if (!sources.has(n)) return false;
            const p = n.properties ?? {};
            const app = Audio.streamName(n).toLowerCase();
            const binary = String(p["application.process.binary"] || "").toLowerCase();
            if (p["media.role"] === "event" || /^(pw-play|paplay|flamenco sounds|quickshell)$/.test(binary || app)) return false;
            if ((Media.cfg.ignored || []).some(name => name.toLowerCase() === app)) return false;
            return !player || !(player === app || (binary && player.includes(binary)) || app.includes(player));
        }));
    }
    // A call can own playback, the microphone and a camera at once.
    // Keep its controls together while showing unrelated streams separately.
    readonly property var callOutput: mic ? playback.find(g => g.name === micUsers) ?? null : null
    readonly property var otherAudio: playback.filter(g => g !== callOutput)
    readonly property bool callCamera: mic && Privacy.camera && Privacy.cameraUsers === micUsers
    readonly property bool sharing: Privacy.screen && !Recorder.recording
    readonly property int count: Number(ActivityClock.active) + Number(Recorder.recording) + Number(mic)
        + Number(Privacy.camera && !callCamera) + Number(sharing) + Number(Media.playing) + otherAudio.length
    readonly property string primary: ActivityClock.active ? "clock" : Recorder.recording ? "record"
        : Media.playing ? "media" : mic ? "mic" : sharing ? "share" : Privacy.camera ? "camera"
        : playback.length ? "audio" : ""
    readonly property string icon: primary === "clock" ? (ActivityClock.finished ? "alarm" : ActivityClock.running ? "timer" : "pause_circle")
        : primary === "record" ? "fiber_manual_record" : primary === "mic" ? "mic"
        : primary === "share" ? "screen_share" : primary === "camera" ? "videocam"
        : primary === "media" ? "music_note" : "graphic_eq"
    readonly property string title: primary === "clock" ? ActivityClock.label
        : primary === "record" ? I18n.tr("Recording") : primary === "mic" ? micUsers || I18n.tr("Microphone")
        : primary === "share" ? Privacy.screenUsers || I18n.tr("Screen sharing")
        : primary === "camera" ? Privacy.cameraUsers || I18n.tr("Camera")
        : primary === "media" ? Media.title : playback[0]?.name ?? ""
    readonly property string time: primary === "clock" ? ActivityClock.display : primary === "record" ? Recorder.clock : ""
}
