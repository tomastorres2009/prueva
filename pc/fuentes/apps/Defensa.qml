import QtQuick
Ventana {
    id: app
    nombre: "Defensa"; prefijo: "D"; buscador: ""; altoFila: 45; acento: "#2fa57c"
    property var estado: ({ motor: false, firmas: 0, bajando: true, vivo: false, vigilando: false, usb: false, cuarentena: 0, sin: true })
    property bool muro: false
    // El analisis vive aca para que siga andando aunque se cambie de pagina.
    property var analisis: ({ fase: "", hechos: 0, total: 0, archivo: "", amenazas: [], segundos: 0 })
    readonly property bool analizando: ["motor", "contando", "mirando"].indexOf(analisis.fase) >= 0
    readonly property int nivel: estado.sin ? 0 : pendientes.length ? 2 : !estado.motor || !estado.vigilando || !muro ? 1 : 0
    readonly property var pendientes: analisis.amenazas.filter(a => !a.aparte)
    function pide(met, args, listo) { sis.pide("org.onda.Defensa", "/org/onda/Defensa", met, args || [], listo) }
    function refresca() { pide("Estado", [], (t, e) => { if (t) app.estado = JSON.parse(t) }); muro = /^ENABLED=yes/m.test(sis.archivo("/etc/ufw/ufw.conf")) }
    function analiza(que) { analisis = { fase: "contando", hechos: 0, total: 0, archivo: "", amenazas: [], segundos: 0 }; sis.sigue("analisis", ["/usr/bin/python3", "-I", "/usr/lib/onda/analiza.py"].concat(que)) }
    function frena() { sis.para("analisis"); analisis = Object.assign({}, analisis, { fase: "parado" }) }
    function cuando(s) { if (!s) return "Todavía no"; const d = new Date(s * 1000), h = new Date(); return d.toDateString() === h.toDateString() ? "Hoy, " + d.toLocaleString(Qt.locale(), "h:mm ap") : d.toLocaleString(Qt.locale(), "d 'de' MMMM, h:mm ap") }
    function apartaTodo() { pendientes.forEach(a => pide("Aparta", [a.ruta, a.virus], t => { const l = app.analisis.amenazas.map(x => x.ruta === a.ruta ? Object.assign({}, x, { aparte: t === "true", fallo: t !== "true" }) : x); app.analisis = Object.assign({}, app.analisis, { amenazas: l }); app.refresca() })) }
    // «analiza-rapido» o «analiza-descargas»: asi lo pide Esparki.
    function pedido(p) { const m = /^analiza-(rapido|descargas)$/.exec(p); if (m) { pagina = "antivirus"; analiza([m[1] === "rapido" ? "rapido" : sis.casa() + "/Descargas"]) } }
    Connections { target: puerta; function onPide(p) { app.pedido(p) } }
    Component.onCompleted: { pedido(paginaInicial); refresca(); sis.escucha("org.onda.Defensa", "/org/onda/Defensa", "Aviso") }
    Timer { interval: 5000; running: app.active; repeat: true; onTriggered: app.refresca() }
    Connections { target: sis
        function onAviso() { app.refresca() }
        function onLinea(id, t) { if (id !== "analisis") return; let d; try { d = JSON.parse(t) } catch (e) { return }
            const a = Object.assign({}, app.analisis)
            if (d.fase === "amenaza") a.amenazas = a.amenazas.concat([{ ruta: d.ruta, virus: d.virus, aparte: false }]); else Object.assign(a, d.fase === "listo" ? { fase: "listo", hechos: d.hechos, segundos: d.segundos, omitidos: d.omitidos, hora: Date.now() / 1000 } : d)
            app.analisis = a }
        function onTermino(id, c) { if (id === "analisis" && app.analizando) app.analisis = Object.assign({}, app.analisis, { fase: "error" }) } }
    secciones: [
        { id: "antivirus", dice: "Antivirus", glifo: "virus", tono: "#1f8a66", sub: "Analizar y vigilar", busca: "" },
        { id: "cuarentena", dice: "Cuarentena", glifo: "caja", tono: "#c9661a", sub: "Lo que se bloqueó", busca: "" },
        { id: "red", dice: "Cortafuegos", glifo: "fuego", tono: "#d9432f", sub: "Quién puede entrar", busca: "" },
        { id: "apps", dice: "Apps y navegador", glifo: "globo", tono: "#2f73c4", sub: "Permisos y descargas", busca: "" },
        { id: "equipo", dice: "Seguridad del equipo", glifo: "equipo", tono: "#6b45a8", sub: "Arranque, disco, clave", busca: "" },
        { id: "historial", dice: "Historial", glifo: "reloj", tono: "#6c6a7c", sub: "Todo lo que pasó", busca: "" },
        { id: "motores", dice: "Protección de pago", glifo: "estrella", tono: "#c98414", sub: "Opciones y para quién", busca: "" }
    ]
}
