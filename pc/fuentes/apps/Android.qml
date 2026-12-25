import QtQuick
// Android: las apps del celular en la PC, cada una en su ventana.
Ventana { id: app
    nombre: "Android"; prefijo: "W"; lado: false; buscador: ""; width: 900; height: 620
    property var d: null; property string paso: ""; property string error: ""; property string codigo: ""
    readonly property var py: ["/usr/bin/python3", "-I", "/usr/lib/onda/android.py"]
    function manda(a, dice, cb) { error = ""; paso = dice; sis.ejecuta(py.concat(a), t => { let r = {}; try { r = JSON.parse(t.trim().split("\n").pop()) } catch (e) { r = { error: "Android no contestó" } } paso = ""; if (r.error) error = r.error; if (cb) cb(r); lee() }) }
    function lee() { sis.ejecuta(py.concat(["estado"]), t => { try { d = JSON.parse(t) } catch (e) { } }) }
    function raiz(a, dice) { error = ""; paso = dice; sis.sigue("raiz", ["pkexec", "/usr/lib/onda/android_raiz.py"].concat(a)) }
    function pone(f) { manda(["instala", f], "Instalando la app") }
    Component.onCompleted: { lee(); if (paginaInicial.endsWith(".apk")) pone(paginaInicial) }
    Connections { target: puerta; function onPide(p) { if (p.endsWith(".apk")) app.pone(p) } }
    Connections { target: sis
        function onLinea(id, t) { if (id !== "raiz") return; if (t.startsWith("fase: ")) app.paso = t.slice(6); else if (t.startsWith("error: ")) app.error = t.slice(7); else if (/^listo: \d+$/.test(t)) app.codigo = t.slice(7) }
        function onTermino(id, c) { if (id !== "raiz") return; app.paso = ""; if (c === 126 || c === 127) app.error = "Sin la clave no se puede cambiar"; app.lee() } }
    Timer { interval: 4000; repeat: true; running: app.visible && app.paso === "" && !!app.d && !app.d.listo; onTriggered: app.lee() }
}
