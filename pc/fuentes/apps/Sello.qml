import QtQuick
// Marca llena («En uso»). Sobre el vidrio, una letra de color se pierde segun el fondo; asi se lee siempre.
Rectangle { id: s; property string dice; property color tono: ventana.acento
    visible: dice !== ""; width: visible ? l.implicitWidth + 20 : 0; height: 25; radius: 12.5; color: Qt.darker(tono, 1.18)
    Letra { id: l; anchors.centerIn: parent; text: s.dice; font.pixelSize: 13; font.weight: Font.DemiBold; color: "white" } }
