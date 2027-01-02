pragma Singleton

import Quickshell
import Quickshell.Io
import qs.Commons

// One index per shell, shared across Settings windows and launcher screens.
Singleton {
    id: root

    property var entries: []
    function ensureLoaded() {
        if (!entries.length && !reader.running)
            reader.running = true;
    }

    Process {
        id: reader
        command: [Paths.bin, "settings-index", "--json"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const rows = JSON.parse(text);
                    if (Array.isArray(rows))
                        root.entries = rows;
                } catch (err) {
                    console.warn("Failed to load settings index", err);
                }
            }
        }
    }
}
