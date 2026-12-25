import QtQuick
// Circulo que enciende + nombre y estado. Tocar el texto abre los detalles, si hay.
Item {
    id: l; property alias glifo: c.glifo; property alias puesto: c.puesto; property alias tono: c.tono; property string dice; property string estado; property bool abre: false
    signal toque(); signal mas()
    implicitHeight: 46
    Accessible.role: Accessible.CheckBox; Accessible.name: dice + ", " + estado; Accessible.checked: puesto; Accessible.onPressAction: toque()
    activeFocusOnTab: true; Keys.onSpacePressed: toque(); Keys.onReturnPressed: abre ? mas() : toque()
    Rectangle { anchors.fill: parent; radius: 16; color: "#ffffff"; opacity: t.containsMouse ? 0.12 : 0; border.width: l.activeFocus ? 2 : 0; Behavior on opacity { NumberAnimation { duration: 130 } } }
    Rectangle { anchors.fill: parent; radius: 16; color: "transparent"; border.width: 2; border.color: "#c0ffffff"; visible: l.activeFocus }
    MouseArea { id: t; anchors.fill: parent; hoverEnabled: true; acceptedButtons: Qt.LeftButton | Qt.RightButton; onClicked: e => l.abre || e.button === Qt.RightButton ? l.mas() : l.toque() }
    Circulo { id: c; x: 5; anchors.verticalCenter: parent.verticalCenter; onToque: l.toque() }
    Column { anchors { left: c.right; leftMargin: 10; right: fl.visible ? fl.left : parent.right; rightMargin: 4; verticalCenter: parent.verticalCenter }
        Letra { width: parent.width; text: l.dice; font.pixelSize: 14; font.weight: Font.DemiBold }
        Letra { width: parent.width; text: l.estado; font.pixelSize: 12; opacity: 0.94 } }
    Glifo { id: fl; visible: l.abre; nombre: "adelante"; tam: 13; grosor: 2.4; opacity: 0.75; anchors { right: parent.right; rightMargin: 7; verticalCenter: parent.verticalCenter } }
}
