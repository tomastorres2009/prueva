// La entrada al escritorio: sigue justo donde quedo la pantalla de encendido, con el mismo logo, fondo y barra, y se va suave.
// La primera vez da la bienvenida y va contando en que anda, para que nadie se quede mirando una pantalla quieta.
import QtQuick
import QtCore
Rectangle {
    id: r
    property int stage; property real va: 0.08; property int cual: -1; property bool primera: false; property int tics: 0
    color: "#000000"; Image { anchors.fill: parent; source: "fondo.png"; fillMode: Image.Stretch; asynchronous: false }
    Settings { id: s; location: StandardPaths.writableLocation(StandardPaths.GenericConfigLocation) + "/onda/entrada.ini"; property bool ya: false }
    Component.onCompleted: { primera = !s.ya; if (primera) cual = 0 }
    onStageChanged: { va = Math.max(va, stage * 0.12); if (primera) cual = Math.max(cual, Math.min(4, stage - 1)); if (stage >= 5) { s.ya = true; s.sync() } }
    // La barra nunca se queda clavada: entre un paso y otro avanza de a poquito. Al llegar al ultimo paso el escritorio todavia tarda en dibujarse:
    // por eso nada se borra aca (quedaba la pantalla vacia hasta 18 segundos); KWin desvanece esta ventana entera cuando ya hay algo detras.
    Timer { interval: 400; running: true; repeat: true; onTriggered: { r.tics++; const tope = r.stage < 6 ? Math.min(0.8, (r.stage + 1) * 0.13) : 0.97; if (r.va < tope) r.va += (tope - r.va) * 0.05; if (r.cual < 0 && r.tics > 9) r.cual = 0; else if (r.cual >= 0 && r.cual < 4 && r.tics % 11 === 0) r.cual++ } }
    Item {
        id: todo; anchors.fill: parent
        // Mismos lugares que onda.script de Plymouth, para que el cambio de una a otra no se note.
        Image { id: logo; source: "logo.png"; x: Math.round(r.width / 2 - width / 2); y: Math.round(r.height / 2 - 60 - height / 2); asynchronous: false
            SequentialAnimation on scale { running: r.primera || r.cual >= 0; loops: Animation.Infinite; NumberAnimation { to: 1.045; duration: 1100; easing.type: Easing.InOutSine } NumberAnimation { to: 1; duration: 1100; easing.type: Easing.InOutSine } } }
        Image { source: "hola.png"; visible: r.primera; x: Math.round(r.width / 2 - width / 2); y: Math.round(r.height / 2 - 60 - logo.height / 2 - 50); asynchronous: false; NumberAnimation on opacity { from: 0; to: 1; duration: 700 } }
        Image { source: "titulo.png"; x: Math.round(r.width / 2 - width / 2); y: Math.round(r.height * 0.889 - height / 2); asynchronous: false }
        Image { id: riel; source: "riel.png"; x: Math.round(r.width / 2 - width / 2); y: Math.round(r.height / 2 + 90); asynchronous: false }
        Item { x: riel.x; y: riel.y; height: riel.height; width: riel.width * r.va; clip: true; Behavior on width { NumberAnimation { duration: 600; easing.type: Easing.OutCubic } } Image { source: "barra.png"; asynchronous: false } }
        Repeater { model: 5; Image { required property int index; source: "dice" + index + ".png"; x: Math.round(r.width / 2 - width / 2); y: riel.y + 30; asynchronous: false; opacity: r.cual === index ? 1 : 0; Behavior on opacity { NumberAnimation { duration: 350 } } } }
    }
}
