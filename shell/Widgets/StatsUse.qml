import QtQuick
import qs.Services

// Counts whoever holds it among the users of a costlier reading (SystemStats: tempUsers,
// gpuUsers, diskUsers), which is only taken while it has some.
QtObject {
    id: root
    required property string what
    property bool active: true
    property bool counted: false
    function sync() {
        if (active === counted)
            return;
        counted = active;
        SystemStats[what] += active ? 1 : -1;
    }
    onActiveChanged: sync()
    Component.onCompleted: sync()
    Component.onDestruction: if (counted) SystemStats[what]--
}
