import QtQuick
import QtQuick.Layouts
Rectangle { visible: app.nota !== ""; Layout.fillWidth: true; implicitHeight: 46; radius: 16; color: "#33ffffff"; border.width: 1; border.color: "#59ffffff"
    Letra { x: 18; width: parent.width - 36; anchors.verticalCenter: parent.verticalCenter; text: app.nota } }
