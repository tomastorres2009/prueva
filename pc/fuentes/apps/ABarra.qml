import QtQuick
import QtQuick.Layouts
// Lo de abajo cuando otra app pide un archivo: el nombre, que tipos se ven, y aceptar o cancelar.
RowLayout { id: b; spacing: 10
    readonly property var q: app.encargo || ({}); readonly property bool guarda: q.modo === "guardar"; readonly property var v: app.marcados
    Rectangle { visible: b.guarda; Layout.fillWidth: true; Layout.preferredHeight: 42; radius: 14; color: "#24ffffff"; border.width: 1; border.color: n.activeFocus ? "#b0ffffff" : "#40ffffff"
        TextInput { id: n; anchors { fill: parent; leftMargin: 16; rightMargin: 16 } verticalAlignment: TextInput.AlignVCenter; color: "#fff"; font.family: "Onest"; font.pixelSize: 15; clip: true; selectByMouse: true; selectionColor: app.acento; maximumLength: 240; text: app.comoSeLlama; onTextEdited: app.comoSeLlama = text; onAccepted: app.listoEncargo(); Accessible.role: Accessible.EditableText; Accessible.name: "Nombre del archivo"
            Component.onCompleted: if (b.guarda) { forceActiveFocus(); const p = text.lastIndexOf("."); select(0, p > 0 ? p : text.length) }
            Connections { target: app; function onComoSeLlamaChanged() { if (n.text !== app.comoSeLlama) n.text = app.comoSeLlama } } }
        Letra { visible: !n.text; x: 16; anchors.verticalCenter: parent.verticalCenter; text: "Nombre del archivo"; opacity: 0.85 } }
    Letra { visible: !b.guarda; Layout.fillWidth: true; font.pixelSize: 14; opacity: 0.94; elide: Text.ElideMiddle; text: b.q.modo === "carpeta" ? (b.v.length && b.v[0].d ? "Carpeta: " + b.v[0].n : app.ruta[0] === "/" ? "Esta carpeta: " + app.titulo(app.ruta) : "Entra a una carpeta") : !b.v.length ? (b.q.varios ? "Con Ctrl eliges varios" : "") : b.v.length === 1 ? b.v[0].n : b.v.length + " elegidos" }
    Boton { id: tipos; visible: !!b.q.filtros && b.q.filtros.length > 1; implicitHeight: 40; Layout.maximumWidth: 260; dice: b.q.filtros && b.q.filtros[app.filtro] ? b.q.filtros[app.filtro].dice : ""; onToque: app.menuEn(tipos, 0, -8, b.q.filtros.map((f, i) => ({ id: "f" + i, dice: f.dice, glifo: i === app.filtro ? "si" : "" })), x => app.filtro = Number(x.slice(1))) }
    Boton { implicitHeight: 40; dice: "Cancelar"; onToque: app.close() }
    Boton { implicitHeight: 40; fuerte: true; dice: b.q.boton || (b.guarda ? "Guardar" : b.q.modo === "carpeta" ? "Elegir esta carpeta" : "Abrir"); onToque: app.listoEncargo() }
}
