// Un aparato en 3D que gira. Son 48 cuadros ya dibujados en una sola imagen: no gasta tarjeta grafica.
import QtQuick
Item {
    id: g
    property string modelo; property real lado: 240; property bool quieto: false; property bool arrastra: false
    property real angulo: reposo                         // en cuadros; puede pasarse de 48 o ser negativo
    readonly property int cuadros: 48; readonly property int columnas: 8; readonly property real reposo: -3
    readonly property bool listo: hoja.status === Image.Ready
    width: lado; height: lado
    function llega() { if (quieto) { angulo = reposo; return } vuelta.stop(); vuelta.from = reposo - 60; vuelta.start() }
    function gira(si) { if (quieto) return; if (si) { vuelta.stop(); sigue.from = angulo; sigue.to = angulo + 48; sigue.start() } else if (sigue.running) { sigue.stop(); vuelta.from = angulo; vuelta.to = Math.ceil(angulo / 48) * 48 + reposo + (Math.ceil(angulo / 48) * 48 + reposo - angulo < 10 ? 48 : 0); vuelta.start() } }
    NumberAnimation { id: vuelta; target: g; property: "angulo"; to: g.reposo; duration: 1900; easing.type: Easing.OutCubic }
    NumberAnimation { id: sigue; target: g; property: "angulo"; duration: 2400; loops: Animation.Infinite }
    Image { id: hoja; visible: false; source: g.modelo ? Qt.resolvedUrl(g.modelo + ".webp") : ""; asynchronous: false; cache: true }
    // Dos cuadros vecinos mezclados: el giro se ve continuo aunque vaya despacio.
    component Cuadro: Item { id: c; property int n: 0; readonly property int k: ((n % g.cuadros) + g.cuadros) % g.cuadros; anchors.fill: parent; clip: true
        Image { source: hoja.source; cache: true; smooth: true; mipmap: g.lado < 160; width: g.lado * g.columnas; height: g.lado * g.cuadros / g.columnas; x: -(c.k % g.columnas) * g.lado; y: -Math.floor(c.k / g.columnas) * g.lado } }
    Cuadro { n: Math.floor(g.angulo) }
    Cuadro { n: Math.floor(g.angulo) + 1; opacity: g.angulo - Math.floor(g.angulo); visible: opacity > 0.02 }
    DragHandler { enabled: g.arrastra; target: null; yAxis.enabled: false; property real ini: 0; onActiveChanged: if (active) { vuelta.stop(); sigue.stop(); ini = g.angulo } else if (!g.quieto) { vuelta.from = g.angulo; vuelta.to = Math.round((g.angulo - g.reposo) / 48) * 48 + g.reposo; vuelta.start() }
        onTranslationChanged: if (active) g.angulo = ini + translation.x / g.lado * 34 }
}
