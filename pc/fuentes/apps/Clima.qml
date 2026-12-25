import QtQuick
import QtQuick.Window
import QtQuick.Layouts
Ventana { id: app
    nombre: "Clima"; prefijo: "U"; lado: false; buscador: ""; width: 900; height: Math.min(700, Screen.desktopAvailableHeight - 60)
    property var d: null; property bool sin: false; property string error: ""; property var hallados: null
    function manda(a, cb) { sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/clima.py"].concat(a), t => { let r = {}; try { r = JSON.parse(t) } catch (e) { r = { error: "No pude mirar el cielo" } } error = r.error || ""; if (cb) cb(r) }) }
    function trae(ya) { manda(ya ? ["trae", "ya"] : ["trae"], r => { sin = !!r.sin; if (r.ahora) d = r }) }
    function busca(t) { if (t) manda(["busca", t], r => { if (r.l) hallados = r.l }) }
    function pon(x) { manda(["pon", String(x.la), String(x.lo), x.n], r => { if (r.ahora) { d = r; sin = false; hallados = null } }) }
    function que(c) { return c === 0 ? "Despejado" : c <= 2 ? "Algo de nubes" : c === 3 ? "Nublado" : c <= 48 ? "Neblina" : c <= 57 ? "Llovizna" : c <= 67 || c >= 80 && c <= 82 ? "Lluvia" : c <= 77 || c <= 86 ? "Nieve" : "Tormenta" }
    readonly property bool h24: String(sis.lee("ondarc", "Hora", "h24", false)) === "true"
    function hora(t, corta) { const h = Number(t.slice(11, 13)), m = t.slice(14, 16); return h24 ? h + ":" + m : (h + 11) % 12 + 1 + (corta ? "" : ":" + m) + (h < 12 ? " a. m." : " p. m.") }
    Component.onCompleted: trae(); Timer { interval: 900000; repeat: true; running: app.visible; onTriggered: app.trae() }
}
