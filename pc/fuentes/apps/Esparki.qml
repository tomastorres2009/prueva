import QtQuick
Ventana {
    id: app
    nombre: "Esparki"; prefijo: "E"; buscador: ""; altoFila: 45; acento: "#e2503a"
    width: 1040; height: 640
    property var estado: ({ lugar: "", modelo: "", habla: true, llamado: false, ritmo: 1, voz: true, charla: [], recordatorios: [], lugares: [], fase: "nada" })
    property string fase: "nada"; property string dicho: ""
    onPaginaChanged: if (!pagina) refresca(false)
    ListModel { id: mensajes }
    property alias charla: mensajes
    function dile(met, args, listo) { sis.dile("org.onda.Esparki", "/org/onda/Esparki", met, args || [], listo) }
    function refresca(todo) { dile("Estado", [], t => { if (!t) return; const e = JSON.parse(t); app.estado = e; app.fase = e.fase; if (todo) { mensajes.clear(); e.charla.forEach(m => mensajes.append(m)) } }) }
    function opcion(k, v) { dile("Opcion", [k, JSON.stringify(v)], () => refresca(false)) }
    readonly property string cerebro: { const l = estado.lugares.find(x => x.id === estado.lugar); return l && estado.modelo ? l.nombre : "" }
    Component.onCompleted: { sis.atiende("org.onda.Esparki", "/org/onda/Esparki", "Cambio"); sis.atiende("org.onda.Esparki", "/org/onda/Esparki", "Mensaje"); refresca(true) }
    Connections { target: sis
        function onSuceso(n, d) { const o = JSON.parse(d); if (n === "Cambio") { app.fase = o.fase; app.dicho = o.texto } else if (n === "Mensaje") mensajes.append(o) } }
    secciones: [
        { id: "charlas", dice: "Conversaciones", glifo: "chat", tono: "#2e8b6a", sub: "Las de antes", busca: "" },
        { id: "modelos", dice: "Modelos de IA", glifo: "estrella", tono: "#6b45a8", sub: "Con quién piensa", busca: "" },
        { id: "voz", dice: "Voz", glifo: "mic", tono: "#d9432f", sub: "Cómo oye y habla", busca: "" },
        { id: "rutinas", dice: "Rutinas", glifo: "reloj", tono: "#2f86c4", sub: "Una frase, varias cosas", busca: "" },
        { id: "hace", dice: "Qué sabe hacer", glifo: "rayo", tono: "#c98414", sub: "Ejemplos para probar", busca: "" }
    ]
}
