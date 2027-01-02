import QtQuick
import qs.Commons

Rectangle {
    radius: Theme.cardRadius
    color: Theme.cardSurface

    Behavior on color { CAnim {} }
}
