import QtQuick
// La mira: chica, quieta y sin tocar el juego. Es un dibujo encima de la pantalla, como una calcomania en el vidrio.
Item { id: r; property string forma: mira.forma; property color c: mira.color; property real t: mira.lado
    component Palo: Rectangle { color: r.c; border.width: 0.5; border.color: "#80000000"; antialiasing: true }
    Item { anchors.centerIn: parent; visible: r.forma === "cruz" || r.forma === "abierta"; readonly property real hueco: r.forma === "abierta" ? r.t * 0.28 : 0
        Palo { width: 2; height: r.t / 2 - parent.hueco; x: -1; y: -r.t / 2 } Palo { width: 2; height: r.t / 2 - parent.hueco; x: -1; y: parent.hueco }
        Palo { height: 2; width: r.t / 2 - parent.hueco; y: -1; x: -r.t / 2 } Palo { height: 2; width: r.t / 2 - parent.hueco; y: -1; x: parent.hueco } }
    Rectangle { anchors.centerIn: parent; visible: r.forma !== "cruz"; width: 4; height: 4; radius: 2; color: r.c; border.width: 0.5; border.color: "#80000000" }
    Rectangle { anchors.centerIn: parent; visible: r.forma === "aro"; width: r.t; height: r.t; radius: r.t / 2; color: "transparent"; border.width: 2; border.color: r.c } }
