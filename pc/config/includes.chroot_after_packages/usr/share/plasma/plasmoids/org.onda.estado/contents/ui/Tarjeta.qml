import QtQuick
// Pieza de vidrio del panel. Entra con un salto corto, una detras de otra segun «turno».
Rectangle {
    id: t; property int turno: 0; property bool ver: false
    radius: 22; color: "#1fffffff"; border.width: 1; border.color: "#40ffffff"
    opacity: ver ? 1 : 0; scale: ver ? 1 : 0.86
    Behavior on opacity { enabled: t.ver; SequentialAnimation { PauseAnimation { duration: t.turno * 32 } NumberAnimation { duration: 170 } } }
    Behavior on scale { enabled: t.ver; SequentialAnimation { PauseAnimation { duration: t.turno * 32 } SpringAnimation { spring: 4.4; damping: 0.36; epsilon: 0.002 } } }
}
