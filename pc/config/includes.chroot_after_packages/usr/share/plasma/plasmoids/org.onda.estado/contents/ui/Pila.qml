import QtQuick
Item {
    property int carga: 0; property bool enchufada: false
    implicitWidth: 25; implicitHeight: 13; width: implicitWidth; height: implicitHeight
    Rectangle { width: 22; height: 13; radius: 4; color: "transparent"; border.width: 1.6; border.color: "#ffffff"
        Rectangle { x: 3; y: 3; height: 7; radius: 2; width: Math.max(2, 16 * parent.parent.carga / 100); color: parent.parent.enchufada ? "#7ff0a2" : parent.parent.carga <= 15 ? "#ff8a75" : "#ffffff" } }
    Rectangle { x: 23; y: 4; width: 2; height: 5; radius: 1; color: "#ffffff" }
}
