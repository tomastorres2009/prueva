import QtQuick
import QtQuick.Shapes
import Onda.Captura
// La captura: la pantalla queda quieta y se elige encima. Arrastrar dibuja otro recuadro, los bordes lo estiran, por dentro se mueve.
Item { id: r; focus: true
    readonly property color naranja: "#e2503a"
    readonly property bool elige: ["elige", "texto", "traduce", "graba", "recorta"].indexOf(cap.modo) >= 0
    readonly property bool completa: cap.modo === "elige"      // con todas las opciones; las otras vienen a una sola cosa
    property string forma: "caja"; property bool marcando: false; property bool grabando: false; property bool volando: false; property bool tocado: false
    property real ve: 0; property var lazo: []; property string agarra: ""
    // --- el recuadro ---
    property real zx: 0; property real zy: 0; property real zw: 0; property real zh: 0; property bool pega: false
    readonly property bool hay: zw > 3 && zh > 3; readonly property bool chico: zw < 90 || zh < 60
    component Resorte: SpringAnimation { spring: 5.5; damping: 0.44; epsilon: 0.3 }
    Behavior on zx { enabled: r.pega && !cap.quieto; Resorte {} } Behavior on zy { enabled: r.pega && !cap.quieto; Resorte {} } Behavior on zw { enabled: r.pega && !cap.quieto; Resorte {} } Behavior on zh { enabled: r.pega && !cap.quieto; Resorte {} }
    // Con el resorte, zx todavia dice donde estaba: las cuentas y la captura van con el destino, no con lo que se ve a mitad de camino
    property rect destino: Qt.rect(0, 0, 0, 0)
    function pon(x, y, w, h, suave) { const a = Math.max(0, Math.min(x, width)), b = Math.max(0, Math.min(y, height)), c = Math.min(w, width - a), d = Math.min(h, height - b); destino = Qt.rect(a, b, c, d); pega = !!suave; zx = a; zy = b; zw = c; zh = d }
    function toda() { if (volando) return; forma = forma === "lazo" ? "caja" : forma; tocado = true; pon(0, 0, width, height, true) }
    function debajo(x, y) { return cap.ventanas.find(v => x >= v.x && x < v.x + v.w && y >= v.y && y < v.y + v.h) || null }
    function sigueVentana(x, y) { const v = debajo(x, y); if (v) pon(Math.max(0, v.x), Math.max(0, v.y), v.w + Math.min(0, v.x), v.h + Math.min(0, v.y), true); else pon(width * 0.2, height * 0.2, width * 0.6, height * 0.6, true) }
    function empieza() {
        forma = "caja"; marcando = false; grabando = cap.modo === "graba"; volando = false; tocado = false; lazo = []; agarra = ""; marcas.limpia(); escribe.visible = false; vuelo.visible = false; ve = 0
        pon(width * 0.26, height * 0.26, width * 0.48, height * 0.48, false); forceActiveFocus()
        if (cap.modo === "entera") { pon(0, 0, width, height, false); return }
        entra.restart(); if (grabando) toda(); else sigueVentana(width / 2, height / 2)
    }
    NumberAnimation { id: entra; target: r; property: "ve"; to: 1; duration: cap.quieto ? 0 : 240; easing.type: Easing.OutCubic }
    Connections { target: cap
        function onMiraron() { if (r.elige && !r.tocado && !r.agarra) r.sigueVentana(raton.mouseX || r.width / 2, raton.mouseY || r.height / 2) }
        function onTermino() { if (cap.visible) r.vuela() } }
    function datos() { const p = []; if (forma === "lazo") lazo.forEach(q => p.push(q.x, q.y)); const q = Math.abs(destino.width - zw) + Math.abs(destino.height - zh) + Math.abs(destino.x - zx) + Math.abs(destino.y - zy) > 0.01 && pega ? destino : Qt.rect(zx, zy, zw, zh); return { x: q.x, y: q.y, w: q.width, h: q.height, forma: forma, puntos: p } }
    function hace(que) {
        if (volando || !hay) return; ponLetra()
        if (que === "graba") { grabando = true; marcando = false; return } if (que === "larga") { cap.empiezaLarga(datos()); return }
        pega = false; cap.termina(datos(), que, marcas) }
    function principal() { if (grabando) cap.graba(datos()); else hace(cap.modo === "elige" ? "guarda" : cap.modo) }
    // --- al terminar, el recorte se encoge y se va a la isla ---
    function vuela() {
        volando = true; cap.vuela(); vuelo.source = ""; vuelo.source = cap.hecha; vuelo.x = zx; vuelo.y = zy; vuelo.width = zw; vuelo.height = zh; vuelo.opacity = 1; vuelo.visible = true
        if (cap.quieto) { cap.cierra(); return } if (cap.modo === "entera") destello.restart(); viaje.restart() }
    SequentialAnimation { id: viaje; readonly property real k: 58 / Math.max(1, r.zh)
        PauseAnimation { duration: cap.modo === "entera" ? 110 : 0 }
        ParallelAnimation {
            NumberAnimation { target: r; property: "ve"; to: 0; duration: 200; easing.type: Easing.OutCubic }
            NumberAnimation { target: vuelo; property: "width"; to: Math.max(40, r.zw * viaje.k); duration: 430; easing.type: Easing.InOutCubic }
            NumberAnimation { target: vuelo; property: "height"; to: 58; duration: 430; easing.type: Easing.InOutCubic }
            NumberAnimation { target: vuelo; property: "x"; to: r.width / 2 - Math.max(40, r.zw * viaje.k) / 2 - 150; duration: 430; easing.type: Easing.InOutCubic }
            NumberAnimation { target: vuelo; property: "y"; to: 22; duration: 430; easing.type: Easing.InOutQuart }
            SequentialAnimation { PauseAnimation { duration: 330 } NumberAnimation { target: vuelo; property: "opacity"; to: 0; duration: 130 } } }
        ScriptAction { script: { vuelo.visible = false; cap.cierra() } } }

    // --- la pantalla quieta, lo dibujado y lo de afuera mas oscuro ---
    Item { id: fondo; anchors.fill: parent; visible: r.elige; opacity: r.volando ? r.ve : 1
        Image { anchors.fill: parent; source: r.elige ? cap.foto : ""; cache: false; smooth: false }
        Marcas { id: marcas; anchors.fill: parent; que: herramienta.que; tinta: herramienta.tinta; grosor: herramienta.grosor } }
    QtObject { id: herramienta; property string que: "lapiz"; property color tinta: "#ff3b30"; property real grosor: 5 }
    Shape { id: sombra; anchors.fill: parent; visible: r.elige; opacity: r.ve * (r.volando ? 0.5 : 1)
        ShapePath { strokeWidth: -1; fillColor: "#8c12041c"; fillRule: ShapePath.OddEvenFill
            PathSvg { path: { const W = r.width, H = r.height, x = r.zx, y = r.zy, w = r.zw, h = r.zh; let d = "M0 0H" + W + "V" + H + "H0z"
                if (r.forma === "aro") d += "M" + x + " " + (y + h / 2) + "a" + w / 2 + " " + h / 2 + " 0 1 0 " + w + " 0a" + w / 2 + " " + h / 2 + " 0 1 0 " + -w + " 0z"
                else if (r.forma === "lazo") { if (r.lazo.length > 2) d += "M" + r.lazo.map(p => p.x.toFixed(1) + " " + p.y.toFixed(1)).join("L") + "z" }
                else d += "M" + x + " " + y + "h" + w + "v" + h + "h" + -w + "z"
                return d } } } }
    Item { id: marco; x: r.zx; y: r.zy; width: r.zw; height: r.zh; visible: r.elige && !r.volando && (r.forma !== "lazo" || r.lazo.length > 2 && !r.agarra); opacity: r.ve
        Rectangle { anchors.fill: parent; visible: r.forma === "caja"; color: "transparent"; border.width: 2; border.color: "#ffffff" }
        Rectangle { anchors { fill: parent; margins: -1 } visible: r.forma === "caja"; color: "transparent"; border.width: 1; border.color: "#59000000" }
        // Tercios, solo mientras se acomoda
        Repeater { model: 2; Rectangle { required property int index; x: parent.width * (index + 1) / 3; width: 1; height: parent.height; color: "#80ffffff"; opacity: r.agarra && r.agarra !== "nuevo" && r.forma === "caja" ? 1 : 0; Behavior on opacity { NumberAnimation { duration: 140 } } } }
        Repeater { model: 2; Rectangle { required property int index; y: parent.height * (index + 1) / 3; height: 1; width: parent.width; color: "#80ffffff"; opacity: r.agarra && r.agarra !== "nuevo" && r.forma === "caja" ? 1 : 0; Behavior on opacity { NumberAnimation { duration: 140 } } } }
        Shape { anchors.fill: parent; visible: r.forma !== "caja"; preferredRendererType: Shape.CurveRenderer
            ShapePath { strokeColor: "#ffffff"; strokeWidth: 2; fillColor: "transparent"
                PathSvg { path: r.forma === "aro" ? "M0 " + r.zh / 2 + "a" + r.zw / 2 + " " + r.zh / 2 + " 0 1 0 " + r.zw + " 0a" + r.zw / 2 + " " + r.zh / 2 + " 0 1 0 " + -r.zw + " 0z" : r.lazo.length > 2 ? "M" + r.lazo.map(p => (p.x - r.zx).toFixed(1) + " " + (p.y - r.zy).toFixed(1)).join("L") + "z" : "" } } }
        Repeater { model: r.forma === "lazo" || r.marcando ? [] : ["ai", "ad", "bi", "bd"]
            Item { id: es; required property string modelData; readonly property bool b: modelData[0] === "b"; readonly property bool d: modelData[1] === "d"; width: 26; height: 26; x: d ? marco.width - 23 : -3; y: b ? marco.height - 23 : -3; scale: r.agarra === modelData ? 1.25 : 1; Behavior on scale { NumberAnimation { duration: 140; easing.type: Easing.OutBack } }
                Rectangle { width: Math.min(26, marco.width / 2); height: 5; radius: 2.5; color: r.naranja; y: es.b ? 21 : 0; anchors.right: es.d ? parent.right : undefined } Rectangle { width: 5; height: Math.min(26, marco.height / 2); radius: 2.5; color: r.naranja; x: es.d ? 21 : 0; anchors.bottom: es.b ? parent.bottom : undefined } } }
        Repeater { model: r.forma === "lazo" || r.marcando || r.chico ? [] : ["a", "b", "i", "d"]
            Rectangle { required property string modelData; readonly property bool acostado: modelData === "a" || modelData === "b"; width: acostado ? 34 : 5; height: acostado ? 5 : 34; radius: 2.5; color: r.naranja; x: acostado ? marco.width / 2 - 17 : modelData === "i" ? -3 : marco.width - 2; y: !acostado ? marco.height / 2 - 17 : modelData === "a" ? -3 : marco.height - 2 } } }
    // Cuanto mide, en puntos reales de la imagen
    Rectangle { visible: marco.visible && r.hay; opacity: r.ve; x: Math.max(8, Math.min(r.width - width - 8, r.zx)); y: r.zy > 40 ? r.zy - 34 : r.zy + 10; width: me.implicitWidth + 20; height: 26; radius: 13; color: "#d9221030"
        Letra { id: me; anchors.centerIn: parent; font.pixelSize: 13; font.features: ({ "tnum": 1 }); readonly property real k: cap.ancho > 0 && r.width > 0 ? cap.ancho / r.width : 1; text: Math.round(r.zw * k) + " × " + Math.round(r.zh * k) } }
    Shape { anchors.fill: parent; visible: r.agarra === "lazo"; preferredRendererType: Shape.CurveRenderer; ShapePath { strokeColor: "#ffffff"; strokeWidth: 2.5; fillColor: "transparent"; capStyle: ShapePath.RoundCap; PathSvg { path: r.lazo.length > 1 ? "M" + r.lazo.map(p => p.x + " " + p.y).join("L") : "" } } }

    MouseArea { id: raton; anchors.fill: parent; hoverEnabled: true; enabled: r.elige && !r.volando; acceptedButtons: Qt.LeftButton | Qt.RightButton; property real px: 0; property real py: 0; property var era: ({})
        function borde(x, y) { if (r.forma === "lazo") return ""; const m = 16, i = Math.abs(x - r.zx) < m, d = Math.abs(x - r.zx - r.zw) < m, a = Math.abs(y - r.zy) < m, b = Math.abs(y - r.zy - r.zh) < m, enX = x > r.zx - m && x < r.zx + r.zw + m, enY = y > r.zy - m && y < r.zy + r.zh + m
            if (!enX || !enY) return ""; return (a ? "a" : b ? "b" : "") + (i ? "i" : d ? "d" : "") }
        function dentro(x, y) { return x > r.zx && x < r.zx + r.zw && y > r.zy && y < r.zy + r.zh }
        cursorShape: r.marcando ? (herramienta.que === "letra" ? Qt.IBeamCursor : Qt.CrossCursor) : r.forma === "lazo" ? Qt.CrossCursor : ({ ai: Qt.SizeFDiagCursor, bd: Qt.SizeFDiagCursor, ad: Qt.SizeBDiagCursor, bi: Qt.SizeBDiagCursor, a: Qt.SizeVerCursor, b: Qt.SizeVerCursor, i: Qt.SizeHorCursor, d: Qt.SizeHorCursor })[borde(mouseX, mouseY)] || (r.tocado && dentro(mouseX, mouseY) ? Qt.SizeAllCursor : Qt.CrossCursor)
        onPressed: e => { r.forceActiveFocus(); if (e.button === Qt.RightButton) { if (r.marcando) marcas.deshace(); else cap.cancela(); return }
            r.ponLetra(); if (r.marcando) { if (herramienta.que === "letra") r.abreLetra(e.x, e.y); else { r.agarra = "marca"; marcas.empieza(e.x, e.y) } return }
            px = e.x; py = e.y; r.pega = false; era = { x: r.zx, y: r.zy, w: r.zw, h: r.zh }
            if (r.forma === "lazo") { r.agarra = "lazo"; r.lazo = [Qt.point(e.x, e.y)]; return }
            const q = borde(e.x, e.y); if (q) r.tocado = true; r.agarra = q || (r.tocado && dentro(e.x, e.y) ? "mueve" : "nuevo") }
        onPositionChanged: e => { const x = Math.max(0, Math.min(width, e.x)), y = Math.max(0, Math.min(height, e.y)), t = r.agarra
            if (!pressed) { if (!r.tocado && !r.marcando && r.forma !== "lazo") r.sigueVentana(x, y); return }
            if (t === "marca") { marcas.sigue(x, y, e.modifiers & Qt.ShiftModifier); return }
            if (t === "lazo") { const u = r.lazo[r.lazo.length - 1]; if (Math.hypot(u.x - x, u.y - y) > 3) r.lazo = r.lazo.concat([Qt.point(x, y)]); return }
            if (t === "nuevo") { if (!r.tocado && Math.hypot(x - px, y - py) < 6) return; r.tocado = true; let w = x - px, h = y - py; if (e.modifiers & Qt.ShiftModifier) { const m = Math.max(Math.abs(w), Math.abs(h)); w = w < 0 ? -m : m; h = h < 0 ? -m : m } r.pon(Math.min(px, px + w), Math.min(py, py + h), Math.abs(w), Math.abs(h)); return }
            if (t === "mueve") { r.pon(Math.max(0, Math.min(width - era.w, era.x + x - px)), Math.max(0, Math.min(height - era.h, era.y + y - py)), era.w, era.h); return }
            let a = era.x, b = era.y, c = era.x + era.w, d = era.y + era.h; if (t.indexOf("i") >= 0) a = x; if (t.indexOf("d") >= 0) c = x; if (t[0] === "a") b = y; if (t[0] === "b") d = y
            r.pon(Math.min(a, c), Math.min(b, d), Math.abs(c - a), Math.abs(d - b)) }
        onReleased: { const t = r.agarra; r.agarra = ""; if (t === "marca") { marcas.suelta(); return }
            if (t === "lazo") { if (r.lazo.length < 8) { r.lazo = []; return } const xs = r.lazo.map(p => p.x), ys = r.lazo.map(p => p.y), x = Math.min(...xs), y = Math.min(...ys); r.tocado = true; r.pon(x, y, Math.max(...xs) - x, Math.max(...ys) - y); return }
            if (t === "nuevo") { if (!r.tocado) r.tocado = true; else if (!r.hay) r.sigueVentana(mouseX, mouseY) } }     // un toque sin arrastrar se queda con esa ventana
        onDoubleClicked: e => { if (!r.marcando && e.button === Qt.LeftButton && r.hay) r.principal() } }
    // --- escribir encima ---
    function abreLetra(x, y) { escribe.x = Math.min(x, width - 200); escribe.y = Math.min(y, height - 40); escribe.text = ""; escribe.visible = true; escribe.forceActiveFocus() }
    function ponLetra() { if (!escribe.visible) return; marcas.escribe(escribe.x, escribe.y, escribe.text); escribe.visible = false; r.forceActiveFocus() }
    TextInput { id: escribe; visible: false; leftPadding: 8; topPadding: 5; rightPadding: 8; bottomPadding: 5; color: "#ffffff"; font.family: "Onest"; font.pixelSize: Math.round(12 + herramienta.grosor * 2.4); font.weight: Font.DemiBold; maximumLength: 200; Keys.onReturnPressed: r.ponLetra(); Keys.onEnterPressed: r.ponLetra(); Keys.onEscapePressed: { visible = false; r.forceActiveFocus() }
        Rectangle { z: -1; anchors.fill: parent; radius: 8; color: herramienta.tinta; border.width: 1; border.color: "#b3ffffff"; implicitWidth: 60 } width: Math.max(60, implicitWidth) }

    component Letra: Text { color: "#fdf6f2"; font.family: "Onest"; font.pixelSize: 14; font.weight: Font.Medium; renderType: Text.NativeRendering }
    // Una pastilla de vidrio que desenfoca la foto que tiene debajo
    component Vidrio: Item { id: v; property real radio: height / 2; default property alias adentro: dentro.data
        Esmerilado { anchors.fill: parent; detras: fondo; radio: v.radio; tinte: "#73341240" } MouseArea { anchors.fill: parent; hoverEnabled: true; acceptedButtons: Qt.AllButtons; cursorShape: Qt.ArrowCursor } Item { id: dentro; anchors.fill: parent } }
    component Accion: Item { id: a; property string glifo; property string dice; property bool fuerte: false; property bool puesto: false; signal toque(); width: 78; height: 66; Accessible.role: Accessible.Button; Accessible.name: dice; Accessible.onPressAction: if (enabled) toque(); scale: az.pressed ? 0.9 : 1; Behavior on scale { NumberAnimation { duration: 160; easing.type: Easing.OutBack } }
        Rectangle { id: ac; width: 38; height: 38; radius: 19; y: 4; anchors.horizontalCenter: parent.horizontalCenter; color: a.fuerte ? r.naranja : a.puesto ? "#73ffffff" : az.containsMouse ? "#4dffffff" : "#26ffffff"; border.width: a.puesto ? 1.5 : 0; border.color: "#ffffff"; Behavior on color { ColorAnimation { duration: 120 } } Glifo { anchors.centerIn: parent; nombre: a.glifo; tam: 21 } }
        Letra { anchors { top: ac.bottom; topMargin: 4; horizontalCenter: parent.horizontalCenter } text: a.dice; font.pixelSize: 12 } MouseArea { id: az; anchors.fill: parent; hoverEnabled: true; onClicked: a.toque() } }
    component Redondo: Rectangle { id: q; property string glifo; property string dice; property bool puesto: false; signal toque(); width: 38; height: 38; radius: 19; color: puesto ? "#73ffffff" : qz.containsMouse ? "#4dffffff" : "transparent"; border.width: puesto ? 1.5 : 0; border.color: "#ffffff"; Accessible.role: Accessible.Button; Accessible.name: dice; Accessible.onPressAction: if (enabled) toque(); scale: qz.pressed ? 0.88 : 1; Behavior on scale { NumberAnimation { duration: 150; easing.type: Easing.OutBack } }
        Glifo { anchors.centerIn: parent; nombre: q.glifo; tam: 20; mirror: q.glifo === "vuelta" } MouseArea { id: qz; anchors.fill: parent; hoverEnabled: true; onClicked: q.toque() } }

    // --- arriba: salir, la forma y toda la pantalla ---
    Vidrio { id: arriba; visible: r.elige && opacity > 0.01; opacity: r.volando || r.agarra ? 0 : r.ve; Behavior on opacity { NumberAnimation { duration: 130 } } anchors.horizontalCenter: parent.horizontalCenter; y: 20 - (1 - r.ve) * 40; width: fa.width + 14; height: 52; z: 5
        Row { id: fa; x: 7; anchors.verticalCenter: parent.verticalCenter; spacing: 4
            Redondo { glifo: "x"; dice: "Salir sin capturar"; onToque: cap.cancela() } Rectangle { width: 1; height: 24; color: "#59ffffff"; anchors.verticalCenter: parent.verticalCenter }
            Redondo { glifo: "cuadro"; dice: "Recuadro"; puesto: r.forma === "caja"; onToque: { if (r.forma === "lazo") r.sigueVentana(r.width / 2, r.height / 2); r.forma = "caja"; r.lazo = [] } }
            Redondo { visible: !r.grabando; glifo: "aro"; dice: "Círculo"; puesto: r.forma === "aro"; onToque: { if (r.forma === "lazo") r.sigueVentana(r.width / 2, r.height / 2); r.forma = "aro"; r.lazo = []; r.tocado = true } }
            Redondo { visible: !r.grabando; glifo: "lazo"; dice: "A mano"; puesto: r.forma === "lazo"; onToque: { r.forma = "lazo"; r.lazo = []; r.tocado = true; r.marcando = false; r.pon(0, 0, 0, 0) } }
            Rectangle { width: 1; height: 24; color: "#59ffffff"; anchors.verticalCenter: parent.verticalCenter }
            Rectangle { width: pt.implicitWidth + 28; height: 38; radius: 19; color: pz.containsMouse ? "#4dffffff" : "transparent"; Letra { id: pt; anchors.centerIn: parent; text: "Pantalla completa" } MouseArea { id: pz; anchors.fill: parent; hoverEnabled: true; onClicked: r.toda() } Accessible.role: Accessible.Button; Accessible.name: pt.text; Accessible.onPressAction: r.toda() } } }

    // --- abajo: que hacer. Se acomoda junto al recuadro sin taparlo ---
    Vidrio { id: abajo; readonly property bool lista: r.hay && !r.agarra && !r.volando && (r.forma !== "lazo" || r.lazo.length > 2); visible: r.elige && opacity > 0.01; opacity: lista ? r.ve : 0; Behavior on opacity { NumberAnimation { duration: 150 } } z: 5; radio: 26
        width: ca.width + 20; height: ca.height + 14
        x: Math.max(12, Math.min(r.width - width - 12, r.zx + r.zw / 2 - width / 2)); y: r.zy + r.zh + 16 + height < r.height - 12 ? r.zy + r.zh + 16 : r.zy - 46 - height > 84 ? r.zy - 46 - height : r.height - height - 26
        Behavior on x { enabled: !cap.quieto; Resorte {} } Behavior on y { enabled: !cap.quieto; Resorte {} } Behavior on width { enabled: !cap.quieto; Resorte {} } Behavior on height { enabled: !cap.quieto; Resorte {} }
        Item { id: ca; anchors.centerIn: parent; width: r.marcando ? dibuja.width : r.grabando ? graba.width : que.width; height: r.marcando ? 92 : 70
            Row { id: que; anchors.verticalCenter: parent.verticalCenter; visible: !r.marcando && !r.grabando; spacing: 0
                Accion { visible: r.completa; glifo: "copiar"; dice: "Copiar"; onToque: r.hace("copia") }
                Accion { glifo: ({ texto: "recoge", traduce: "traduce", recorta: "tilde" })[cap.modo] || "bajar"; dice: ({ texto: "Copiar texto", traduce: "Traducir", recorta: "Listo" })[cap.modo] || "Guardar"; fuerte: true; width: r.completa ? 78 : 96; onToque: r.principal() }
                Accion { visible: r.completa; glifo: "compartir"; dice: "Compartir"; onToque: r.hace("comparte") }
                Accion { visible: r.completa || cap.modo === "recorta"; glifo: "lapiz"; dice: "Marcar"; puesto: marcas.cuantas > 0; onToque: r.marcando = true }
                Accion { visible: r.completa; glifo: "recoge"; dice: "Texto"; onToque: r.hace("texto") }
                Accion { visible: r.completa; glifo: "traduce"; dice: "Traducir"; onToque: r.hace("traduce") }
                Accion { visible: r.completa; glifo: "chat"; dice: "Preguntar"; onToque: r.hace("pregunta") }
                Accion { visible: r.completa && r.forma === "caja"; glifo: "larga"; dice: "Página larga"; onToque: r.hace("larga") }
                Accion { visible: r.completa && r.forma === "caja"; glifo: "graba"; dice: "Grabar"; onToque: r.hace("graba") } }
            Row { id: graba; anchors.verticalCenter: parent.verticalCenter; visible: r.grabando
                Accion { visible: r.completa; glifo: "atras"; dice: "Volver"; onToque: r.grabando = false }
                Accion { glifo: cap.sonido ? "sonido" : "mudo"; dice: "Sonido"; puesto: cap.sonido; onToque: { cap.sonido = !cap.sonido; cap.cambio() } }
                Accion { glifo: "mic"; dice: "Micrófono"; puesto: cap.micro; onToque: { cap.micro = !cap.micro; cap.cambio() } }
                Accion { glifo: "graba"; dice: "Empezar"; fuerte: true; width: 96; onToque: r.principal() } }
            Column { id: dibuja; visible: r.marcando; spacing: 8; anchors.verticalCenter: parent.verticalCenter
                Row { spacing: 4; anchors.horizontalCenter: parent.horizontalCenter
                    Repeater { model: [["lapiz", "lapiz", "Lápiz"], ["marcador", "marcador", "Resaltar"], ["flecha", "flecha", "Flecha"], ["caja", "cuadro", "Recuadro"], ["aro", "aro", "Círculo"], ["letra", "letra", "Escribir"], ["numero", "numero", "Número"], ["tapar", "tapar", "Tapar"]]; Redondo { required property var modelData; glifo: modelData[1]; dice: modelData[2]; puesto: herramienta.que === modelData[0]; onToque: { r.ponLetra(); herramienta.que = modelData[0]; if (modelData[0] === "marcador" && herramienta.tinta == "#ff3b30") herramienta.tinta = "#ffd60a" } } }
                    Rectangle { width: 1; height: 24; color: "#59ffffff"; anchors.verticalCenter: parent.verticalCenter }
                    Redondo { glifo: "vuelta"; dice: "Deshacer"; opacity: marcas.cuantas ? 1 : 0.4; onToque: marcas.deshace() } Redondo { glifo: "tilde"; dice: "Listo"; onToque: { r.ponLetra(); r.marcando = false } } }
                Row { spacing: 10; anchors.horizontalCenter: parent.horizontalCenter
                    Repeater { model: ["#ff3b30", "#ff9f0a", "#ffd60a", "#30d158", "#0a84ff", "#bf5af2", "#ffffff", "#1c1c1e"]; Rectangle { required property string modelData; readonly property bool es: Qt.colorEqual(herramienta.tinta, modelData); width: 26; height: 26; radius: 13; color: modelData; border.width: es ? 3 : 1; border.color: es ? "#ffffff" : "#80ffffff"; scale: es ? 1.12 : 1; Behavior on scale { NumberAnimation { duration: 140; easing.type: Easing.OutBack } } Accessible.role: Accessible.Button; Accessible.name: "Color"; MouseArea { anchors { fill: parent; margins: -4 } onClicked: herramienta.tinta = parent.modelData } } }
                    Rectangle { width: 1; height: 22; color: "#59ffffff"; anchors.verticalCenter: parent.verticalCenter }
                    Repeater { model: [3, 5, 9]; Item { required property int modelData; width: 28; height: 26; Rectangle { anchors.centerIn: parent; width: 26; height: 26; radius: 13; color: herramienta.grosor === parent.modelData ? "#73ffffff" : "transparent" } Rectangle { anchors.centerIn: parent; width: parent.modelData + 4; height: width; radius: width / 2; color: "#ffffff" } MouseArea { anchors.fill: parent; onClicked: herramienta.grosor = parent.modelData } Accessible.role: Accessible.Button; Accessible.name: "Grosor " + modelData } } } } } }

    Image { id: vuelo; visible: false; cache: false; smooth: true; mipmap: true; fillMode: Image.Stretch; z: 8; Rectangle { anchors.fill: parent; color: "transparent"; border.width: 1.5; border.color: "#ccffffff"; radius: 4 } }
    Rectangle { id: brillo; anchors.fill: parent; color: "#ffffff"; opacity: 0; z: 9; SequentialAnimation { id: destello; NumberAnimation { target: brillo; property: "opacity"; to: 0.6; duration: 60 } NumberAnimation { target: brillo; property: "opacity"; to: 0; duration: 220; easing.type: Easing.OutCubic } } }

    Keys.onPressed: e => { if (!elige || volando) return; const c = e.modifiers & Qt.ControlModifier, p = e.modifiers & Qt.ShiftModifier ? 10 : 1; e.accepted = true
        if (e.key === Qt.Key_Escape) { if (marcando) marcando = false; else if (grabando && completa) grabando = false; else cap.cancela() }
        else if (e.key === Qt.Key_Return || e.key === Qt.Key_Enter || c && e.key === Qt.Key_S) { if (marcando) marcando = false; else principal() }
        else if (c && e.key === Qt.Key_C) hace(completa ? "copia" : cap.modo); else if (c && e.key === Qt.Key_Z) marcas.deshace(); else if (c && e.key === Qt.Key_A || e.key === Qt.Key_Print) toda()
        else if (e.key === Qt.Key_Left) { tocado = true; pon(Math.max(0, zx - p), zy, zw, zh) } else if (e.key === Qt.Key_Right) { tocado = true; pon(Math.min(width - zw, zx + p), zy, zw, zh) } else if (e.key === Qt.Key_Up) { tocado = true; pon(zx, Math.max(0, zy - p), zw, zh) } else if (e.key === Qt.Key_Down) { tocado = true; pon(zx, Math.min(height - zh, zy + p), zw, zh) }
        else e.accepted = false }
}
