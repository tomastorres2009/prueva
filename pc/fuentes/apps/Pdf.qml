import QtQuick
// Leer, imprimir, firmar y llenar PDF. Lo que se pone encima al firmar vive en medidas de 0 a 1 de la pagina, asi se guarda donde se ve.
Ventana { id: app
    nombre: "PDF"; prefijo: "F"; lado: false; buscador: ""; pestanas: true; width: 1040; height: 760; readonly property var ventana: app
    property bool firmar: false; hojaFija: firmar ? "FInicio.qml" : "FLeer.qml"
    // --- Leer: una pestaña por PDF, y cada uno se abre donde iba ---
    property ListModel docs: ListModel { dynamicRoles: true } property int cual: -1; property var hojaLeer: null; readonly property var doc: { docs.count; return cual >= 0 && cual < docs.count ? docs.get(cual) : null } property int llave: 0
    property var iba: { try { return JSON.parse(sis.lee("ondarc", "Pdf", "paginas", "{}")) } catch (e) { return ({}) } }
    function corto(r) { return r ? r.slice(r.lastIndexOf("/") + 1) : "" }
    function limpia(r) { return r.startsWith("file://") ? sis.ruta(r) : r }
    function ve(r) { if (!r) return; firmar = false; for (let i = 0; i < docs.count; i++) if (docs.get(i).ruta === r) { cual = i; return } docs.append({ k: ++llave, ruta: r, pag: iba[r] || 0 }); cual = docs.count - 1 }
    function voy(r, n) { const o = Object.assign({}, iba); delete o[r]; if (n > 0) o[r] = n; const l = Object.keys(o); while (l.length > 60) delete o[l.shift()]; iba = o; anotaIba.restart() }
    Timer { id: anotaIba; interval: 1200; onTriggered: sis.pon("ondarc", "Pdf", "paginas", JSON.stringify(app.iba)) } onClosing: sis.pon("ondarc", "Pdf", "paginas", JSON.stringify(app.iba))
    function cierra(i) { const era = cual; docs.remove(i); cual = docs.count ? Math.max(0, Math.min(docs.count - 1, era > i ? era - 1 : era)) : -1 }
    function pide_(p) { if (!p) return; const l = p.split("\n"), q = ["firma", "imprime"].indexOf(l[l.length - 1]) >= 0 ? l.pop() : ""; for (const r of l) ve(limpia(r)); if (q === "firma") aFirmar(); else if (q === "imprime") pideImprimir() }
    function aFirmar() { if (!doc) return; const r = doc.ruta; firmar = true; if (r !== ruta || !d) abre(r) } signal pideImprimir()
    Shortcut { sequences: ["Ctrl+W", "Ctrl+F4"]; onActivated: if (app.firmar) app.firmar = false; else if (app.docs.count) app.cierra(app.cual); else app.close() } Shortcut { sequences: [StandardKey.Open]; onActivated: app.busca() } Shortcut { enabled: app.docs.count > 1 && !app.firmar; sequence: "Ctrl+Tab"; onActivated: app.cual = (app.cual + 1) % app.docs.count }
    cabeza: Component { Item {
        Row { visible: app.firmar; spacing: 10; Botoncito { glifo: "atras"; dice: "Volver a leer"; onToque: app.firmar = false; anchors.verticalCenter: parent.verticalCenter } Letra { text: "Firmar y llenar"; font.pixelSize: 26; font.weight: Font.DemiBold; anchors.verticalCenter: parent.verticalCenter } }
        ListView { id: li; visible: !app.firmar; height: 36; width: Math.min(contentWidth, parent.width - 232); orientation: ListView.Horizontal; spacing: 8; clip: true; model: app.docs; boundsBehavior: Flickable.StopAtBounds; currentIndex: app.cual; highlightMoveDuration: 180; cacheBuffer: 6000; onWidthChanged: positionViewAtIndex(currentIndex, ListView.Contain); onCurrentIndexChanged: positionViewAtIndex(currentIndex, ListView.Contain)
            delegate: Rectangle { id: p; required property int index; required property var model; readonly property bool es: index === app.cual; width: Math.min(250, tx.implicitWidth + 58); height: 36; radius: 12; color: es ? "#59ffffff" : z.containsMouse ? "#33ffffff" : "#1fffffff"; border.width: 1; border.color: es ? "#99ffffff" : "#40ffffff"; Behavior on color { ColorAnimation { duration: 130 } }
                Accessible.role: Accessible.PageTab; Accessible.name: tx.text; Accessible.onPressAction: app.cual = index
                Letra { id: tx; x: 16; width: Math.min(implicitWidth, 192); text: app.corto(p.model.ruta).replace(/\.pdf$/i, ""); anchors.verticalCenter: parent.verticalCenter; font.pixelSize: 14 }
                MouseArea { id: z; anchors.fill: parent; hoverEnabled: true; acceptedButtons: Qt.LeftButton | Qt.MiddleButton; onClicked: m => m.button === Qt.MiddleButton ? app.cierra(p.index) : app.cual = p.index }
                Rectangle { anchors { right: parent.right; rightMargin: 7; verticalCenter: parent.verticalCenter } width: 24; height: 24; radius: 12; color: x.containsMouse ? "#40ffffff" : "transparent"; Accessible.role: Accessible.Button; Accessible.name: "Cerrar " + tx.text; Accessible.onPressAction: app.cierra(p.index); Glifo { anchors.centerIn: parent; nombre: "x"; tam: 12; grosor: 2.6 } MouseArea { id: x; anchors.fill: parent; hoverEnabled: true; onClicked: app.cierra(p.index) } } } }
        Botoncito { visible: !app.firmar && app.docs.count > 0; x: li.width + 8; anchors.verticalCenter: li.verticalCenter; glifo: "mas"; dice: "Abrir otro"; onToque: app.busca() }
        Row { visible: !app.firmar && !!app.doc; anchors { right: parent.right; rightMargin: 4; verticalCenter: li.verticalCenter } spacing: 8
            Botoncito { glifo: "lista"; dice: "Páginas e índice"; onToque: app.hojaLeer.lado = !app.hojaLeer.lado } Botoncito { glifo: "lupa"; dice: "Buscar en el PDF"; onToque: app.hojaLeer.buscar() } Botoncito { glifo: "impresora"; dice: "Imprimir"; onToque: app.pideImprimir() } Botoncito { glifo: "lapiz"; dice: "Firmar y llenar"; onToque: app.aFirmar() } Botoncito { id: mas; glifo: "puntos"; dice: "Más"; onToque: app.hojaLeer.menu(mas) } } } }
    // --- Firmar y llenar ---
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
    Selector { id: elige; title: "Elegir un PDF"; nameFilters: ["PDF (*.pdf)"]; onAccepted: if (app.firmar) app.abre(selectedFile.toString()); else app.ve(sis.ruta(selectedFile)) } function busca() { elige.open() }
    property bool yaListo: false; onHojaLeerChanged: if (hojaLeer && !yaListo) { yaListo = true; pide_(paginaInicial) } Connections { target: puerta; function onPide(p) { app.show(); app.pide_(p) } }
    Shortcut { sequence: "Delete"; enabled: app.elegida >= 0; onActivated: app.quita(app.elegida) }
}
