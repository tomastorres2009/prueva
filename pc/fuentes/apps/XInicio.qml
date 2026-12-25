import QtQuick
import QtQuick.Layouts
Item { id: h
    Connections { target: app; function onPon(t) { te.text = t; te.cursorPosition = t.length } }
    component Hojita: Rectangle { id: hj; property alias ed: ho; default property alias pie: pi.data; Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 10; radius: 24; color: "#1fffffff"; border.width: 1; border.color: ho.activeFocus && !ho.readOnly ? "#90ffffff" : "#38ffffff"
        Flickable { id: fl; anchors { fill: parent; margins: 22; bottomMargin: 66 } clip: true; contentHeight: ho.height; boundsBehavior: Flickable.StopAtBounds
            TextEdit { id: ho; width: fl.width; height: Math.max(implicitHeight, fl.height); wrapMode: TextEdit.Wrap; textFormat: TextEdit.PlainText; color: "#fff"; font.family: "Onest"; font.pixelSize: text.length > 400 ? 16 : text.length > 120 ? 19 : 23; selectByMouse: true; selectionColor: app.acento
                onCursorRectangleChanged: { if (cursorRectangle.y < fl.contentY) fl.contentY = cursorRectangle.y; else if (cursorRectangle.y + cursorRectangle.height > fl.contentY + fl.height) fl.contentY = cursorRectangle.y + cursorRectangle.height - fl.height } } }
        RowLayout { id: pi; anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 16 } spacing: 8 } }
    ColumnLayout { anchors { fill: parent; bottomMargin: 22 } spacing: 14
        RowLayout { Layout.fillWidth: true; spacing: 12
            component Idioma: Boton { id: bi; property string cual; readonly property var l: app.idiomas.map(x => ({ id: x.id, dice: x.dice + (x.esta ? "" : app.baja === x.id ? ", bajando" : ", bajar") })); Layout.fillWidth: true; Layout.preferredWidth: 10; implicitHeight: 42
                onToque: app.despliega(bi, cual === "de" ? [{ id: "solo", dice: "Detectar español o inglés" }].concat(l) : l, cual === "de" ? app.de : app.aVerdad, i => app.elige(cual, i)) }
            Idioma { cual: "de"; dice: app.de === "solo" ? "Detectar" : app.nombres[app.de] }
            Botoncito { implicitWidth: 42; implicitHeight: 42; radius: 21; glifo: "vuelta"; dice: "Al revés"; onToque: app.voltea() }
            Idioma { cual: "a"; dice: app.nombres[app.de === "solo" && ["es", "en"].indexOf(app.a) >= 0 ? (app.visto === "es" ? "en" : "es") : app.aVerdad] || "" } }
        Letra { visible: app.baja !== ""; Layout.fillWidth: true; font.pixelSize: 14; text: "Bajando " + (app.nombres[app.baja] || "").toLowerCase() + ", " + Math.round(app.va * 100) + " %" }
        RowLayout { Layout.fillWidth: true; Layout.fillHeight: true; spacing: 14
            Hojita { id: iz; ed.onTextChanged: app.texto = ed.text; ed.Accessible.name: "Texto por traducir"; Component.onCompleted: ed.forceActiveFocus()
                Letra { parent: iz; visible: !iz.ed.text; x: 22; y: 22; width: parent.width - 44; wrapMode: Text.Wrap; text: app.oye === "oye" ? "Habla, te escucho" : app.oye ? "Preparando el oído" : "Escribe, pega o habla"; font.pixelSize: 23; opacity: 0.72 }
                Boton { dice: app.oye ? "Parar" : "Hablar"; fuerte: app.oye !== ""; onToque: app.escucha() } Boton { dice: "De la pantalla"; onToque: app.pantalla() } Item { Layout.fillWidth: true } Boton { visible: iz.ed.text !== ""; dice: "Borrar"; onToque: { iz.ed.text = ""; iz.ed.forceActiveFocus() } } }
            Hojita { id: de; ed.readOnly: true; ed.text: app.sale; ed.opacity: app.ocupado ? 0.6 : 1; ed.Accessible.name: "Traducción"
                Letra { Layout.fillWidth: true; Layout.leftMargin: 6; text: app.error || (app.ocupado ? "Traduciendo" : "Sin internet: no sale de tu PC"); font.pixelSize: 13; opacity: 0.85 }
                Boton { visible: app.sale !== "" && (app.de === "solo" && app.a === "en" ? (app.visto === "es" ? "en" : "es") : app.aVerdad) === "es"; dice: app.habla ? "Callar" : "Oír"; onToque: app.lee(app.sale) } Boton { id: co; visible: app.sale !== ""; dice: "Copiar"; fuerte: true; onToque: { sis.ponTexto(app.sale); hecho.start() } SequentialAnimation { id: hecho; ScriptAction { script: co.dice = "Copiado" } PauseAnimation { duration: 1300 } ScriptAction { script: co.dice = "Copiar" } } } } } }
    property alias te: iz.ed
}
