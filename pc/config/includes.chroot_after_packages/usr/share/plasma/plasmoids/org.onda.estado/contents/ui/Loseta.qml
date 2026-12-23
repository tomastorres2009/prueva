import QtQuick
import QtQuick.Layouts
// Toque: prende o apaga. Clic derecho o mantener: abre sus ajustes.
Rectangle {
    id: l
    property string glifo; property string dice; property bool puesta: false; property bool flecha: false
    signal toque(); signal mas()
    Layout.fillWidth: true; Layout.preferredHeight: 78; radius: 17
    color: puesta ? "#66ffffff" : r.containsMouse ? "#2effffff" : "#1cffffff"
    border.width: 1; border.color: puesta ? "#80ffffff" : "#3cffffff"
    scale: r.pressed ? 0.95 : 1
    Behavior on color { ColorAnimation { duration: 160 } }
    Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } }
    Accessible.role: Accessible.CheckBox; Accessible.name: dice; Accessible.checked: puesta; Accessible.onPressAction: toque()
    Glifo { nombre: l.glifo; tam: 22; anchors.horizontalCenter: parent.horizontalCenter; y: 16 }
    Letra { text: l.dice; anchors { left: parent.left; right: parent.right; margins: 6; bottom: parent.bottom; bottomMargin: 14 } horizontalAlignment: Text.AlignHCenter }
    MouseArea { id: r; anchors.fill: parent; hoverEnabled: true; acceptedButtons: Qt.LeftButton | Qt.RightButton
        onClicked: e => e.button === Qt.RightButton ? l.mas() : l.toque(); onPressAndHold: l.mas() }
    // Zona de la flecha: abre la lista sin prender ni apagar.
    Rectangle { visible: l.flecha; anchors { right: parent.right; top: parent.top; margins: 6 } width: 28; height: 28; radius: 14; color: f.containsMouse ? "#40ffffff" : "#1fffffff"
        Glifo { anchors.centerIn: parent; nombre: "adelante"; tam: 14 }
        MouseArea { id: f; anchors.fill: parent; anchors.margins: -4; hoverEnabled: true; onClicked: l.mas() } }
}
