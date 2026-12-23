import QtQuick
Ventana { id: app
    nombre: "Compartir"; prefijo: "C"; buscador: ""; lado: false; acento: "#e2503a"; secciones: []
    width: 1120; height: 620
    readonly property var motor: ["/usr/bin/python3", "-I", "/usr/lib/onda/compartir.py"]
    property var cerca: ({ wifi: [], bt: [], cable: [], celular: false, ip: "", bluetooth: false })
    property var elegidos: []          // rutas que esperan
    property var cola: []              // lo que se manda o llega ahora
    property var enlace: null; property string nota: ""; property bool enviando: false
    function mira() { sis.corre("/usr/bin/python3 -I /usr/lib/onda/compartir.py equipos", t => { try { app.cerca = JSON.parse(t) } catch (e) {} }) }
    function ruta(u) { return decodeURIComponent(String(u).replace(/^file:\/\//, "")) }
    function suma(v) { const n = v.filter(r => r.startsWith("/") && elegidos.indexOf(r) < 0); if (!n.length) return; elegidos = elegidos.concat(n); if (!enviando) cola = []; nota = ""; if (enlace) abreQr() }
    function manda(como, id) { if (!elegidos.length) { nota = "Primero elige qué enviar"; return } if (enviando) return; nota = ""; enviando = true; cola = []; sis.sigue("envio", motor.concat([como, id], elegidos)) }
    function abreQr() { nota = ""; cola = []; sis.sigue("qr", motor.concat(["qr"], elegidos)) }
    function cierraQr() { sis.para("qr"); enlace = null }
    function tam(b) { const u = ["B", "KB", "MB", "GB"]; let i = 0; while (b >= 1000 && i < 3) { b /= 1000; i++ } return (i && b < 100 ? b.toFixed(1).replace(".", ",").replace(",0", "") : Math.round(b)) + " " + u[i] }
    Component.onCompleted: { mira(); if (paginaInicial) suma(paginaInicial.split("\n").map(ruta)) }
    onClosing: cierraQr()
    Timer { interval: 6000; repeat: true; running: app.active; onTriggered: app.mira() }
    Connections { target: puerta; function onPide(p) { if (p) app.suma(p.split("\n").map(app.ruta)) } }
    Connections { target: sis
        function onLinea(id, t) { if (id !== "envio" && id !== "qr") return; let d; try { d = JSON.parse(t) } catch (e) { return }
            if (d.archivos) app.cola = d.archivos.map(a => ({ nombre: a.nombre, total: a.total, hecho: 0, fase: "espera", texto: "", desde: 0 }))
            if (d.enlace) app.enlace = d
            else if (d.fase === "apagado") app.enlace = null
            else if (d.n === undefined && d.fase === "error") app.nota = d.texto
            else if (d.n !== undefined) { const c = app.cola.slice(); while (c.length <= d.n) c.push({ nombre: "", total: 0, hecho: 0, fase: "espera", desde: 0 })
                c[d.n] = Object.assign({}, c[d.n], { texto: "" }, d, { desde: c[d.n].desde || Date.now() }); app.cola = c
                if (d.fase === "listo" && (d.llega || !app.active)) sis.dile("org.onda.Isla", "/org/onda/Isla", "Alerta", [JSON.stringify({ tipo: d.llega ? "descarga" : "bien", titulo: d.llega ? "Llegó un archivo" : "Archivo enviado", texto: d.nombre })]) } }
        function onTermino(id, c) { if (id === "envio") { app.enviando = false; if (!c && !app.nota && app.cola.every(x => x.fase === "listo")) app.elegidos = [] } else if (id === "qr") app.enlace = null } }
}
