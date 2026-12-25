import QtQuick
Item { id: w
    Letra { x: 20; y: 16; text: "Notas"; font.pixelSize: 16; font.weight: Font.DemiBold }
    Flickable { id: f; anchors { fill: parent; topMargin: 44; margins: 18; bottomMargin: 14 } contentHeight: te.implicitHeight; clip: true; boundsBehavior: Flickable.StopAtBounds
        TextEdit { id: te; width: f.width; height: Math.max(implicitHeight, f.height); wrapMode: TextEdit.Wrap; color: "#fff"; selectionColor: "#e2503a"; font.family: "Onest"; font.pixelSize: 15; textFormat: TextEdit.PlainText; text: raiz.conf.nota; Accessible.name: "Notas"; onActiveFocusChanged: if (activeFocus) raiz.escribe(); else guarda.triggered(); onTextChanged: guarda.restart(); Keys.onEscapePressed: focus = false
            onCursorRectangleChanged: { const r = cursorRectangle; if (r.y < f.contentY) f.contentY = r.y; else if (r.y + r.height > f.contentY + f.height) f.contentY = r.y + r.height - f.height } }
        Timer { id: guarda; interval: 700; onTriggered: if (raiz.conf.nota !== te.text) raiz.conf.nota = te.text } }
    MouseArea { anchors.fill: f; cursorShape: Qt.IBeamCursor; onPressed: m => { raiz.escribe(); te.forceActiveFocus(); m.accepted = false } }
    Letra { visible: !te.text; x: 18; y: 44; text: "Escribe aquí"; font.pixelSize: 15; opacity: 0.94 } }
