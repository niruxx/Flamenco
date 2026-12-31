import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Io
import Quickshell.Widgets
import qs.Commons
import qs.Services
import qs.Widgets
import qs.Modules.Settings.Pages

// The KDE Store's wallpapers (store.kde.org → Wallpapers KDE Plasma), through
// `flamenco get`. A click downloads the biggest picture (one without a logo when
// there's a choice) into <wallpaper folder>/kde-store and sets it; ones already
// there are just set. Settings → Get themes lists them too, with Remove.
ColumnLayout {
    id: root

    property string screenName: ""
    signal wallpaperApplied()
    property string query: ""
    property string sorting: "rating"       // rating | downloads | new
    property var results: []
    property var got: ({})                  // id → its picture, downloaded since the search
    property int page: 1
    property bool more: false
    property bool loading: false
    property string error: ""
    property string busy: ""                // the id being downloaded
    property int seq: 0
    property var pending: null

    function search(again) {
        page = again ? page + 1 : 1;
        loading = true;
        error = "";
        seq++;
        searcher.createObject(root, { tag: seq, append: !!again, command: [Paths.bin, "get", "search", "wallpapers", query.trim(), String(page), sorting] }).running = true;
    }
    function pathOf(r) {
        return got[r.id] || (r.paths || [])[0] || "";
    }
    function pick(r) {
        if (busy !== "" || pending)
            return;
        const have = pathOf(r);
        if (have) {
            Wallpapers.set(have, screenName);
            root.wallpaperApplied();
            return;
        }
        busy = r.id;
        error = "";
        dl.item = r;
        dl.phase = "prepare";
        dl.command = [Paths.bin, "get", "prepare", "wallpapers", r.id];
        dl.running = true;
    }
    function confirmPending() {
        if (!pending || dl.running)
            return;
        dl.phase = "commit";
        dl.token = pending.token;
        dl.command = [Paths.bin, "get", "commit", pending.token];
        dl.running = true;
    }
    function discardPending() {
        if (!pending || dl.running)
            return;
        dl.phase = "discard";
        dl.token = pending.token;
        dl.command = [Paths.bin, "get", "discard", pending.token];
        pending = null;
        dl.running = true;
    }

    Component.onCompleted: search(false)
    spacing: Theme.sp3

    RowLayout {
        Layout.fillWidth: true
        spacing: Theme.sp2
        FTextField {
            Layout.fillWidth: true
            implicitHeight: 38
            icon: "search"
            placeholder: I18n.tr("Search the KDE Store (abstract, space, nature…)")
            onAccepted: {
                root.query = text;
                root.search(false);
            }
        }
        FSegmented {
            implicitWidth: 300
            implicitHeight: 38
            options: [{ value: "rating", label: I18n.tr("Top rated") }, { value: "downloads", label: I18n.tr("Popular") }, { value: "new", label: I18n.tr("Newest") }]
            current: root.sorting
            onSelected: v => {
                root.sorting = v;
                root.search(false);
            }
        }
    }

    Group {
        visible: root.pending !== null
        title: I18n.tr("Safe download confirmation")
        SettingRow {
            title: root.pending ? root.pending.item.name : ""
            subtitle: I18n.tr("ClamAV found no threats. This is not a guarantee of safety; review the source and install only if you trust it.")
            icon: "verified_user"
            Row {
                spacing: 8
                FButton {
                    text: I18n.tr("Confirm and use")
                    icon: "download"
                    disabled: root.pending === null || dl.running
                    onClicked: root.confirmPending()
                }
                FButton {
                    text: I18n.tr("Cancel")
                    variant: "outlined"
                    disabled: root.pending === null || dl.running
                    onClicked: root.discardPending()
                }
            }
        }
    }

    GridView {
        id: grid
        Layout.fillWidth: true
        Layout.fillHeight: true
        Layout.preferredHeight: 420
        readonly property int cols: Math.max(2, Math.floor(width / 220))
        cellWidth: width / cols
        cellHeight: cellWidth * 0.62
        clip: true
        // diffed: the next page is added below instead of replacing the list
        model: ScriptModel { values: root.results }
        boundsBehavior: Flickable.OvershootBounds
        SmoothWheel { view: grid }
        onAtYEndChanged: if (atYEnd && !root.loading && root.more && count > 0) root.search(true)

        FText {
            anchors.centerIn: parent
            visible: grid.count === 0
            text: root.loading ? I18n.tr("Searching…") : root.error || I18n.tr("Nothing found")
            color: root.error ? Theme.error : Theme.textDim
        }

        delegate: Item {
            id: cell
            required property var modelData
            readonly property bool here: root.pathOf(modelData) !== ""
            readonly property bool current: here && Wallpapers.current === root.pathOf(modelData)
            width: grid.cellWidth
            height: grid.cellHeight
            ClippingRectangle {
                anchors.fill: parent
                anchors.margins: 6
                radius: Theme.rMd
                color: Theme.surfaceHigh
                border.width: cell.current ? 2 : 0
                border.color: Theme.accent
                Image {
                    anchors.fill: parent
                    source: cell.modelData.thumb || cell.modelData.preview || ""
                    sourceSize.width: 440
                    fillMode: Image.PreserveAspectCrop
                    asynchronous: true
                }
                Rectangle {
                    anchors.fill: parent
                    color: Theme.alpha(Theme.bg, 0.55)
                    visible: root.busy === cell.modelData.id
                    FText { anchors.centerIn: parent; text: I18n.tr("Downloading…"); color: "white" }
                }
                // its name, and whether it's here already
                Rectangle {
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.bottom: parent.bottom
                    height: 28
                    gradient: Gradient {
                        GradientStop { position: 0; color: "transparent" }
                        GradientStop { position: 1; color: "#a0000000" }
                    }
                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 8
                        anchors.rightMargin: 8
                        spacing: 4
                        FText {
                            Layout.fillWidth: true
                            text: cell.modelData.name
                            color: "white"
                            font.pixelSize: Theme.fsXs
                            elide: Text.ElideRight
                        }
                        FIcon {
                            visible: cell.here
                            icon: cell.current ? "check_circle" : "download_done"
                            size: 14
                            color: "white"
                        }
                        FText {
                            text: "★ " + cell.modelData.score
                            color: "white"
                            font.pixelSize: Theme.fsXs
                        }
                    }
                }
                StateLayer {
                    disabled: root.busy !== "" || root.pending !== null
                    onClicked: root.pick(cell.modelData)
                }
            }
        }
    }

    FText {
        Layout.fillWidth: true
        text: I18n.tr("From store.kde.org · saved to ") + Wallpapers.dir + I18n.tr("/kde-store · remove them in Settings → Get themes")
        dim: true
        font.pixelSize: Theme.fsXs
        elide: Text.ElideRight
    }

    Component {
        id: searcher
        Process {
            id: sp
            property int tag
            property bool append
            stdout: StdioCollector {
                onStreamFinished: {
                    if (sp.tag !== root.seq)
                        return;
                    try {
                        const d = JSON.parse(text);
                        if (!sp.append)
                            root.got = {};
                        root.results = (sp.append ? root.results : []).concat(d.results || []);
                        root.more = !!d.more;
                        root.error = d.error || "";
                    } catch (e) {
                        root.error = I18n.tr("Unexpected answer from the KDE Store");
                    }
                }
            }
            onExited: {
                if (sp.tag === root.seq)
                    root.loading = false;
                sp.destroy();
            }
        }
    }
    Process {
        id: dl
        property var item
        property string phase: ""
        property string token: ""
        stdout: StdioCollector { id: dlout }
        stderr: StdioCollector {
            id: dlerr
        }
        onExited: code => {
            root.busy = "";
            const output = dlout.text.trim();
            if (code !== 0) {
                root.error = (dlerr.text.trim().split("\n").pop() || I18n.tr("Download security check failed")).replace(/^flamenco: /, "");
                return;
            }
            let result;
            try {
                result = output ? JSON.parse(output) : {};
            } catch (e) {
                root.error = I18n.tr("The scan didn't produce a valid confirmation; installation was blocked.");
                return;
            }
            if (dl.phase === "prepare") {
                if (!result.token || result.scan !== "clean") {
                    root.error = I18n.tr("The scan didn't produce a valid confirmation; installation was blocked.");
                    return;
                }
                root.pending = { token: result.token, item: dl.item };
            } else if (dl.phase === "commit") {
                const path = (result.paths || [])[0] || "";
                if (result.installed !== true || !path) {
                    root.error = I18n.tr("The installer didn't confirm success.");
                    return;
                }
                const g = Object.assign({}, root.got);
                g[dl.item.id] = path;
                root.got = g;
                root.pending = null;
                Wallpapers.set(path, root.screenName);
                Wallpapers.rescan();
                root.wallpaperApplied();
            } else if (dl.phase === "discard") {
                root.error = "";
            }
        }
    }
}
