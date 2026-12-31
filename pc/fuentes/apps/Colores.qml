import QtQuick
import QtQuick.Layouts
// Colores para elegir: los de siempre a un toque y, con el arcoiris, cualquier otro.
ColumnLayout { id: k
    property string dice; property string elegido; property var opciones: ["#d9432f", "#e07a1f", "#e3b21c", "#4fa83d", "#1f9d8b", "#2f7fd9", "#6b4fd0", "#c23a8f", "#fff3e6", "#111014"]; property bool abierto: false; signal elige(string c)
    property Gradient arco: Gradient { orientation: Gradient.Horizontal; GradientStop { position: 0; color: "#ff5b5b" } GradientStop { position: 0.35; color: "#ffd23f" } GradientStop { position: 0.65; color: "#3fd18b" } GradientStop { position: 1; color: "#5b8bff" } }
    Layout.fillWidth: true; spacing: 0
    function hex(c) { return "#" + [c.r, c.g, c.b].map(x => Math.round(x * 255).toString(16).padStart(2, "0")).join("") }
    readonly property bool propio: elegido !== "" && !opciones.some(o => Qt.colorEqual(o, elegido))
    Letra { visible: k.dice !== ""; text: k.dice; font.pixelSize: 15; Layout.topMargin: 8 }
    Flow { Layout.fillWidth: true; Layout.topMargin: 8; Layout.bottomMargin: 10; spacing: 9
        Repeater { model: k.opciones
            Rectangle { id: r; required property string modelData; readonly property bool es: k.elegido !== "" && Qt.colorEqual(k.elegido, modelData); width: 26; height: 26; radius: 13; color: modelData; border.width: es ? 2.5 : 1; border.color: es ? "#ffffff" : "#59ffffff"; scale: ma.pressed ? 0.85 : es ? 1.14 : 1
                Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } } Accessible.role: Accessible.RadioButton; Accessible.name: k.dice + " " + modelData; Accessible.checked: es
                MouseArea { id: ma; anchors.fill: parent; anchors.margins: -4; onClicked: { k.abierto = false; k.elige(k.hex(Qt.color(r.modelData))) } } } }
        Rectangle { width: 26; height: 26; radius: 13; color: "transparent"; border.width: k.propio || k.abierto ? 2.5 : 1; border.color: k.propio || k.abierto ? "#ffffff" : "#59ffffff"; Accessible.role: Accessible.Button; Accessible.name: "Otro color"
            Rectangle { anchors.fill: parent; anchors.margins: 3; radius: 10; color: k.propio ? k.elegido : "transparent"; gradient: k.propio ? null : k.arco }
            MouseArea { anchors.fill: parent; anchors.margins: -4; onClicked: k.abierto = !k.abierto } } }
    // Tono arriba, claro u oscuro abajo
    component Franja: Item { id: f; property real va: 0.5; property alias colores: fondo.gradient; signal mueve(real v); signal suelta(); Layout.fillWidth: true; implicitHeight: 24; Layout.bottomMargin: 8
        Rectangle { id: fondo; anchors.fill: parent; radius: 12; border.width: 1; border.color: "#59ffffff" }
        Rectangle { width: 20; height: 20; radius: 10; y: 2; x: 2 + f.va * (f.width - 24); color: "transparent"; border.width: 3; border.color: "#ffffff" }
        MouseArea { anchors.fill: parent; preventStealing: true; function a(m) { f.va = Math.max(0, Math.min(1, (m.x - 12) / (f.width - 24))); f.mueve(f.va) } onPressed: m => a(m); onPositionChanged: m => a(m); onReleased: f.suelta() } }
    Pliegue { abierto: k.abierto
        Franja { id: t; onMueve: k.muestra = k.arma(); onSuelta: k.elige(k.hex(k.arma())); colores: Gradient { orientation: Gradient.Horizontal; GradientStop { position: 0; color: "#ff0000" } GradientStop { position: 0.167; color: "#ffff00" } GradientStop { position: 0.333; color: "#00ff00" } GradientStop { position: 0.5; color: "#00ffff" } GradientStop { position: 0.667; color: "#0000ff" } GradientStop { position: 0.833; color: "#ff00ff" } GradientStop { position: 1; color: "#ff0000" } } }
        Franja { id: l; onMueve: k.muestra = k.arma(); onSuelta: k.elige(k.hex(k.arma())); colores: Gradient { orientation: Gradient.Horizontal; GradientStop { position: 0; color: "#000000" } GradientStop { position: 0.5; color: Qt.hsla(t.va, 0.85, 0.5, 1) } GradientStop { position: 1; color: "#ffffff" } } } }
    property color muestra: "#000000"; function arma() { return Qt.hsla(Math.min(t.va, 0.999), 0.85, l.va, 1) }
}
