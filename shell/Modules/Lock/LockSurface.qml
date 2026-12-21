import QtQuick
import QtQuick.Layouts
import Quickshell.Widgets
import qs.Commons
import qs.Services
import qs.Widgets

Item {
    id: root

    property var ctx: null
    property string screenName: ""
    // 0 → 1 on lock, back to 0 while unlocking
    property real p: 0
    Component.onCompleted: p = 1
    Connections {
        target: root.ctx
        function onUnlockingChanged() {
            if (root.ctx.unlocking)
                root.p = 0;
        }
        function onLockedChanged() {
            if (root.ctx.locked)
                root.p = 1;
        }
    }
    readonly property bool editing: ctx === null
    readonly property var cfg: Settings.data.lock
    Behavior on p { Anim { motionRole: root.ctx?.unlocking ? "exit" : "enter"; area: "lock" } }

    Rectangle { anchors.fill: parent; color: "#191622" }
    Image {
        anchors.fill: parent
        source: Wallpapers.stillUrl(Wallpapers.forScreen(root.screenName))
        sourceSize: Qt.size(width * Screen.devicePixelRatio, height * Screen.devicePixelRatio)
        fillMode: Image.PreserveAspectCrop
        opacity: 1 - 0.45 * root.p
    }

    component Label: FText {
        color: "#f0eefb"
        font.pixelSize: 26
    }
    component Button: Rectangle {
        id: btn
        property string glyph
        property string caption: ""
        property int glyphSize: 36
        property color ink: "#f0eefb"
        signal clicked
        height: 92
        width: caption ? contents.width + 60 : height
        radius: height / 2
        color: "#423d55"
        Row {
            id: contents
            anchors.centerIn: parent
            spacing: 8
            FIcon { anchors.verticalCenter: parent.verticalCenter; icon: btn.glyph; size: btn.glyphSize; color: btn.ink; fill: 1 }
            Label { anchors.verticalCenter: parent.verticalCenter; visible: !!btn.caption; text: btn.caption; font.pixelSize: 28 }
        }
        Rectangle { anchors.fill: parent; radius: parent.radius; color: "white"; opacity: hit.pressed ? 0.2 : hit.containsMouse ? 0.09 : 0 }
        MouseArea {
            id: hit
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: btn.clicked()
        }
    }

    Item {
        id: stage
        readonly property bool editing: root.editing
        readonly property real outputScale: Math.min(1.5, Math.max(0.5,
            (Number(root.cfg.screenScales[root.screenName]) || 100) / 100))
        readonly property real fit: Math.min(root.width / 2560, root.height / 1600)
        readonly property real factor: Math.max(0.001, Math.min(root.height / 1200, fit * outputScale))
        width: Math.max(1600, root.width / factor)
        height: Math.max(1200, root.height / factor)
        // Reserve the bottom row for actions and media as output scaling increases.
        readonly property real centerY: Math.min(height / 2, height - 800)
        transformOrigin: Item.TopLeft
        scale: factor
        opacity: root.p

        LockBlock {
            keyName: "status"
            visible: root.cfg.showStatus
            width: statuses.width
            height: 65
            home: Qt.point(1 - 53 / roomX, 53 / roomY)
            Row {
                id: statuses
                spacing: 19
                component Pill: Rectangle {
                    id: pill
                    required property string glyph
                    required property string value
                    height: 65
                    width: line.width + 44
                    color: "#e6191622"
                    radius: 33
                    Row {
                        id: line
                        anchors.centerIn: parent
                        spacing: 6
                        FIcon { anchors.verticalCenter: parent.verticalCenter; icon: pill.glyph; color: "#f0eefb"; fill: 1; size: 32 }
                        Label { anchors.verticalCenter: parent.verticalCenter; text: pill.value; width: Math.min(280, implicitWidth); elide: Text.ElideRight }
                    }
                }
                Pill { glyph: Network.icon; value: Network.label }
                Pill { visible: Power.hasBattery; glyph: Power.icon; value: Power.percent + "%" }
                Pill { glyph: Audio.icon; value: Math.round(Audio.volume * 100) + "%" }
                Pill {
                    glyph: "keyboard"
                    value: Niri.currentLayout.match(/\(([A-Z]{2,3})\)/)?.[1] || Niri.currentLayout.slice(0, 2).toUpperCase() || "—"
                    MouseArea {
                        anchors.fill: parent
                        enabled: !root.editing && Niri.layouts.length > 1
                        onClicked: Niri.action("switch-layout", "next")
                    }
                }
            }
        }

        LockBlock {
            keyName: "clock"
            visible: root.cfg.showClock
            width: 900
            height: 360
            home: Qt.point(0.5, (stage.centerY - 216) / roomY)
            Label {
                anchors.horizontalCenter: parent.horizontalCenter
                height: 46
                font.pixelSize: 37
                text: I18n.locale.toString(Time.now, "dddd, MMMM d")
            }
            Label {
                anchors.horizontalCenter: parent.horizontalCenter
                y: 53
                height: 320
                font.pixelSize: 302
                font.variableAxes: ({ "wdth": 65 })
                font.letterSpacing: -24
                anchors.horizontalCenterOffset: -12
                font.weight: Font.Medium
                text: (Time.hours.length < 2 ? "0" : "") + Time.hourMinute
            }
        }

        LockBlock {
            keyName: "actions"
            visible: root.cfg.showActions
            width: actions.width
            height: 92
            home: Qt.point(53 / roomX, 1 - 53 / roomY)
            Row {
                id: actions
                enabled: !root.editing
                spacing: 19
                Button { glyph: "bedtime"; caption: I18n.tr("Suspend"); onClicked: Power.suspend() }
                Button { glyph: "restart_alt"; caption: I18n.tr("Reboot"); onClicked: Power.reboot() }
                Button { glyph: "power_settings_new"; caption: I18n.tr("Shut Down"); onClicked: Power.shutdown() }
                Button { glyph: "desktop_windows"; caption: I18n.tr("Session"); onClicked: info.visible = !info.visible }
            }
            Rectangle {
                id: info
                visible: false
                y: parent.y > height + 20 ? -height - 20 : parent.height + 20
                anchors.right: parent.right
                width: details.width + 52
                height: details.height + 32
                color: "#191622"
                radius: 32
                Column {
                    id: details
                    anchors.centerIn: parent
                    spacing: 12
                    Label { text: Paths.user + " · " + root.screenName }
                    Button { visible: Power.canSwitchUser; glyph: "switch_account"; caption: I18n.tr("Switch user"); onClicked: Power.switchUser() }
                }
            }
        }

        LockBlock {
            keyName: "media"
            visible: root.cfg.showMedia && (root.editing || Media.active)
            width: 679
            height: 290
            home: Qt.point(1 - 53 / roomX, 1 - 53 / roomY)
            Rectangle {
                anchors.fill: parent
                enabled: !root.editing
                radius: 56
                color: "#fa191622"
                ClippingRectangle {
                    x: 31; y: 31
                    width: 229; height: 228
                    color: "#423d55"
                    radius: 32
                    FIcon { anchors.centerIn: parent; icon: "music_note"; size: 76; color: "#f0eefb" }
                    Image { anchors.fill: parent; source: Media.art; fillMode: Image.PreserveAspectCrop; asynchronous: true; sourceSize: Qt.size(320, 320) }
                }
                Label { x: 290; y: 29; width: 350; text: Media.title; elide: Text.ElideRight; font.pixelSize: 31 }
                Label { x: 290; y: 78; width: 350; text: Media.artist; elide: Text.ElideRight; color: "#afa9c1" }
                Rectangle {
                    x: 290; y: 131; width: 350; height: 10
                    radius: 5
                    color: "#262232"
                    Rectangle {
                        height: 10; radius: 5; color: "#c8b8ff"
                        width: Media.length > 0 ? parent.width * Math.min(1, Math.max(0, Media.position / Media.length)) : 0
                    }
                    MouseArea { anchors.fill: parent; anchors.margins: -10; onClicked: mouse => Media.seek(Math.max(0, Math.min(1, (mouse.x - 10) / 350))) }
                }
                Button { x: 300; y: 162; glyph: "skip_previous"; glyphSize: 56; color: "transparent"; onClicked: Media.previous() }
                Button { x: 404; y: 162; width: 122; glyph: Media.playing ? "pause" : "play_arrow"; glyphSize: 60; color: "#c8b8ff"; ink: "black"; onClicked: Media.toggle() }
                Button { x: 541; y: 162; glyph: "skip_next"; glyphSize: 56; color: "transparent"; onClicked: Media.next() }
            }
        }

        LockBlock {
            keyName: "auth"
            width: 732
            height: 225
            home: Qt.point(0.5, (stage.centerY + 175) / roomY)
            Rectangle {
                anchors.horizontalCenter: parent.horizontalCenter
                width: username.width + 80
                height: 88
                radius: 44
                color: "#e6191622"
                Label { id: username; anchors.centerIn: parent; width: Math.min(640, implicitWidth); elide: Text.ElideRight; text: Paths.user; font.pixelSize: 34 }
            }
            Rectangle {
                id: field
                y: 111
                width: parent.width
                height: 114
                radius: 57
                color: "#191622"
                border.width: 4
                border.color: root.ctx?.errorText ? Theme.error : "#c8b8ff"
                enabled: !root.editing
                // shake on failure
                transform: Translate { id: shake }
                SequentialAnimation {
                    id: shakeAnim
                    loops: 1
                    NumberAnimation { target: shake; property: "x"; to: -16; duration: 50 }
                    NumberAnimation { target: shake; property: "x"; to: 14; duration: 70 }
                    NumberAnimation { target: shake; property: "x"; to: -10; duration: 70 }
                    NumberAnimation { target: shake; property: "x"; to: 6; duration: 70 }
                    NumberAnimation { target: shake; property: "x"; to: 0; duration: 70 }
                }
                Connections {
                    target: root.ctx
                    function onShakeCountChanged() { shakeAnim.restart(); }
                    function onBufferChanged() {
                        if (input.text !== root.ctx.buffer)
                            input.text = root.ctx.buffer;
                    }
                }

                TextInput {
                    id: input
                    x: 46; width: 474; height: parent.height
                    verticalAlignment: TextInput.AlignVCenter
                    clip: true
                    color: "#f0eefb"
                    font.family: Theme.fontFamily
                    font.pixelSize: 28
                    focus: !root.editing
                    echoMode: TextInput.Password
                    opacity: reveal.pressed ? 0 : 1
                    passwordMaskDelay: 0
                    readOnly: root.ctx?.authenticating ?? true
                    onTextEdited: root.ctx.buffer = text
                    onAccepted: root.ctx.submit()
                    Keys.onEscapePressed: root.ctx.buffer = ""
                    Component.onCompleted: if (!root.editing) forceActiveFocus()
                    cursorDelegate: Rectangle { width: 4; height: 40; radius: 2; color: "#c8b8ff" }
                }
                Label {
                    x: 46; height: parent.height
                    width: input.width
                    elide: Text.ElideLeft
                    text: reveal.pressed ? input.text : ""
                    font.pixelSize: input.font.pixelSize
                }
                Label {
                    x: 46; height: parent.height
                    visible: !input.text
                    text: root.ctx?.authenticating ? I18n.tr("Checking…") : root.ctx?.errorText || I18n.tr("Password")
                    color: root.ctx?.errorText ? Theme.error : "#afa9c1"
                }
                Button {
                    x: 529; y: 11
                    glyph: reveal.pressed ? "visibility_off" : "visibility"
                    color: "transparent"; ink: "#afa9c1"; glyphSize: 42
                    MouseArea {
                        id: reveal
                        anchors.fill: parent
                        cursorShape: Qt.PointingHandCursor
                    }
                }
                Button {
                    x: 629; y: 11
                    glyph: "chevron_right"; glyphSize: 60
                    color: "#c8b8ff"; ink: "black"
                    onClicked: root.ctx.submit()
                }
            }
            Label {
                visible: root.ctx?.fpWanted ?? false
                anchors.horizontalCenter: parent.horizontalCenter
                y: parent.y + parent.height + 44 < stage.height ? 232 : -44
                text: root.ctx?.fpText || I18n.tr("Or touch the fingerprint reader")
                color: root.ctx?.fpError ? Theme.error : "#f0eefb"
            }
        }
    }
}
