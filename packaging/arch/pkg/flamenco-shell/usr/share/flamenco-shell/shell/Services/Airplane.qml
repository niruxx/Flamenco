pragma Singleton

import QtQuick
import Quickshell
import qs.Commons

// Airplane mode: Wi-Fi, mobile data and Bluetooth off together. Turning it off brings back
// the ones that were on; turning any of them on by hand ends it.
Singleton {
    id: root

    readonly property var g: Settings.data.general
    readonly property bool on: g.airplane && !Network.wifiEnabled && !BluetoothState.enabled

    readonly property string wwan: Paths.cacheDir + "/airplane-wwan"      // whether mobile data was on

    function set(on) {
        if (on === root.on)
            return;
        if (on) {
            g.airplaneRestore = { wifi: Network.wifiEnabled, bluetooth: BluetoothState.enabled };
            g.airplane = true;
            Network.setWifi(false);
            Quickshell.execDetached(["sh", "-c", 'nmcli radio wwan > "$1"; nmcli radio wwan off', "sh", wwan]);
            if (BluetoothState.enabled)
                BluetoothState.setEnabled(false);
        } else {
            const was = g.airplaneRestore || {};
            g.airplane = false;
            Quickshell.execDetached(["sh", "-c", 'grep -q enabled "$1" && nmcli radio wwan on; rm -f "$1"', "sh", wwan]);
            if (was.wifi !== false)
                Network.setWifi(true);
            if (was.bluetooth)
                BluetoothState.setEnabled(true);
        }
    }
}
