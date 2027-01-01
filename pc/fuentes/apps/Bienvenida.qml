import QtQuick
// Lo de los primeros dias: juegos, apps y de donde vienes. Lo que es de la PC (equipo, drivers, limpieza...) vive en Ajustes.
Ventana {
    id: app
    nombre: "Bienvenida"; buscador: ""; altoFila: 45; acento: "#8a5bc0"; inicio: "b-inicio"; pagina: "b-inicio"
    width: 1120; height: 660
    readonly property var mudadas: ({ equipo: "b-equipo", nucleo: "b-nucleo", limpieza: "b-limpieza", privacidad: "b-privacidad", proyecto: "b-proyecto", codigo: "b-equipo:codigo" })
    readonly property string afuera: mudadas[paginaInicial] || ""
    visible: afuera === ""
    Component.onCompleted: if (afuera) { sis.abre(["onda-ajustes", afuera]); Qt.callLater(Qt.quit) } else partes0()
    function partes0() { venia = pagina; historia = [] }
    Connections { target: puerta; function onPide(p) { if (app.mudadas[p]) sis.abre(["onda-ajustes", app.mudadas[p]]) } }
    secciones: [
        { id: "b-inicio", dice: "Tu PC", glifo: "estrella", tono: "#8a5bc0" },
        { id: "b-juegos", dice: "Juegos", glifo: "juego", tono: "#8a2850" },
        { id: "b-corre", dice: "¿Corre en Onda?", glifo: "lupa", tono: "#c98414" },
        { id: "b-apps", dice: "Apps", glifo: "apps", tono: "#2f73c4" },
        { id: "b-vienes", dice: "¿Vienes de Windows?", glifo: "bajar", tono: "#2370a0" },
        { id: "b-programar", dice: "Programar", glifo: "codigo", tono: "#1f8a66" }
    ].map(s => Object.assign({ sub: "", busca: "", mod: "Bienvenida" }, s))
}
