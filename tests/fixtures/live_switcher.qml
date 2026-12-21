import QtQuick
import Quickshell
import Quickshell.Wayland
import qs.Commons
import qs.Services
import qs.Modules.Switcher as Win
ShellRoot {
    readonly property string highlightColors: Switcher.recentColors
    Component { Win.Switcher {} }
    Window {
        id: second
        visible: true
        flags: Qt.WindowDoesNotAcceptFocus
        width: 240; height: 120
        title: "Flamenco second preview test"
        Rectangle {
            width: 42; height: 42; color: "red"
            NumberAnimation on x { from: 0; to: 140; duration: 360; loops: Animation.Infinite }
        }
    }
    Window {
        id: test
        visible: true
        flags: Qt.WindowDoesNotAcceptFocus
        width: 240; height: 120
        title: "Flamenco preview self-test"
        Rectangle {
            width: parent.width/2
            height: parent.height
            color: "#493e90"
            Rectangle {
                width: 22; height: 22; color: "white"
                NumberAnimation on y { from: 0; to: 90; duration: 450; loops: Animation.Infinite }
            }
        }
        Win.WindowPreview {
            id: shot
            property int frames: 0
            property bool seen: false
            property int dropouts: 0
            onReadyChanged: {
                if (ready) seen = true;
                else if (capturing && seen) dropouts++;
            }
            onFrameChanged: if (frame) frames++
            width: 110; height: 100; x: parent.width/2
            capturing: true
            windowInfo: Niri.windows.find(w=>w.title===test.title) ?? null
        }
        Win.WindowPreview {
            id: other
            property int frames: 0
            property bool seen: false
            property int dropouts: 0
            onReadyChanged: {
                if (ready) seen = true;
                else if (capturing && seen) dropouts++;
            }
            onFrameChanged: if (frame) frames++
            width: 110; height: 100
            capturing: shot.capturing
            windowInfo: Niri.windows.find(w=>w.title===second.title) ?? null
        }
        Timer {
            interval: 1600; running: true
            onTriggered: {
                console.log("CHECKLIVE",Settings.data.switcher.previews,shot.ready,shot.frames,other.ready,other.frames,Switcher.recentColors);
                console.log("DROPOUTS", shot.dropouts, other.dropouts);
                shot.capturing = false;
                done.start()
            }
        }
        Timer {
            id: done
            interval: 200
            onTriggered: {
                console.log("STOPPED",NiriPreviews.clients.size,NiriPreviews.request.length,shot.frame.length,other.frame.length);
                Qt.quit()
            }
        }
    }
}
