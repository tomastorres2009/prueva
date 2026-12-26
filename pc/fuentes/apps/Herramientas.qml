import QtQuick
// Lo que se necesita de vez en cuando: arreglar algo, preparar una USB, escanear, sacar un color, compartir en la red, apagar luego.
Ventana { id: app
    nombre: "Herramientas"; prefijo: "Z"; buscador: ""; inicio: "arregla"; pagina: "arregla"; altoFila: 40; acento: "#c9661a"
    readonly property var py: ["/usr/bin/python3", "-I", "/usr/lib/onda/herramientas.py"]
    property string imagen: ""      // la imagen que se va a grabar en una USB
    property string carpeta: ""     // la carpeta que se va a compartir
    property string arreglaYa: ""   // lo que pidieron arreglar desde afuera
    function json(t) { try { return JSON.parse(t.trim().split("\n").pop()) } catch (e) { return { error: "Esa parte de Onda no contestó" } } }
    function hace(o, listo) { sis.ejecuta(py.concat(o), t => { const d = json(t); if (listo) listo(d) }) }
    // «usb:/ruta/imagen.iso», «red:/carpeta», «arregla:internet» o el nombre de una pagina
    function pedido(p) { const m = /^(usb|red|arregla):([\s\S]+)$/.exec(p); if (m) { if (m[1] === "usb") imagen = m[2]; else if (m[1] === "red") carpeta = m[2]; else arreglaYa = m[2]; pagina = m[1] } }
    Connections { target: puerta; function onPide(p) { app.pedido(p) } }
    Component.onCompleted: pedido(paginaInicial)
    secciones: [
        { id: "arregla", dice: "Arreglar un problema", glifo: "rayo", tono: "#c9661a", sub: "Internet, sonido, impresora", busca: "" },
        { id: "usb", dice: "Memorias USB", glifo: "usb", tono: "#3f77a6", sub: "Formatear o grabar un sistema", busca: "" },
        { id: "escaner", dice: "Escanear", glifo: "hoja2", tono: "#1f8a66", sub: "Papel a PDF o foto", busca: "" },
        { id: "red", dice: "Carpetas en la red", glifo: "carpeta", tono: "#d08a16", sub: "Para otras PC de la casa", busca: "" },
        { id: "color", dice: "Sacar un color", glifo: "gota", tono: "#ad3f78", sub: "De cualquier parte de la pantalla", busca: "" },
        { id: "luego", dice: "Apagar luego", glifo: "apagar", tono: "#7a4bb0", sub: "O mantenerla despierta", busca: "" }
    ]
}
