import QtQuick
import QtQuick.Layouts
// Parte que se despliega con suavidad en vez de aparecer de golpe.
Item {
    id: p; property bool abierto: false; default property alias dentro: c.data
    Layout.fillWidth: true; implicitHeight: abierto ? c.implicitHeight : 0; visible: implicitHeight > 0.5 || abierto; clip: true
    Behavior on implicitHeight { enabled: !ventana.quieto; NumberAnimation { duration: 230; easing.type: Easing.OutCubic } }
    ColumnLayout { id: c; width: parent.width; spacing: 0; opacity: p.abierto ? 1 : 0; Behavior on opacity { NumberAnimation { duration: 190 } } }
}
