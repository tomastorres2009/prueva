import QtQuick
import QtQuick.Layouts
ColumnLayout { id: h; spacing: 12
    property var otro: null; property bool buscando: false; property string filtro: ""
    readonly property var grupos: [["", "Todos"], ["conversar", "Conversar"], ["programar", "Programar"], ["fotos", "Ven fotos"]]
    readonly property var ve: { const p = ventana.plano(c.text).split(" ").filter(x => x), o = ["completo", "casi", "procesador", "mitad", "lento", "no"]; return app.d.modelos.filter(m => (!filtro || m.para.indexOf(filtro) >= 0) && p.every(x => ventana.plano(m.nombre + " " + m.tam + " " + m.id + " " + m.dice).indexOf(x) >= 0)).sort((a, b) => (b.esta - a.esta) || o.indexOf(a.cabe) - o.indexOf(b.cabe) || b.nota - a.nota) }
    function busca() { const t = c.text.trim().toLowerCase().replace(/^https:\/\/ollama\.com\/(library\/)?/, "").replace(/^ollama (run|pull) /, ""); if (!t) return; buscando = true; otro = null; app.pide(["busca", t], r => { buscando = false; if (r && r.id) otro = r }) }
    RowLayout { Layout.fillWidth: true; spacing: 10
        Campo { id: c; Layout.fillWidth: true; pista: "Busca un modelo, o escribe uno de ollama.com, como gemma3:4b"; onTextChanged: { h.otro = null; app.nota = "" } onAcepta: h.busca() }
        Repeater { model: h.grupos; Rectangle { required property var modelData; readonly property bool es: h.filtro === modelData[0]; Layout.preferredWidth: g.implicitWidth + 28; Layout.preferredHeight: 38; radius: 19; color: es ? "#4dffffff" : gz.containsMouse ? "#2bffffff" : "#1affffff"; border.width: 1; border.color: es ? "#a0ffffff" : "#38ffffff"; Letra { id: g; anchors.centerIn: parent; text: modelData[1]; font.pixelSize: 14 } MouseArea { id: gz; anchors.fill: parent; hoverEnabled: true; onClicked: h.filtro = modelData[0] } Accessible.role: Accessible.RadioButton; Accessible.name: modelData[1]; Accessible.checked: es } } }
    Letra { visible: app.nota !== ""; Layout.fillWidth: true; wrapMode: Text.Wrap; text: app.nota; font.pixelSize: 14 }
    ListView { id: l; Layout.fillWidth: true; Layout.fillHeight: true; Layout.bottomMargin: 14; clip: true; spacing: 10; boundsBehavior: Flickable.StopAtBounds; model: h.otro ? [h.otro] : h.ve
        delegate: IaFila { required property var modelData; m: modelData; width: l.width }
        Column { visible: l.count === 0; anchors.centerIn: parent; spacing: 14; width: 460
            Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap; font.pixelSize: 16; text: h.buscando ? "Buscándolo en Ollama…" : "No está en la lista de Onda" }
            Boton { visible: !h.buscando && c.text.trim() !== ""; anchors.horizontalCenter: parent.horizontalCenter; dice: "Buscarlo en Ollama"; fuerte: true; onToque: h.busca() } } }
}
