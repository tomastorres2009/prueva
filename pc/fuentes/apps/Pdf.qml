import QtQuick
import QtQuick.Dialogs
// Firmar y llenar un PDF. Lo que se pone encima vive en medidas de 0 a 1 de la pagina, asi se guarda donde se ve.
Ventana { id: app
    nombre: "Firmar PDF"; prefijo: "F"; lado: false; buscador: ""; width: 1040; height: 720
    property string ruta: ""; property var d: null; property int pag: 0; property string foto: ""; property var cosas: []; property var campos: ({}); property int elegida: -1; property string nota: ""; property bool mal: false; property bool anda: false; property var firma: null; property string hecho: ""
    readonly property var py: ["/usr/bin/python3", "-I", "/usr/lib/onda/pdf.py"]
    function abre(r) { if (!r) return; ruta = r.replace(/^file:\/\//, ""); if (r.startsWith("file://")) ruta = decodeURIComponent(ruta); d = null; cosas = []; campos = {}; pag = 0; foto = ""; hecho = ""; elegida = -1; dile("", false); sis.ejecuta(py.concat(["mira", ruta]), t => { const x = lee(t); if (x.error) dile(x.error, true); else { d = x; firma = x.firma; dibuja() } }) }
    function lee(t) { try { return JSON.parse(t) } catch (e) { return { error: "No me respondió" } } } function dile(t, m) { nota = t; mal = m }
    function dibuja() { const n = pag; sis.ejecuta(py.concat(["pagina", ruta, String(n), "1400"]), t => { const x = lee(t); if (x.n === pag) foto = x.error ? "" : sis.direccion(x.foto) }) }
    onPagChanged: { elegida = -1; if (d) dibuja() }
    function pon(que) { const p = d.paginas[pag], r = p.an / p.al; const m = { firma: [0.3, firma ? 0.3 * r * firma.al / firma.an : 0.1], texto: [0.35, 0.024], fecha: [0.2, 0.024], visto: [0.035, 0.035 * r] }[que]; cosas = cosas.concat([{ pag: pag, que: que, x: 0.5 - m[0] / 2, y: 0.45, an: m[0], al: m[1], t: que === "fecha" ? Qt.formatDate(new Date(), "dd/MM/yyyy") : "" }]); elegida = cosas.length - 1; hecho = "" }
    function cambia(i, x) { const l = cosas.slice(); l[i] = Object.assign({}, l[i], x); cosas = l; hecho = "" } function quita(i) { elegida = -1; cosas = cosas.filter((x, k) => k !== i) }
    function guarda() { anda = true; dile("", false); sis.entrega("pdf", py.concat(["guarda", ruta]), JSON.stringify({ cosas: cosas.filter(c => c.que === "firma" || c.que === "visto" || c.t.trim()), campos: campos })) }
    function ponFirma(tr, tinta) { sis.entrega("firma", py.concat(["firma"]), JSON.stringify({ trazos: tr, tinta: tinta })) } signal firmada()
    Connections { target: sis; function onLinea(id, t) { if (id !== "pdf" && id !== "firma") return; const x = app.lee(t); if (x.error) app.dile(x.error, true); else if (id === "pdf") { app.hecho = x.ruta; app.dile("Listo: " + x.ruta.split("/").pop(), false) } else { app.firma = x.firma; app.firmada() } } function onTermino(id, c) { if (id === "pdf") app.anda = false } }
    FileDialog { id: elige; title: "Elegir un PDF"; nameFilters: ["PDF (*.pdf)"]; onAccepted: app.abre(selectedFile.toString()) } function busca() { elige.open() }
    Component.onCompleted: abre(paginaInicial); Connections { target: puerta; function onPide(p) { app.abre(p) } }
    Shortcut { sequence: "Delete"; enabled: app.elegida >= 0; onActivated: app.quita(app.elegida) }
}
