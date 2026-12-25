import QtQuick
import QtQuick.Layouts
Rectangle {
    id: t
    property string titulo; default property alias dentro: col.data
    Layout.fillWidth: true; implicitHeight: col.implicitHeight + 22; radius: 20; color: Application.styleHints.colorScheme === 1 ? "\x237affffff" : "\x231affffff"; border.width: 1; border.color: "#38ffffff"
    ColumnLayout { id: col; anchors { left: parent.left; right: parent.right; top: parent.top; leftMargin: 17; rightMargin: 17; topMargin: 13 } spacing: 0
        Letra { visible: t.titulo !== ""; text: t.titulo; font.pixelSize: 16; font.weight: Font.DemiBold; Layout.bottomMargin: 8; Layout.fillWidth: true } }
}
