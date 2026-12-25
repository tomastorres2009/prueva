import QtQuick
import QtQuick.Layouts
Item { id: h
    property var l: []; property string cual: ""; property var cartas: []; property var cola: []; property bool vuelta: false; property bool escribe: false; property int buenas: 0; readonly property var c: cola[0] || null
    function lee() { app.manda(["mazos"], r => h.l = Array.isArray(r) ? r : []) } Component.onCompleted: lee()
    function estudia(n, todas) { app.manda(["mazo", n], r => { const hoy = Qt.formatDate(new Date(), "yyyy-MM-dd"); cual = n; cartas = r; buenas = 0; vuelta = false; cola = r.filter(x => todas || !x.toca || x.toca <= hoy).sort(() => Math.random() - 0.5) }) }
    function dije(q) { const x = c; app.manda(["respondi", cual, String(x.n), q]); vuelta = false; const r = cola.slice(1); if (q === "bien") buenas++; else r.push(x); cola = r; if (!r.length) lee() }
    Shortcut { sequence: "Space"; enabled: !!h.c && !h.escribe; onActivated: h.vuelta = !h.vuelta } Shortcut { sequence: "1"; enabled: h.vuelta; onActivated: h.dije("mal") } Shortcut { sequence: "2"; enabled: h.vuelta; onActivated: h.dije("casi") } Shortcut { sequence: "3"; enabled: h.vuelta; onActivated: h.dije("bien") }
    // --- los mazos
    ColumnLayout { visible: h.cual === "" && !h.escribe; anchors { fill: parent; bottomMargin: 18 } spacing: 12
        ListView { Layout.fillWidth: true; Layout.fillHeight: true; clip: true; spacing: 10; model: h.l; boundsBehavior: Flickable.StopAtBounds
            delegate: Rectangle { id: m; required property var modelData; property bool seguro: false; width: ListView.view.width; height: 84; radius: 20; color: "#1affffff"; border.width: 1; border.color: "#38ffffff"
                Loseta { id: lo; x: 18; lado: 46; glifo: "doble"; tono: "#7a55c0"; anchors.verticalCenter: parent.verticalCenter }
                Column { anchors { left: lo.right; leftMargin: 16; right: bs.left; rightMargin: 12; verticalCenter: parent.verticalCenter } spacing: 3; Letra { width: parent.width; text: m.modelData.nombre; font.pixelSize: 17; font.weight: Font.DemiBold } Letra { width: parent.width; font.pixelSize: 14; opacity: 0.9; text: m.modelData.cuantas + " tarjetas, " + (m.modelData.tocan ? m.modelData.tocan + " para hoy" : "nada para hoy") } }
                Row { id: bs; anchors { right: parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter } spacing: 8
                    Boton { dice: m.seguro ? "Sí, borrar" : "Borrar"; onToque: { if (!m.seguro) { m.seguro = true; return } app.manda(["borra", m.modelData.nombre], () => h.lee()) } } Boton { visible: m.seguro; dice: "Cancelar"; onToque: m.seguro = false } Boton { visible: !m.seguro; dice: "Agregar"; onToque: { no.text = m.modelData.nombre; te.text = ""; h.escribe = true; te.forceActiveFocus() } }
                    Boton { visible: !m.seguro; enabled: m.modelData.cuantas > 0; fuerte: m.modelData.tocan > 0; dice: m.modelData.tocan ? "Estudiar" : "Repasar todo"; onToque: h.estudia(m.modelData.nombre, !m.modelData.tocan) } } }
            Letra { visible: h.l.length === 0; anchors.centerIn: parent; width: Math.min(parent.width - 40, 420); horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap; text: "Escribe una pregunta y su respuesta. Onda te las pregunta justo antes de que las olvides." } }
        Boton { Layout.alignment: Qt.AlignHCenter; dice: "Hacer tarjetas"; fuerte: true; onToque: { no.text = ""; te.text = ""; h.escribe = true; no.forceActiveFocus() } } }
    // --- escribir
    ColumnLayout { visible: h.escribe; anchors { fill: parent; bottomMargin: 18 } spacing: 12
        Campo { id: no; Layout.fillWidth: true; pista: "Nombre, por ejemplo Inglés" }
        Rectangle { Layout.fillWidth: true; Layout.fillHeight: true; radius: 18; color: "#24ffffff"; border.width: 1; border.color: te.activeFocus ? "#b0ffffff" : "#40ffffff"
            Letra { visible: !te.text; x: 16; y: 14; text: "Una por renglón:\n\nhola ; hello\nRío más largo de Colombia ; Magdalena"; opacity: 0.94 }
            Flickable { id: fl; anchors { fill: parent; margins: 14 } clip: true; contentHeight: te.height; TextEdit { id: te; width: fl.width; height: Math.max(implicitHeight, fl.height); color: "#fff"; font.family: "Onest"; font.pixelSize: 16; wrapMode: TextEdit.Wrap; selectByMouse: true; selectionColor: app.acento; Accessible.name: "Tarjetas, una por renglón"; onCursorRectangleChanged: { if (cursorRectangle.y < fl.contentY) fl.contentY = cursorRectangle.y; else if (cursorRectangle.y + cursorRectangle.height > fl.contentY + fl.height) fl.contentY = cursorRectangle.y + cursorRectangle.height - fl.height } } } }
        RowLayout { spacing: 8; Letra { Layout.fillWidth: true; text: app.error; font.pixelSize: 14; color: "#ffd0c8" } Boton { dice: "Cancelar"; onToque: { h.escribe = false; app.error = "" } }
            Boton { dice: "Guardar"; fuerte: true; enabled: no.text.trim() !== "" && te.text.trim() !== ""; onToque: { sis.entrega("tarj", app.py.concat(["agrega", no.text]), te.text) } } }
        Connections { target: sis; function onLinea(id, t) { if (id !== "tarj") return; let r = {}; try { r = JSON.parse(t) } catch (e) { } app.error = r.error || ""; if (!r.error) { h.escribe = false; h.lee() } } } }
    // --- estudiar
    ColumnLayout { visible: h.cual !== "" && !h.escribe; anchors { fill: parent; bottomMargin: 18 } spacing: 14
        RowLayout { Layout.fillWidth: true; Botoncito { glifo: "atras"; dice: "Volver a los mazos"; onToque: { h.cual = ""; h.lee() } } Letra { Layout.fillWidth: true; Layout.leftMargin: 6; text: h.cual; font.weight: Font.DemiBold } Letra { text: h.c ? "Quedan " + h.cola.length : ""; opacity: 0.9 } }
        Item { Layout.fillWidth: true; Layout.fillHeight: true
            Item { id: ca; visible: !!h.c; anchors.centerIn: parent; width: Math.min(parent.width, 560); height: Math.min(parent.height, 320)
                property real g: h.vuelta ? 180 : 0; Behavior on g { NumberAnimation { duration: app.quieto ? 0 : 420; easing.type: Easing.InOutCubic } } transform: Rotation { origin.x: ca.width / 2; origin.y: ca.height / 2; axis { x: 0; y: 1; z: 0 } angle: ca.g > 90 ? ca.g - 180 : ca.g }
                Rectangle { anchors.fill: parent; radius: 28; color: ca.g > 90 ? "#40ffffff" : "#2effffff"; border.width: 1; border.color: "#59ffffff"
                    Letra { anchors { fill: parent; margins: 28 } horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter; wrapMode: Text.WordWrap; fontSizeMode: Text.Fit; minimumPixelSize: 15; font.pixelSize: 34; font.weight: Font.DemiBold; text: !h.c ? "" : ca.g > 90 ? h.c.d : h.c.f }
                    MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: h.vuelta = !h.vuelta } } }
            Column { visible: !h.c; anchors.centerIn: parent; spacing: 12; Loseta { anchors.horizontalCenter: parent.horizontalCenter; lado: 64; glifo: "si"; tono: "#1f8a66" } Letra { anchors.horizontalCenter: parent.horizontalCenter; text: "Listo por hoy"; font.pixelSize: 22; font.weight: Font.DemiBold } Letra { anchors.horizontalCenter: parent.horizontalCenter; text: h.buenas + (h.buenas === 1 ? " aprendida" : " aprendidas") } } }
        RowLayout { Layout.alignment: Qt.AlignHCenter; spacing: 10; visible: !!h.c; Boton { visible: !h.vuelta; implicitWidth: 170; implicitHeight: 42; dice: "Ver la respuesta"; fuerte: true; onToque: h.vuelta = true } Boton { visible: h.vuelta; implicitWidth: 130; implicitHeight: 42; dice: "No la sabía"; onToque: h.dije("mal") } Boton { visible: h.vuelta; implicitWidth: 130; implicitHeight: 42; dice: "Casi"; onToque: h.dije("casi") } Boton { visible: h.vuelta; implicitWidth: 130; implicitHeight: 42; dice: "La sabía"; fuerte: true; onToque: h.dije("bien") } } }
}
