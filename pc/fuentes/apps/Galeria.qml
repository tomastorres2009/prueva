import QtQuick
Ventana { id: app
    nombre: "Galería"; prefijo: "G"; buscador: ""; inicio: "fotos"; tapa: visor.abierto
    secciones: [ { id: "fotos", dice: "Fotos", glifo: "foto", tono: "#3f77a6", sub: "", busca: "" }, { id: "personas", dice: "Personas y lugares", glifo: "persona", tono: "#1f8a66", sub: "", busca: "" }, { id: "videos", dice: "Videos", glifo: "camara", tono: "#7a55c0", sub: "", busca: "" }, { id: "favoritos", dice: "Favoritos", glifo: "estrella", tono: "#c98414", sub: "", busca: "" },
        { id: "capturas", dice: "Capturas", glifo: "pantalla", tono: "#5b6070", sub: "", busca: "" }, { id: "celular", dice: "Del celular", glifo: "celular", tono: "#d9432f", sub: "", busca: "" } ]
    readonly property var ventana: app; property var todo: null; property string carpeta: ""; property string nota: ""; property int vuelta: 0; property var listas: ({})
    readonly property string py: "/usr/bin/python3 -I /usr/lib/onda/galeria.py "
    function cita(t) { return "'" + String(t).replace(/'/g, "'\\''") + "'" }
    function json(t, d) { try { return JSON.parse(t) } catch (e) { return d } }
    function url(r) { return r ? "file://" + r.split("/").map(encodeURIComponent).join("/") : "" }
    function reloj(s) { return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0") }
    function solo(que) { const l = todo || []; return que === "videos" ? l.filter(x => x.que === "video") : que === "favoritos" ? l.filter(x => x.gusta) : que === "capturas" ? l.filter(x => x.captura) : que === "celular" ? l.filter(x => x.celular) : l.filter(x => x.que === "foto") }
    function mira() { sis.corre(py + "lista", t => { const r = json(t, { fotos: [] }); carpeta = r.carpeta || ""; todo = r.fotos || []; if (espera.length) { const e = espera; espera = []; abre(e) } sis.sigue("minis", ["/usr/bin/python3", "-I", "/usr/lib/onda/galeria.py", "minis"]) }) }
    property bool ve_hay: false; function ve_mira() { sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/fotos_busca.py", "estado"], t => { const r = json(t, {}); ve_hay = r.hay === true; if (ve_hay && r.faltan > 0) sis.sigue("busca", ["/usr/bin/python3", "-I", "/usr/lib/onda/fotos_busca.py", "indexa"]) }) }
    property var espera: []
    // Una sola foto tuya: con las flechas se ven las demas de su carpeta.
    function abre(rutas) { if (todo === null) { espera = rutas; return } const c = r => r.slice(0, r.lastIndexOf("/")); if (rutas.length === 1) { const l = todo.filter(x => c(x.ruta) === c(rutas[0]) && x.que === "foto"), i = l.findIndex(x => x.ruta === rutas[0]); if (i >= 0) return visor.abre(l, i) } sis.corre(py + "archivos " + rutas.map(cita).join(" "), t => { const l = json(t, { fotos: [] }).fotos; if (l.length) visor.abre(l, 0); else nota = "No pude abrir ese archivo" }) }
    function gusta(f) { const si = !f.gusta; todo = (todo || []).map(x => x.ruta === f.ruta ? Object.assign({}, x, { gusta: si }) : x); sis.corre(py + "gusta " + cita(f.ruta) + (si ? " si" : " no")); return si }
    function ve(l, i) { if (l[i].que === "video") sis.abre(["xdg-open", l[i].ruta]); else visor.abre(l, i) }
    Connections { target: sis; function onLinea(id, t) { if (id !== "minis") return; const r = app.json(t, {}); if (r.ruta) { app.listas[r.ruta] = true; pinta.restart() } } }
    Timer { id: pinta; interval: 160; onTriggered: app.vuelta++ }
    Connections { target: puerta; function onPide(p) { if (app.pide_(p)) return; if (p && !app.secciones.some(s => s.id === p)) app.abre(p.split("\n")) } }
    property bool sali: false; onActiveChanged: if (!active) sali = true; else if (sali) { sali = false; mira() }
    signal buscaEsto(string q); property string porBuscar: ""; function pide_(p) { if (!p.startsWith("busca:")) return false; pagina = "fotos"; porBuscar = p.slice(6); buscaEsto(porBuscar); return true }
    Component.onCompleted: { mira(); ve_mira(); if (pide_(paginaInicial)) return; if (paginaInicial && !secciones.some(s => s.id === paginaInicial)) abre(paginaInicial.split("\n")) }
    Visor { id: visor; anchors.fill: parent; anchors.margins: 5; z: 20 }
}
