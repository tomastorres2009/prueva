import QtQuick
import QtQuick.Layouts
// Toque: prende o apaga. Clic derecho o mantener: abre sus ajustes.
Tarjeta {
    id: l
    property string glifo; property string dice; property bool puesta: false; property color tono: "#ff5a3c"
    signal toque(); signal mas()
    Layout.fillWidth: true; Layout.preferredHeight: 75; color: r.containsMouse ? "#33ffffff" : "#1fffffff"
    Accessible.role: Accessible.CheckBox; Accessible.name: dice; Accessible.checked: puesta; Accessible.onPressAction: toque()
    activeFocusOnTab: true; Keys.onSpacePressed: toque(); Keys.onReturnPressed: toque()
    Rectangle { anchors.fill: parent; radius: 22; color: "transparent"; border.width: 2; border.color: "#c0ffffff"; visible: l.activeFocus }
    Circulo { glifo: l.glifo; puesto: l.puesta; tono: l.tono; anchors.horizontalCenter: parent.horizontalCenter; y: 9; scale: r.pressed ? 0.86 : 1 }
    Letra { text: l.dice; font.pixelSize: 12; anchors { left: parent.left; right: parent.right; margins: 3; bottom: parent.bottom; bottomMargin: 8 } horizontalAlignment: Text.AlignHCenter }
    MouseArea { id: r; anchors.fill: parent; hoverEnabled: true; acceptedButtons: Qt.LeftButton | Qt.RightButton; onClicked: e => e.button === Qt.RightButton ? l.mas() : l.toque(); onPressAndHold: l.mas() }
}
