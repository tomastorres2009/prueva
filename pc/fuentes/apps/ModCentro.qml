import QtQuick
Modulo { id: app; letra: "K"
    property var d: null; property string nota: ""; property bool sopla: false
    function json(t, x) { try { return JSON.parse(t) } catch (e) { return x } }
    function manda(a, listo) { sis.ejecuta(["pkexec", "/usr/lib/onda/notebook.py"].concat(a), (t, c) => { const r = json(t, {}); nota = r.error || (c > 1 ? "No se pudo cambiar" : ""); if (listo) listo(!nota) }) }
    function miles(n) { return Number(n).toLocaleString(Qt.locale("es_CO"), "f", 0) }
    Connections { target: sis; function onLinea(id, t) { if (id === "centro") { const r = app.json(t, null); if (r && r.cpu) app.d = r } } }
    onNotaChanged: borra.restart(); Timer { id: borra; interval: 6000; onTriggered: app.nota = "" }
    // Solo mide mientras se ve: medir tambien gasta.
    onSeVeChanged: mira(); function mira() { if (seVe) sis.sigue("centro", ["/usr/bin/python3", "-I", "/usr/lib/onda/notebook.py", "sigue"]); else sis.para("centro") }
    Component.onCompleted: sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/notebook.py", "mira"], t => { const r = json(t, null); if (r && r.cpu) d = r })
}
