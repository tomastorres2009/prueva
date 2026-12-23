import QtQuick
Ventana { id: app
    nombre: "Internet"; prefijo: "N"; buscador: ""; lado: false; acento: "#e2503a"; secciones: []
    width: 1120; height: 640
    readonly property var motor: ["/usr/bin/python3", "-I", "/usr/lib/onda/internet.py"]
    property var red: ({ interfaz: "", wifi: null, cable: false, zona: { puesta: false, equipos: 0, nombre: "", clave: "", puede: false } })
    property var gasto: ({ mes: null, tope: 0, ultima: null })
    property var baja: []; property var sube: []            // un minuto de trafico
    property var medida: ({}); property bool midiendo: false
    property var pasos: []; property string fin: ""; property bool arreglando: false
    property var codigo: null; property bool cambiando: false; property string nota: ""
    function leeGasto() { sis.sigue("gasto", motor.concat(["gasto"])) }
    function mide() { if (midiendo) return; medida = {}; midiendo = true; nota = ""; sis.sigue("mide", motor.concat(["mide"])) }
    function arregla() { if (arreglando) return; pasos = []; fin = ""; arreglando = true; sis.sigue("arregla", motor.concat(["arregla"])) }
    function zona(si) { cambiando = true; nota = ""; sis.sigue("zona", motor.concat(["zona", si ? "si" : "no"])) }
    function tam(b) { const u = ["B", "KB", "MB", "GB", "TB"]; let i = 0; while (b >= 1000 && i < 4) { b /= 1000; i++ } return (i && b < 100 ? b.toFixed(1).replace(".", ",").replace(",0", "") : Math.round(b)) + " " + u[i] }
    // Mientras la ventana no se ve, no se mide nada.
    readonly property bool seVe: visibility !== Window.Minimized && visible
    onSeVeChanged: seVe ? sis.sigue("vivo", motor.concat(["vivo"])) : sis.para("vivo")
    Component.onCompleted: { sis.sigue("vivo", motor.concat(["vivo"])); leeGasto() }
    onClosing: ["vivo", "mide", "arregla"].forEach(x => sis.para(x))
    Timer { interval: 60000; repeat: true; running: app.active; onTriggered: app.leeGasto() }
    Connections { target: sis
        function onLinea(id, t) { let d; try { d = JSON.parse(t) } catch (e) { return }
            if (id === "vivo") { if (d.interfaz !== undefined) app.red = d; else { app.baja = app.baja.concat([d.baja]).slice(-60); app.sube = app.sube.concat([d.sube]).slice(-60) } }
            else if (id === "gasto") app.gasto = d
            else if (id === "mide") { if (d.error) app.nota = d.error; else app.medida = Object.assign({}, app.medida, d) }
            else if (id === "arregla") { if (d.fin) app.fin = d.fin; else app.pasos = app.pasos.concat([d]) }
            else if (id === "zona") app.nota = d.error || d.aviso || app.nota
            else if (id === "qr") { if (d.error) app.nota = d.error; else app.codigo = d } }
        function onTermino(id, c) { if (id === "mide") { app.midiendo = false; app.leeGasto() } else if (id === "arregla") app.arreglando = false; else if (id === "zona") app.cambiando = false; else if (id === "llama" && c) app.nota = "Ese nombre o esa clave no sirven" } }
}
