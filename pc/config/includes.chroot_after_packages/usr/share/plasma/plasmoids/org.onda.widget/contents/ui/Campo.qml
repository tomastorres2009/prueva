import QtQuick
Rectangle { id: c; property string pista; signal listo(string t); property alias texto: ti.text; height: 36; radius: 18; color: "#26ffffff"; border.width: 1; border.color: ti.activeFocus ? "#b0ffffff" : "#33ffffff"
    TextInput { id: ti; anchors { fill: parent; leftMargin: 15; rightMargin: 15 } verticalAlignment: TextInput.AlignVCenter; color: "#fff"; font.family: "Onest"; font.pixelSize: 14; clip: true; Accessible.name: c.pista; onAccepted: { const t = text.trim(); if (t) { c.listo(t); text = "" } } Keys.onEscapePressed: focus = false; onActiveFocusChanged: if (activeFocus) raiz.escribe() }
    Letra { visible: !ti.text; x: 15; anchors.verticalCenter: parent.verticalCenter; text: c.pista; font.pixelSize: 14; opacity: 0.85 }
    MouseArea { anchors.fill: parent; cursorShape: Qt.IBeamCursor; onPressed: m => { raiz.escribe(); ti.forceActiveFocus(); m.accepted = false } } }
