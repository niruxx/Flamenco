import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Services
import qs.Widgets

// Settings → Boot splash: Plymouth themes. The installed ones with a picture of
// each (the theme's own preview, background or logo), a test run, and more from
// the KDE Store's "Plymouth Themes". Themes live in /usr/share/plymouth/themes,
// so `flamenco plymouth …` runs in a terminal with one sudo prompt (switching also
// rebuilds the initramfs), like the login screen's Apply.
CompactPage {
    id: page
    title: I18n.tr("Boot splash")
    subtitle: I18n.tr("The animation you see while the computer starts and shuts down (Plymouth). Pick a theme, try it, or get more from the KDE Store.")

    property var st: ({ installed: false, themes: [], current: "" })
    property bool loaded: false
    property string tab: "installed"           // installed | store
    property var installedPreview: null
    property var storePreview: null
    readonly property var selected: tab === "store" ? storePreview : installedPreview

    // the store
    property string query: ""
    property string sort: "rating"
    property int pageNo: 1
    property var results: []
    property bool more: false
    property int total: 0
    property string error: ""
    property bool loading: false
    property int seq: 0
    property bool searched: false
    property var pending: null
    property string prepareLabel: ""

    function themeColumns(width, spacing) {
        return Math.max(1, Math.min(3, Math.floor((width + spacing) / (248 * Theme.scale + spacing))));
    }

    function refresh() {
        if (!getter.running)
            getter.running = true;
    }
    function inTerminal(args) {
        runner.command = Paths.termHold(Paths.shellQuote(Paths.bin) + " plymouth " + args);
        runner.running = true;
    }
    function prepareStore(item) {
        if (prepareRunner.running || pending || runner.running)
            return;
        error = "";
        prepareLabel = item.name;
        prepareRunner.command = [Paths.bin, "plymouth", "prepare", item.id];
        prepareRunner.running = true;
    }
    function prepareArchive(path) {
        if (prepareRunner.running || pending || runner.running)
            return;
        error = "";
        prepareLabel = Paths.fileName(path);
        prepareRunner.command = [Paths.bin, "plymouth", "prepare-file", path];
        prepareRunner.running = true;
    }
    function confirmPending() {
        if (!pending || runner.running)
            return;
        inTerminal("commit " + Paths.shellQuote(pending.token));
    }
    function discardPending() {
        if (!pending || prepareRunner.running)
            return;
        discardRunner.command = [Paths.bin, "plymouth", "discard", pending.token];
        discardRunner.running = true;
        pending = null;
    }
    function search(again) {
        pageNo = again ? pageNo + 1 : 1;
        if (!again) {
            results = [];
            error = "";
        }
        seq++;
        loading = true;
        searched = true;
        searcher.createObject(page, { tag: seq, append: !!again, command: [Paths.bin, "get", "search", "plymouth", query, String(pageNo), sort] }).running = true;
    }
    function installedFromStore(id) {
        return st.themes.some(t => t.storeId === id);
    }
    function fmtCount(v) {
        return v >= 1e6 ? (v / 1e6).toFixed(1) + "M" : v >= 1e3 ? Math.round(v / 1e3) + "k" : String(v);
    }

    Component.onCompleted: refresh()
    onTabChanged: if (tab === "store" && !searched) search(false)
    onSortChanged: if (searched) search(false)

    Process {
        id: getter
        command: [Paths.bin, "plymouth", "status", "--json"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    page.st = JSON.parse(text);
                    page.loaded = true;
                    if (!page.installedPreview) {
                        const cur = page.st.themes.find(t => t.id === page.st.current);
                        if (cur)
                            page.installedPreview = { name: cur.name, picture: cur.picture };
                    }
                } catch (e) {}
            }
        }
    }
    // the terminal: look again once it's closed
    Process {
        id: runner
        onExited: {
            page.pending = null;
            page.refresh();
        }
    }
    Process {
        id: prepareRunner
        stdout: StdioCollector { id: prepareOut }
        stderr: StdioCollector { id: prepareErr }
        onExited: code => {
            if (code !== 0) {
                page.error = (prepareErr.text.trim().split("\n").pop() || I18n.tr("Download security check failed")).replace(/^flamenco: /, "");
                return;
            }
            try {
                const result = JSON.parse(prepareOut.text.trim());
                if (!result.token || result.scan !== "clean")
                    throw new Error(I18n.tr("Missing clean scan confirmation"));
                page.pending = { token: result.token, label: result.label || page.prepareLabel };
            } catch (e) {
                page.error = I18n.tr("The scan didn't produce a valid confirmation; installation was blocked.");
            }
        }
    }
    Process {
        id: discardRunner
    }

    // ── Plymouth itself ──
    Group {
        SettingRow {
            title: !page.loaded ? I18n.tr("Checking…")
                : !page.st.installed ? I18n.tr("Plymouth isn't installed")
                : page.st.current ? I18n.tr("Boot splash: ") + ((page.st.themes.find(t => t.id === page.st.current) || {}).name || page.st.current)
                : I18n.tr("Plymouth is installed")
            subtitle: !page.loaded ? ""
                : !page.st.installed ? I18n.tr("Install it to get a boot splash: ") + page.st.installHint
                : page.st.themes.length + I18n.tr(" themes in ") + page.st.dir
            icon: page.st.installed ? "check_circle" : "info"
            Row {
                spacing: 8
                FButton {
                    visible: page.loaded && !page.st.installed
                    text: I18n.tr("Install Plymouth")
                    variant: "tonal"
                    onClicked: {
                        runner.command = Paths.termHold(page.st.installHint);
                        runner.running = true;
                    }
                }
                FIconButton {
                    icon: "refresh"
                    size: 32
                    onClicked: page.refresh()
                }
            }
        }
        SettingRow {
            visible: page.loaded && page.st.installed && page.st.hook === false
            title: I18n.tr("Not in the initramfs yet")
            subtitle: I18n.tr("Add plymouth to HOOKS in /etc/mkinitcpio.conf (after systemd or udev), then pick a theme here so the initramfs is rebuilt")
            icon: "warning"
        }
        SettingRow {
            visible: page.loaded && page.st.installed && !page.st.splashArg
            title: I18n.tr("The kernel isn't asked for a splash")
            subtitle: I18n.tr("Add \"splash\" (and \"quiet\") to your kernel command line in your boot loader's config, or the theme won't show")
            icon: "warning"
        }
    }

    PanePicker {
        underline: true
        Layout.fillWidth: true
        options: [{ value: "installed", label: I18n.tr("Installed"), icon: "check_circle" }, { value: "store", label: I18n.tr("Get more"), icon: "download" }]
        current: page.tab
        onSelected: v => page.tab = v
    }

    // ── the big preview ──
    Rectangle {
        Layout.fillWidth: true
        Layout.preferredHeight: Math.min(Math.round(width * 9 / 16), 300 * Theme.scale)
        visible: !!page.selected
        radius: Math.max(12, Theme.rLg)
        color: "black"                      // what Plymouth draws on
        clip: true
        SafeImage {
            id: big
            anchors.fill: parent
            anchors.margins: page.tab === "store" ? 0 : parent.height * 0.18
            path: page.selected ? Paths.toUrl(page.selected.picture) : ""
            fillMode: page.tab === "store" ? Image.PreserveAspectCrop : Image.PreserveAspectFit
            sourceSize.width: 1280
            opacity: status === Image.Ready ? 1 : 0
            Behavior on opacity { Anim {} }
        }
        FIcon {
            visible: big.status !== Image.Ready
            anchors.centerIn: parent
            icon: big.status === Image.Loading ? "hourglass_empty" : "image_not_supported"
            size: 36
            color: "#888"
        }
        Rectangle {
            anchors.left: parent.left
            anchors.bottom: parent.bottom
            anchors.margins: Theme.sp3
            height: cap.implicitHeight + Theme.sp2
            width: Math.max(0, Math.min(cap.implicitWidth + Theme.sp4, parent.width - 2 * Theme.sp3))
            radius: height / 2
            color: Qt.rgba(0, 0, 0, 0.6)
            FText {
                id: cap
                anchors.centerIn: parent
                width: Math.max(0, parent.width - Theme.sp4)
                text: page.selected?.name ?? ""
                color: "white"
                font.pixelSize: Theme.fsXs
                elide: Text.ElideRight
            }
        }
    }

    // ── installed themes ──
    Item {
        Layout.fillWidth: true
        visible: page.tab === "installed"
        implicitHeight: mine.implicitHeight
        Flow {
            id: mine
            width: parent.width
            spacing: Theme.sp3
            readonly property int cols: page.themeColumns(width, spacing)
            readonly property real cardW: Math.floor((width - spacing * (cols - 1)) / cols)
            Repeater {
                model: ScriptModel { values: page.st.themes }
                Rectangle {
                    id: card
                    required property var modelData
                    readonly property bool current: modelData.id === page.st.current
                    readonly property bool shown: page.installedPreview?.picture === modelData.picture && page.installedPreview?.name === modelData.name
                    width: mine.cardW
                    height: body.implicitHeight + Theme.sp3 * 2
                    radius: Math.max(12, Theme.rLg)
                    color: Theme.alpha(Theme.surface, Math.min(1, Theme.settingsOp + 0.04))
                    border.width: current || shown ? 2 : 1
                    border.color: current ? Theme.accent : shown ? Theme.alpha(Theme.accent, 0.5) : Theme.alpha(Theme.text, 0.06)

                    ColumnLayout {
                        id: body
                        x: Theme.sp3
                        y: Theme.sp3
                        width: parent.width - Theme.sp3 * 2
                        spacing: Theme.sp2

                        Rectangle {
                            Layout.fillWidth: true
                            Layout.preferredHeight: Math.round(width * 0.56)
                            radius: Theme.rMd
                            color: "black"
                            clip: true
                            SafeImage {
                                id: pic
                                anchors.fill: parent
                                anchors.margins: parent.height * 0.15
                                path: Paths.toUrl(card.modelData.picture)
                                fillMode: Image.PreserveAspectFit
                                sourceSize.width: 480
                                opacity: status === Image.Ready ? 1 : 0
                                Behavior on opacity { Anim {} }
                            }
                            FIcon {
                                visible: pic.status !== Image.Ready
                                anchors.centerIn: parent
                                icon: card.modelData.picture ? "hourglass_empty" : "image_not_supported"
                                size: 28
                                color: "#888"
                            }
                            Rectangle {
                                visible: card.current
                                anchors.top: parent.top
                                anchors.right: parent.right
                                anchors.margins: 6
                                height: 22
                                width: tag.implicitWidth + 16
                                radius: 11
                                color: Theme.accent
                                FText {
                                    id: tag
                                    anchors.centerIn: parent
                                    text: I18n.tr("In use")
                                    font.pixelSize: Theme.fsXs
                                    font.weight: Font.DemiBold
                                    color: Theme.onAccent
                                }
                            }
                            MouseArea {
                                anchors.fill: parent
                                cursorShape: Qt.PointingHandCursor
                                onClicked: page.installedPreview = { name: card.modelData.name, picture: card.modelData.picture }
                            }
                        }
                        FText {
                            Layout.fillWidth: true
                            text: card.modelData.name
                            font.weight: Font.DemiBold
                            elide: Text.ElideRight
                        }
                        FText {
                            Layout.fillWidth: true
                            text: [card.modelData.id !== card.modelData.name ? card.modelData.id : "", card.modelData.module, card.modelData.storeId ? I18n.tr("from Flamenco") : ""].filter(s => s).join(" · ") || " "
                            dim: true
                            font.pixelSize: Theme.fsXs
                            elide: Text.ElideRight
                        }
                        FText {
                            Layout.fillWidth: true
                            visible: text !== ""
                            text: card.modelData.description
                            dim: true
                            font.pixelSize: Theme.fsXs
                            wrapMode: Text.Wrap
                            maximumLineCount: 2
                            elide: Text.ElideRight
                        }
                        Flow {
                            id: installedActions
                            Layout.fillWidth: true
                            spacing: Theme.sp1
                            FButton {
                                width: Math.min(implicitWidth, installedActions.width)
                                visible: !card.current
                                text: I18n.tr("Use")
                                icon: "check"
                                disabled: runner.running || !page.st.canSet
                                onClicked: page.inTerminal("set " + Paths.shellQuote(card.modelData.id))
                            }
                            FButton {
                                width: Math.min(implicitWidth, installedActions.width)
                                text: I18n.tr("Test")
                                icon: "play_arrow"
                                variant: "tonal"
                                disabled: runner.running
                                onClicked: page.inTerminal("test " + Paths.shellQuote(card.modelData.id) + " 6")
                            }
                            FButton {
                                width: Math.min(implicitWidth, installedActions.width)
                                visible: !!card.modelData.storeId && !card.current
                                text: I18n.tr("Remove")
                                variant: "text"
                                disabled: runner.running
                                onClicked: page.inTerminal("remove " + Paths.shellQuote(card.modelData.id))
                            }
                        }
                    }
                }
            }
        }
    }
    FText {
        Layout.fillWidth: true
        visible: page.tab === "installed" && page.loaded && page.st.themes.length === 0
        text: I18n.tr("No themes found in /usr/share/plymouth/themes")
        dim: true
    }
    Group {
        visible: page.tab === "installed"
        title: I18n.tr("Install from a file")
        SettingRow {
            id: archiveRow
            title: I18n.tr("Theme archive")
            subtitle: I18n.tr("A .tar.gz, .tar.xz or .zip with a folder holding a .plymouth file")
            icon: "folder_zip"
            Flow {
                width: Math.min(archiveRow.controlWidth, archive.implicitWidth + installArchive.implicitWidth + spacing)
                spacing: Theme.sp2
                FTextField {
                    id: archive
                    implicitWidth: 240
                    width: Math.min(implicitWidth, parent.width)
                    icon: "draft"
                    placeholder: "~/Downloads/theme.tar.gz"
                    onAccepted: if (!installArchive.disabled) installArchive.clicked()
                }
                FButton {
                    id: installArchive
                    width: Math.min(implicitWidth, parent.width)
                    text: prepareRunner.running ? I18n.tr("Scanning…") : I18n.tr("Scan and review")
                    icon: "download"
                    variant: "tonal"
                    implicitHeight: 38
                    disabled: runner.running || prepareRunner.running || page.pending !== null || archive.text.trim() === ""
                    onClicked: page.prepareArchive(Paths.expand(archive.text.trim()))
                }
            }
        }
    }

    // ── the KDE Store ──
    GridLayout {
        Layout.fillWidth: true
        visible: page.tab === "store"
        columns: width >= (260 + 170) * Theme.scale + columnSpacing ? 2 : 1
        columnSpacing: Theme.sp2
        rowSpacing: Theme.sp2
        FTextField {
            Layout.fillWidth: true
            icon: "search"
            placeholder: I18n.tr("Search boot splashes on the KDE Store")
            onAccepted: {
                page.query = text.trim();
                page.search(false);
            }
        }
        FDropdown {
            Layout.fillWidth: parent.columns === 1
            Layout.preferredWidth: 170 * Theme.scale
            options: [{ value: "rating", label: I18n.tr("Best rated") }, { value: "downloads", label: I18n.tr("Most downloaded") }, { value: "new", label: I18n.tr("Newest") }]
            current: page.sort
            onSelected: v => page.sort = v
        }
    }
    FText {
        Layout.fillWidth: true
        visible: page.tab === "store" && text !== ""
        text: page.error !== "" ? page.error : page.total > 0 ? page.total.toLocaleString(Qt.locale(), "f", 0) + I18n.tr(" found on the KDE Store (store.kde.org)") : ""
        color: page.error !== "" ? Theme.error : Theme.textDim
        font.pixelSize: Theme.fsSm
        wrapMode: Text.Wrap
    }
    Item {
        Layout.fillWidth: true
        visible: page.tab === "store"
        implicitHeight: store.implicitHeight
        Flow {
            id: store
            width: parent.width
            spacing: Theme.sp3
            readonly property int cols: page.themeColumns(width, spacing)
            readonly property real cardW: Math.floor((width - spacing * (cols - 1)) / cols)
            Repeater {
                model: ScriptModel { values: page.results }
                Rectangle {
                    id: sc
                    required property var modelData
                    readonly property bool have: page.installedFromStore(modelData.id)
                    width: store.cardW
                    height: sbody.implicitHeight + Theme.sp3 * 2
                    radius: Math.max(12, Theme.rLg)
                    color: Theme.alpha(Theme.surface, Math.min(1, Theme.settingsOp + 0.04))
                    border.width: 1
                    border.color: Theme.alpha(Theme.text, 0.06)

                    ColumnLayout {
                        id: sbody
                        x: Theme.sp3
                        y: Theme.sp3
                        width: parent.width - Theme.sp3 * 2
                        spacing: Theme.sp2
                        Rectangle {
                            Layout.fillWidth: true
                            Layout.preferredHeight: Math.round(width * 0.56)
                            radius: Theme.rMd
                            color: "black"
                            clip: true
                            SafeImage {
                                id: spic
                                anchors.fill: parent
                                path: sc.modelData.thumb || sc.modelData.preview || ""
                                fillMode: Image.PreserveAspectCrop
                                sourceSize.width: 480
                                opacity: status === Image.Ready ? 1 : 0
                                Behavior on opacity { Anim {} }
                            }
                            FIcon {
                                visible: spic.status !== Image.Ready
                                anchors.centerIn: parent
                                icon: spic.status === Image.Error || !(sc.modelData.thumb || sc.modelData.preview) ? "image_not_supported" : "hourglass_empty"
                                size: 28
                                color: "#888"
                            }
                            MouseArea {
                                anchors.fill: parent
                                cursorShape: Qt.PointingHandCursor
                                onClicked: page.storePreview = { name: sc.modelData.name, picture: sc.modelData.preview || sc.modelData.thumb }
                            }
                        }
                        FText {
                            Layout.fillWidth: true
                            text: sc.modelData.name
                            font.weight: Font.DemiBold
                            elide: Text.ElideRight
                        }
                        FText {
                            Layout.fillWidth: true
                            text: ["★ " + sc.modelData.score, page.fmtCount(sc.modelData.downloads) + I18n.tr(" downloads"), sc.modelData.updated].filter(s => s).join(" · ")
                            dim: true
                            font.pixelSize: Theme.fsXs
                            elide: Text.ElideRight
                        }
                        FText {
                            Layout.fillWidth: true
                            visible: text !== ""
                            text: sc.modelData.summary || ""
                            dim: true
                            font.pixelSize: Theme.fsXs
                            wrapMode: Text.Wrap
                            maximumLineCount: 2
                            elide: Text.ElideRight
                        }
                        RowLayout {
                            Layout.fillWidth: true
                            spacing: Theme.sp1
                            FButton {
                                Layout.fillWidth: true
                                text: sc.have ? I18n.tr("Installed") : prepareRunner.running ? I18n.tr("Scanning…") : I18n.tr("Scan and review")
                                icon: sc.have ? "check" : "download"
                                disabled: sc.have || runner.running || prepareRunner.running || page.pending !== null || !page.st.installed
                                onClicked: page.prepareStore(sc.modelData)
                            }
                            FIconButton {
                                visible: !!sc.modelData.page
                                icon: "open_in_new"
                                onClicked: Qt.openUrlExternally(sc.modelData.page)
                            }
                        }
                    }
                }
            }
        }
    }
    FText {
        Layout.fillWidth: true
        visible: page.tab === "store" && (page.loading || page.results.length === 0)
        text: page.loading ? I18n.tr("Searching the KDE Store…") : page.error !== "" ? I18n.tr("Couldn't reach the KDE Store") : I18n.tr("Nothing found")
        dim: true
        horizontalAlignment: Text.AlignHCenter
        wrapMode: Text.Wrap
    }
    FButton {
        Layout.alignment: Qt.AlignHCenter
        visible: page.tab === "store" && page.more && !page.loading
        text: I18n.tr("Show more")
        icon: "expand_more"
        variant: "tonal"
        onClicked: page.search(true)
    }
    Group {
        visible: page.pending !== null
        title: I18n.tr("Safe download confirmation")
        SettingRow {
            title: page.pending ? page.pending.label : ""
            subtitle: I18n.tr("ClamAV found no threats. This is not a guarantee of safety; review the source and install only if you trust it. Shell and installer scripts are blocked.")
            icon: "verified_user"
            Row {
                spacing: 8
                FButton {
                    text: I18n.tr("Confirm install")
                    icon: "download"
                    disabled: runner.running || !page.pending
                    onClicked: page.confirmPending()
                }
                FButton {
                    text: I18n.tr("Cancel")
                    variant: "outlined"
                    disabled: !page.pending || discardRunner.running
                    onClicked: page.discardPending()
                }
            }
        }
    }
    FText {
        Layout.fillWidth: true
        visible: page.tab === "store"
        text: I18n.tr("Themes made by the community: look at what you install. They're unpacked in your home folder first, then copied into /usr/share/plymouth/themes (that asks for your password). Install, then Use, to see one at boot.")
        dim: true
        font.pixelSize: Theme.fsXs
        wrapMode: Text.Wrap
    }

    Component {
        id: searcher
        Process {
            id: sp
            property int tag
            property bool append
            stdout: StdioCollector {
                onStreamFinished: {
                    if (sp.tag !== page.seq)
                        return;
                    try {
                        const d = JSON.parse(text);
                        page.results = sp.append ? page.results.concat(d.results || []) : (d.results || []);
                        page.more = !!d.more;
                        page.total = d.total || 0;
                        page.error = d.error || "";
                    } catch (e) {
                        page.error = I18n.tr("The search failed");
                    }
                }
            }
            onExited: {
                if (sp.tag === page.seq)
                    page.loading = false;
                sp.destroy();
            }
        }
    }
}
