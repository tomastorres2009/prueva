import QtQuick
import QtQuick.Layouts
// Apagarla dentro de un rato, o que no se duerma mientras baja algo o presentas.
Hoja { id: h
    property var d: ({ luego: null, despierta: null }); property string que: "apaga"; property string dijo: ""
    readonly property var nombres: ({ apaga: "Se apaga", suspende: "Se duerme", reinicia: "Se reinicia" })
    function pon(r) { if (r.error) dijo = r.error; else { d = r; dijo = "" } }
    function hora(s) { return new Date(s * 1000).toLocaleString(Qt.locale(), "h:mm ap") }
    Timer { interval: 5000; running: app.active; repeat: true; triggeredOnStart: true; onTriggered: app.hace(["luego"], r => h.pon(r)) }
    arriba: Letra { visible: h.dijo !== ""; Layout.fillWidth: true; text: h.dijo }
    izquierda: Tarjeta { titulo: h.d.luego ? h.nombres[h.d.luego.que] + " a las " + h.hora(h.d.luego.fin) : "Dentro de un rato"
        Letra { visible: !!h.d.luego; Layout.fillWidth: true; Layout.bottomMargin: 6; wrapMode: Text.WordWrap; opacity: 0.94; text: h.d.luego ? "Faltan " + h.d.luego.falta + " min. Un minuto antes te aviso para que guardes." : "" }
        Boton { visible: !!h.d.luego; Layout.bottomMargin: 14; dice: "Cancelar"; fuerte: true; onToque: app.hace(["luego", "nada"], r => h.pon(r)) }
        Segmentos { visible: !h.d.luego; Layout.fillWidth: true; opciones: [{ id: "apaga", dice: "Apagar" }, { id: "suspende", dice: "Dormir" }, { id: "reinicia", dice: "Reiniciar" }]; elegida: h.que; onToque: v => h.que = v }
        Flow { visible: !h.d.luego; Layout.fillWidth: true; Layout.topMargin: 12; Layout.bottomMargin: 14; spacing: 8; Repeater { model: [[15, "15 min"], [30, "30 min"], [45, "45 min"], [60, "1 hora"], [90, "1 h 30"], [120, "2 horas"], [180, "3 horas"]]; Boton { required property var modelData; dice: modelData[1]; onToque: app.hace(["luego", h.que, String(modelData[0])], r => h.pon(r)) } } } }
    derecha: Tarjeta { titulo: h.d.despierta ? (h.d.despierta.fin ? "Despierta hasta las " + h.hora(h.d.despierta.fin) : "Despierta hasta que lo quites") : "Mantenerla despierta"
        Letra { Layout.fillWidth: true; Layout.bottomMargin: 6; wrapMode: Text.WordWrap; opacity: 0.94; text: "La pantalla no se apaga ni la PC se duerme sola. Sirve para una descarga larga o una presentación." }
        Boton { visible: !!h.d.despierta; Layout.bottomMargin: 14; dice: "Que vuelva a dormirse sola"; fuerte: true; onToque: app.hace(["despierta", "no"], r => h.pon(r)) }
        Flow { visible: !h.d.despierta; Layout.fillWidth: true; Layout.topMargin: 6; Layout.bottomMargin: 14; spacing: 8; Repeater { model: [["30", "30 min"], ["60", "1 hora"], ["120", "2 horas"], ["240", "4 horas"], ["siempre", "Hasta que lo quite"]]; Boton { required property var modelData; dice: modelData[1]; onToque: app.hace(["despierta", modelData[0]], r => h.pon(r)) } } } }
}
