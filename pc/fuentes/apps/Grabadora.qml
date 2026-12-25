import QtQuick
import QtMultimedia
Ventana { id: app
    nombre: "Grabadora"; prefijo: "R"; lado: false; buscador: ""; width: 900; height: 620
    property var l: null; property string cual: ""; property string error: ""; property bool graba: false; property bool cierra: false; property double desde: 0; property real van: 0; property var niveles: []; property string de: "micro"
    property string escribe: ""; property var renglones: []; property real avance: 0       // la que se esta pasando a texto
    readonly property var esta: (l || []).find(x => x.id === cual) || null; readonly property var texto: escribe && escribe === cual ? renglones : esta ? esta.texto : null
    readonly property real va: disco.position / 1000; readonly property bool suena: disco.playbackState === MediaPlayer.PlayingState
    readonly property var py: ["/usr/bin/python3", "-I", "/usr/lib/onda/grabadora.py"]
    function manda(a, cb) { sis.ejecuta(py.concat(a), t => { let r = {}; try { r = JSON.parse(t) } catch (e) { r = { error: "No pude hacerlo" } } error = r.error || ""; if (cb) cb(r) }) }
    function trae(id) { manda(["lista"], r => { if (r.l) { l = r.l; if (id) cual = id; else if (!esta) cual = l.length ? l[0].id : "" } }) }
    function empieza() { disco.stop(); error = ""; niveles = []; van = 0; desde = Date.now(); graba = true; sis.sigue("graba", py.concat(["graba", de])) }
    function para() { if (graba) sis.para("graba") }
    function aTexto() { if (escribe || !esta) return; renglones = []; avance = 0; error = ""; escribe = cual; sis.sigue("escribe", py.concat(["texto", cual])) }
    function reloj(s) { s = Math.max(0, Math.floor(s)); const h = Math.floor(s / 3600); return (h ? h + ":" + String(Math.floor(s / 60) % 60).padStart(2, "0") : Math.floor(s / 60)) + ":" + String(s % 60).padStart(2, "0") }
    Connections { target: sis
        function onLinea(id, t) { if (id === "graba") { if (t[0] !== "{") { niveles = niveles.concat([Number(t)]).slice(-120); return } const r = JSON.parse(t); if (r.error) error = r.error; else trae(r.listo) }
            else if (id === "escribe" && t[0] === "{") { const r = JSON.parse(t); if (r.error) error = r.error; else if (r.t) { renglones = renglones.concat([r]); avance = r.va } } }
        function onTermino(id, c) { if (id === "graba") { graba = false; if (cierra) app.close(); else trae() } else if (id === "escribe") { if (c && !error) error = "No pude pasarla a texto"; escribe = ""; trae() } } }
    onClosing: e => { if (graba) { e.accepted = false; cierra = true; para() } }
    onCualChanged: { disco.stop(); disco.source = esta ? sis.direccion(esta.ruta) : "" }
    Timer { interval: 200; repeat: true; running: app.graba; onTriggered: app.van = (Date.now() - app.desde) / 1000 }
    MediaPlayer { id: disco; audioOutput: AudioOutput { } } property alias disco: disco
    Component.onCompleted: { trae(); if (paginaInicial === "graba") empieza() }
    Connections { target: puerta; function onPide(p) { if (p === "graba" && !app.graba) app.empieza() } }
}
