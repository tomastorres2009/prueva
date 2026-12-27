import QtQuick
// Biblioteca de IA: modelos que corren dentro de esta PC. Todo lo que decide sale de ia.py; aca solo se muestra.
Ventana { id: app
    nombre: "Biblioteca de IA"; prefijo: "I"; buscador: ""; lado: false; acento: "#e2503a"; width: 1240; height: 748; minimumWidth: 700
    secciones: [{ id: "conversar", dice: "Conversar", glifo: "chat", tono: "#e2503a", sub: "", busca: "" }, { id: "todos", dice: "Todos los modelos", glifo: "lista", tono: "#5a4fc4", sub: "", busca: "" }]
    readonly property var py: ["/usr/bin/python3", "-I", "/usr/lib/onda/ia.py"]
    property var d: ({ pc: { grafica: "", gpu: 0, ram: 0, libre: 0, paraGpu: 0, paraRam: 0 }, modelos: [], recomendados: {}, usa: "", ocupa: 0, motor: { esta: false, peso: 0 } })
    property bool listo: false
    property string baja: ""; property var va: ({ paso: "", va: 0, mb: 0, de: 0 }); property string nota: ""; property string ocupa: ""     // ocupa: el modelo que se esta midiendo o borrando
    property string elegido: ""; property string busco: ""
    readonly property var tengo: d.modelos.filter(m => m.esta)
    function modelo(id) { return d.modelos.find(m => m.id === id) || null }
    function pon(t) { let r; try { r = JSON.parse(t) } catch (e) { return null } if (r.error) nota = r.error; else if (r.modelos) { d = r; listo = true; if (!modelo(elegido) || !modelo(elegido).esta) elegido = r.usa || (tengo.length ? tengo[0].id : "") } return r }
    function pide(a, cb) { nota = ""; sis.ejecuta(py.concat(a), t => { const r = pon(t); ocupa = ""; if (cb) cb(r) }) }
    function mira() { sis.ejecuta(py.concat(["lista"]), t => pon(t)) }
    function trae(id) { if (baja) { nota = "Espera a que termine la otra descarga"; return } nota = ""; va = { paso: "", va: 0, mb: 0, de: 0 }; baja = id; sis.sigue("baja", py.concat(["baja", id])) }
    function deja() { sis.para("baja"); baja = ""; nota = "Pausado. Si lo descargas otra vez, sigue donde iba"; mira() }
    function habla(id) { elegido = id; vaA("conversar") }
    function gb(b) { const g = b / 1e9; return g < 1 ? Math.round(b / 1e6) + " MB" : g.toFixed(1).replace(".", ",").replace(",0", "") + " GB" }
    readonly property string paso: { const p = va.paso, x = " " + va.mb + " de " + va.de + " MB"; return p === "motor" ? "Bajando el motor," + x : p === "arma" ? "Armando el motor" : p === "modelo" ? "Bajando," + x : p === "prueba" ? "Probándolo en tu PC" : "Preparando" }
    readonly property var veces: ({ completo: ["Entra completo en la gráfica", "#5ad1a0"], casi: ["Casi todo entra en la gráfica", "#5ad1a0"], procesador: ["Lo mueve el procesador", "#5ad1a0"], mitad: ["Usa la gráfica y parte de la memoria", "#ffb35c"], lento: ["Funciona, pero lento", "#ffb35c"], no: ["No para esta PC", "#ff8a7a"] })
    function porque(m) { const p = d.pc; return m.nombre + " necesita " + m.usa.toFixed(1).replace(".", ",") + " GB cargado. Tu PC puede darle " + (p.paraGpu ? p.paraGpu.toFixed(1).replace(".", ",") + " de la gráfica y " : "") + p.paraRam.toFixed(1).replace(".", ",") + " de la memoria, sin dejar al resto sin aire." }
    function opciones(m) { const l = [{ id: "habla", dice: "Conversar", glifo: "chat" }]; if (m.para.indexOf("conversar") >= 0 || m.suyo) l.push(d.usa === m.id ? { id: "noesparki", dice: "Dejar de usarlo en Esparki", glifo: "estrella" } : { id: "esparki", dice: "Usar en Esparki", glifo: "estrella" }); l.push({ id: "mide", dice: "Medir qué tan rápido va", glifo: "medidor" }, { id: "quita", dice: "Borrar, libera " + gb(m.peso), glifo: "papelera" }); return l }
    function hace(m, que) { if (que === "habla") habla(m.id); else if (que === "esparki") pide(["usa", m.id]); else if (que === "noesparki") pide(["usa", "-"]); else if (que === "mide") { ocupa = m.id; pide(["mide", m.id], () => mira()) } else if (que === "quita") { ocupa = m.id; pide(["quita", m.id]) } }
    // Una foto que llega de la captura («Preguntar») o de otra app: se abre con un modelo que las vea
    property string traigo: ""; property bool pendiente: false
    function trajo(p) { if (p.indexOf("foto:") !== 0) return; traigo = p.slice(5); if (listo) conFoto(); else pendiente = true }
    function conFoto() { pendiente = false; const m = tengo.filter(x => x.sabe.indexOf("Ve fotos") >= 0).sort((a, b) => (b.id === d.usa) - (a.id === d.usa) || b.nota - a.nota)[0]; if (m) { elegido = m.id; if (pagina === "conversar") pagina = ""; vaA("conversar") } else { vaA(""); nota = "Para preguntar por una imagen necesitas un modelo que vea fotos. Descarga uno, como Gemma 3, y vuelve a tocar Preguntar." } }
    onListoChanged: if (listo && pendiente) conFoto()
    Component.onCompleted: { mira(); trajo(paginaInicial) }
    onActiveChanged: if (active && listo && !baja) mira()
    Connections { target: puerta; function onPide(p) { app.trajo(p) } }
    Connections { target: sis
        function onLinea(id, t) { if (id !== "baja" || t[0] !== "{") return; const r = app.pon(t); if (r && r.paso) app.va = Object.assign({ va: 0, mb: 0, de: 0 }, r) }
        function onTermino(id, c) { if (id !== "baja") return; const m = app.modelo(app.baja); app.baja = ""; if (c) app.mira(); else if (m) { app.elegido = m.id; if (!app.active) sis.dile("org.onda.Isla", "/org/onda/Isla", "Alerta", [JSON.stringify({ tipo: "bien", titulo: m.nombre + " ya está en tu PC", texto: "Puedes conversar con él sin internet" })]) } } }
    onClosing: { if (baja) sis.para("baja"); sis.para("charla") }
}
