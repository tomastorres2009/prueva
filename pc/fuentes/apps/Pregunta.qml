import QtQuick
import QtQuick.Window
// Una pregunta o un aviso, para lo que corre fuera de una app: onda-pregunta '{"titulo": …}'. Contesta por la salida normal.
// {titulo, texto, tipo: aviso|mal|clave|menu|va, opciones: [{id, dice, abajo}], si: "Seguir", no: "Cancelar", corre: [...], } — va: muestra el avance de un programa que escribe «N frase», «MAL frase» o «DATO algo»
Window { id: v
    readonly property var q: { try { return JSON.parse(paginaInicial) } catch (e) { return { titulo: "Onda", texto: paginaInicial } } } property bool dicho: false; property int cual: 0; property real por: 0; property string frase: q.texto || ""; property var datos: []
    readonly property color acento: { const p = String(sis.lee("kdeglobals", "Colors:Window", "DecorationFocus", "226,80,58")).split(","); return Qt.rgba(p[0] / 255, p[1] / 255, p[2] / 255, 1) }
    readonly property var ventana: v
    function di(o) { if (dicho) return; dicho = true; sis.responde(JSON.stringify(o)); v.close() }
    title: q.titulo || "Onda"; visible: true; color: "transparent"; flags: Qt.Dialog | Qt.FramelessWindowHint; width: q.tipo === "menu" ? 560 : 480; height: c.implicitHeight + 52
    onClosing: e => { if (q.tipo === "va" && !dicho) { e.accepted = false; return } if (!dicho) { dicho = true; sis.responde("{}") } }
    Component.onCompleted: { if (q.tipo === "va") sis.sigue("va", q.corre); if (q.tipo === "clave") tx.forceActiveFocus(); else c.forceActiveFocus(); sis.encimaDe(v, q.padre || "") }
    Connections { target: sis; function onLinea(id, t) { const m = t.match(/^(\S+)\s*(.*)$/); if (!m) return; if (m[1] === "MAL") v.di({ mal: m[2] }); else if (/^\d+$/.test(m[1])) { v.por = Number(m[1]); if (m[2]) v.frase = m[2] } else v.datos.push(t) }
        function onTermino(id, n) { v.di(n === 0 || v.por >= 100 ? { ok: true, datos: v.datos } : { mal: "Se interrumpió" }) } }
    Rectangle { id: marco; anchors.fill: parent; radius: 24; color: "#f52a1634"; border.width: 1; border.color: "#73ffffff"
        ParallelAnimation { running: true; NumberAnimation { target: marco; property: "opacity"; from: 0; to: 1; duration: 150 } NumberAnimation { target: marco; property: "scale"; from: 0.94; to: 1; duration: 240; easing.type: Easing.OutCubic } }
        DragHandler { target: null; onActiveChanged: if (active) v.startSystemMove() }
        Column { id: c; x: 26; y: 24; width: parent.width - 52; spacing: 10; focus: true
            Keys.onEscapePressed: if (v.q.tipo !== "va") v.close(); Keys.onReturnPressed: v.acepta(); Keys.onDownPressed: v.cual = Math.min((v.q.opciones || []).length - 1, v.cual + 1); Keys.onUpPressed: v.cual = Math.max(0, v.cual - 1)
            Row { spacing: 12; Glifo { nombre: v.q.tipo === "mal" ? "alerta" : v.q.tipo === "clave" ? "candado" : "info"; tam: 24 } Letra { width: c.width - 36; text: v.q.titulo || "Onda"; font.pixelSize: 20; font.weight: Font.DemiBold; wrapMode: Text.Wrap } }
            Letra { visible: text !== ""; width: parent.width; text: v.frase; textFormat: Text.StyledText; wrapMode: Text.Wrap; font.pixelSize: 15; lineHeight: 1.12 }
            Item { width: 1; height: 2 }
            Rectangle { visible: v.q.tipo === "clave"; width: parent.width; height: 44; radius: 14; color: "#24ffffff"; border.width: 1; border.color: tx.activeFocus ? "#b0ffffff" : "#40ffffff"
                TextInput { id: tx; anchors { fill: parent; leftMargin: 16; rightMargin: 16 } verticalAlignment: TextInput.AlignVCenter; color: "#fff"; font.family: "Onest"; font.pixelSize: 16; clip: true; echoMode: TextInput.Password; selectionColor: v.acento; Accessible.name: v.q.titulo || ""; Keys.onReturnPressed: v.acepta(); Keys.onEscapePressed: v.close() } }
            Rectangle { visible: v.q.tipo === "va"; width: parent.width; height: 8; radius: 4; color: "#40ffffff"; Rectangle { height: 8; radius: 4; color: "#ffab7a"; width: parent.width * Math.min(1, v.por / 100); Behavior on width { NumberAnimation { duration: 260 } } } }
            Repeater { model: v.q.tipo === "menu" ? v.q.opciones : []
                Rectangle { id: o; required property var modelData; required property int index; width: c.width; height: ot.implicitHeight + 26; radius: 16; color: v.cual === index ? "#4dffffff" : om.containsMouse ? "#26ffffff" : "#17ffffff"; border.width: 1; border.color: v.cual === index ? "#b0ffffff" : "#33ffffff"; Accessible.role: Accessible.RadioButton; Accessible.name: modelData.dice; Accessible.checked: v.cual === index; Accessible.onPressAction: v.cual = index
                    Column { id: ot; x: 16; width: parent.width - 32; anchors.verticalCenter: parent.verticalCenter; spacing: 3; Letra { width: parent.width; text: o.modelData.dice; font.weight: Font.DemiBold; wrapMode: Text.Wrap } Letra { visible: !!o.modelData.abajo; width: parent.width; text: o.modelData.abajo || ""; font.pixelSize: 14; opacity: 0.9; wrapMode: Text.Wrap } }
                    MouseArea { id: om; anchors.fill: parent; hoverEnabled: true; onClicked: v.cual = o.index; onDoubleClicked: v.acepta() } } }
            Item { width: 1; height: 4 }
            Row { visible: v.q.tipo !== "va"; anchors.right: parent.right; spacing: 10
                Boton { visible: v.q.no !== ""; implicitHeight: 40; dice: v.q.no || "Cancelar"; onToque: v.close() }
                Boton { implicitHeight: 40; fuerte: true; dice: v.q.si || "Listo"; onToque: v.acepta() } } } }
    function acepta() { if (q.tipo === "va") return; if (q.tipo === "clave") { if (tx.text) di({ clave: tx.text }); return } di(q.tipo === "menu" ? { id: q.opciones[cual].id } : { ok: true }) }
}
