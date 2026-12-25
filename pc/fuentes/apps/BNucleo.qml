import QtQuick
import QtQuick.Layouts
Hoja { id: h
    readonly property var p: app.pc || ({ nvidia: false, driver: "", gpu: "", nucleo: "", reciente: false, juegos: false, mesaNueva: false, mesa: "" })
    arriba: BNota {}
    izquierda: Tarjeta { titulo: "Gráfica"
        Repeater { model: h.p.gpu.split("|").filter(x => x); Fila { required property string modelData; dice: modelData } }
        Fila { dice: "Driver"; valor: h.p.driver ? "NVIDIA " + h.p.driver : h.p.nvidia ? "Sin cargar" : "Incluido en el sistema"; abajo: h.p.nvidia && !h.p.driver ? "Revisa que el Arranque seguro esté apagado en la BIOS" : "" }
        Fila { visible: h.p.nvidia; dice: "Panel de NVIDIA"; flecha: true; onToque: sis.abre(["nvidia-settings"]) }
        Fila { dice: "Firmware de la PC"; flecha: true; onToque: sis.abre(["plasma-discover", "--mode", "update"]) } }
    // Las tres ramas y lo que gana o pierde cada una, dicho claro.
    readonly property var ramas: [
        { id: "", nombre: "Estable", de: "Debian 13", dice: "La más probada.", puesta: true },
        { id: "nucleo-nuevo", nombre: "Reciente", de: "Debian, más nuevo", dice: "Para notebooks recién salidas.", puesta: h.p.reciente },
        { id: "nucleo-juegos", nombre: "Juegos", de: "XanMod", dice: "De otra comunidad, más ágil.", puesta: h.p.juegos }]
    readonly property bool ocupado: ramas.some(r => r.id && app.andan[r.id])
    derecha: ColumnLayout { spacing: 14
        Tarjeta { Layout.fillWidth: true; titulo: "Núcleo del sistema"
            Repeater { model: h.ramas
                Fila { id: fr; required property var modelData; dice: modelData.nombre + "  ·  " + modelData.de; abajo: app.andan[modelData.id] || modelData.dice
                    valor: !modelData.puesta ? "" : modelData.id === "nucleo-juegos" && !h.p.nucleo.includes("xanmod") ? "Se usa al reiniciar" : "Instalado"
                    Boton { visible: !fr.modelData.puesta; dice: "Instalar"; enabled: !h.ocupado && app.pc !== null; onToque: app.cambia(fr.modelData.id) } } }
            Letra { Layout.fillWidth: true; Layout.topMargin: 6; Layout.bottomMargin: 10; wrapMode: Text.Wrap; font.pixelSize: 13; opacity: 0.94; text: "En uso: " + h.p.nucleo.split("+")[0] + ". El estable nunca se quita: si algo falla, elígelo al encender en Opciones avanzadas. Si una rama no va con tu driver, se deshace sola." } }
        Tarjeta { Layout.fillWidth: true; titulo: "Gráfica AMD e Intel"
            Fila { dice: "Mesa " + h.p.mesa; abajo: app.andan["mesa-nueva"] || (h.p.nvidia ? "Tu NVIDIA usa su propio driver; esto mejora la gráfica integrada" : "La versión nueva mejora juegos recientes"); valor: h.p.mesaNueva ? "Al día" : ""
                Boton { visible: !h.p.mesaNueva; dice: "Poner al día"; enabled: !app.andan["mesa-nueva"] && !h.ocupado && app.pc !== null; onToque: app.cambia("mesa-nueva") } } } }
}
