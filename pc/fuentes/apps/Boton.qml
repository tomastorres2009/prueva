import QtQuick
Rectangle {
    id: b; property string dice; property bool fuerte: false; signal toque()
    implicitWidth: t.implicitWidth + 28; implicitHeight: 34; radius: 12; opacity: enabled ? 1 : 0.5
    color: fuerte ? (m.containsMouse ? Qt.lighter(ventana.acento, 1.12) : ventana.acento) : m.containsMouse ? "#4dffffff" : "#30ffffff"; border.width: 1; border.color: "#40ffffff"
    scale: m.pressed ? 0.94 : 1
    Behavior on color { ColorAnimation { duration: 140 } }
    Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } }
    activeFocusOnTab: true; Keys.onReturnPressed: toque(); Keys.onSpacePressed: toque()
    Accessible.role: Accessible.Button; Accessible.name: dice; Accessible.onPressAction: if (enabled) toque()
    Rectangle { anchors.fill: parent; anchors.margins: -3; radius: 15; color: "transparent"; border.width: 2; border.color: "#c0ffffff"; visible: b.activeFocus }
    Letra { id: t; text: b.dice; color: b.fuerte ? "white" : "#fdf6f2"; font.pixelSize: 14; anchors.centerIn: parent }
    MouseArea { id: m; anchors.fill: parent; hoverEnabled: true; onClicked: b.toque() }
}
