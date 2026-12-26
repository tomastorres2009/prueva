import QtQuick
Ventana {
    id: app
    nombre: "Bienvenida"; prefijo: "B"; buscador: ""; altoFila: 45; acento: "#8a5bc0"
    width: 1120; height: 660
    property var pc: null
    property var andan: ({})            // tareas en curso: id -> texto
    property string nota: ""
    function mira() { sis.corre("/usr/lib/onda/equipo.sh", t => { try { app.pc = JSON.parse(t) } catch (e) { app.nota = "No pude revisar la PC" } }) }
    function tiene(id) { return app.pc !== null && app.pc.apps.indexOf(id) >= 0 }
    function marca(id, t) { const a = Object.assign({}, andan); if (t) a[id] = t; else delete a[id]; andan = a }
    function instala(id) { if (andan[id]) return; nota = ""; marca(id, "Instalando…"); sis.sigue("fp:" + id, ["flatpak", "install", "--noninteractive", "-y", "flathub", id]) }
    function cambia(que) { if (andan[que]) return; nota = ""; marca(que, "Esperando tu clave…"); sis.sigue("ca:" + que, ["pkexec", "/usr/lib/onda/cambia.sh", que]) }
    property bool codigoYa: false   // «codigo»: Mi equipo con el QR ya abierto
    function pedido(p) { if (p === "codigo") { codigoYa = true; pagina = "equipo" } }
    Connections { target: puerta; function onPide(p) { app.pedido(p) } }
    Component.onCompleted: { mira(); pedido(paginaInicial) }
    Connections { target: sis
        function onLinea(id, t) { if (!id.startsWith("ca:")) return; const m = /^(fase|listo|error): (.*)$/.exec(t); if (!m) return; if (m[1] === "fase") app.marca(id.slice(3), m[2]); else app.nota = m[2] }
        function onTermino(id, c) { const k = id.slice(3); if (id.startsWith("fp:")) { app.marca(k, ""); if (c) app.nota = "No se pudo instalar. Revisa el internet" } else if (id.startsWith("ca:")) { app.marca(k, ""); if (c && !app.nota) app.nota = "No cambié nada" } app.mira() } }
    secciones: [
        { id: "equipo", dice: "Mi equipo", glifo: "equipo", tono: "#2370a0", sub: "Qué anda y qué falta", busca: "" },
        { id: "juegos", dice: "Juegos", glifo: "juego", tono: "#8a2850", sub: "Steam, Heroic, Proton", busca: "" },
        { id: "corre", dice: "¿Corre en Onda?", glifo: "lupa", tono: "#c98414", sub: "Averigua antes de instalar", busca: "" },
        { id: "apps", dice: "Apps", glifo: "apps", tono: "#2f73c4", sub: "Las más pedidas", busca: "" },
        { id: "vienes", dice: "¿Vienes de Windows?", glifo: "bajar", tono: "#2370a0", sub: "Dónde quedó cada cosa", busca: "" },
        { id: "programar", dice: "Programar", glifo: "codigo", tono: "#1f8a66", sub: "Proyectos listos para empezar", busca: "" },
        { id: "nucleo", dice: "Drivers y núcleo", glifo: "rayo", tono: "#c98414", sub: "Gráfica al día", busca: "" },
        { id: "limpieza", dice: "Limpieza", glifo: "hoja", tono: "#1f8a66", sub: "Quita lo que no uses", busca: "" },
        { id: "privacidad", dice: "Privacidad", glifo: "candado", tono: "#6b45a8", sub: "Qué sale de tu PC", busca: "" },
        { id: "proyecto", dice: "El proyecto", glifo: "info", tono: "#6c6a7c", sub: "Novedades y reportes", busca: "" }
    ]
}
