import QtQuick
import QtQuick.Layouts
Hoja { id: h
    readonly property var p: app.pc || ({ nvidia: false, driver: "", gpu: "", nucleo: "", reciente: false })
    arriba: BNota {}
    izquierda: Tarjeta { titulo: "Gráfica"
        Repeater { model: h.p.gpu.split("|").filter(x => x); Fila { required property string modelData; dice: modelData } }
        Fila { dice: "Driver"; valor: h.p.driver ? "NVIDIA " + h.p.driver : h.p.nvidia ? "Sin cargar" : "Incluido en el sistema"; abajo: h.p.nvidia && !h.p.driver ? "Revisa que el Arranque seguro esté apagado en la BIOS" : "" }
        Fila { visible: h.p.nvidia; dice: "Panel de NVIDIA"; flecha: true; onToque: sis.abre(["nvidia-settings"]) }
        Fila { dice: "Firmware de la PC"; flecha: true; onToque: sis.abre(["plasma-discover", "--mode", "update"]) } }
    derecha: Tarjeta { titulo: "Núcleo del sistema"
        Fila { dice: "En uso"; valor: h.p.nucleo.split("+")[0] }
        Fila { dice: "Rama"; valor: h.p.reciente ? "Reciente" : "Estable de Debian 13" }
        Letra { Layout.fillWidth: true; Layout.topMargin: 8; Layout.bottomMargin: 12; wrapMode: Text.Wrap; font.pixelSize: 14; opacity: 0.88; text: h.p.reciente ? "El anterior sigue instalado. Si algo falla, elígelo al encender en Opciones avanzadas." : "El reciente trae mejor soporte para notebooks y controles nuevos. El actual se queda guardado, y si no va con tu driver se deshace solo." }
        Boton { visible: !h.p.reciente; Layout.bottomMargin: 8; dice: app.andan["nucleo-nuevo"] || "Instalar el núcleo reciente"; fuerte: true; enabled: !app.andan["nucleo-nuevo"] && app.pc !== null; onToque: app.cambia("nucleo-nuevo") } }
}
