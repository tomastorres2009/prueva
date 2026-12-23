import QtQuick
import QtQuick.Effects
Item { property alias fuente: i.source; property real radio: 14
    Image { id: i; anchors.fill: parent; asynchronous: true; fillMode: Image.PreserveAspectCrop; sourceSize.width: 640; visible: false }
    Rectangle { id: m; anchors.fill: parent; radius: parent.radio; visible: false; layer.enabled: true }
    MultiEffect { anchors.fill: parent; source: i; maskEnabled: true; maskSource: m; maskThresholdMin: 0.5; maskSpreadAtMin: 1; visible: i.status === Image.Ready }
}
