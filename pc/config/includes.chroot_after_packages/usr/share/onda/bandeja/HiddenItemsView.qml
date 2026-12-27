import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PlasmaComponents3
import "items" as Items
// Las apps que siguen abiertas por detras: solo sus iconos, en un cuadrito, como en Windows. El nombre sale al pasar el puntero.
Item {
    id: vista
    property alias layout: rejilla
    GridView {
        id: rejilla
        readonly property int itemCount: count
        readonly property int columnas: count < 5 ? Math.max(1, count) : Math.min(5, Math.ceil(Math.sqrt(count)))
        readonly property int filas: Math.max(1, Math.ceil(count / columnas)); readonly property int lado: 44
        width: columnas * lado; height: filas * lado; anchors.centerIn: parent
        cellWidth: lado; cellHeight: lado; interactive: false; currentIndex: -1
        model: root.ondaModel
        highlight: Item { Rectangle { anchors.fill: parent; anchors.margins: 2; radius: 11; color: "#ffffff"; opacity: 0.18 } }
        highlightMoveDuration: 0
        delegate: Item { id: c; width: rejilla.lado; height: rejilla.lado; required property int index; required property var model
            HoverHandler { onHoveredChanged: rejilla.currentIndex = hovered ? c.index : -1 }
            Items.ItemLoader { anchors.fill: parent; index: c.index; model: c.model } }
        keyNavigationEnabled: true; activeFocusOnTab: true
        onActiveFocusChanged: if (!activeFocus) currentIndex = -1
    }
}
