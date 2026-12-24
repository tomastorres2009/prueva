import QtQuick
Ventana { id: app
    nombre: "Tareas"; prefijo: "T"; lado: false; buscador: ""
    property var d: null; property var hist: ({ cpu: [], mem: [], gpu: [], red: [] });
    readonly property var py: ["/usr/bin/python3", "-I", "/usr/lib/onda/tareas.py"]
    function mide(b) { return b >= 1e9 ? (b / 1073741824).toLocaleString(Qt.locale(), "f", 1) + " GB" : Math.round(b / 1048576) + " MB" }
    function va(b) { return b >= 1e6 ? (b / 1e6).toLocaleString(Qt.locale(), "f", 1) + " MB/s" : Math.round(b / 1000) + " KB/s" }
    function suma(l, x) { const n = l.concat([x]); return n.slice(-40) }
    function llega(x) { hist = { cpu: suma(hist.cpu, x.cpu / 100), mem: suma(hist.mem, x.mem / x.memt), gpu: suma(hist.gpu, (x.gpu || 0) / 100), red: suma(hist.red, x.baja + x.sube) }; d = x }
    readonly property bool seVe: visibility !== 3 && visible; onSeVeChanged: mira()
    function mira() { if (seVe) sis.sigue("tareas", py.concat(["mira"])); else sis.para("tareas") }
    Component.onCompleted: mira()
    Connections { target: sis; function onLinea(id, t) { if (id !== "tareas") return; try { app.llega(JSON.parse(t)) } catch (e) { } } }
}
