import QtQuick
import QtQuick.Dialogs
// Editor de video: partes en fila, cada una con su recorte, su texto y su volumen. Se arma al final en un archivo nuevo.
Ventana { id: app
    nombre: "Video"; prefijo: "V"; lado: false; buscador: ""; width: 1080; height: 720
    property var l: []; property int cual: -1; property var musica: ({ ruta: "", volumen: 0.5 }); property string forma: "ancho"; property int calidad: 1080; property bool paso: true; property string nota: ""; property bool mal: false; property real va: -1; property string hecho: ""; property bool trae: false
    readonly property var py: ["/usr/bin/python3", "-I", "/usr/lib/onda/video.py"]; readonly property var p: l[cual] || null; readonly property real total: l.reduce((s, x) => s + x.a - x.de, 0) - (paso ? 0.5 * Math.max(0, l.length - 1) : 0)
    function reloj(s) { s = Math.max(0, s); return Math.floor(s / 60) + ":" + String(Math.floor(s % 60)).padStart(2, "0") }
    function suma(r) { if (!r.length) return; trae = true; nota = ""; sis.ejecuta(py.concat(["mira"], r), t => { trae = false; let x = {}; try { x = JSON.parse(t) } catch (e) { x = { error: "No pude abrirlo" } } if (x.error) { nota = x.error; mal = true; return } const n = l.length; l = l.concat(x.l.map(f => ({ ruta: f.ruta, nombre: f.nombre, dura: f.foto ? 30 : f.dura, foto: f.foto, tira: f.tira ? sis.direccion(f.tira) : "", de: 0, a: f.dura, volumen: 1, texto: "", donde: "abajo" }))); cual = n; hecho = "" }) }
    function cambia(x) { if (!p) return; const n = l.slice(); n[cual] = Object.assign({}, n[cual], x); l = n; hecho = "" }
    function mueve(d) { const j = cual + d; if (j < 0 || j >= l.length) return; const n = l.slice(), t = n[cual]; n[cual] = n[j]; n[j] = t; l = n; cual = j; hecho = "" }
    function quita() { const n = l.filter((x, i) => i !== cual); const c = Math.min(cual, n.length - 1); cual = -1; l = n; cual = c; hecho = "" }
    function parte(t) { if (!p || p.foto || t - p.de < 0.3 || p.a - t < 0.3) return; const n = l.slice(); n.splice(cual, 1, Object.assign({}, p, { a: t }), Object.assign({}, p, { de: t, texto: "" })); l = n; hecho = "" }
    function arma() { va = 0; nota = ""; hecho = ""; sis.entrega("arma", py.concat(["arma"]), JSON.stringify({ partes: l.map(x => ({ ruta: x.ruta, de: x.de, a: x.a, volumen: x.volumen, texto: x.texto, donde: x.donde })), musica: musica, forma: forma, calidad: calidad, paso: paso ? 1 : 0 })) }
    Connections { target: sis; function onLinea(id, t) { if (id !== "arma") return; let r = {}; try { r = JSON.parse(t) } catch (e) { return } if (r.va !== undefined) app.va = r.va; if (r.error) { app.nota = r.error; app.mal = true } if (r.listo) { app.hecho = r.listo; app.mal = false; app.nota = "Listo, quedó en Videos, Editados" } } function onTermino(id, c) { if (id === "arma") app.va = -1 } }
    FileDialog { id: elige; title: "Elegir videos o fotos"; fileMode: FileDialog.OpenFiles; nameFilters: ["Videos y fotos (*.mp4 *.mkv *.webm *.mov *.avi *.m4v *.jpg *.jpeg *.png *.webp)"]; onAccepted: app.suma(selectedFiles.map(u => sis.ruta(u))) } function busca() { elige.open() }
    FileDialog { id: eligeM; title: "Elegir música"; nameFilters: ["Música (*.mp3 *.m4a *.ogg *.opus *.flac *.wav)"]; onAccepted: app.musica = { ruta: sis.ruta(selectedFile), volumen: app.musica.volumen } } function buscaMusica() { eligeM.open() }
    function abre(t) { if (t) suma(t.split("\n").map(x => x.startsWith("file://") ? decodeURIComponent(x.slice(7)) : x).filter(x => x)) }
    Component.onCompleted: abre(paginaInicial); Connections { target: puerta; function onPide(p) { app.abre(p) } } onClosing: sis.para("arma")
}
