// La entrada al escritorio: sigue justo donde quedo la pantalla de encendido, con el mismo logo, fondo y barra, y se va suave.
import QtQuick
Rectangle {
    id: r
    property int stage; property real va: 0.08
    color: "#1c0c17"
    onStageChanged: { va = Math.max(va, Math.min(1, stage / 6)); if (stage >= 6) todo.opacity = 0 }
    Item {
        id: todo; anchors.fill: parent
        Behavior on opacity { NumberAnimation { duration: 260; easing.type: Easing.InOutQuad } }
        // Mismos lugares que onda.script de Plymouth, para que el cambio de una a otra no se note.
        Image { source: "logo.png"; x: Math.round(r.width / 2 - width / 2); y: Math.round(r.height / 2 - height); asynchronous: false }
        Image { id: riel; source: "riel.png"; x: Math.round(r.width / 2 - width / 2); y: Math.round(r.height / 2 + 60); asynchronous: false }
        Item { x: riel.x; y: riel.y; height: riel.height; width: riel.width * r.va; clip: true; Behavior on width { NumberAnimation { duration: 600; easing.type: Easing.OutCubic } } Image { source: "barra.png"; asynchronous: false } }
    }
}
