import QtQuick
import QtQuick.Layouts
// Los codigos que pide Onda para cambiar la contraseña. Se entra con una contraseña propia, distinta a la de la PC.
Ventana { id: app
    nombre: "Códigos"; prefijo: "K"; lado: false; buscador: ""; width: 560; height: 640; minimumWidth: 460
    property var e: ({ si: false, fase: "", falta: 0, olvido: null }); property string clave: ""; property string error: ""; property bool ocupada: false; property bool lista: false
    readonly property bool dentro: clave !== "" && e.si; property var luego: null
    function manda(q, d, listo) { if (ocupada) return; ocupada = true; luego = listo; sis.entrega("codigos", ["/usr/bin/python3", "-I", "/usr/lib/onda/codigos.py", q], JSON.stringify(d || {})) }
    Connections { target: sis
        function onLinea(id, t) { if (id !== "codigos") return; let r; try { r = JSON.parse(t) } catch (x) { return } app.lista = true; app.ocupada = false; app.error = r.error || ""; const f = app.luego; app.luego = null; if (!r.error) app.e = r; if (f) f(r) }
        function onTermino(id, c) { if (id === "codigos") app.ocupada = false } }
    function mira() { if (dentro) manda("abre", { clave: clave }, r => { if (r.error) clave = "" }); else manda("estado") }
    Component.onCompleted: mira()
    Timer { interval: 1000; repeat: true; running: app.visible && app.e.falta > 0; onTriggered: { const n = Object.assign({}, app.e); n.falta = Math.max(0, n.falta - 1); app.e = n; if (n.falta === 0) app.mira() } }
    Timer { interval: 4000; repeat: true; running: app.visible && app.dentro && !app.ocupada; onTriggered: app.mira() }
    // Sola se vuelve a cerrar: al rato, o al dejar la ventana
    Timer { interval: app.active ? 300000 : 30000; running: app.dentro; onTriggered: app.clave = "" }
    function rato(s) { return s >= 5400 ? "en " + Math.round(s / 3600) + " horas" : s >= 90 ? "en " + Math.ceil(s / 60) + " minutos" : s > 0 ? "en " + s + " segundos" : "ya" }
    function reloj(s) { return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0") }
    secciones: []
}
