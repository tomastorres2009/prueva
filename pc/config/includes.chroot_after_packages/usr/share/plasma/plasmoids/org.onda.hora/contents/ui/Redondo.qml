import QtQuick
Rectangle {
    id: b; property string glifo; property string dice; signal toque()
    implicitWidth: 38; implicitHeight: 38; radius: 19; color: r.containsMouse ? "#48ffffff" : "#26ffffff"; border.width: 1; border.color: "#40ffffff"; scale: r.pressed ? 0.9 : 1
    Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } }
    Accessible.role: Accessible.Button; Accessible.name: dice; Accessible.onPressAction: toque()
    Glifo { nombre: b.glifo; tam: 19; anchors.centerIn: parent }
    MouseArea { id: r; anchors.fill: parent; hoverEnabled: true; onClicked: b.toque() }
}
