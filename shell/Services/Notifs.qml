pragma Singleton

import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Services.Notifications
import qs.Commons

// Notification daemon + popup queue + persistent history.
Singleton {
    id: root

    readonly property alias popups: popupModel
    readonly property alias history: historyModel
    readonly property bool dnd: Settings.data.notifications.dnd
    property var live: ({})
    property int unread: 0

    function setDnd(on) {
        Settings.data.notifications.dnd = on;
    }

    function entryFor(n) {
        // libnotify sends -i as image-path. Keep named icons in history
        // and reserve the thumbnail slot for actual image attachments.
        const image = String(n.image || "");
        const named = image.startsWith("image://icon/");
        const icon = named ? Paths.themeIconName(image) : "";
        return {
            nid: n.id,
            appName: n.appName || "",
            appIcon: icon || n.appIcon || "",
            image: named ? "" : image,
            summary: n.summary || "",
            body: n.body || "",
            urgency: n.urgency === NotificationUrgency.Critical ? 2 : n.urgency === NotificationUrgency.Low ? 0 : 1,
            time: Date.now(),
            timeout: n.expireTimeout > 0 ? n.expireTimeout : 0,
            actionsJson: JSON.stringify((n.actions || []).map(a => ({ id: a.identifier, text: a.text })))
        };
    }

    // the first rule for this notification's app (and text, when the rule says)
    function ruleFor(e) {
        const app = String(e.appName || "").toLowerCase();
        const text = (e.summary + " " + e.body).toLowerCase();
        for (const r of Settings.data.notifications.rules || []) {
            if (!r.app || String(r.app).toLowerCase() !== app)
                continue;
            if (r.contains && !text.includes(String(r.contains).toLowerCase()))
                continue;
            return r;
        }
        return null;
    }
    // apps that have sent notifications (for adding rules)
    readonly property var apps: {
        const seen = [];
        for (let i = 0; i < historyModel.count; i++) {
            const a = historyModel.get(i).appName;
            if (a && !seen.includes(a))
                seen.push(a);
        }
        return seen.sort((a, b) => a.localeCompare(b));
    }

    function indexIn(model, nid) {
        for (let i = 0; i < model.count; i++)
            if (model.get(i).nid === nid)
                return i;
        return -1;
    }

    function hidePopup(nid) {
        const i = indexIn(popupModel, nid);
        if (i >= 0)
            popupModel.remove(i);
    }

    function dismiss(nid) {
        hidePopup(nid);
        const i = indexIn(historyModel, nid);
        if (i >= 0) {
            historyModel.remove(i);
            saveTimer.restart();
        }
        live[nid]?.dismiss();
        delete live[nid];
    }

    function invoke(nid, actionId) {
        const n = live[nid];
        const a = n?.actions?.find(x => x.identifier === actionId);
        a?.invoke();
        hidePopup(nid);
    }

    function clearAll() {
        for (const id in live)
            live[id]?.dismiss();
        live = {};
        popupModel.clear();
        if (historyModel.count) {
            historyModel.clear();
            saveTimer.restart();
        }
        unread = 0;
    }

    function markRead() {
        unread = 0;
    }

    // the notification service is the shell's unless mako shows them (Settings →
    // Notifications → Shown by): then it's let go, for mako (Mako) to take
    readonly property bool own: !Mako.on
    LazyLoader {
        active: root.own
        NotificationServer {
            keepOnReload: true
            actionsSupported: true
            bodyMarkupSupported: true
            bodySupported: true
            imageSupported: true
            persistenceSupported: true

            onNotification: n => {
                n.tracked = true;
                root.live[n.id] = n;
                n.closed.connect(() => delete root.live[n.id]);
                // Quickshell re-emits tracked notifications on a live reload.
                // History comes from the cache, so only reconnect the live handle.
                if (n.lastGeneration)
                    return;

                const e = root.entryFor(n);

                // App rules (Settings → Notifications): urgency, how long, pop-up, sound, history
                const r = root.ruleFor(e);
                if (r && r.urgency && r.urgency !== "default")
                    e.urgency = ({ low: 0, normal: 1, critical: 2 })[r.urgency] ?? e.urgency;
                if (r && r.timeout)
                    e.timeout = r.timeout < 0 ? -1 : r.timeout * 1000;
                const popup = r?.popup === "never" ? false : r?.popup === "always" ? true : Settings.data.notifications.popups && (!root.dnd || e.urgency === 2);

                if (r?.history !== false) {
                    historyModel.insert(0, e);
                    while (historyModel.count > 100)
                        historyModel.remove(historyModel.count - 1);
                    root.unread++;
                    saveTimer.restart();
                }

                if (popup) {
                    if (r?.sound !== false)
                        Sounds.notification(e.urgency === 2);
                    popupModel.insert(0, e);
                    while (popupModel.count > 5)
                        popupModel.remove(popupModel.count - 1);
                }
            }
        }
    }

    ListModel { id: popupModel }
    ListModel { id: historyModel }

    // ── persistence (images from the bus can't survive a restart; drop them) ──
    FileView {
        id: store
        path: Paths.cacheDir + "/notifications.json"
        onLoaded: {
            try {
                const items = JSON.parse(text());
                for (const e of items)
                    historyModel.append(Object.assign({ timeout: 0, appIcon: "", appName: "", body: "", summary: "", urgency: 1, time: Date.now(), actionsJson: "[]" }, e, { image: "", nid: -Math.abs(e.nid || Math.random() * 1e9) }));
            } catch (err) {}
        }
    }

    Timer {
        id: saveTimer
        interval: 1000
        onTriggered: {
            const out = [];
            for (let i = 0; i < historyModel.count; i++) {
                const e = historyModel.get(i);
                out.push({ nid: e.nid, appName: e.appName, appIcon: e.appIcon, summary: e.summary, body: e.body, urgency: e.urgency, time: e.time, timeout: 0, image: "", actionsJson: "[]" });
            }
            store.setText(JSON.stringify(out));
        }
    }

    function ago(t) {
        const s = Math.floor((Date.now() - t) / 1000);
        if (s < 60)
            return "now";
        if (s < 3600)
            return Math.floor(s / 60) + "m";
        if (s < 86400)
            return Math.floor(s / 3600) + "h";
        return Math.floor(s / 86400) + "d";
    }
}
