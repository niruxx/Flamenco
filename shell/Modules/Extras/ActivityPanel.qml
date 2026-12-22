import QtQuick
import QtQuick.Layouts
import Quickshell
import qs.Commons
import qs.Services
import qs.Widgets
import qs.Modules.ControlCenter
import qs.Modules.Calendar

Variants {
    model: Quickshell.screens

    OverlayPanel {
        id: panel
        name: "activities"
        cardWidth: Math.round(720 * Theme.scale)
        cardPadding: Theme.sp4
        bottomDrawer: Theme.barFlush && !Theme.barVertical
        exclusiveKeyboard: true
        onOpened: resetScroll()
        function start(seconds) {
            ActivityClock.start(seconds, labelField.text);
            labelField.text = "";
        }

        ColumnLayout {
            width: parent.width
            spacing: Theme.sp3

            RowLayout {
                Layout.fillWidth: true
                spacing: Theme.sp3
                FIcon {
                    icon: ActivityClock.active ? Activities.icon : "dynamic_feed"
                    color: Theme.text
                }
                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 2
                    FText {
                        Layout.fillWidth: true
                        text: ActivityClock.active ? ActivityClock.label : I18n.tr("Live activities")
                        font.weight: Font.DemiBold
                        elide: Text.ElideRight
                    }
                    FText {
                        visible: ActivityClock.active
                        text: ActivityClock.finished ? I18n.tr("Time’s up") : !ActivityClock.running ? I18n.tr("Paused")
                            : ActivityClock.countdown ? I18n.tr("Countdown") : I18n.tr("Stopwatch")
                        dim: true
                        font.pixelSize: Theme.fsSm
                    }
                }
                FIconButton {
                    icon: "close"
                    accessibleName: I18n.tr("Close")
                    onClicked: Panels.close()
                }
            }

            ActivityRow {
                visible: Recorder.recording
                symbol: "fiber_manual_record"
                tint: Theme.error
                title: I18n.tr("Recording") + "  ·  " + Recorder.clock
                detail: Paths.fileName(Recorder.file)
                action: "stop"
                actionName: I18n.tr("Stop recording")
                onTriggered: Recorder.stop()
            }
            ActivityRow {
                visible: Activities.mic
                symbol: Audio.micMuted ? "mic_off" : "mic"
                title: Activities.micUsers || I18n.tr("Microphone")
                detail: (Audio.micMuted ? I18n.tr("Microphone muted") : I18n.tr("Microphone in use"))
                    + (Activities.callCamera ? " · " + I18n.tr("Camera") : "")
                output: Activities.callOutput
                action: Audio.micMuted ? "mic" : "mic_off"
                actionName: Audio.micMuted ? I18n.tr("Unmute microphone") : I18n.tr("Mute microphone")
                onTriggered: Audio.toggleMicMute()
            }
            ActivityRow {
                visible: Activities.sharing
                symbol: "screen_share"
                title: I18n.tr("Screen capture")
                detail: Privacy.screenLabel
            }
            ActivityRow {
                visible: Privacy.camera && !Activities.callCamera
                symbol: "videocam"
                title: I18n.tr("Camera in use")
                detail: Privacy.cameraUsers
            }
            MediaCard {
                Layout.fillWidth: true
                visible: Media.active
                onOpenPlayer: Panels.openDashboard("media", panel.modelData.name)
            }
            Repeater {
                model: panel.shouldShow ? Activities.otherAudio : []
                ActivityRow {
                    required property var modelData
                    readonly property bool muted: Audio.groupMuted(modelData)
                    symbol: "graphic_eq"
                    title: modelData.name
                    detail: muted ? I18n.tr("Muted") : Audio.streamTitle(modelData.nodes[0]) || I18n.tr("Playing audio")
                    action: muted ? "volume_off" : "volume_up"
                    actionName: muted ? I18n.tr("Unmute") : I18n.tr("Mute")
                    onTriggered: Audio.toggleGroupMute(modelData)
                }
            }

            Rectangle {
                Layout.fillWidth: true
                implicitHeight: 1
                color: Theme.border
            }

            GridLayout {
                id: tools
                Layout.fillWidth: true
                readonly property bool wide: width >= 610 * Theme.scale
                columns: wide ? 3 : 1
                columnSpacing: Theme.sp4
                rowSpacing: Theme.sp3

                Loader {
                    Layout.fillWidth: true
                    Layout.preferredWidth: 340 * Theme.scale
                    Layout.alignment: Qt.AlignTop
                    active: panel.visible
                    sourceComponent: CalendarView {}
                }

                Rectangle {
                    Layout.fillWidth: !tools.wide
                    Layout.fillHeight: tools.wide
                    implicitWidth: 1
                    implicitHeight: 1
                    color: Theme.border
                }

                ColumnLayout {
                    Layout.fillWidth: true
                    Layout.preferredWidth: 300 * Theme.scale
                    Layout.alignment: Qt.AlignTop
                    ColumnLayout {
                        Layout.fillWidth: true
                        visible: ActivityClock.active
                        spacing: Theme.sp3
                        FText {
                            text: ActivityClock.display
                            font.pixelSize: Math.round(26 * Theme.scale)
                            font.weight: Font.DemiBold
                            color: ActivityClock.finished ? Theme.accent : Theme.text
                        }
                        Rectangle {
                            visible: ActivityClock.countdown
                            Layout.fillWidth: true
                            implicitHeight: 5
                            radius: 3
                            color: Theme.alpha(Theme.text, 0.18)
                            Rectangle {
                                width: parent.width * ActivityClock.progress
                                height: parent.height
                                radius: parent.radius
                                color: Theme.accent
                            }
                        }
                        RowLayout {
                            Layout.fillWidth: true
                            spacing: Theme.sp2
                            FButton {
                                visible: !ActivityClock.finished
                                Layout.fillWidth: true
                                Layout.preferredWidth: 1
                                radius: height / 2
                                text: ActivityClock.running ? I18n.tr("Pause") : I18n.tr("Resume")
                                onClicked: ActivityClock.toggle()
                            }
                            FButton {
                                visible: ActivityClock.countdown
                                Layout.fillWidth: true
                                Layout.preferredWidth: 1
                                radius: height / 2
                                variant: "tonal"
                                text: I18n.tr("+1 min")
                                onClicked: ActivityClock.extend()
                            }
                            FButton {
                                Layout.fillWidth: true
                                Layout.preferredWidth: 1
                                radius: height / 2
                                color: Theme.mix(Theme.surface, Theme.error, 0.26)
                                variant: "tonal"
                                text: ActivityClock.finished ? I18n.tr("Done") : ActivityClock.countdown ? I18n.tr("Cancel") : I18n.tr("Reset")
                                onClicked: ActivityClock.cancel()
                            }
                        }
                    }
                    ColumnLayout {
                        visible: !ActivityClock.active
                        Layout.fillWidth: true
                        spacing: Theme.sp2
                        RowLayout {
                            FIcon { icon: "timer"; color: Theme.accent }
                            FText {
                                text: I18n.tr("Timer")
                                font.pixelSize: Theme.fsLg
                                font.weight: Font.Bold
                            }
                        }
                        FTextField {
                            id: labelField
                            Layout.fillWidth: true
                            placeholder: I18n.tr("Label (optional)")
                            input.maximumLength: 60
                            onAccepted: duration.focusInput()
                        }
                        RowLayout {
                            Layout.fillWidth: true
                            FTextField {
                                id: duration
                                readonly property int seconds: ActivityClock.parseDuration(text)
                                Layout.fillWidth: true
                                Layout.minimumWidth: 0
                                icon: "timer"
                                text: "5:00"
                                placeholder: "mm:ss"
                                input.maximumLength: 7
                                onAccepted: if (seconds) panel.start(seconds)
                            }
                            FButton {
                                text: I18n.tr("Start timer")
                                disabled: !duration.seconds
                                onClicked: panel.start(duration.seconds)
                            }
                        }
                        FText {
                            text: I18n.tr("Enter minutes or mm:ss")
                            font.pixelSize: Theme.fsXs
                            dim: true
                        }
                        Rectangle {
                            Layout.fillWidth: true
                            Layout.topMargin: Theme.sp2
                            Layout.bottomMargin: Theme.sp2
                            implicitHeight: 1
                            color: Theme.border
                        }
                        FButton {
                            icon: "play_arrow"
                            Layout.fillWidth: true
                            text: I18n.tr("Start stopwatch")
                            variant: "tonal"
                            onClicked: panel.start(0)
                        }
                    }
                }
            }
        }

        component ActivityRow: RowLayout {
            id: row
            required property string symbol
            required property string title
            property string detail: ""
            property color tint: Theme.accent
            property var output: null
            property string action: ""
            property string actionName: ""
            signal triggered()
            Layout.fillWidth: true
            spacing: Theme.sp3
            FIcon { icon: row.symbol; color: row.tint }
            ColumnLayout {
                Layout.fillWidth: true
                spacing: 2
                FText { Layout.fillWidth: true; text: row.title; font.weight: Font.DemiBold; elide: Text.ElideRight }
                FText { Layout.fillWidth: true; visible: !!row.detail; text: row.detail; dim: true; font.pixelSize: Theme.fsSm; elide: Text.ElideRight }
            }
            FIconButton {
                visible: !!row.output
                readonly property bool muted: !!row.output && Audio.groupMuted(row.output)
                icon: muted ? "volume_off" : "volume_up"
                accessibleName: muted ? I18n.tr("Unmute app") : I18n.tr("Mute app")
                onClicked: if (row.output) Audio.toggleGroupMute(row.output)
            }
            FIconButton {
                visible: !!row.action
                icon: row.action
                accessibleName: row.actionName
                onClicked: row.triggered()
            }
        }
    }
}
