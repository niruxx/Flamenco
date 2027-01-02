import QtQuick
import Quickshell
import Quickshell.Widgets
import qs.Commons
import qs.Services
import qs.Widgets

// One notification. Swipe sideways to dismiss; hover pauses the timeout.
// Laid out with plain Columns and explicit widths so wrapped text always gets
// its full height (Layouts can under-measure wrapped Text and crop it).
Item {
    id: root

    required property int nid
    required property string appName
    required property string appIcon
    required property string image
    required property string summary
    required property string body
    required property int urgency
    required property real time
    required property int timeout
    required property string actionsJson
    required property bool canReply
    required property string replyHint
    property bool answering: false
    onAnsweringChanged: {
        if (answering)
            replyField.focusInput();
        if (popup)
            Notifs.replying = answering ? nid : Notifs.replying === nid ? 0 : Notifs.replying;
    }
    Component.onDestruction: if (Notifs.replying === nid) Notifs.replying = 0
    function sendReply() {
        Notifs.reply(nid, replyField.text);
        replyField.text = "";
        answering = false;
    }
    property bool popup: false
    property bool stripe: false                 // an accent line down its left side (the shade)

    readonly property var actions: JSON.parse(actionsJson || "[]")
    readonly property bool critical: urgency === 2
    // -1: stays until dismissed (an app rule)
    readonly property int life: timeout > 0 ? timeout : Settings.data.notifications.timeout * 1000
    readonly property bool stays: critical || timeout < 0
    readonly property int pad: 14

    implicitWidth: 380
    implicitHeight: card.height

    Rectangle {
        id: card

        width: parent.width
        height: content.height + root.pad * 2
        radius: root.popup ? Theme.rXxl : Theme.cardRadius
        // in the center: soft cards like the dashboard's; urgent ones tinted
        color: root.popup ? Theme.popupBg : root.critical ? Theme.alpha(Theme.error, 0.1) : Theme.alpha(Theme.text, 0.05)
        border.width: root.critical ? 2 : 1
        border.color: root.critical ? Theme.error : hover.hovered ? Theme.alpha(Theme.accent, 0.65) : root.popup ? Theme.alpha(Theme.border, 0.6) : Theme.alpha(Theme.text, 0.08)
        Behavior on border.color { CAnim { area: "notifications" } }
        readonly property real swipe: Math.min(1, Math.abs(x) / Math.max(1, width))
        opacity: Math.max(0, 1 - swipe * 1.4)
        scale: Theme.spatialMotion("notifications") ? 1 - 0.06 * swipe : 1
        Behavior on x {
            enabled: !drag.active
            Anim { area: "notifications"; motionRole: "shape" }
        }

        Rectangle {
            visible: root.stripe
            x: 7
            anchors.top: parent.top
            anchors.bottom: parent.bottom
            anchors.margins: 12
            width: 3
            radius: 2
            color: root.critical ? Theme.error : Theme.accent3
        }

        Column {
            id: content
            x: root.pad + (root.stripe ? 6 : 0)
            y: root.pad
            width: card.width - root.pad * 2 - (root.stripe ? 6 : 0)
            spacing: 8

            // header: icon · app name · time · close
            Item {
                width: parent.width
                height: 30

                // the app's icon in a tinted bubble
                Rectangle {
                    id: appIco
                    anchors.left: parent.left
                    anchors.verticalCenter: parent.verticalCenter
                    width: 30
                    height: 30
                    radius: 15
                    color: Theme.alpha(root.critical ? Theme.error : Theme.accent, 0.16)
                    NotificationIcon {
                        anchors.centerIn: parent
                        implicitSize: 18
                        name: root.appIcon || root.appName.toLowerCase()
                        tint: root.critical ? Theme.error : Theme.accent
                    }
                }
                FText {
                    anchors.left: appIco.right
                    anchors.leftMargin: 8
                    anchors.right: when.left
                    anchors.rightMargin: 8
                    anchors.verticalCenter: parent.verticalCenter
                    text: root.appName || I18n.tr("Notification")
                    color: root.critical ? Theme.error : Theme.accent
                    font.pixelSize: Theme.fsXs
                    font.weight: Font.Bold
                    elide: Text.ElideRight
                }
                FText {
                    id: when
                    anchors.right: closeBtn.left
                    anchors.rightMargin: 6
                    anchors.verticalCenter: parent.verticalCenter
                    text: Notifs.ago(root.time)
                    dim: true
                    font.pixelSize: Theme.fsXs
                }
                FIconButton {
                    id: closeBtn
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    icon: "close"
                    size: 24
                    iconSize: 14
                    onClicked: Notifs.dismiss(root.nid)
                }
            }

            // image + text
            Item {
                width: parent.width
                height: Math.max(img.visible ? img.height : 0, texts.height)

                ClippingRectangle {
                    id: img
                    visible: attachment.status === Image.Ready
                    width: 48
                    height: 48
                    radius: Theme.rMd
                    color: Theme.surfaceHighest
                    Image {
                        id: attachment
                        anchors.fill: parent
                        source: root.image
                        sourceSize: Qt.size(96, 96)
                        fillMode: Image.PreserveAspectCrop
                        asynchronous: true
                    }
                }

                Column {
                    id: texts
                    x: img.visible ? img.width + 12 : 0
                    width: parent.width - x
                    spacing: 3

                    FText {
                        width: parent.width
                        visible: text !== ""
                        text: root.summary
                        font.weight: Font.Bold
                        verticalAlignment: Text.AlignTop
                        wrapMode: Text.Wrap
                        maximumLineCount: 3
                        elide: Text.ElideRight
                    }
                    FText {
                        width: parent.width
                        visible: text !== ""
                        // any app can send this: no images (they'd be fetched from anywhere)
                        text: String(root.body).replace(/<img\b[^>]*>/gi, "")
                        textFormat: Text.StyledText
                        dim: true
                        font.pixelSize: Theme.fsSm
                        verticalAlignment: Text.AlignTop
                        wrapMode: Text.Wrap
                        maximumLineCount: root.popup ? 4 : 8
                        elide: Text.ElideRight
                        lineHeight: 1.1
                        // only web and mail links: a notification shouldn't open files or other handlers
                        onLinkActivated: link => {
                            if (/^(https?:|mailto:)/i.test(String(link)))
                                Qt.openUrlExternally(link);
                        }
                    }
                }
            }

            // actions share the width evenly
            Row {
                readonly property int count: root.actions.length + (root.canReply ? 1 : 0)
                visible: count > 0 && !root.answering
                width: parent.width
                spacing: 6
                FButton {
                    visible: root.canReply
                    width: (parent.width - parent.spacing * (parent.count - 1)) / Math.max(1, parent.count)
                    implicitHeight: 30
                    icon: "reply"
                    text: I18n.tr("Reply")
                    onClicked: root.answering = true
                }
                Repeater {
                    model: root.actions
                    FButton {
                        required property var modelData
                        width: (parent.width - parent.spacing * (parent.count - 1)) / Math.max(1, parent.count)
                        implicitHeight: 30
                        text: modelData.text
                        variant: "tonal"
                        onClicked: Notifs.invoke(root.nid, modelData.id)
                    }
                }
            }

            // the answer: Enter sends it, Esc puts it away
            Item {
                visible: root.answering
                width: parent.width
                height: replyField.implicitHeight
                FTextField {
                    id: replyField
                    anchors.left: parent.left
                    anchors.right: send.left
                    anchors.rightMargin: 6
                    placeholder: root.replyHint || I18n.tr("Write a reply")
                    onAccepted: root.sendReply()
                    onKeyPressed: event => {
                        if (event.key === Qt.Key_Escape) {
                            root.answering = false;
                            event.accepted = true;
                        }
                    }
                }
                FIconButton {
                    id: send
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    icon: "send"
                    accessibleName: I18n.tr("Send")
                    active: true
                    disabled: !replyField.text.trim()
                    onClicked: root.sendReply()
                }
            }
        }

        // timeout bar
        Rectangle {
            visible: root.popup && !root.stays
            anchors.bottom: parent.bottom
            anchors.left: parent.left
            anchors.bottomMargin: 4
            anchors.leftMargin: Theme.rLg / 2
            height: 3
            radius: 2
            width: (parent.width - Theme.rLg) * lifeAnim.progress
            color: Theme.accent
            opacity: 0.7
        }

        QtObject {
            id: lifeAnim
            property real progress: 1
        }

        NumberAnimation {
            target: lifeAnim
            property: "progress"
            running: root.popup && !root.stays
            paused: running && (hover.hovered || drag.active || root.answering)
            from: 1
            to: 0
            duration: root.life
            onFinished: Notifs.hidePopup(root.nid)
        }

        HoverHandler { id: hover }

        DragHandler {
            id: drag
            target: card
            yAxis.enabled: false
            onActiveChanged: if (!active) {
                if (Math.abs(card.x) > card.width * 0.35) {
                    card.x = card.x > 0 ? card.width * 1.3 : -card.width * 1.3;
                    Notifs.dismiss(root.nid);
                } else {
                    card.x = 0;
                }
            }
        }
    }
}
