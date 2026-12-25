import QtQuick
import QtQuick.Layouts
Item { id: h
    property bool seguro: false; readonly property bool h24: String(sis.lee("ondarc", "Hora", "h24", false)) === "true"
    readonly property var muestra: { const p = app.plano(b.text).split(" ").filter(x => x); return (app.l || []).filter(x => { const t = app.plano(x.todo); return p.every(q => t.indexOf(q) >= 0) }) }
    function cuando(s) { const d = new Date(s * 1000), n = new Date(), ayer = new Date(n.getFullYear(), n.getMonth(), n.getDate() - 1); return d.toDateString() === n.toDateString() ? (h24 ? Qt.formatTime(d, "HH:mm") : (d.getHours() + 11) % 12 + 1 + Qt.formatTime(d, ":mm") + (d.getHours() < 12 ? " a. m." : " p. m.")) : d.toDateString() === ayer.toDateString() ? "Ayer" : Qt.formatDate(d, "dd/MM/yyyy") }
    Connections { target: app; function onEscribe() { te.forceActiveFocus() } function onCualChanged() { h.seguro = false } }
    RowLayout { anchors { fill: parent; bottomMargin: 22 } spacing: 16
        ColumnLayout { Layout.preferredWidth: 270; Layout.maximumWidth: 270; Layout.fillHeight: true; spacing: 10
            RowLayout { Layout.fillWidth: true; spacing: 8; Campo { id: b; Layout.fillWidth: true; implicitHeight: 38; pista: "Buscar" } Botoncito { implicitWidth: 38; implicitHeight: 38; radius: 19; glifo: "mas"; dice: "Nota nueva"; color: app.acento; tinta: "white"; onToque: app.nueva() } }
            ListView { id: li; Layout.fillWidth: true; Layout.fillHeight: true; clip: true; spacing: 6; model: h.muestra; boundsBehavior: Flickable.StopAtBounds
                delegate: Rectangle { id: f; required property var modelData; readonly property bool esta: modelData.id === app.cual; width: li.width; height: 74; radius: 18; color: esta ? "#59ffffff" : z.containsMouse ? "#2effffff" : "#1affffff"; border.width: esta ? 1 : 0; border.color: "#73ffffff"; Behavior on color { ColorAnimation { duration: 130 } } Accessible.role: Accessible.ListItem; Accessible.name: modelData.titulo; Accessible.onPressAction: app.cual = modelData.id
                    Letra { x: 15; y: 10; width: parent.width - (f.modelData.id && app.pegadas.indexOf(f.modelData.id) >= 0 ? 48 : 30); text: f.modelData.titulo; font.weight: Font.DemiBold } Letra { x: 15; y: 30; width: parent.width - 30; text: f.modelData.resto || "Sin más texto"; font.pixelSize: 13; opacity: 0.85 } Letra { x: 15; y: 49; text: h.cuando(f.modelData.en); font.pixelSize: 12; opacity: 0.78 }
                    Glifo { visible: app.pegadas.indexOf(f.modelData.id) >= 0; anchors { right: parent.right; rightMargin: 14 } y: 12; nombre: "pin"; tam: 15 } MouseArea { id: z; anchors.fill: parent; hoverEnabled: true; onClicked: { app.baja(); app.cual = f.modelData.id } onDoubleClicked: app.pega(f.modelData.id) } }
                Letra { visible: !!app.l && !h.muestra.length; anchors.centerIn: parent; text: b.text ? "No encontré nada con eso" : "Aún no hay notas"; opacity: 0.85 } } }
        Rectangle { Layout.fillWidth: true; Layout.fillHeight: true; radius: 22; color: "#1fffffff"; border.width: 1; border.color: te.activeFocus ? "#80ffffff" : "#38ffffff"
            Flickable { id: fl; visible: !!app.esta; anchors { fill: parent; margins: 22; bottomMargin: 62 } clip: true; contentHeight: te.height; boundsBehavior: Flickable.StopAtBounds
                TextEdit { id: te; width: fl.width; height: Math.max(implicitHeight, fl.height); wrapMode: TextEdit.Wrap; textFormat: TextEdit.PlainText; color: "#fff"; font.family: "Onest"; font.pixelSize: 17; selectByMouse: true; selectionColor: app.acento; Accessible.name: "Texto de la nota"
                    property string de: ""; readonly property string fuera: app.esta ? app.esta.todo : ""; function pone() { if (de !== app.cual || fuera !== text) { const p = de === app.cual ? cursorPosition : 0; de = ""; text = fuera; de = app.cual; cursorPosition = Math.min(p || (activeFocus ? text.length : 0), text.length) } }
                    onFueraChanged: pone(); Component.onCompleted: pone(); onTextChanged: if (de && de === app.cual && text !== fuera) app.cambia(de, text)
                    onCursorRectangleChanged: { if (cursorRectangle.y < fl.contentY) fl.contentY = cursorRectangle.y; else if (cursorRectangle.y + cursorRectangle.height > fl.contentY + fl.height) fl.contentY = cursorRectangle.y + cursorRectangle.height - fl.height } }
                Letra { visible: !te.text; text: "Escribe aquí"; font.pixelSize: 17; opacity: 0.75 } }
            Column { visible: !!app.l && !app.esta; anchors.centerIn: parent; spacing: 12; Letra { anchors.horizontalCenter: parent.horizontalCenter; text: "Lo que quieras recordar"; font.pixelSize: 19; font.weight: Font.DemiBold } Boton { anchors.horizontalCenter: parent.horizontalCenter; dice: "Escribir la primera"; fuerte: true; onToque: app.nueva() } }
            RowLayout { visible: !!app.esta; anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 14 } spacing: 8
                Letra { Layout.fillWidth: true; Layout.leftMargin: 8; text: app.error || "Se guarda sola"; font.pixelSize: 13; opacity: 0.85 }
                Boton { visible: h.seguro; dice: "Dejarla"; onToque: h.seguro = false } Boton { dice: h.seguro ? "Sí, a la papelera" : "Eliminar"; fuerte: h.seguro; onToque: if (h.seguro || !app.esta.todo.trim()) { h.seguro = false; app.borra(app.cual) } else h.seguro = true }
                Boton { dice: app.pegadas.indexOf(app.cual) >= 0 ? "Despegar" : "Pegar en la pantalla"; onToque: app.pegadas.indexOf(app.cual) >= 0 ? app.despega(app.cual) : app.pega(app.cual) } } } }
}
