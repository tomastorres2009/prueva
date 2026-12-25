import QtQuick
import QtQuick.Layouts
// Lo de toda la PC, junto en un solo lugar. Cada renglon abre su pagina.
Hoja {
    component Va: Item { id: v; property string va; readonly property var s: ventana.secciones.find(x => x.id === va) || ({}); property bool linea: true
        Layout.fillWidth: true; implicitHeight: 58; activeFocusOnTab: true; Keys.onReturnPressed: ventana.pagina = va; Keys.onSpacePressed: ventana.pagina = va
        Accessible.role: Accessible.Button; Accessible.name: s.dice || ""; Accessible.onPressAction: ventana.pagina = va
        Rectangle { visible: v.linea; width: parent.width; height: 1; color: "#1cffffff" }
        Rectangle { anchors { fill: parent; leftMargin: -9; rightMargin: -9; topMargin: 2; bottomMargin: 1 } radius: 13; color: "#ffffff"; opacity: z.pressed ? 0.2 : z.containsMouse ? 0.11 : 0; Behavior on opacity { NumberAnimation { duration: 130 } } }
        Rectangle { anchors { fill: parent; leftMargin: -9; rightMargin: -9 } radius: 13; color: "transparent"; border.width: 2; border.color: "#c0ffffff"; visible: v.activeFocus }
        Loseta { id: l; lado: 34; glifo: v.s.glifo || "info"; tono: v.s.tono || "#50505e"; anchors.verticalCenter: parent.verticalCenter }
        Column { anchors { left: l.right; leftMargin: 13; right: f.left; rightMargin: 10; verticalCenter: parent.verticalCenter }
            Letra { width: parent.width; text: v.s.dice || "" } Letra { width: parent.width; text: v.s.sub || ""; font.pixelSize: 13; font.weight: Font.Normal; opacity: 0.8 } }
        Glifo { id: f; nombre: "adelante"; tam: 14; grosor: 2.4; opacity: 0.8; anchors { right: parent.right; verticalCenter: parent.verticalCenter } }
        MouseArea { id: z; anchors.fill: parent; hoverEnabled: true; onClicked: ventana.pagina = v.va } }
    izquierda: [ Tarjeta { Va { va: "acerca"; linea: false } Va { va: "actualizar" } Va { va: "espacio" } } ]
    derecha: [ Tarjeta { Va { va: "fecha"; linea: false } Va { va: "impresoras" } Va { va: "windows" } Va { va: "nube" } } ]
}
