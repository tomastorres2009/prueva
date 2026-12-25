import QtQuick
// Cuadrito de color con dibujo blanco, como los iconos de Onda.
Rectangle {
    property string glifo; property color tono: "#50505e"; property real lado: 27
    width: lado; height: lado; radius: lado * 0.29; border.width: 1; border.color: "#59ffffff"
    gradient: Gradient { GradientStop { position: 0; color: Qt.lighter(tono, 1.38) } GradientStop { position: 0.65; color: tono } }
    Glifo { tinta: "white"; nombre: parent.glifo; tam: parent.lado * 0.6; grosor: 2; anchors.centerIn: parent }
}
