import QtQuick
// Caja para escribir. «tapado» esconde lo escrito (claves).
Rectangle {
    id: c
    property alias text: t.text; property string pista; property bool tapado: false; readonly property bool activo: t.activeFocus
    signal acepta(string texto)
    function enfoca() { t.forceActiveFocus() }
    implicitHeight: 44; radius: height / 2; color: "#24ffffff"; border.width: 1; border.color: t.activeFocus ? "#b0ffffff" : "#40ffffff"; Behavior on border.color { ColorAnimation { duration: 140 } }
    TextInput { id: t; activeFocusOnTab: true; anchors { fill: parent; leftMargin: 18; rightMargin: 18 } verticalAlignment: TextInput.AlignVCenter; color: "#fff"; font.family: "Onest"; font.pixelSize: 15; clip: true; selectByMouse: true; selectionColor: ventana.acento
        echoMode: c.tapado ? TextInput.Password : TextInput.Normal; inputMethodHints: c.tapado ? Qt.ImhSensitiveData | Qt.ImhNoPredictiveText : Qt.ImhNone
        Accessible.name: c.pista; onAccepted: c.acepta(text.trim()) }
    Letra { visible: !t.text; x: 18; anchors.verticalCenter: parent.verticalCenter; text: c.pista; font.pixelSize: 15; opacity: 0.94 }
}
