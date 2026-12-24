import QtQuick
import QtQuick.Layouts
// Pagina: algo ancho arriba (opcional) y dos columnas de tarjetas.
Flickable {
    id: h
    property alias arriba: ancha.data; property alias izquierda: izq.data; property alias derecha: der.data
    contentHeight: todo.implicitHeight + 20; clip: true; boundsBehavior: Flickable.StopAtBounds
    ColumnLayout { id: todo; width: h.width - 6; spacing: 14
        ColumnLayout { id: ancha; Layout.fillWidth: true; spacing: 14; visible: children.length > 0 }
        // Si lo de arriba esta plegado, no deja su hueco.
        RowLayout { Layout.fillWidth: true; Layout.topMargin: ancha.visible && ancha.implicitHeight < 1 ? -14 : 0; spacing: 14; uniformCellSizes: true
            ColumnLayout { id: izq; Layout.fillWidth: true; Layout.preferredWidth: 100; Layout.alignment: Qt.AlignTop; spacing: 14 }
            ColumnLayout { id: der; Layout.fillWidth: true; Layout.preferredWidth: 100; Layout.alignment: Qt.AlignTop; spacing: 14 } } }
    Rectangle { visible: h.contentHeight > h.height + 4; parent: h; x: h.width - 4; width: 4; radius: 2; color: "#66ffffff"
        height: h.height * h.height / h.contentHeight; y: h.visibleArea.yPosition * h.height; opacity: h.moving ? 1 : 0.4; Behavior on opacity { NumberAnimation { duration: 200 } } }
}
