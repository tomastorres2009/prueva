import QtQuick
import QtQuick.Layouts
// Pizarra: dibujar libre. Los trazos viven como puntos, asi deshacer es exacto y se guarda nitida.
Item { id: h
    property var trazos: []; property var fuera: []; property string tinta: tintas[0]; property real grueso: 4; property string util: "lapiz"; property string nota: ""
    readonly property var tintas: ["\x231c1326", "\x23d9432f", "\x232f73c4", "\x231f8a66", "\x23c98414", "\x237a55c0"]
    function pinta(c, t) { c.globalCompositeOperation = "source-over"; c.lineCap = c.lineJoin = "round"; c.strokeStyle = c.fillStyle = t.util === "borra" ? "white" : t.util === "marca" ? Qt.rgba(1, 0.85, 0.2, 0.45) : t.c; c.lineWidth = t.g; const p = t.p
        if (t.util === "linea" || t.util === "caja" || t.util === "ovalo") { const a = p[0], b = p[p.length - 1]; c.beginPath(); if (t.util === "linea") { c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]) } else if (t.util === "caja") c.rect(Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.abs(b[0] - a[0]), Math.abs(b[1] - a[1])); else c.ellipse(Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.abs(b[0] - a[0]), Math.abs(b[1] - a[1])); c.stroke(); return }
        c.beginPath(); if (p.length < 3) { c.arc(p[0][0], p[0][1], t.g / 2, 0, 7); c.fill(); return } c.moveTo(p[0][0], p[0][1]); for (let i = 1; i < p.length - 1; i++) c.quadraticCurveTo(p[i][0], p[i][1], (p[i][0] + p[i + 1][0]) / 2, (p[i][1] + p[i + 1][1]) / 2); c.lineTo(p[p.length - 1][0], p[p.length - 1][1]); c.stroke() }
    function deshace() { if (!trazos.length) return; fuera = fuera.concat([trazos[trazos.length - 1]]); trazos = trazos.slice(0, -1); lz.requestPaint() } function rehace() { if (!fuera.length) return; trazos = trazos.concat([fuera[fuera.length - 1]]); fuera = fuera.slice(0, -1); lz.requestPaint() }
    function guarda() { sis.corre("d=$(xdg-user-dir PICTURES)/Pizarra; mkdir -p \"$d\"; echo \"$d\"", d => { const f = d.trim() + "/Pizarra " + Qt.formatDateTime(new Date(), "yyyy-MM-dd HH.mm.ss") + ".png"; hoja.grabToImage(r => { h.nota = r.saveToFile(sis.direccion(f)) ? "Guardada en Imágenes, Pizarra" : "No pude guardarla"; quita.restart() }, Qt.size(hoja.width * 2, hoja.height * 2)) }) }
    Timer { id: quita; interval: 3500; onTriggered: h.nota = "" } Shortcut { sequence: StandardKey.Undo; onActivated: h.deshace() } Shortcut { sequence: StandardKey.Redo; onActivated: h.rehace() } Shortcut { sequence: StandardKey.Save; onActivated: h.guarda() }
    ColumnLayout { anchors { fill: parent; bottomMargin: 18 } spacing: 12
        Rectangle { id: hoja; Layout.fillWidth: true; Layout.fillHeight: true; radius: 18; color: "white"; clip: true
            Canvas { id: lz; anchors.fill: parent; renderStrategy: Canvas.Cooperative; onPaint: { const c = getContext("2d"); c.reset(); for (const t of h.trazos) h.pinta(c, t) } onWidthChanged: requestPaint(); onHeightChanged: requestPaint() }
            Canvas { id: vivo; anchors.fill: parent; property var t: null; onPaint: { const c = getContext("2d"); c.reset(); if (t) h.pinta(c, t) } }
            MouseArea { anchors.fill: parent; preventStealing: true; cursorShape: Qt.CrossCursor
                onPressed: e => { vivo.t = { util: h.util, c: h.tinta, g: h.util === "borra" ? h.grueso * 6 : h.util === "marca" ? h.grueso * 4 : h.grueso, p: [[e.x, e.y]] }; vivo.requestPaint() }
                onPositionChanged: e => { if (!vivo.t) return; const u = vivo.t.p[vivo.t.p.length - 1]; if (Math.abs(u[0] - e.x) + Math.abs(u[1] - e.y) < 2) return; vivo.t.p.push([e.x, e.y]); vivo.requestPaint() }
                onReleased: { if (!vivo.t) return; h.trazos = h.trazos.concat([vivo.t]); h.fuera = []; vivo.t = null; lz.requestPaint(); vivo.requestPaint() } } }
        RowLayout { Layout.fillWidth: true; spacing: 10
            Segmentos { Layout.preferredWidth: 430; elegida: h.util; opciones: [{ id: "lapiz", dice: "Lápiz" }, { id: "marca", dice: "Resalta" }, { id: "linea", dice: "Línea" }, { id: "caja", dice: "Cuadro" }, { id: "ovalo", dice: "Óvalo" }, { id: "borra", dice: "Borra" }]; onToque: id => h.util = id }
            Row { spacing: 8; Repeater { model: h.tintas; Rectangle { required property string modelData; width: 26; height: 26; radius: 13; color: modelData; border.width: h.tinta === modelData ? 3 : 1; border.color: h.tinta === modelData ? "#ffffff" : "#59ffffff"; MouseArea { anchors.fill: parent; onClicked: h.tinta = parent.modelData } } } }
            Item { Layout.fillWidth: true } }
        RowLayout { Layout.fillWidth: true; spacing: 8; Letra { text: "Grosor"; font.pixelSize: 14 } Deslizador { Layout.preferredWidth: 130; dice: "Grosor"; valor: (h.grueso - 1) / 19; onSuelta: v => h.grueso = 1 + v * 19 } Letra { Layout.fillWidth: true; Layout.leftMargin: 6; text: h.nota; font.pixelSize: 14 } Boton { dice: "Deshacer"; enabled: h.trazos.length > 0; onToque: h.deshace() } Boton { dice: "Rehacer"; enabled: h.fuera.length > 0; onToque: h.rehace() } Boton { dice: "Limpiar"; enabled: h.trazos.length > 0; onToque: { h.fuera = []; h.trazos = []; lz.requestPaint() } } Boton { dice: "Guardar"; fuerte: true; enabled: h.trazos.length > 0; onToque: h.guarda() } } }
}
