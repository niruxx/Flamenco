import QtQuick
import Quickshell.Io
import qs.Commons
import qs.Services

Item {
    id: root
    required property bool watching
    property var apps: []
    property bool failed: false
    readonly property string windows: JSON.stringify(Niri.windows.map(w => ({pid: w.pid, app_id: w.app_id})))
    readonly property bool busy: stop.running

    function refresh() {
        if (watching && !scan.running && !busy) {
            scan.command = [Paths.bin, "background-apps", windows];
            scan.running = true;
        }
    }
    function terminate(app) {
        if (busy) return;
        failed = false;
        stop.command = [Paths.bin, "background-apps", windows, app.token];
        stop.running = true;
    }
    onWindowsChanged: debounce.restart()
    onWatchingChanged: if (!watching) failed = false
    Timer {
        interval: 5000
        running: root.watching
        triggeredOnStart: true
        repeat: true
        onTriggered: root.refresh()
    }
    Timer { id: debounce; interval: 450; onTriggered: root.refresh() }
    Process {
        id: scan
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    root.apps = JSON.parse(text);
                } catch (e) {
                    root.apps = [];
                    root.failed = true;
                }
            }
        }
    }
    Process {
        id: stop
        onExited: code => {
            root.failed = code !== 0;
            debounce.restart();
        }
    }
}
