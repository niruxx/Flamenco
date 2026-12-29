pragma Singleton

import QtQuick
import Quickshell
import Quickshell.Io

// Share one capture helper across all switcher cards, including duplicate
// edge cards in the carousel. Send titles on stdin, never in process arguments.
Singleton {
    id: root
    property var clients: new Set()
    property string request: ""
    // Unchanged windows may only send a single frame. Reuse it if the
    // carousel reassigns that window to a different delegate.
    property var latest: new Map()
    function refresh(client) {
        if (client.request) {
            clients.add(client);
            client.frame = latest.get(client.request[0]) ?? "";
        } else {
            clients.delete(client);
            client.frame = "";
        }
        update.restart();
    }
    function remove(client) {
        clients.delete(client);
        update.restart();
    }
    Timer {
        id: update
        interval: 12
        onTriggered: {
            const entries = new Map();
            for (const client of root.clients) {
                if (client.request) entries.set(client.request[0], client.request);
            }
            for (const key of root.latest.keys())
                if (!entries.has(key)) root.latest.delete(key);
            if (!entries.size) {
                root.request = "";
                helper.running = false;
                return;
            }
            const next = JSON.stringify(Array.from(entries.values())) + "\n";
            if (helper.running && root.request !== next) helper.write(next);
            root.request = next;
            if (!helper.running) helper.running = true;
        }
    }
    Process {
        id: helper
        command: ["python3", Quickshell.shellDir + "/Modules/Switcher/previews.py"]
        stdinEnabled: true
        stderr: SplitParser { onRead: line => console.warn("capture:",line) }
        onStarted: write(root.request)
        stdout: SplitParser {
            onRead: line => {
                const split = line.indexOf(" ");
                const key = line.slice(0, split);
                for (const client of root.clients) {
                    if (client.request?.[0] === key) {
                        client.frame = "data:image/jpeg;base64," + line.slice(split + 1);
                        root.latest.set(key, client.frame);
                    }
                }
            }
        }
    }
}
