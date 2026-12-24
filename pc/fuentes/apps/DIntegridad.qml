import QtQuick
import QtQuick.Layouts
// Compara cada programa con la huella que firmo Debian.
Hoja { id: h
    property var f: []
    readonly property var r: app.revision; readonly property bool anda: r.fase === "mirando"; readonly property var grupos: { const g = {}; r.cambios.forEach(x => { const k = x.paquete || x.cambio; (g[k] = g[k] || { paquete: x.paquete, cosas: [] }).cosas.push(x) }); return Object.values(g) }
    property string repara: ""; property string dijo: ""
    Component.onCompleted: sis.corre("/usr/lib/onda/centro.py fuentes", t => { try { h.f = JSON.parse(t) } catch (e) {} })
    Connections { target: sis; function onTermino(id, c) { if (id !== "repara") return; h.dijo = c === 0 ? h.repara + " quedó como nuevo" : c === 126 || c === 127 ? "No se hizo nada: faltó la clave" : "No se pudo reparar " + h.repara + ". ¿Hay internet?"; h.repara = ""; if (c === 0) app.revisa() } }
    arriba: Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 124; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#40ffffff"
        Escudo { id: es; x: 20; lado: 74; nivel: h.r.cambios.length ? 1 : 0; gira: h.anda; anchors.verticalCenter: parent.verticalCenter }
        Column { anchors { left: es.right; leftMargin: 18; right: bo.left; rightMargin: 14; verticalCenter: parent.verticalCenter } spacing: 5
            Letra { width: parent.width; font.pixelSize: 21; font.weight: Font.DemiBold; text: h.anda ? "Revisando " + h.r.hechos + " de " + (h.r.total || "…") : h.r.fase === "listo" ? (h.r.cambios.length ? "Hay programas distintos al original" : "Todo está como salió de fábrica") : h.r.fase === "error" ? "No se pudo terminar" : "¿Alguien cambió tus programas?" }
            Letra { width: parent.width; visible: !h.anda; font.pixelSize: 14; opacity: 0.9; wrapMode: Text.WordWrap; maximumLineCount: 2; text: h.dijo || (h.r.fase === "listo" ? h.r.total + " programas revisados" + (h.r.cambios.length ? ". Si no los cambiaste tú, repáralos" : "") : "Compara cada uno con la huella que firmó Debian. Tarda unos minutos.") }
            Rectangle { visible: h.anda; width: parent.width; height: 7; radius: 3.5; color: "#30ffffff"; Rectangle { height: 7; radius: 3.5; color: app.acento; width: parent.width * (h.r.total ? h.r.hechos / h.r.total : 0); Behavior on width { NumberAnimation { duration: 300 } } } } }
        Boton { id: bo; anchors { right: parent.right; rightMargin: 20; verticalCenter: parent.verticalCenter } fuerte: !h.anda; enabled: h.repara === ""; dice: h.anda ? "Parar" : h.r.fase === "listo" ? "Revisar otra vez" : "Revisar"; onToque: { h.dijo = ""; h.anda ? app.frenaRevision() : app.revisa() } } }
    izquierda: Tarjeta { titulo: "Programas cambiados"
        Repeater { model: h.grupos
            Fila { id: q; required property var modelData; required property int index; linea: index > 0; dice: modelData.paquete || modelData.cosas[0].cambio.split("/").pop(); abajo: (modelData.cosas[0].falta ? "Falta " : "Cambió ") + modelData.cosas[0].cambio + (modelData.cosas.length > 1 ? " y " + (modelData.cosas.length - 1) + " más" : "")
                Boton { visible: q.modelData.paquete !== ""; enabled: h.repara === "" && !h.anda; dice: h.repara === q.modelData.paquete ? "Reparando…" : "Reparar"; onToque: { h.dijo = ""; h.repara = q.modelData.paquete; sis.sigue("repara", ["pkexec", "/usr/lib/onda/raiz.py", "repara", q.modelData.paquete]) } } } }
        Letra { visible: !h.grupos.length; Layout.fillWidth: true; Layout.bottomMargin: 12; font.pixelSize: 14; text: h.r.fase === "listo" ? "Ninguno" : h.anda ? "Hasta ahora, ninguno" : "Todavía no se ha revisado" } }
    derecha: Tarjeta { titulo: "De dónde se bajan programas"
        Repeater { model: h.f; Fila { required property var modelData; required property int index; linea: index > 0; dice: modelData.sitio; valor: modelData.firmada ? "Firmado" : "Sin firma"; Glifo { nombre: modelData.firmada ? "si" : "alerta"; tam: 15; grosor: 2.6; tinta: modelData.firmada ? "#7be3b4" : "#ffcf8a"; anchors.verticalCenter: parent ? parent.verticalCenter : undefined } } }
        Letra { Layout.fillWidth: true; Layout.topMargin: 4; Layout.bottomMargin: 12; wrapMode: Text.WordWrap; font.pixelSize: 13; opacity: 0.85; text: "Si a un programa le cambian algo en el camino, la firma no cuadra y Onda no lo instala." } }
}
