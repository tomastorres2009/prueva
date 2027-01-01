import QtQuick
// Una parte grande de Ajustes (Defensa, tu PC, herramientas...). Guarda su estado mientras la ventana este abierta:
// un analisis o una instalacion siguen aunque se cambie de pagina. Sus paginas la llaman «app».
Item { id: m
    property string letra; property string hoja: ""          // la pagina que se esta viendo; vacia si se ve otra parte
    readonly property string clave: letra.toLowerCase() + "-"
    readonly property bool active: hoja !== "" && ventana.active
    readonly property bool seVe: hoja !== "" && ventana.visibility !== 3 && ventana.visibility !== 0      // ni minimizada ni escondida
    readonly property color acento: ventana.acento
    readonly property var secciones: ventana.secciones.filter(s => s.mod && s.id.indexOf(clave) === 0 && s.id !== clave + "inicio")
    function vaA(id) { ventana.irA(clave + id) }
    function pedido(dato) { }                                 // lo que llega despues de los dos puntos: «z-usb:/ruta»
    Loader { id: l; anchors.fill: parent; source: m.hoja ? m.letra + m.hoja.charAt(0).toUpperCase() + m.hoja.slice(1) + ".qml" : ""; onLoaded: entra.restart()
        transform: Translate { id: c }
        ParallelAnimation { id: entra; NumberAnimation { target: l; property: "opacity"; from: 0; to: 1; duration: ventana.quieto ? 0 : 200 } NumberAnimation { target: c; property: "y"; from: 16; to: 0; duration: ventana.quieto ? 0 : 280; easing.type: Easing.OutCubic } } }
}
