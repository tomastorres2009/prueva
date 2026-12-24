import QtQuick
// Busca alrededor: anillos que se abren y cada equipo que aparece sale con un salto. equipos: [{ id, nombre, glifo, tono }]
Item {
    id: r; property var equipos: []; property string centro: "equipo"; property bool busca: true; signal elige(string id)
    property real t: 0
    NumberAnimation on t { running: r.visible && r.busca && !ventana.quieto; from: 0; to: 1; duration: 3600; loops: Animation.Infinite }
    readonly property real cx: width / 2; readonly property real cy: height / 2
    // Lugares fijos repartidos alrededor, para que nadie se mueva cuando llega otro.
    readonly property var lugares: [[-0.30, -0.24], [0.30, -0.26], [0.34, 0.25], [-0.34, 0.24], [0.02, -0.40], [0.01, 0.40], [-0.43, 0.0], [0.44, -0.01]]
    property var puestos: ({})
    function acomoda() { const n = Object.assign({}, puestos); const usa = Object.values(n); for (const q of equipos) if (n[q.id] === undefined) for (let i = 0; i < lugares.length; i++) if (usa.indexOf(i) < 0) { n[q.id] = i; usa.push(i); break } puestos = n }
    onEquiposChanged: acomoda()
    Repeater { model: 4
        Rectangle { required property int index; readonly property real k: ventana.quieto ? (index + 1) / 4.6 : (r.t + index / 4) % 1; width: 84 + k * (Math.min(r.width, r.height * 1.9) - 84); height: width; radius: width / 2; x: r.cx - width / 2; y: r.cy - height / 2; color: "transparent"; border.width: 1.5; border.color: "#ffffff"; opacity: (1 - k) * 0.5 } }
    Rectangle { width: 74; height: 74; radius: 37; x: r.cx - 37; y: r.cy - 37; border.width: 1; border.color: "#8cffffff"; gradient: Gradient { GradientStop { position: 0; color: "#8f7ee6" } GradientStop { position: 0.75; color: "#5b4bb5" } } Glifo { nombre: r.centro; tam: 34; anchors.centerIn: parent } }
    Repeater { model: r.equipos.filter(q => r.puestos[q.id] !== undefined).map(q => q.id)
        Item { id: q; required property string modelData; readonly property var d: r.equipos.find(x => x.id === modelData) || ({ nombre: "", glifo: "bt", tono: "#2f73c4" }); readonly property var lu: r.lugares[r.puestos[modelData] || 0]
            width: 150; height: 92; x: r.cx + lu[0] * r.width - width / 2; y: r.cy + lu[1] * r.height - height / 2
            scale: 0; Component.onCompleted: ventana.quieto ? scale = 1 : salta.start(); NumberAnimation { id: salta; target: q; property: "scale"; from: 0; to: 1; duration: 460; easing.type: Easing.OutBack; easing.overshoot: 1.8 }
            activeFocusOnTab: true; Keys.onReturnPressed: r.elige(modelData); Keys.onSpacePressed: r.elige(modelData); Accessible.role: Accessible.Button; Accessible.name: "Conectar " + d.nombre; Accessible.onPressAction: r.elige(modelData)
            Loader { id: tres; active: !!q.d.modelo; source: "file:///usr/share/onda/aparatos/Giro.qml"; anchors.horizontalCenter: parent.horizontalCenter; y: -22; scale: bo.scale; onLoaded: { item.lado = 96; item.quieto = ventana.quieto; item.modelo = Qt.binding(() => q.d.modelo || ""); item.llega() } }
            Rectangle { id: bo; opacity: q.d.modelo ? (q.activeFocus ? 0.4 : 0) : 1; width: 58; height: 58; radius: 29; anchors.horizontalCenter: parent.horizontalCenter; border.width: q.activeFocus ? 3 : 1; border.color: q.activeFocus ? "#ffffff" : "#8cffffff"; scale: zq.pressed ? 0.9 : zq.containsMouse ? 1.08 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.32 } }
                gradient: Gradient { GradientStop { position: 0; color: Qt.lighter(q.d.tono, 1.4) } GradientStop { position: 0.75; color: q.d.tono } } Glifo { nombre: q.d.glifo; tam: 28; anchors.centerIn: parent } }
            Letra { anchors { top: bo.bottom; topMargin: 7 } width: parent.width; horizontalAlignment: Text.AlignHCenter; text: q.d.nombre; font.pixelSize: 14 }
            MouseArea { id: zq; anchors.fill: parent; hoverEnabled: true; onClicked: r.elige(q.modelData) } } }
}
