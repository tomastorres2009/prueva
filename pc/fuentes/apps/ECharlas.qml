import QtQuick
import QtQuick.Layouts
// Las conversaciones de antes: se retoman donde quedaron
Hoja { id: h
    property var l: []; property var borra: null
    function lee() { app.dile("Charlas", [], t => { try { h.l = JSON.parse(t) } catch (e) { } }) } Component.onCompleted: lee()
    function dia(s) { const d = new Date(s * 1000), n = new Date(), y = new Date(n.getFullYear(), n.getMonth(), n.getDate() - 1); const q = d.toDateString() === n.toDateString() ? "Hoy" : d.toDateString() === y.toDateString() ? "Ayer" : d.toLocaleDateString(Qt.locale("es_CO"), "d 'de' MMMM"); return q + ", " + d.toLocaleTimeString(Qt.locale("es_CO"), "h:mm ap") }
    arriba: Tarjeta { titulo: "Conversaciones"; Layout.fillWidth: true
        Letra { visible: h.l.length === 0; Layout.fillWidth: true; Layout.topMargin: 6; Layout.bottomMargin: 8; wrapMode: Text.WordWrap; font.pixelSize: 14; text: "Aquí quedan cuando tocas «Nueva». Se guardan solo en esta PC." }
        Repeater { model: h.l; Fila { required property var modelData; required property int index; linea: index > 0; dice: modelData.titulo; abajo: h.dia(modelData.hora)
            Row { spacing: 6; Boton { dice: "Abrir"; onToque: app.dile("Retoma", [String(modelData.id)], () => { app.refresca(true); app.irA("") }) }
                Boton { dice: h.borra === modelData.id ? "¿Borrar?" : "Borrar"; onToque: { if (h.borra !== modelData.id) { h.borra = modelData.id; return } h.borra = null; app.dile("Borra", [String(modelData.id)], () => h.lee()) } } } } } }
}
