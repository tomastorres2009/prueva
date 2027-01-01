import QtQuick
import QtQuick.Layouts
Hoja { id: h
    property var d: JSON.parse(sis.sabido("PNube.d") || "null") || ({ puede: true, l: [] }); onDChanged: sis.anota("PNube.d", JSON.stringify(d)); property string anda: ""; property string error: ""
    function manda(a, dice) { anda = dice || ""; error = ""; sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/nube.py"].concat(a), t => { anda = ""; let r = {}; try { r = JSON.parse(t.trim().split("\n").pop()) } catch (e) { r = { error: "Esa parte de Onda no contestó" } } if (r.error) { error = r.error; if (a[0] !== "estado") manda(["estado"]) } else d = r }) }
    Component.onCompleted: manda(["estado"])
    izquierda: Tarjeta { titulo: "Tus nubes"
        Letra { visible: h.d.l.length === 0; Layout.fillWidth: true; Layout.bottomMargin: 12; wrapMode: Text.WordWrap; font.pixelSize: 14; text: "Conecta una y aparece en Archivos como una carpeta más. Los archivos se bajan cuando los abres." }
        Repeater { model: h.d.l; Fila { id: f; required property var modelData; required property int index; property bool seguro: false; linea: index > 0; dice: modelData.nombre; abajo: modelData.abierta ? "Abierta en Archivos" : "Cerrada"
            Boton { dice: f.seguro ? "Sí, desconectar" : "Desconectar"; enabled: !h.anda; onToque: { if (!f.seguro) { f.seguro = true; return } h.manda(["olvida", f.modelData.id], "Desconectando") } } Boton { visible: f.seguro; dice: "Cancelar"; onToque: f.seguro = false }
            Boton { visible: !f.seguro; fuerte: true; enabled: !h.anda; dice: f.modelData.abierta ? "Ver" : "Abrir"; onToque: f.modelData.abierta ? sis.abre(["onda-archivos", f.modelData.carpeta]) : h.manda(["abre", f.modelData.id], "Abriendo") } } }
        Letra { visible: h.anda !== "" || h.error !== ""; Layout.fillWidth: true; Layout.bottomMargin: 12; wrapMode: Text.WordWrap; font.pixelSize: 14; color: h.error ? "#ffd0c8" : "#ffffff"; text: h.error || h.anda } }
    derecha: Tarjeta { titulo: "Conectar"
        Repeater { model: [["drive", "Google Drive"], ["onedrive", "OneDrive"], ["dropbox", "Dropbox"]]; Fila { required property var modelData; required property int index; linea: index > 0; dice: modelData[1]; flecha: true; enabled: !h.anda; onToque: h.manda(["conecta", modelData[0]], "Entra a tu cuenta en el navegador") } }
        Letra { Layout.fillWidth: true; Layout.topMargin: 6; Layout.bottomMargin: 12; wrapMode: Text.WordWrap; font.pixelSize: 13; opacity: 0.94; text: "Se abre la página del proveedor para que entres ahí. Onda nunca ve tu clave." } }
}
