import QtQuick
Rectangle {
    id: b; property string glifo; property string dice; property color tinta: "#ffffff"; signal toque()
    implicitWidth: 32; implicitHeight: 32; radius: 16; color: m.containsMouse ? "#50ffffff" : "#2affffff"; border.width: 1; border.color: "#40ffffff"; scale: m.pressed ? 0.88 : 1
    Behavior on color { ColorAnimation { duration: 130 } }
    Behavior on scale { SpringAnimation { spring: 5; damping: 0.32 } }
    activeFocusOnTab: true; Keys.onReturnPressed: toque(); Keys.onSpacePressed: toque()
    Accessible.role: Accessible.Button; Accessible.name: dice; Accessible.onPressAction: if (enabled) toque()
    Rectangle { anchors.fill: parent; anchors.margins: -3; radius: 19; color: "transparent"; border.width: 2; border.color: "#c0ffffff"; visible: b.activeFocus }
    Glifo { tinta: b.tinta; nombre: b.glifo; tam: 14; grosor: 2.6; anchors.centerIn: parent }
    MouseArea { id: m; anchors.fill: parent; hoverEnabled: true; onClicked: b.toque() }
}
