import QtQuick
import QtMultimedia
Ventana { id: app
    nombre: "Cámara"; prefijo: "Y"; lado: false; buscador: ""; width: 940; height: 660
    property string modo: "foto"; property string error: ""; property int cuenta: 0; property int espera: 0; property var qr: null; property string ultima: ""; property bool espejo: true
    readonly property bool graba: rec.recorderState === MediaRecorder.RecordingState; property alias camara: cam; property alias sesion: ses; readonly property var camaras: disp.videoInputs; readonly property bool hay: camaras.length > 0
    MediaDevices { id: disp }
    CaptureSession { id: ses; camera: Camera { id: cam; active: app.hay && app.visible && app.visibility !== 3; cameraDevice: disp.defaultVideoInput; onErrorOccurred: (e, t) => app.error = "La cámara no respondió. Puede que otra app la esté usando" }
        audioInput: app.modo === "video" ? micro : null
        imageCapture: ImageCapture { id: foto; onImageSaved: (i, r) => { if (app.modo === "hoja") app.hojas = app.hojas.concat([r]); else app.ultima = r; app.guardo() } onErrorOccurred: (i, e, t) => app.error = "No pude guardar la foto" }
        recorder: MediaRecorder { id: rec; quality: MediaRecorder.HighQuality; onRecorderStateChanged: if (recorderState === MediaRecorder.StoppedState && String(actualLocation)) { app.ultima = sis.ruta(actualLocation); app.guardo() } onErrorOccurred: (e, t) => app.error = "No pude grabar el video" } }
    AudioInput { id: micro } property alias grabador: rec; signal guardo()
    property string fotos: ""; property string videos: ""
    function nombre2() { return Qt.formatDateTime(new Date(), "yyyy-MM-dd HH.mm.ss") }
    function dispara() { if (!hay) return; if (modo === "video") { if (graba) rec.stop(); else { error = ""; rec.outputLocation = sis.direccion(videos + "/Video " + nombre2() + ".mp4"); rec.record() } return } if (cuenta) { reloj.stop(); cuenta = 0; return } if (espera) { cuenta = espera; reloj.start() } else toma() }
    property var hojas: []; property bool arma: false; property int nHoja: 0
    function guardaHojas() { arma = true; error = "Enderezando y limpiando"; sis.ejecuta(["sh", "-c", "echo \"$(xdg-user-dir DOCUMENTS)/Escaneos/Escaneo $(date '+%Y-%m-%d %H.%M.%S').pdf\""], d => sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/fotos_ia.py", "escanea", d.trim()].concat(hojas), t => { arma = false; let r = {}; try { r = JSON.parse(t) } catch (e) { } if (!r.ruta) { error = r.error || "No pude armar el PDF"; return } hojas = []; ultima = r.ruta; error = r.vio ? "Quedó en Documentos, Escaneos" : "Quedó en Documentos, Escaneos. No vi bien los bordes de alguna hoja" })) }
    function toma() { error = ""; if (modo === "hoja") { foto.captureToFile(sis.lugarDePaso("onda-hoja-" + (++nHoja) + ".jpg")); return } foto.captureToFile(fotos + "/Foto " + nombre2() + ".jpg") }
    Timer { id: reloj; interval: 1000; repeat: true; onTriggered: { app.cuenta--; if (!app.cuenta) { stop(); app.toma() } } }
    Component.onCompleted: sis.corre("d=$(xdg-user-dir PICTURES)/Cámara; v=$(xdg-user-dir VIDEOS)/Cámara; mkdir -p \"$d\" \"$v\"; echo \"$d\"; echo \"$v\"", t => { const l = t.trim().split("\n"); fotos = l[0]; videos = l[1]; if (paginaInicial === "qr" || paginaInicial === "hoja") modo = paginaInicial })
    Connections { target: puerta; function onPide(p) { if (p === "qr" || p === "hoja") app.modo = p } }
    onModoChanged: { qr = null; error = "" }
    onClosing: if (graba) rec.stop()
}
