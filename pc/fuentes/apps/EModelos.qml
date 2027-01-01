import QtQuick
import QtQuick.Layouts
Hoja { id: h
    property string elegido: app.estado.lugar || (app.estado.frecuencia ? "frecuencia" : "claude"); readonly property bool frec: elegido === "frecuencia"; readonly property string usado: app.estado.lugar || (app.estado.frecuencia ? "frecuencia" : "")
    property var modelos: []; property string fallo: ""; property bool probando: false
    readonly property var lugar: app.estado.lugares.find(l => l.id === elegido) || ({ id: "", nombre: "", claves: "" })
    onElegidoChanged: { modelos = []; fallo = "" }
    function conecta(k) { probando = true; fallo = ""; app.dile("Conecta", [elegido, k], (t, e) => { probando = false; const r = t ? JSON.parse(t) : { error: "Esparki no respondió" }; if (r.error) { fallo = r.error; return } modelos = r.modelos; clave.text = ""; if (app.estado.lugar !== elegido) app.opcion("lugar", elegido); if (!r.modelos.length) fallo = "No tiene modelos disponibles" }) }
    arriba: [
        Letra { Layout.fillWidth: true; wrapMode: Text.Wrap; text: "Las órdenes de la PC funcionan sin internet y sin cuenta. Para conversar, entra con tu cuenta de Frecuencia, o conecta otro modelo con tu propia clave."; font.pixelSize: 14; opacity: 0.9 },
        Flow { Layout.fillWidth: true; spacing: 10
            Repeater { model: app.estado.lugares
                Rectangle { id: op; required property var modelData; readonly property bool es: h.elegido === modelData.id; width: (h.width - 26) / 3; height: 64; radius: 18; color: es ? "#4dffffff" : oz.containsMouse ? "#2bffffff" : "#1affffff"; border.width: 1; border.color: es ? "#a0ffffff" : "#38ffffff"; Behavior on color { ColorAnimation { duration: 140 } }
                    Accessible.role: Accessible.RadioButton; Accessible.name: modelData.nombre; Accessible.checked: es
                    Column { x: 18; anchors.verticalCenter: parent.verticalCenter; spacing: 1
                        Letra { text: op.modelData.nombre; font.weight: Font.DemiBold }
                        Letra { text: h.usado === op.modelData.id && (app.estado.modelo || op.modelData.id === "frecuencia") ? "En uso" : op.modelData.id === "frecuencia" ? (app.estado.frecuencia ? "Conectado a tu cuenta" : "Con tu cuenta, sin claves") : op.modelData.id === "ollama" ? "Gratis, sin internet" : "Con tu clave"; font.pixelSize: 12; opacity: 0.94 } }
                    Glifo { visible: h.usado === op.modelData.id && (app.estado.modelo !== "" || op.modelData.id === "frecuencia"); anchors { right: parent.right; rightMargin: 16; verticalCenter: parent.verticalCenter } nombre: "si"; tam: 20 }
                    MouseArea { id: oz; anchors.fill: parent; hoverEnabled: true; onClicked: h.elegido = op.modelData.id } } } } ]
    izquierda: Tarjeta { titulo: h.lugar.nombre
        Letra { Layout.fillWidth: true; Layout.bottomMargin: 10; wrapMode: Text.Wrap; font.pixelSize: 13; opacity: 0.94; text: h.frec ? (app.estado.frecuencia ? "Conversa con el mismo Esparki de Frecuencia, con tu cuenta. Si cierras la sesión, se desconecta solo." : "Entra con tu cuenta y Esparki queda conectado. Mientras no entres, nada sale de tu PC.") : h.elegido === "ollama" ? "Corre dentro de tu PC, sin internet y sin cuenta. Los modelos se eligen y se bajan en la Biblioteca de IA." : "La clave se guarda en la billetera del sistema. Lo que uses se cobra en tu cuenta de " + h.lugar.nombre + "." }
        Campo { id: clave; visible: h.elegido !== "ollama" && !h.frec; Layout.fillWidth: true; Layout.bottomMargin: 10; tapado: true; pista: "Pega aquí tu clave"; onAcepta: t => { if (t) h.conecta(t) } }
        RowLayout { Layout.fillWidth: true; Layout.bottomMargin: 6; spacing: 10
            Boton { visible: h.elegido === "ollama"; dice: "Abrir la Biblioteca"; fuerte: true; onToque: sis.abre(["onda-ia"]) }
            Boton { visible: h.frec && !app.estado.frecuencia; dice: "Entrar con mi cuenta"; fuerte: true; onToque: sis.abre(["onda-ajustes", "frecuencia"]) }
            Boton { visible: h.frec && app.estado.frecuencia && app.estado.lugar !== ""; dice: "Usar este"; fuerte: true; onToque: app.opcion("lugar", "") }
            Boton { visible: h.elegido !== "ollama" && !h.frec; dice: h.probando ? "Probando…" : clave.text ? "Conectar" : "Usar la guardada"; fuerte: true; enabled: !h.probando; onToque: h.conecta(clave.text.trim()) }
            Boton { visible: h.lugar.claves !== ""; dice: "Conseguir una clave"; onToque: Qt.openUrlExternally(h.lugar.claves) } }
        Letra { visible: h.fallo !== ""; Layout.fillWidth: true; Layout.bottomMargin: 4; wrapMode: Text.Wrap; text: h.fallo; color: "#ffd0c4"; font.pixelSize: 14 }
        Fila { visible: app.estado.lugar === h.elegido; dice: h.elegido === "ollama" ? "Dejar de usarlo en Esparki" : "Desconectar y borrar la clave"; flecha: true; onToque: app.dile("Desconecta", [h.elegido], () => { h.modelos = []; app.refresca(false) }) } }
    derecha: Tarjeta { visible: !h.frec; titulo: "Modelo"
        Letra { visible: h.modelos.length === 0; Layout.fillWidth: true; wrapMode: Text.Wrap; font.pixelSize: 14; opacity: 0.94; text: app.estado.lugar === h.elegido && app.estado.modelo ? "Usando " + app.estado.modelo : h.elegido === "ollama" ? "Baja uno en la Biblioteca y toca «Usar en Esparki»" : "Conecta y aquí eliges entre los modelos que tu clave permite" }
        ListView { visible: h.modelos.length > 0; Layout.fillWidth: true; Layout.preferredHeight: Math.min(260, count * 40); clip: true; model: h.modelos; boundsBehavior: Flickable.StopAtBounds
            delegate: Rectangle { id: mo; required property string modelData; readonly property bool es: app.estado.modelo === modelData; width: ListView.view.width; height: 40; radius: 11; color: es ? "#4dffffff" : moz.containsMouse ? "#22ffffff" : "transparent"
                Letra { x: 12; width: parent.width - 50; anchors.verticalCenter: parent.verticalCenter; text: mo.modelData; font.pixelSize: 14 }
                Glifo { visible: mo.es; anchors { right: parent.right; rightMargin: 12; verticalCenter: parent.verticalCenter } nombre: "si"; tam: 17 }
                MouseArea { id: moz; anchors.fill: parent; hoverEnabled: true; onClicked: app.opcion("modelo", mo.modelData) } } } }
}
