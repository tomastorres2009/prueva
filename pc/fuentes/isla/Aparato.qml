import QtQuick
import QtQuick.Shapes
import "file:///usr/share/onda/aparatos/aparatos.js" as Cual
// Tarjeta que sube cuando se conecta un aparato: se ve en 3D girando, con su bateria. Se puede girar con el raton.
Item {
    id: raiz
    property var d: ({}); property bool arriba: false; readonly property string modelo: Cual.cual(d.icono, d.nombre); readonly property int carga: d.carga === undefined ? -1 : d.carga; property real va: 0
    readonly property bool suena: /^audio/.test(d.icono || "")
    function llega(x) { d = x; arriba = true; va = 0; guarda.restart(); giro.item.llega(); if (capa.quieto) va = 1; else llena.restart() }
    function baja() { arriba = false; fuera.restart() }
    Timer { id: guarda; interval: 6200; onTriggered: if (encima.hovered) restart(); else raiz.baja() }
    Timer { id: fuera; interval: 420; onTriggered: if (!raiz.arriba) capa.hide() }
    SequentialAnimation { id: llena; PauseAnimation { duration: 700 } NumberAnimation { target: raiz; property: "va"; to: 1; duration: 1100; easing.type: Easing.OutCubic } }
    component Letra: Text { color: "#ffffff"; font.family: "Onest"; font.pixelSize: 15; font.weight: Font.Medium; elide: Text.ElideRight; textFormat: Text.PlainText; renderType: Text.NativeRendering }
    component Boton: Rectangle { id: b; property string dice; property bool fuerte: false; signal toque(); height: 42; radius: 21; color: fuerte ? (zb.containsMouse ? "#f0644e" : "#e2503a") : zb.containsMouse ? "#4dffffff" : "#2effffff"; border.width: 1; border.color: "#40ffffff"; scale: zb.pressed ? 0.94 : 1
        Behavior on scale { SpringAnimation { spring: 5; damping: 0.32 } } Behavior on color { ColorAnimation { duration: 140 } } Accessible.role: Accessible.Button; Accessible.name: dice; Accessible.onPressAction: if (enabled) toque()
        Letra { anchors.centerIn: parent; text: b.dice } MouseArea { id: zb; anchors.fill: parent; hoverEnabled: true; onClicked: b.toque() } }
    Rectangle { id: hoja; width: 372; height: 432; radius: 38; anchors.horizontalCenter: parent.horizontalCenter; color: "#99201030"; border.width: 1.2; border.color: "#66ffffff"
        y: raiz.arriba ? raiz.height - height - 26 : raiz.height + 12
        Behavior on y { enabled: !capa.quieto; SpringAnimation { spring: 3.4; damping: 0.36; epsilon: 0.3 } }
        onYChanged: capa.forma(x, y, width, height, radius)
        gradient: Gradient { GradientStop { position: 0; color: gustos.vidrio ? "#66361a4a" : "#f2361a4a" } GradientStop { position: 1; color: gustos.vidrio ? "#661c0e2a" : "#f21c0e2a" } }
        HoverHandler { id: encima }
        Letra { id: nom; y: 26; width: parent.width - 96; anchors.horizontalCenter: parent.horizontalCenter; horizontalAlignment: Text.AlignHCenter; font.pixelSize: 23; font.weight: Font.DemiBold; text: raiz.d.nombre || "" }
        Rectangle { width: 32; height: 32; radius: 16; anchors { right: parent.right; top: parent.top; margins: 18 } color: zx.containsMouse ? "#50ffffff" : "#2effffff"; Accessible.role: Accessible.Button; Accessible.name: "Cerrar"; Accessible.onPressAction: raiz.baja()
            Shape { anchors.centerIn: parent; width: 12; height: 12; ShapePath { strokeColor: "#ffffff"; strokeWidth: 2.2; fillColor: "transparent"; capStyle: ShapePath.RoundCap; PathSvg { path: "M1 1l10 10M11 1L1 11" } } } MouseArea { id: zx; anchors.fill: parent; hoverEnabled: true; onClicked: raiz.baja() } }
        // luz detras y sombra debajo, para que no parezca pegado
        Image { width: 340; height: 300; anchors.horizontalCenter: parent.horizontalCenter; y: 46; opacity: 0.6; source: "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='340' height='300'><defs><radialGradient id='a'><stop offset='0' stop-color='%23ff9a7a' stop-opacity='.75'/><stop offset='.45' stop-color='%23d060b0' stop-opacity='.28'/><stop offset='1' stop-color='%239050ff' stop-opacity='0'/></radialGradient></defs><ellipse cx='170' cy='150' rx='170' ry='150' fill='url(%23a)'/></svg>" }
        Image { width: 200 + flota.sube * 4; height: 34; anchors.horizontalCenter: parent.horizontalCenter; y: 288; opacity: 0.75 + flota.sube * 0.03; source: "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='200' height='34'><defs><radialGradient id='a'><stop offset='0' stop-color='%23000' stop-opacity='.62'/><stop offset='1' stop-color='%23000' stop-opacity='0'/></radialGradient></defs><ellipse cx='100' cy='17' rx='100' ry='17' fill='url(%23a)'/></svg>" }
        Item { id: flota; anchors.horizontalCenter: parent.horizontalCenter; width: 276; height: 276; property real sube: 0; y: 48 + sube
            SequentialAnimation on sube { running: raiz.arriba && !capa.quieto; loops: Animation.Infinite; NumberAnimation { to: -7; duration: 1700; easing.type: Easing.InOutSine } NumberAnimation { to: 0; duration: 1700; easing.type: Easing.InOutSine } }
            scale: raiz.arriba || capa.quieto ? 1 : 0.6; Behavior on scale { NumberAnimation { duration: 640; easing.type: Easing.OutBack; easing.overshoot: 1.3 } }
            Loader { id: giro; source: "file:///usr/share/onda/aparatos/Giro.qml"; onLoaded: { item.lado = 276; item.arrastra = true; item.quieto = Qt.binding(() => capa.quieto); item.modelo = Qt.binding(() => raiz.modelo) } } }
        Row { anchors.horizontalCenter: parent.horizontalCenter; y: 324; spacing: 10; height: 26
            Item { visible: raiz.carga >= 0; width: 42; height: 21; anchors.verticalCenter: parent.verticalCenter
                Rectangle { width: 38; height: 21; radius: 6.5; color: "transparent"; border.width: 1.7; border.color: "#ccffffff"; Rectangle { x: 3.5; y: 3.5; height: 14; radius: 3.6; width: Math.max(4, 31 * raiz.carga / 100 * raiz.va); color: raiz.carga <= 20 ? "#ff7b6b" : "#6fe39a" } } Rectangle { x: 39; y: 7; width: 2.6; height: 7; radius: 1.3; color: "#ccffffff" } }
            Letra { visible: raiz.carga >= 0; anchors.verticalCenter: parent.verticalCenter; text: Math.round(raiz.carga * raiz.va) + " %"; font.pixelSize: 18; font.weight: Font.DemiBold; font.features: ({ "tnum": 1 }) }
            Letra { visible: raiz.carga < 0; anchors.verticalCenter: parent.verticalCenter; text: "Conectado"; font.pixelSize: 17; opacity: 0.92 } }
        Row { anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 22 } spacing: 10
            Boton { visible: raiz.suena; width: (parent.width - 10) / 2; dice: "Sonido"; onToque: { capa.abre("pantalla"); raiz.baja() } }
            Boton { width: raiz.suena ? (parent.width - 10) / 2 : parent.width; fuerte: true; dice: "Listo"; onToque: raiz.baja() } } }
}
