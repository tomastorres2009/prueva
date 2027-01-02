import QtQuick
Modulo { id: app; letra: "B"
    property var pc: null
    property var andan: ({})            // tareas en curso: id -> texto
    property string nota: ""
    function mira() { sis.corre("/usr/lib/onda/equipo.sh", t => { try { app.pc = JSON.parse(t) } catch (e) { app.nota = "No pude revisar la PC" } }) }
    function tiene(id) { return app.pc !== null && app.pc.apps.indexOf(id) >= 0 }
    function marca(id, t) { const a = Object.assign({}, andan); if (t) a[id] = t; else delete a[id]; andan = a }
    // De a una: las demas esperan su turno
    property var cola: []; readonly property alias motor: mo
    Motor { id: mo; onListo: (q, bien) => { app.marca(q, ""); if (!bien) app.nota = error; else if (q.startsWith("oficial:") && abre) sis.ejecuta(["/usr/bin/python3", "/usr/lib/onda/anclar.py", "poner", "barra", abre]); app.mira(); app.sigue() } onPasoChanged: if (cual) app.marca(cual, paso) }
    function sigue() { if (mo.anda || !cola.length) return; const id = cola[0]; cola = cola.slice(1); marca(id, "Preparando"); if (id.startsWith("oficial:")) mo.corre(id, ["oficial", id.slice(8)], true); else mo.corre(id, ["flatpak", id], false) }
    function instala(id) { if (andan[id]) return; nota = ""; marca(id, "En espera"); cola = cola.concat([id]); sigue() }
    function cambia(que) { if (andan[que]) return; nota = ""; marca(que, "Esperando tu clave…"); sis.sigue("ca:" + que, ["pkexec", "/usr/lib/onda/cambia.sh", que]) }
    property string apoyo: String(sis.lee("ondarc", "Apoyo", "enlace", ""))      // el enlace de donaciones va en /etc/xdg/ondarc; sin el, la fila no sale
    property bool codigoYa: false   // «codigo»: Mi equipo con el QR ya abierto
    function pedido(p) { if (p === "codigo") codigoYa = true }
    Component.onCompleted: mira()
    Connections { target: sis
        function onLinea(id, t) { if (!id.startsWith("ca:")) return; const m = /^(fase|listo|error): (.*)$/.exec(t); if (!m) return; if (m[1] === "fase") app.marca(id.slice(3), m[2]); else app.nota = m[2] }
        function onTermino(id, c) { const k = id.slice(3); if (id.startsWith("ca:")) { app.marca(k, ""); if (c && !app.nota) app.nota = "No cambié nada" } app.mira() } }
}
