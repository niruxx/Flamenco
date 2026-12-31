import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Io
import Quickshell.Widgets
import qs.Commons
import qs.Services
import qs.Widgets
import qs.Modules.Settings.Pages

// Wallhaven (wallhaven.cc), safe-for-work images at least the screen's size.
// A click downloads it into <wallpaper folder>/wallhaven and sets it.
ColumnLayout {
    id: root

    property string screenName: ""
    signal wallpaperApplied()
    property size minSize: Qt.size(1920, 1080)
    property string query: ""
    property string sorting: "toplist"
    property var results: []
    property int page: 1
    property int lastPage: 1
    property bool loading: false
    property string error: ""
    property string busy: ""                // the image being downloaded
    property var pending: null

    function prepare(url, name) {
        if (busy !== "" || pending)
            return;
        error = "";
        busy = url;
        dl.item = { url: url, name: name };
        dl.phase = "prepare";
        dl.command = [Paths.bin, "wallhaven", "prepare", url];
        dl.running = true;
    }
    function confirmPending() {
        if (!pending || dl.running)
            return;
        dl.phase = "commit";
        dl.command = [Paths.bin, "wallhaven", "commit", pending.token];
        dl.running = true;
    }
    function discardPending() {
        if (!pending || dl.running)
            return;
        dl.phase = "discard";
        dl.command = [Paths.bin, "wallhaven", "discard", pending.token];
        pending = null;
        dl.running = true;
    }

    function search(more) {
        page = more ? page + 1 : 1;
        loading = true;
        error = "";
        const q = encodeURIComponent(query.trim());
        const url = "https://wallhaven.cc/api/v1/search?q=" + q + "&categories=110&purity=100&sorting=" + sorting
            + (sorting === "toplist" ? "&topRange=1M" : "") + "&atleast=" + Math.round(minSize.width) + "x" + Math.round(minSize.height) + "&page=" + page;
        const xhr = new XMLHttpRequest();
        xhr.onreadystatechange = () => {
            if (xhr.readyState !== XMLHttpRequest.DONE)
                return;
            loading = false;
            if (xhr.status !== 200) {
                error = xhr.status === 429 ? I18n.tr("Wallhaven is busy; try again in a minute") : I18n.tr("Couldn't reach Wallhaven") + (xhr.status ? " (" + xhr.status + ")" : "");
                return;
            }
            try {
                const d = JSON.parse(xhr.responseText);
                results = (more ? results : []).concat(d.data ?? []);
                lastPage = d.meta?.last_page ?? 1;
            } catch (e) {
                error = I18n.tr("Unexpected answer from Wallhaven");
            }
        };
        xhr.open("GET", url);
        xhr.send();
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
            placeholder: I18n.tr("Search Wallhaven (nature, city, minimal…)")
            onAccepted: {
                root.query = text;
                root.search(false);
            }
        }
        FSegmented {
            implicitWidth: 320
            implicitHeight: 38
            options: [{ value: "toplist", label: I18n.tr("Top") }, { value: "date_added", label: I18n.tr("Latest") }, { value: "random", label: I18n.tr("Random") }, { value: "relevance", label: I18n.tr("Relevant") }]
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
            title: root.pending ? root.pending.name : ""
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
        Layout.preferredHeight: 420
        readonly property int cols: Math.max(2, Math.floor(width / 220))
        cellWidth: width / cols
        cellHeight: cellWidth * 0.62
        clip: true
        // diffed: the next page is added below instead of replacing the list (which scrolled to the top)
        model: ScriptModel { values: root.results }
        boundsBehavior: Flickable.OvershootBounds
        SmoothWheel { view: grid }
        // the next page when the end comes into view
        onAtYEndChanged: if (atYEnd && !root.loading && root.page < root.lastPage && count > 0) root.search(true)

        FText {
            anchors.centerIn: parent
            visible: grid.count === 0
            text: root.loading ? I18n.tr("Searching…") : root.error || I18n.tr("Nothing found")
            color: root.error ? Theme.error : Theme.textDim
        }

        delegate: Item {
            id: cell
            required property var modelData
            width: grid.cellWidth
            height: grid.cellHeight
            ClippingRectangle {
                anchors.fill: parent
                anchors.margins: 6
                radius: Theme.rMd
                color: Theme.surfaceHigh
                Image {
                    anchors.fill: parent
                    source: cell.modelData.thumbs?.small ?? ""
                    fillMode: Image.PreserveAspectCrop
                    asynchronous: true
                }
                Rectangle {
                    anchors.fill: parent
                    color: Theme.alpha(Theme.bg, 0.55)
                    visible: root.busy === cell.modelData.path
                    FText { anchors.centerIn: parent; text: I18n.tr("Downloading…"); color: "white" }
                }
                FText {
                    anchors.right: parent.right
                    anchors.bottom: parent.bottom
                    anchors.margins: 6
                    text: cell.modelData.resolution ?? ""
                    color: "white"
                    font.pixelSize: Theme.fsXs
                    style: Text.Outline
                    styleColor: "#80000000"
                }
                StateLayer {
                    disabled: root.busy !== "" || root.pending !== null
                    onClicked: root.prepare(cell.modelData.path, cell.modelData.id || cell.modelData.resolution || I18n.tr("Wallhaven image"))
                }
            }
        }
    }

    FText {
        Layout.fillWidth: true
        text: I18n.tr("From wallhaven.cc · saved to ") + Wallpapers.dir + "/wallhaven"
        dim: true
        font.pixelSize: Theme.fsXs
    }

    Process {
        id: dl
        property string phase: ""
        property var item: null
        stdout: StdioCollector { id: dlout }
        stderr: StdioCollector {
            id: dlerr
        }
        onExited: code => {
            root.busy = "";
            if (code !== 0) {
                root.error = (dlerr.text.trim().split("\n").pop() || I18n.tr("Download security check failed")).replace(/^flamenco: /, "");
                return;
            }
            if (dl.phase === "commit") {
                const path = dlout.text.trim();
                if (!path) {
                    root.error = I18n.tr("The installer didn't confirm success.");
                    return;
                }
                root.pending = null;
                Wallpapers.set(path, root.screenName);
                Wallpapers.rescan();
                root.wallpaperApplied();
                return;
            }
            let result;
            try {
                result = dlout.text.trim() ? JSON.parse(dlout.text.trim()) : {};
            } catch (e) {
                root.error = I18n.tr("The scan didn't produce a valid confirmation; installation was blocked.");
                return;
            }
            if (dl.phase === "prepare") {
                if (!result.token || result.scan !== "clean") {
                    root.error = I18n.tr("The scan didn't produce a valid confirmation; installation was blocked.");
                    return;
                }
                root.pending = { token: result.token, name: dl.item.name };
            } else if (dl.phase === "discard") {
                root.error = "";
            }
        }
    }
}
