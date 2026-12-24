import QtQuick
// La escena de conectar: tu PC a un lado, lo otro al otro, y luz que viaja entre los dos.
// fase: "uniendo", "listo" o "fallo".
Item {
    id: e; property string fase: "uniendo"; property string de: "equipo"; property string a: "bt"; property string modelo; property color tonoDe: "#5b4bb5"; property color tonoA: "#2f73c4"; property real lado: 78
    readonly property bool quieto: ventana.quieto; property real t: 0
    implicitHeight: lado + 34; implicitWidth: 460
    readonly property real lejos: fase === "listo" ? lado * 0.98 : Math.min(width / 2 - lado * 0.62, 176)
    property real cx: lejos; Behavior on cx { SpringAnimation { spring: 3.2; damping: 0.3; epsilon: 0.3 } }
    NumberAnimation on t { running: e.visible && e.fase === "uniendo" && !e.quieto; from: 0; to: 1; duration: 1500; loops: Animation.Infinite }
    onFaseChanged: if (fase === "fallo" && !quieto) niega.restart()
    property real tiembla: 0
    SequentialAnimation { id: niega; loops: 2; NumberAnimation { target: e; property: "tiembla"; to: 9; duration: 60 } NumberAnimation { target: e; property: "tiembla"; to: -9; duration: 100 } NumberAnimation { target: e; property: "tiembla"; to: 0; duration: 60 } }
    component Bola: Item { id: b; property string glifo; property color tono; property bool llama: false; property string modelo; width: e.lado; height: e.lado; y: (e.height - height) / 2
        Repeater { model: b.llama ? 2 : 0 // ondas que salen del que se busca
            Rectangle { required property int index; anchors.centerIn: parent; width: e.lado; height: width; radius: width / 2; color: "transparent"; border.width: 2; border.color: "#ffffff"; readonly property real k: (e.t + index * 0.5) % 1; scale: 1 + k * 0.62; opacity: e.fase === "uniendo" && !e.quieto ? (1 - k) * 0.55 : 0 } }
        Loader { active: b.modelo !== ""; anchors.centerIn: parent; source: "file:///usr/share/onda/aparatos/Giro.qml"; onLoaded: { item.lado = Qt.binding(() => e.lado * 1.75); item.quieto = ventana.quieto; item.modelo = Qt.binding(() => b.modelo); mueve(); } function mueve() { if (item) item.gira(e.fase === "uniendo") } Connections { target: e; function onFaseChanged() { b.mueve() } function onVisibleChanged() { b.mueve() } } id: gi }
        function mueve() { gi.mueve() }
        Rectangle { visible: b.modelo === ""; anchors.fill: parent; radius: width / 2; border.width: 1; border.color: "#8cffffff"; gradient: Gradient { GradientStop { position: 0; color: Qt.lighter(b.tono, 1.4) } GradientStop { position: 0.75; color: b.tono } }
            Glifo { nombre: b.glifo; tam: e.lado * 0.46; grosor: 1.8; anchors.centerIn: parent } } }
    // El camino: puntos que se prenden cuando pasa la luz.
    Repeater { model: 9
        Rectangle { required property int index; readonly property real p: (index + 1) / 10; readonly property real luz: e.quieto ? 0.6 : Math.max(0, 1 - Math.abs(((e.t * 1.5 - 0.2) - p)) * 4.4)
            width: 7 + luz * 5; height: width; radius: width / 2; color: "#ffffff"; opacity: e.fase === "uniendo" ? 0.28 + luz * 0.72 : 0; Behavior on opacity { NumberAnimation { duration: 180 } }
            x: e.width / 2 - e.cx + e.lado / 2 + p * (2 * e.cx - e.lado) - width / 2; y: (e.height - height) / 2 } }
    Bola { glifo: e.de; tono: e.tonoDe; x: e.width / 2 - e.cx - width / 2 + e.tiembla }
    Bola { glifo: e.a; tono: e.tonoA; modelo: e.modelo; llama: true; x: e.width / 2 + e.cx - width / 2 - e.tiembla }
    Tilde { lado: e.lado * 0.62; mal: e.fase === "fallo"; puesto: e.fase === "listo" || e.fase === "fallo"; anchors.centerIn: parent }
}
