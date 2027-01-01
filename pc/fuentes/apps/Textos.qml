import QtQuick
// Textos: el bloc de notas de Onda. Varias pestañas, y lo que se queda sin guardar sigue ahi al volver a abrirla.
Ventana { id: app
    readonly property var ventana: app
    nombre: "Textos"; prefijo: "X"; lado: false; buscador: ""; pestanas: true; hojaFija: "TextosHoja.qml"; width: 980; height: 690
    property ListModel docs: ListModel { dynamicRoles: true } property int cual: -1; property var hoja: null; property int van: 0; property string nota: ""; property bool mal: false; property bool listo: false
    readonly property var py: ["/usr/bin/python3", "-I", "/usr/lib/onda/textos.py"]; readonly property var d: { docs.count; van; return cual >= 0 && cual < docs.count ? docs.get(cual) : null }
    property int letra: Number(sis.lee("ondarc", "Textos", "letra", 15)); property bool ajusta: String(sis.lee("ondarc", "Textos", "ajusta", true)) === "true"; property bool numeros: String(sis.lee("ondarc", "Textos", "numeros", false)) === "true"
    function guardaGusto(k, v) { app[k] = v; sis.pon("ondarc", "Textos", k, v) }
    function dile(t, m) { nota = t; mal = !!m; if (t) callate.restart() } Timer { id: callate; interval: 7000; onTriggered: app.nota = "" }
    function lee(t) { try { return JSON.parse(t) } catch (e) { return { error: "No me respondió" } } }
    function corto(r) { return r ? r.slice(r.lastIndexOf("/") + 1) : "" } function titulo(x) { return x ? corto(x.ruta) || (x.primera ? x.primera.slice(0, 24) : "Sin título") : "" }
    property int llave: 0
    function pone(x) { docs.append({ k: ++llave, ruta: x.ruta || "", cod: x.cod || "utf-8", fin: x.fin || "lf", mod: String(x.mod || 0), escribe: x.escribe !== false, cambiado: !!x.suelto, inicial: x.t || "", pos: x.pos || 0, primera: "", movido: !!x.movido }); cual = docs.count - 1 }
    function nuevo() { pone({}) }
    function vacio(i) { const x = docs.get(i); return x && !x.ruta && !x.cambiado && hoja && !hoja.texto(i) }
    function abre(l) { l = l.filter(r => r); if (!l.length) return; const ya = []; const faltan = l.filter(r => { for (let i = 0; i < docs.count; i++) if (docs.get(i).ruta === r) { ya.push(i); return false } return true }); if (ya.length) cual = ya[0]; if (!faltan.length) return
        sis.ejecuta(py.concat(["abre"], faltan), t => { const r = lee(t); if (r.error) return dile(r.error, true); const sobra = docs.count === 1 && vacio(0); let bien = 0
            for (const x of r.l) { if (x.error && x.falta) { pone({ ruta: x.ruta }); docs.setProperty(docs.count - 1, "cambiado", true); bien++; dile("«" + corto(x.ruta) + "» es nuevo: se crea al guardar") } else if (x.error) dile("«" + corto(x.ruta) + "»: " + x.error, true); else { pone(x); bien++ } }
            if (sobra && bien) { docs.remove(0); cual = docs.count - 1 } anota() }) }
    // Guardar. «luego» corre solo si de verdad quedo en el disco.
    property var luego: ({})
    function guarda(i, f, encima) { const x = docs.get(i); if (!x) return; if (!x.ruta || !x.escribe && !encima) return guardaComo(i, f); const t = hoja.texto(i); luego[x.k] = { f: f, t: t, ruta: x.ruta }; sis.entrega("tx-" + x.k, py.concat(["guarda", x.ruta, x.cod, x.fin, encima ? "0" : x.mod]), t) }
    property var pideRuta: null
    function guardaComo(i, f) { const x = docs.get(i); pideRuta = { k: x.k, f: f }; como.nombre = corto(x.ruta) || (x.primera ? x.primera.replace(/[\/\\:*?"<>|]/g, "").trim().slice(0, 40) : "") || "Sin título.txt"; if (como.nombre.indexOf(".") < 0) como.nombre += ".txt"; como.carpeta = x.ruta ? x.ruta.slice(0, x.ruta.lastIndexOf("/")) : ""; como.open() }
    function indice(k) { for (let i = 0; i < docs.count; i++) if (docs.get(i).k === k) return i; return -1 }
    Selector { id: como; title: "Guardar como"; modo: "guardar"; nameFilters: ["Texto (*.txt)", "Todos los archivos (*)"]; defaultSuffix: "txt"
        onAccepted: { const i = app.indice(app.pideRuta.k), r = sis.ruta(selectedFile); if (i < 0 || !r) return; app.docs.setProperty(i, "ruta", r); app.docs.setProperty(i, "mod", "0"); app.docs.setProperty(i, "escribe", true); app.van++; app.guarda(i, app.pideRuta.f) } }
    Selector { id: elige; title: "Abrir un texto"; varios: true; nameFilters: ["Textos (*.txt *.md *.log *.ini *.conf *.cfg *.json *.csv *.xml *.html *.css *.js *.ts *.py *.sh *.sql *.yml *.yaml *.c *.cpp *.h *.java)"]; onAccepted: app.abre(selectedFiles.map(f => sis.ruta(f))) } function busca() { elige.open() }
    Connections { target: sis
        function onLinea(id, t) { if (id.slice(0, 3) !== "tx-" || id === "tx-anota") return; const k = Number(id.slice(3)), i = app.indice(k), l = app.luego[k], r = app.lee(t); if (!l || i < 0) return; delete app.luego[k]
            if (r.choque) return app.hoja.pregunta("«" + app.corto(l.ruta) + "» cambió en el disco", "Otro programa lo guardó después de que lo abriste", [{ id: "", dice: "Cancelar" }, { id: "lee", dice: "Abrir lo nuevo" }, { id: "si", dice: "Guardar lo mío", fuerte: true }], q => { if (q === "si") app.guarda(i, l.f, true); else if (q === "lee") app.recarga(i) })
            if (r.error) return app.dile(r.error, true)
            app.docs.setProperty(i, "mod", String(r.mod)); app.docs.setProperty(i, "cod", r.cod); app.docs.setProperty(i, "movido", false); if (app.hoja.texto(i) === l.t) app.docs.setProperty(i, "cambiado", false); app.van++; app.dile("Guardado"); app.anota(); if (l.f) l.f() } }
    function recarga(i) { const r = docs.get(i).ruta; sis.ejecuta(py.concat(["abre", r]), t => { const x = (lee(t).l || [{ error: "No pude abrirlo" }])[0]; if (x.error) return dile(x.error, true); hoja.ponTexto(i, x.t); for (const k of ["cod", "fin", "escribe"]) docs.setProperty(i, k, x[k]); docs.setProperty(i, "mod", String(x.mod)); docs.setProperty(i, "cambiado", false); docs.setProperty(i, "movido", false); van++; anota() }) }
    function saca(i) { const era = cual; docs.remove(i); if (!docs.count) { anota(); cerrando = true; close(); return } cual = Math.max(0, Math.min(docs.count - 1, era > i ? era - 1 : era)); van++; anota() }
    function cierra(i) { const x = docs.get(i); if (!x) return; if (!x.cambiado || !hoja.texto(i) && !x.ruta) return saca(i); cual = i; const k = x.k
        hoja.pregunta("¿Guardar «" + titulo(x) + "»?", "Si no, lo que escribiste se pierde", [{ id: "", dice: "Cancelar" }, { id: "no", dice: "No guardar" }, { id: "si", dice: "Guardar", fuerte: true }], q => { const j = indice(k); if (q === "si") guarda(j, () => saca(indice(k))); else if (q === "no") saca(j) }) }
    // La sesion: que hay abierto, y el texto de lo que aun no esta en su archivo
    function anota() { if (!listo || !hoja) return; const l = []; for (let i = 0; i < docs.count; i++) { const x = docs.get(i); if (vacio(i)) continue; const o = { ruta: x.ruta, cod: x.cod, fin: x.fin, mod: Number(x.mod), escribe: x.escribe, pos: hoja.cursor(i) }; if (x.cambiado || !x.ruta) o.t = hoja.texto(i); l.push(o) } sis.entrega("tx-anota", py.concat(["anota"]), JSON.stringify({ l: l, cual: cual })) }
    function primera(i, t) { const p = (t.slice(0, 200).split("\n").find(s => s.trim()) || "").trim(); if (p !== docs.get(i).primera) { docs.setProperty(i, "primera", p); van++ } }
    function toca(i, t) { const x = docs.get(i); if (!x) return; if (!x.cambiado) { docs.setProperty(i, "cambiado", true); van++ } if (!x.ruta) primera(i, t); espera.restart() }
    Timer { id: espera; interval: 2000; onTriggered: app.anota() }
    property bool cerrando: false; onClosing: if (!cerrando) anota()
    onCualChanged: if (listo) espera.restart()
    onHojaChanged: if (hoja && !listo) sis.ejecuta(py.concat(["queda"]), t => { const r = lee(t); for (const x of r.l || []) pone(x); if (docs.count) cual = Math.min(docs.count - 1, r.cual || 0); listo = true; if (paginaInicial) pide_(paginaInicial); if (!docs.count && !paginaInicial) nuevo() })
    function pide_(p) { if (p === "nuevo") nuevo(); else if (p) abre(p.split("\n")) }
    Connections { target: puerta; function onPide(p) { app.show(); app.pide_(p) } }
    Shortcut { sequences: [StandardKey.New, "Ctrl+T"]; onActivated: app.nuevo() } Shortcut { sequences: [StandardKey.Open]; onActivated: app.busca() } Shortcut { sequences: [StandardKey.Save]; onActivated: app.guarda(app.cual) } Shortcut { sequence: "Ctrl+Shift+S"; onActivated: app.guardaComo(app.cual) }
    Shortcut { sequences: ["Ctrl+W", "Ctrl+F4"]; onActivated: app.cierra(app.cual) } Shortcut { sequence: "Ctrl+Tab"; onActivated: app.cual = (app.cual + 1) % app.docs.count } Shortcut { sequence: "Ctrl+Shift+Tab"; onActivated: app.cual = (app.cual + app.docs.count - 1) % app.docs.count }
    Shortcut { sequences: [StandardKey.ZoomIn, "Ctrl++", "Ctrl+="]; onActivated: app.guardaGusto("letra", Math.min(40, app.letra + 1)) } Shortcut { sequences: [StandardKey.ZoomOut]; onActivated: app.guardaGusto("letra", Math.max(9, app.letra - 1)) } Shortcut { sequence: "Ctrl+0"; onActivated: app.guardaGusto("letra", 15) }
    cabeza: Component { Item {
        ListView { id: li; height: 36; width: Math.min(contentWidth, parent.width - 190); orientation: ListView.Horizontal; spacing: 8; clip: true; model: app.docs; boundsBehavior: Flickable.StopAtBounds; currentIndex: app.cual; highlightMoveDuration: 180; cacheBuffer: 6000; onWidthChanged: positionViewAtIndex(currentIndex, ListView.Contain); onCurrentIndexChanged: positionViewAtIndex(currentIndex, ListView.Contain)
            delegate: Rectangle { id: p; required property int index; required property var model; readonly property bool es: index === app.cual; width: Math.min(220, tx.implicitWidth + 70); height: 36; radius: 12; color: es ? "#59ffffff" : z.containsMouse ? "#33ffffff" : "#1fffffff"; border.width: 1; border.color: es ? "#99ffffff" : "#40ffffff"; Behavior on color { ColorAnimation { duration: 130 } }
                Accessible.role: Accessible.PageTab; Accessible.name: tx.text; Accessible.onPressAction: app.cual = index
                Rectangle { x: 14; width: 8; height: 8; radius: 4; anchors.verticalCenter: parent.verticalCenter; color: p.model.cambiado ? app.acento : "#59ffffff" }
                Letra { id: tx; x: 31; width: Math.min(implicitWidth, 150); text: { app.van; return app.titulo(p.model) } anchors.verticalCenter: parent.verticalCenter; font.pixelSize: 14 }
                MouseArea { id: z; anchors.fill: parent; hoverEnabled: true; acceptedButtons: Qt.LeftButton | Qt.MiddleButton; onClicked: m => m.button === Qt.MiddleButton ? app.cierra(p.index) : app.cual = p.index }
                Rectangle { anchors { right: parent.right; rightMargin: 7; verticalCenter: parent.verticalCenter } width: 24; height: 24; radius: 12; color: x.containsMouse ? "#40ffffff" : "transparent"; Accessible.role: Accessible.Button; Accessible.name: "Cerrar " + tx.text; Accessible.onPressAction: app.cierra(p.index); Glifo { anchors.centerIn: parent; nombre: "x"; tam: 12; grosor: 2.6 } MouseArea { id: x; anchors.fill: parent; hoverEnabled: true; onClicked: app.cierra(p.index) } } } }
        Botoncito { x: li.width + 8; anchors.verticalCenter: li.verticalCenter; glifo: "mas"; dice: "Texto nuevo"; onToque: app.nuevo() }
        Row { anchors { right: parent.right; rightMargin: 4; verticalCenter: li.verticalCenter } spacing: 8
            Botoncito { glifo: "carpeta"; dice: "Abrir"; onToque: app.busca() } Botoncito { glifo: "lupa"; dice: "Buscar en el texto"; onToque: app.hoja.buscar(false) }
            Botoncito { id: mas; glifo: "puntos"; dice: "Más"; onToque: app.hoja.menu(mas) } } } }
}
