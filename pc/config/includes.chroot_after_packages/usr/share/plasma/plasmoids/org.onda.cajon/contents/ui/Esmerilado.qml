import QtQuick
import QtQuick.Effects
// Vidrio para lo que se abre dentro de una ventana (menus): desenfoca lo que tiene detras.
Item {
    id: e
    property Item detras; property real radio: 17; property color tinte: "#593a1b4a"
    ShaderEffectSource { id: f; anchors.fill: parent; visible: false; sourceItem: e.visible ? e.detras : null; live: true; hideSource: false;
        sourceRect: { e.x; e.y; e.width; e.parent.x; e.parent.y; const p = e.detras && e.parent ? e.parent.mapToItem(e.detras, e.x, e.y) : Qt.point(0, 0); return Qt.rect(p.x, p.y, e.width, e.height) } }
    Rectangle { id: m; anchors.fill: parent; radius: e.radio; visible: false; layer.enabled: true }
    Rectangle { anchors.fill: parent; radius: e.radio; color: "#e6351a43" }
    MultiEffect { anchors.fill: parent; autoPaddingEnabled: false; source: f; blurEnabled: true; blur: 1; blurMax: 32; saturation: 0.15; maskEnabled: true; maskSource: m; maskThresholdMin: 0.5; maskSpreadAtMin: 1 }
    Rectangle { anchors.fill: parent; radius: e.radio; color: e.tinte; border.width: 1; border.color: "#73ffffff" }
}
