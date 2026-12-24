import QtQuick
import QtQuick.Layouts
Hoja {
    id: h
    property var lista: []; property string defecto: ""; property bool listo: false
    // El nombre lo pone CUPS y no admite espacios ni barras; igual se revisa antes de usarlo.
    function lee() { sis.corre("LC_ALL=C lpstat -e 2>/dev/null; echo ==; LC_ALL=C lpstat -d 2>/dev/null; echo ==; LC_ALL=C lpstat -o 2>/dev/null", t => { const p = t.split("=="); h.lista = p[0].trim().split("\n").filter(x => /^[^\s\/#]+$/.test(x)); h.defecto = ((p[1] || "").match(/destination: (\S+)/) || ["", ""])[1]; h.cola = (p[2] || "").trim().split("\n").filter(x => x); h.listo = true }) }
    property var cola: []
    Component.onCompleted: lee()
    Timer { interval: 6000; running: h.visible; repeat: true; onTriggered: h.lee() }
    izquierda: Tarjeta { titulo: "Tus impresoras"
        Letra { visible: h.listo && !h.lista.length; Layout.fillWidth: true; Layout.bottomMargin: 10; wrapMode: Text.Wrap; font.pixelSize: 14; font.weight: Font.Normal; opacity: 0.88; text: "Todavía no hay ninguna. Las que estén en tu wifi aparecen solas en unos segundos." }
        Repeater { model: h.lista
            Fila { required property string modelData; readonly property int espera: h.cola.filter(x => x.indexOf(modelData + "-") === 0).length; dice: modelData.replace(/_/g, " "); abajo: espera ? espera + (espera === 1 ? " hoja en espera" : " en espera") : "Lista"
                Boton { dice: h.defecto === modelData ? "La de siempre" : "Usar siempre"; fuerte: h.defecto === modelData; enabled: h.defecto !== modelData; onToque: { sis.abre(["lpoptions", "-d", modelData]); h.defecto = modelData } } } } }
    derecha: Tarjeta { titulo: "Agregar"
        Fila { dice: "Agregar o configurar"; abajo: "Por cable, wifi o dirección"; flecha: true; onToque: ventana.abreKde("kcm_printer_manager") }
        Fila { dice: "Escanear una hoja"; visible: sis.programa("skanpage") !== "" || sis.programa("simple-scan") !== ""; flecha: true; onToque: sis.abre([sis.programa("skanpage") || sis.programa("simple-scan")]) } }
}
