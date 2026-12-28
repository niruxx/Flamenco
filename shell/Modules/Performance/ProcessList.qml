import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Services
import qs.Widgets

// The performance panel's Processes tab: every process, to search, sort by CPU, memory
// or name, and end (or, for one that won't, kill). Someone else's asks for your password first.
ColumnLayout {
    id: root
    property bool live: false                 // showing right now
    property int listHeight: 480
    spacing: Theme.sp3

    property var procs: []
    property string query: ""
    property string sort: "cpu"
    property bool mineOnly: true
    property int asking: 0                    // the pid whose End asks "sure?"
    property string status: ""

    readonly property var rows: {
        const q = query.trim().toLowerCase();
        let l = procs.filter(p => (!mineOnly || p.mine) && (!q || p.name.toLowerCase().includes(q) || p.cmd.toLowerCase().includes(q) || String(p.pid) === q));
        l = l.slice().sort((a, b) => sort === "mem" ? b.rss - a.rss : sort === "name" ? a.name.localeCompare(b.name) : b.cpu - a.cpu);
        return l.slice(0, 200);
    }
    function end(p, how) {
        status = "";
        killer.command = [Paths.bin, "procs", "kill", String(p.pid), how];
        killer.running = true;
        asking = 0;
    }
    function mb(b) {
        return b >= 1073741824 ? (b / 1073741824).toFixed(1) + " GB" : Math.round(b / 1048576) + " MB";
    }

    onLiveChanged: start()
    Component.onCompleted: start()
    function start() {
        if (!live)
            return;
        lister.running = true;
        field.focusInput();
    }
    Timer {
        running: root.live
        interval: 2000
        repeat: true
        onTriggered: if (!lister.running) lister.running = true
    }
    Process {
        id: lister
        command: [Paths.bin, "procs"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    root.procs = JSON.parse(text);
                } catch (e) {}
            }
        }
    }
    Process {
        id: killer
        stderr: StdioCollector { onStreamFinished: if (text.trim()) root.status = text.trim().split("\n").pop().replace(/^flamenco: /, "") }
        onExited: lister.running = true
    }

    RowLayout {
        Layout.fillWidth: true
        spacing: Theme.sp2
        FTextField {
            id: field
            Layout.fillWidth: true
            icon: "search"
            placeholder: I18n.tr("Search by name, command or PID")
            onEdited: t => root.query = t
            onKeyPressed: event => {
                if (event.key === Qt.Key_Escape) {
                    Panels.close();
                    event.accepted = true;
                }
            }
        }
        FSegmented {
            implicitWidth: 270
            options: [{ value: "cpu", label: I18n.tr("CPU") }, { value: "mem", label: I18n.tr("Memory") }, { value: "name", label: I18n.tr("Name") }]
            current: root.sort
            onSelected: v => root.sort = v
        }
        Row {
            spacing: 6
            FSwitch { anchors.verticalCenter: parent.verticalCenter; checked: root.mineOnly; onToggled: c => root.mineOnly = c }
            FText { anchors.verticalCenter: parent.verticalCenter; text: I18n.tr("Mine only"); dim: true }
        }
    }
    FText { Layout.fillWidth: true; visible: root.status !== ""; text: root.status; color: Theme.error; font.pixelSize: Theme.fsSm }

    ListView {
        id: list
        Layout.fillWidth: true
        implicitHeight: root.listHeight
        clip: true
        model: ScriptModel { values: root.rows; objectProp: "pid" }
        spacing: 2
        delegate: Rectangle {
            id: row
            required property var modelData
            width: list.width
            height: 46
            radius: Theme.rMd
            color: rowHov.hovered ? Theme.alpha(Theme.text, 0.05) : "transparent"
            HoverHandler { id: rowHov }
            RowLayout {
                anchors.fill: parent
                anchors.leftMargin: 10
                anchors.rightMargin: 10
                spacing: 12
                AppIcon { implicitSize: 26; name: Apps.iconFor(row.modelData.name) }
                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 0
                    FText { Layout.fillWidth: true; text: row.modelData.name; font.weight: Font.DemiBold; elide: Text.ElideRight }
                    FText { Layout.fillWidth: true; text: row.modelData.pid + " · " + row.modelData.user + " · " + row.modelData.cmd; dim: true; font.pixelSize: Theme.fsXs; elide: Text.ElideRight }
                }
                FText { Layout.preferredWidth: 64; horizontalAlignment: Text.AlignRight; text: row.modelData.cpu.toFixed(1) + "%"; mono: true; color: SystemStats.colorFor("cpu", row.modelData.cpu, Theme.text) }
                FText { Layout.preferredWidth: 80; horizontalAlignment: Text.AlignRight; text: root.mb(row.modelData.rss); mono: true; dim: true }
                FButton {
                    visible: rowHov.hovered || root.asking === row.modelData.pid
                    text: root.asking === row.modelData.pid ? I18n.tr("Sure?") : I18n.tr("End")
                    variant: root.asking === row.modelData.pid ? "filled" : "tonal"
                    implicitHeight: 30
                    onClicked: root.asking === row.modelData.pid ? root.end(row.modelData, "term") : root.asking = row.modelData.pid
                }
                FButton {
                    visible: rowHov.hovered
                    text: I18n.tr("Kill")
                    variant: "text"
                    implicitHeight: 30
                    onClicked: root.end(row.modelData, "kill")
                }
            }
        }
    }
}
