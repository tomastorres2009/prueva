import QtQuick
import QtQuick.Layouts
Hoja { id: h
    readonly property var p: app.pc || ({ nvidia: false, driver: "", gpu: "", nucleo: "", reciente: false, juegos: false, usa: "estable", seguro: false, solaNvidia: false, mesaNueva: false, mesa: "" })
    arriba: ColumnLayout { spacing: 10; BNota {}
        Tarjeta { Layout.fillWidth: true; visible: h.numero !== "" && h.p.seguro && !h.p.driver; titulo: "Falta un paso para tu NVIDIA: " + h.numero
            Letra { Layout.fillWidth: true; Layout.bottomMargin: 10; wrapMode: Text.Wrap; font.pixelSize: 14; text: "Anota ese número y reinicia. En la pantalla azul elige Enroll MOK, después Continue y Yes, y escríbelo. Al final elige Reboot." } } }
    property string numero: ""; onPChanged: sis.corre("cat /etc/onda/numero-firma 2>/dev/null", t => h.numero = /^\d{8}$/.test(t.trim()) ? t.trim() : "")
    izquierda: Tarjeta { titulo: "Gráfica"
        Repeater { model: h.p.gpu.split("|").filter(x => x); Fila { required property string modelData; dice: modelData } }
        Fila { dice: "Driver"; valor: h.p.driver ? "NVIDIA " + h.p.driver : h.p.nvidia ? "Sin cargar" : "Incluido en el sistema"; abajo: h.p.nvidia && !h.p.driver && !h.p.seguro ? "Reinicia, o prueba otro núcleo" : "" }
        Fila { visible: h.p.nvidia && h.p.seguro && !h.p.driver; dice: "Secure Boot no deja entrar a tu NVIDIA"; abajo: app.andan["firma-nvidia"] || (h.p.solaNvidia ? "Tu PC no tiene otra gráfica: por eso se ve lenta" : "Mientras tanto dibuja la otra gráfica"); Boton { dice: "Arreglar"; enabled: !app.andan["firma-nvidia"]; onToque: app.cambia("firma-nvidia") } }
        Fila { visible: h.p.nvidia; dice: "Panel de NVIDIA"; flecha: true; onToque: sis.abre(["nvidia-settings"]) }
        Fila { dice: "Firmware de la PC"; flecha: true; onToque: sis.abre(["plasma-discover", "--mode", "update"]) } }
    // Las tres ramas y lo que gana o pierde cada una, dicho claro.
    readonly property var ramas: [
        { id: "", rama: "estable", nombre: "Estable", de: "Debian 13", dice: "La más probada.", puesta: true },
        { id: "nucleo-nuevo", rama: "nuevo", nombre: "Reciente", de: "Debian, más nuevo", dice: "Ya viene. Para el wifi, dormir y ASUS.", puesta: h.p.reciente },
        { id: "nucleo-juegos", rama: "juegos", nombre: "Juegos", de: "XanMod", dice: "De otra comunidad, más ágil.", puesta: h.p.juegos }]
    readonly property string enUso: h.p.nucleo.includes("xanmod") ? "juegos" : h.p.nucleo.startsWith("6.12.") ? "estable" : "nuevo"
    readonly property bool ocupado: ramas.some(r => r.id && app.andan[r.id] || app.andan["usa-" + r.rama])
    derecha: ColumnLayout { spacing: 14
        Tarjeta { Layout.fillWidth: true; titulo: "Núcleo del sistema"
            Repeater { model: h.ramas
                Fila { id: fr; required property var modelData; dice: modelData.nombre + "  ·  " + modelData.de; abajo: app.andan[modelData.id] || modelData.dice
                    readonly property bool es: h.p.usa === modelData.rama; readonly property bool corre: h.enUso === modelData.rama; valor: !modelData.puesta ? "" : es && corre ? "En uso" : es ? "Se usa al reiniciar" : ""
                    Boton { visible: fr.modelData.puesta && !fr.es; dice: "Usar"; enabled: !h.ocupado; onToque: app.cambia("usa-" + fr.modelData.rama) }
                    Boton { visible: !fr.modelData.puesta; dice: "Instalar"; enabled: !h.ocupado && app.pc !== null; onToque: app.cambia(fr.modelData.id) } } }
            Letra { Layout.fillWidth: true; Layout.topMargin: 6; Layout.bottomMargin: 10; wrapMode: Text.Wrap; font.pixelSize: 13; opacity: 0.94; text: "En uso: " + h.p.nucleo.split("+")[0] + ". El estable nunca se quita: si algo falla con otro, elígelo en el menú de encendido." } }
        Tarjeta { Layout.fillWidth: true; titulo: "Gráfica AMD e Intel"
            Fila { dice: "Mesa " + h.p.mesa; abajo: app.andan["mesa-nueva"] || (h.p.nvidia ? "Tu NVIDIA usa su propio driver; esto mejora la gráfica integrada" : "La versión nueva mejora juegos recientes"); valor: h.p.mesaNueva ? "Al día" : ""
                Boton { visible: !h.p.mesaNueva; dice: "Poner al día"; enabled: !app.andan["mesa-nueva"] && !h.ocupado && app.pc !== null; onToque: app.cambia("mesa-nueva") } } } }
}
