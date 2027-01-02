import QtQuick
Rectangle {
    id: i
    property bool puesto: false; property string dice; signal toque(bool si)
    implicitWidth: 44; implicitHeight: 26; radius: 13; color: puesto ? ventana.acento : "#3bffffff"; border.width: 1; border.color: "#26ffffff"
    Behavior on color { ColorAnimation { duration: 200 } }
    Accessible.role: Accessible.CheckBox; Accessible.name: dice; Accessible.checkable: true; Accessible.checked: puesto; Accessible.onPressAction: if (enabled) toque(!puesto); Accessible.onToggleAction: if (enabled) toque(!puesto)
    activeFocusOnTab: true; Keys.onSpacePressed: toque(!puesto)
    Rectangle { anchors.fill: parent; anchors.margins: -3; radius: 16; color: "transparent"; border.width: 2; border.color: "#c0ffffff"; visible: i.activeFocus }
    Rectangle { // la perilla se estira mientras se aprieta, como en macOS
        width: m.pressed ? 25 : 20; height: 20; radius: 10; color: "white"; y: 3; x: i.puesto ? i.width - width - 3 : 3
        Behavior on x { SpringAnimation { spring: 5.5; damping: 0.42; epsilon: 0.2 } }
        Behavior on width { NumberAnimation { duration: 130 } }
    }
    MouseArea { id: m; anchors.fill: parent; anchors.margins: -6; onClicked: i.toque(!i.puesto) }
}
