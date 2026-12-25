import QtQuick
import QtMultimedia
// Musica: suena lo tuyo, con su letra. Sigue sonando mientras la ventana este abierta o minimizada.
Ventana { id: app
    nombre: "Música"; prefijo: "M"; lado: false; buscador: ""
    property var temas: null; property string carpeta: ""; property var fila: []; property int cual: -1; property var ondas: []; property var letra: ({ ritmo: false, l: [] })
    readonly property var tema: cual >= 0 && cual < fila.length ? fila[cual] : null
    property bool mezcla: String(sis.lee("ondarc", "Musica", "mezcla", false)) === "true"; property int repite: Number(sis.lee("ondarc", "Musica", "repite", 0))   // 0 no, 1 todo, 2 esta
    property real volumen: Number(sis.lee("ondarc", "Musica", "volumen", 1)); property real tope: 0; property string nota: ""
    readonly property bool suena: disco.playbackState === MediaPlayer.PlayingState; readonly property real dura: disco.duration > 0 ? disco.duration / 1000 : tema ? tema.dura : 0; readonly property real va: disco.position / 1000
    readonly property string py: "/usr/bin/python3 -I /usr/lib/onda/musica.py "
    // Las rutas las pone la persona: se citan para que el shell no lea nada de adentro.
    function cita(t) { return "'" + String(t).replace(/'/g, "'\\''") + "'" }
    function json(t, d) { try { return JSON.parse(t) } catch (e) { return d } }
    function url(r) { return r ? "file://" + r.split("/").map(encodeURIComponent).join("/") : "" }
    function reloj(s) { s = Math.max(0, Math.round(s)); const h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60; return (h ? h + ":" + String(m).padStart(2, "0") : m) + ":" + String(s % 60).padStart(2, "0") }
    function mira() { sis.corre(py + "lista", t => { const r = json(t, { temas: [] }); carpeta = r.carpeta || ""; temas = r.temas || []; if (ansia) { ansia = false; if (!suena && !espera.length) alterna() } if (espera.length) { const e = espera; espera = []; abre(e) } }) }
    property var espera: []
    property bool ansia: false   // pidieron musica antes de que cargara la lista
    // Una sola cancion de tu musica: despues siguen las demas.
    function abre(rutas) { if (temas === null) { espera = rutas; return } const i = rutas.length === 1 ? temas.findIndex(x => x.ruta === rutas[0]) : -1; if (i >= 0) return toca(temas, i); sis.corre(py + "archivos " + rutas.map(cita).join(" "), t => { const l = json(t, { temas: [] }).temas; if (l.length) toca(l, 0); else nota = "No pude abrir ese archivo" }) }
    function toca(l, i) { fila = l; va_a(i, true) }
    function va_a(i, ya) { cual = i; ondas = []; letra = { ritmo: false, l: [] }; nota = ""; if (!tema) { disco.stop(); return cuenta() }
        const r = tema.ruta; disco.source = url(r); if (ya) disco.play()
        sis.corre(py + "ondas " + cita(r), t => { if (tema && tema.ruta === r) ondas = json(t, []) }); sis.corre(py + "letra " + cita(r), t => { if (tema && tema.ruta === r) letra = json(t, { ritmo: false, l: [] }) }); cuenta() }
    property var pasado: []
    function sigue(sola) {
        if (!fila.length) return
        if (sola && repite === 2) { disco.position = 0; return disco.play() }
        pasado = pasado.concat([cual]).slice(-60)
        if (mezcla && fila.length > 1) { let n; const hace = pasado.slice(-Math.min(fila.length - 1, 30)); const l = fila.map((x, i) => i).filter(i => hace.indexOf(i) < 0); n = l.length ? l[Math.floor(Math.random() * l.length)] : (cual + 1) % fila.length; return va_a(n, true) }
        if (cual + 1 < fila.length) va_a(cual + 1, true); else if (repite === 1 || !sola) va_a(0, true); else { disco.pause(); disco.position = 0 } }
    function antes() { if (va > 4 || !fila.length) { disco.position = 0; return mpris.ponLugar(0, true) } const p = pasado.slice(); let n = mezcla && p.length ? p.pop() : cual - 1; pasado = p; va_a(n < 0 ? fila.length - 1 : n, true) }
    function alterna() { if (suena) disco.pause(); else if (tema) disco.play(); else if (temas && temas.length) toca(temas, mezcla ? Math.floor(Math.random() * temas.length) : 0) }
    function salta(s) { disco.position = Math.max(0, Math.min(dura - 0.2, s)) * 1000; mpris.ponLugar(s, true) }
    function gusta(t) { const si = !t.gusta, m = x => x.ruta === t.ruta ? Object.assign({}, x, { gusta: si }) : x; if (temas) temas = temas.map(m); fila = fila.map(m); sis.corre(py + "gusta " + cita(t.ruta) + (si ? " si" : " no")) }
    function cuenta() { mpris.pon(tema ? Object.assign({}, tema, { estado: suena ? "Playing" : "Paused", volumen: volumen, dura: dura }) : { estado: "Stopped" }) }
    onVolumenChanged: { guardaV.restart(); cuenta() } Timer { id: guardaV; interval: 600; onTriggered: sis.pon("ondarc", "Musica", "volumen", app.volumen) }
    onSuenaChanged: cuenta(); onMezclaChanged: sis.pon("ondarc", "Musica", "mezcla", mezcla); onRepiteChanged: sis.pon("ondarc", "Musica", "repite", repite)
    MediaPlayer { id: disco; audioOutput: AudioOutput { volume: apaga.baja * app.volumen * app.volumen }   // al cuadrado: el oido no escucha en linea recta
        onMediaStatusChanged: if (mediaStatus === MediaPlayer.EndOfMedia) app.sigue(true)
        onDurationChanged: app.cuenta(); onPositionChanged: mpris.ponLugar(disco.position / 1000, false)
        onErrorOccurred: (e, t) => { app.nota = "No pude tocar «" + (app.tema ? app.tema.titulo : "") + "»"; if (app.fila.length > 1 && ++app.fallos < 4) brinca.restart() } onPlaybackStateChanged: if (disco.playbackState === MediaPlayer.PlayingState) app.fallos = 0 }
    property int fallos: 0; Timer { id: brinca; interval: 1400; onTriggered: app.sigue(false) }
    // Apagar en: los ultimos 12 segundos baja de a poco.
    property int minutos: 0; property real hasta: 0; property int quedan: 0
    onMinutosChanged: { hasta = minutos ? Date.now() + minutos * 60000 : 0; quedan = minutos * 60; apaga.baja = 1 }
    Timer { id: apaga; property real baja: 1; interval: 500; repeat: true; running: app.minutos > 0; onTriggered: { const q = (app.hasta - Date.now()) / 1000; app.quedan = Math.max(0, Math.ceil(q)); baja = Math.max(0, Math.min(1, q / 12)); if (q <= 0) { disco.pause(); app.minutos = 0 } } }
    Connections { target: mpris; function onOrden(q, v) {
        if (q === "sigue") app.sigue(false); else if (q === "antes") app.antes(); else if (q === "alterna") app.alterna(); else if (q === "toca") { if (app.temas === null) app.ansia = true; else if (!app.suena) app.alterna() } else if (q === "pausa") disco.pause(); else if (q === "lugar") app.salta(v)
        else if (q === "volumen") app.volumen = Math.max(0, Math.min(1, v)); else if (q === "muestra") { app.show(); app.raise(); app.requestActivate() } else if (q === "cierra") app.close() } }
    Connections { target: puerta; function onPide(p) { if (p) app.abre(p.split("\n")) } }
    Shortcut { sequence: "Space"; onActivated: app.alterna() } Shortcut { sequence: "Ctrl+Right"; onActivated: app.sigue(false) } Shortcut { sequence: "Ctrl+Left"; onActivated: app.antes() } Shortcut { sequence: "Ctrl+Up"; onActivated: app.volumen = Math.min(1, app.volumen + .08) } Shortcut { sequence: "Ctrl+Down"; onActivated: app.volumen = Math.max(0, app.volumen - .08) }
    onActiveChanged: if (active && temas !== null) mira()
    Component.onCompleted: { mira(); if (paginaInicial) abre(paginaInicial.split("\n")) }
}
