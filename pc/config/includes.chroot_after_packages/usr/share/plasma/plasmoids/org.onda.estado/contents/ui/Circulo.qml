import QtQuick
// Boton redondo de encender: se llena de color y el dibujo da un salto.
Rectangle {
    id: c; property string glifo; property bool puesto: false; property color tono: "#ff5a3c"; signal toque()
    width: 36; height: 36; radius: 18; color: puesto ? tono : r.containsMouse ? "#48ffffff" : "#30ffffff"; border.width: 1; border.color: puesto ? "#66ffffff" : "#30ffffff"; scale: r.pressed ? 0.86 : 1
    Behavior on color { ColorAnimation { duration: 200 } }
    Behavior on scale { SpringAnimation { spring: 5; damping: 0.3 } }
    onPuestoChanged: salto.restart()
    SequentialAnimation { id: salto; NumberAnimation { target: g; property: "scale"; to: 0.7; duration: 80 } SpringAnimation { target: g; property: "scale"; to: 1; spring: 5; damping: 0.22; epsilon: 0.005 } }
    Glifo { id: g; nombre: c.glifo; tam: 20; grosor: 2; anchors.centerIn: parent }
    MouseArea { id: r; anchors.fill: parent; anchors.margins: -4; hoverEnabled: true; onClicked: c.toque() }
}
