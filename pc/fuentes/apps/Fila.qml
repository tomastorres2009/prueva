import QtQuick
import QtQuick.Layouts
// Renglon de una tarjeta. Con «valor» muestra texto y flecha; lo que se ponga adentro va a la derecha.
Item {
    id: f
    property string dice; property string abajo; property string valor; property bool flecha: false; property bool linea: true
    default property alias dentro: der.data
    signal toque()
    Layout.fillWidth: true; implicitHeight: abajo !== "" ? 54 : 44
    Accessible.role: flecha ? Accessible.Button : Accessible.Row; Accessible.name: dice + (valor ? ", " + valor : ""); Accessible.onPressAction: if (flecha && enabled) toque()
    activeFocusOnTab: flecha; Keys.onReturnPressed: if (flecha) toque(); Keys.onSpacePressed: if (flecha) toque()
    Rectangle { visible: f.linea; width: parent.width; height: 1; color: "#1cffffff" }
    Rectangle { anchors { fill: parent; leftMargin: -9; rightMargin: -9; topMargin: 2; bottomMargin: 1 } radius: 11; color: "#ffffff"; opacity: f.flecha && m.containsMouse ? (m.pressed ? 0.2 : 0.11) : 0; Behavior on opacity { NumberAnimation { duration: 130 } }
        }
    Rectangle { anchors { fill: parent; leftMargin: -9; rightMargin: -9 } radius: 11; color: "transparent"; border.width: 2; border.color: "#c0ffffff"; visible: f.activeFocus }
    MouseArea { id: m; anchors.fill: parent; hoverEnabled: true; enabled: f.flecha; onClicked: f.toque() }
    Column { anchors { left: parent.left; right: der.left; rightMargin: 12; verticalCenter: parent.verticalCenter } spacing: 1
        Letra { width: parent.width; text: f.dice }
        Letra { width: parent.width; visible: f.abajo !== ""; text: f.abajo; font.pixelSize: 13; font.weight: Font.Normal; opacity: 0.94 } }
    Row { id: der; anchors { right: parent.right; verticalCenter: parent.verticalCenter } spacing: 6
        Letra { visible: f.valor !== ""; text: f.valor; width: Math.min(implicitWidth, f.width * 0.58); font.pixelSize: 14; opacity: 0.94; anchors.verticalCenter: parent ? parent.verticalCenter : undefined }
        Glifo { visible: f.flecha; nombre: "adelante"; tam: 14; grosor: 2.4; opacity: 0.8; anchors.verticalCenter: parent ? parent.verticalCenter : undefined } }
}
