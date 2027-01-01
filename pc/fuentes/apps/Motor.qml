import QtQuick
// Maneja instala.py: pone, quita y actualiza programas contando como va. Uno a la vez.
QtObject { id: m
    property string cual: ""; property string paso: ""; property real va: 0; property string baja: ""; property string error: ""; property string abre: ""; property bool reinicia: false
    readonly property bool anda: cual !== ""; readonly property string clave: "motor-" + Math.random().toString(36).slice(2, 9)
    signal listo(string cual, bool bien)
    function corre(id, args, raiz) { if (anda) return; cual = id; paso = raiz ? "Esperando tu clave" : "Preparando"; va = -1; baja = ""; error = ""; abre = ""; sis.sigue(clave, (raiz ? ["pkexec", "/usr/lib/onda/instala.py"] : ["/usr/bin/python3", "-I", "/usr/lib/onda/instala.py"]).concat(args)) }
    property var oye: Connections { target: sis
        function onLinea(id, t) { if (id !== m.clave || t[0] !== "{") return; let r; try { r = JSON.parse(t) } catch (e) { return } if (r.error) m.error = r.error; else if (r.fin) { m.abre = r.abre || ""; m.reinicia = !!r.reinicia } else if (r.paso) { m.paso = r.paso; m.va = r.va === 0 && r.paso === "Preparando" ? -1 : r.va; m.baja = r.baja || "" } }
        function onTermino(id, c) { if (id !== m.clave) return; const q = m.cual; if (c && !m.error) m.error = c === 126 || c === 127 ? "Faltó autorizarlo con tu clave" : "No se pudo"; m.cual = ""; m.listo(q, c === 0) } }
}
