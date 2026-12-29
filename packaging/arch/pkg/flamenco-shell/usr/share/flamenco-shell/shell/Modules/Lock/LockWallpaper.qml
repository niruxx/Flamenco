import QtQuick
import qs.Services

// Use the same cache key on the secure surface and the desktop reveal layer.
// The latter keeps the decoded still warm while its window is hidden.
Image {
    property var output: null
    source: Wallpapers.stillUrl(Wallpapers.forScreen(output?.name ?? ""))
    readonly property real dpr: output?.devicePixelRatio ?? 1
    sourceSize: Qt.size(Math.max(1, Math.round((output?.width ?? width) * dpr)),
                        Math.max(1, Math.round((output?.height ?? height) * dpr)))
    fillMode: Image.PreserveAspectCrop
    asynchronous: true
    retainWhileLoading: true
}
