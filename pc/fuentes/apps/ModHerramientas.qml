import QtQuick
// Lo que se necesita de vez en cuando: arreglar algo, preparar una USB, escanear, sacar un color, compartir en la red, apagar luego.
Modulo { id: app; letra: "Z"
    readonly property var py: ["/usr/bin/python3", "-I", "/usr/lib/onda/herramientas.py"]
    property string imagen: ""      // la imagen que se va a grabar en una USB
    property string carpeta: ""     // la carpeta que se va a compartir
    property string arreglaYa: ""   // lo que pidieron arreglar desde afuera
    function json(t) { try { return JSON.parse(t.trim().split("\n").pop()) } catch (e) { return { error: "Esa parte de Onda no contestó" } } }
    function hace(o, listo) { sis.ejecuta(py.concat(o), t => { const d = json(t); if (listo) listo(d) }) }
    function pedido(dato) { if (hoja === "usb") imagen = dato; else if (hoja === "red") carpeta = dato; else if (hoja === "arregla") arreglaYa = dato }
}
