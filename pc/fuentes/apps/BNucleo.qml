import QtQuick
import QtQuick.Layouts
Hoja { id: h
    readonly property var p: app.pc || ({ nvidia: false, driver: "", gpu: "", nucleo: "", reciente: false, juegos: false, usa: "estable", seguro: false, solaNvidia: false, familia: "", mesaNueva: false, mesa: "" })
    arriba: ColumnLayout { spacing: 10; BNota {}
        Tarjeta { Layout.fillWidth: true; visible: h.numero !== "" && h.p.seguro && !h.p.driver; titulo: "Falta un paso para tu NVIDIA: " + h.numero
            Letra { Layout.fillWidth: true; Layout.bottomMargin: 10; wrapMode: Text.Wrap; font.pixelSize: 14; text: "Anota ese número y reinicia. En la pantalla azul elige Enroll MOK, después Continue y Yes, y escríbelo. Al final elige Reboot." } } }
    property string numero: ""; onPChanged: sis.corre("cat /etc/onda/numero-firma 2>/dev/null", t => h.numero = /^\d{8}$/.test(t.trim()) ? t.trim() : "")
    izquierda: Tarjeta { titulo: "Gráfica"
        Repeater { model: h.p.gpu.split("|").filter(x => x); Fila { required property string modelData; dice: modelData } }
        Fila { dice: "Driver"; valor: h.p.driver ? "NVIDIA " + h.p.driver : h.libre ? "Libre, incluido" : h.p.nvidia ? "Sin cargar" : "Incluido en el sistema"; abajo: h.p.familia === "vieja" ? "Tu NVIDIA es de antes de 2014: el libre es el único que le queda" : !h.libre && h.p.nvidia && !h.p.driver && !h.p.seguro ? "Reinicia, o prueba otro núcleo" : "" }
        Fila { visible: h.p.familia === "media" && !h.p.driver; dice: "Controlador de NVIDIA para tu gráfica"; abajo: app.andan["nvidia-anterior"] || "El 550, el último para las GTX 900 y 10. Mejora los juegos"; Boton { dice: "Instalar"; enabled: !app.andan["nvidia-anterior"] && !h.ocupado; onToque: app.cambia("nvidia-anterior") } }
        Fila { visible: h.p.nvidia && !h.libre && h.p.seguro && !h.p.driver; dice: "Secure Boot no deja entrar a tu NVIDIA"; abajo: app.andan["firma-nvidia"] || (h.p.solaNvidia ? "Tu PC no tiene otra gráfica: por eso se ve lenta" : "Mientras tanto dibuja la otra gráfica"); Boton { dice: "Arreglar"; enabled: !app.andan["firma-nvidia"]; onToque: app.cambia("firma-nvidia") } }
        Fila { visible: h.p.nvidia && !h.libre; dice: "Panel de NVIDIA"; flecha: true; onToque: sis.abre(["nvidia-settings"]) }
        Fila { dice: "Firmware de la PC"; abajo: h.placa; Boton { visible: h.firmes > 0; dice: "Actualizar"; enabled: !h.subiendo; onToque: { h.subiendo = true; h.placa = "Actualizando. No apagues la PC"; sis.ejecuta(["fwupdmgr", "update", "-y", "--no-unreported-check"], (t, c) => { h.subiendo = false; h.firmes = 0; h.placa = c ? "No se pudo" : "Listo. Reinicia para terminar" }) } } Boton { visible: !h.firmes && !h.subiendo; dice: "Buscar"; onToque: { h.placa = "Buscando…"; sis.corre("fwupdmgr refresh >/dev/null 2>&1; fwupdmgr get-updates --json 2>/dev/null", t => { try { h.firmes = (JSON.parse(t).Devices || []).length } catch (e) { h.firmes = 0 } h.placa = h.firmes ? h.firmes + (h.firmes === 1 ? " parte por actualizar" : " partes por actualizar") : "Al día" }) } } } }
    property string placa: "Lo que trae la placa de fábrica"; property int firmes: 0; property bool subiendo: false
    // Las tres ramas y lo que gana o pierde cada una, dicho claro.
    readonly property var ramas: [
        { id: "", rama: "estable", nombre: "Estable", de: "Debian 13", dice: "La más probada.", puesta: true },
        { id: "nucleo-nuevo", rama: "nuevo", nombre: "Reciente", de: "Debian, más nuevo", dice: "Ya viene. Para el wifi, dormir y ASUS.", puesta: h.p.reciente },
        { id: "nucleo-juegos", rama: "juegos", nombre: "Juegos", de: "XanMod", dice: "De otra comunidad, más ágil.", puesta: h.p.juegos }]
    readonly property bool libre: !h.p.driver && (h.p.familia === "media" || h.p.familia === "vieja")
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
