import QtQuick
// Habla con ajusta.py: trae como esta algo del sistema, lo cambia y guarda lo que quedo de verdad (no lo que se pidio).
QtObject { id: p
    property string que; property var d: JSON.parse(sis.sabido("pide." + que) || "null");      // al volver a entrar sale lo ultimo que se supo, no lo de fabrica
     property string error: ""; property bool yendo: false; property bool solo: true      // solo: lee al abrir la pagina
    signal hecho(var r)
    readonly property string clave: "pide-" + que + Math.random().toString(36).slice(2, 8)
    property var fin: null
    // Lo que va en «dato» entra por la entrada del programa: una clave en la orden quedaria a la vista.
    property var cola: null      // lo tocado mientras algo va en camino espera su turno: no se pierde
    function manda(a, dato, listo) { if (yendo) { if (a && a.length) cola = [a, dato, listo]; return } yendo = true; error = ""; fin = listo || null; sis.entrega(clave, ["/usr/bin/python3", "-I", "/usr/lib/onda/ajusta.py", que].concat(a || []), dato ? dato + "\n" : "") }
    property var oye: Connections { target: sis
        function onLinea(id, t) { if (id !== p.clave) return; let r; try { r = JSON.parse(t) } catch (e) { return } if (r.error) p.error = r.error; else { p.d = r; sis.anota("pide." + que, JSON.stringify(r)); p.hecho(r) } }
        function onTermino(id, c) { if (id !== p.clave) return; p.yendo = false; if (c && !p.error) p.error = "No se pudo cambiar"; if (p.fin) { const f = p.fin; p.fin = null; f(!p.error) } if (p.cola && !p.yendo) { const q = p.cola; p.cola = null; p.manda(q[0], q[1], q[2]) } } }
    Component.onCompleted: if (solo) manda([])
}
