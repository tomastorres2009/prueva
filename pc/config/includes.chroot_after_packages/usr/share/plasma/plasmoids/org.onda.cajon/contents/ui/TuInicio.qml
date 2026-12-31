import QtQuick
import org.kde.plasma.plasmoid
// El panel «Tu inicio»: aparece solo mientras se edita.
Item { id: t
    readonly property var c: Plasmoid.configuration
    readonly property var tamanos: [{ v: 54, d: "Pequeños" }, { v: 70, d: "Medianos" }, { v: 88, d: "Grandes" }]
    component Linea: Item { property string dice; default property alias lo: der.data; width: col.width; height: 43; Rectangle { width: parent.width; height: 1; color: "#26ffffff" } Letra { anchors.verticalCenter: parent.verticalCenter; text: parent.dice; font.pixelSize: 14 } Item { id: der; anchors { right: parent.right; top: parent.top; bottom: parent.bottom } width: 130 } }
    component Llave: Linea { id: ll; property string clave
        Rectangle { id: r; readonly property bool si: t.c[ll.clave]; anchors { right: parent.right; verticalCenter: parent.verticalCenter } width: 46; height: 27; radius: 14; color: si ? "#e2503a" : "#40ffffff"; border.width: 1; border.color: "#50ffffff"; Behavior on color { ColorAnimation { duration: 150 } }
            Accessible.role: Accessible.CheckBox; Accessible.name: ll.dice; Accessible.checked: si; Accessible.onPressAction: t.c[ll.clave] = !si
            Rectangle { width: 21; height: 21; radius: 11; y: 3; x: r.si ? 22 : 3; Behavior on x { NumberAnimation { duration: 170; easing.type: Easing.OutCubic } } } MouseArea { anchors.fill: parent; anchors.margins: -6; onClicked: t.c[ll.clave] = !r.si } } }
    // Menos y mas, con el valor en medio.
    component Pasos: Linea { id: pa; property string valor; property bool menos: true; property bool mas: true; signal cambia(int d)
        Row { anchors { right: parent.right; verticalCenter: parent.verticalCenter } spacing: 6
            Repeater { model: [-1, 0, 1]
                Item { id: b; required property int modelData; readonly property bool puede: modelData < 0 ? pa.menos : pa.mas; width: modelData ? 28 : 74; height: 28; anchors.verticalCenter: parent.verticalCenter
                    Letra { visible: !b.modelData; anchors.centerIn: parent; text: pa.valor; font.pixelSize: 14 }
                    Rectangle { visible: !!b.modelData; anchors.fill: parent; radius: 14; opacity: b.puede ? 1 : 0.4; color: bm.containsMouse ? "#50ffffff" : "#2effffff"; border.width: 1; border.color: "#50ffffff"
                        Rectangle { anchors.centerIn: parent; width: 11; height: 2; radius: 1 } Rectangle { visible: b.modelData > 0; anchors.centerIn: parent; width: 2; height: 11; radius: 1 }
                        Accessible.role: Accessible.Button; Accessible.name: pa.dice + (b.modelData > 0 ? ": más" : ": menos"); Accessible.onPressAction: pa.cambia(b.modelData)
                        MouseArea { id: bm; anchors.fill: parent; hoverEnabled: true; enabled: b.puede; onClicked: pa.cambia(b.modelData) } } } } } }
    Column { id: col; width: parent.width
        Letra { text: "Tu inicio"; font.pixelSize: 17; font.weight: Font.DemiBold }
        Item { width: 1; height: 13 }
        Row { width: parent.width; spacing: 9
            Repeater { model: [{ v: "ventana", d: "Ventana", r: Qt.rect(.26, .22, .48, .52) }, { v: "completo", d: "Completo", r: Qt.rect(.07, .09, .86, .82) }, { v: "lista", d: "Lista", r: Qt.rect(.09, .12, .28, .72) }]
                Item { id: fo; required property var modelData; readonly property bool es: t.c.forma === modelData.v; width: (col.width - 18) / 3; height: 86
                    Accessible.role: Accessible.RadioButton; Accessible.name: modelData.d; Accessible.checked: es; Accessible.onPressAction: t.c.forma = modelData.v
                    Rectangle { id: mi; width: parent.width; height: 58; radius: 13; color: "#2effffff"; border.width: fo.es ? 2.5 : 1; border.color: fo.es ? "#ff8a66" : "#50ffffff"; scale: fm.pressed ? 0.95 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } }
                        Rectangle { x: fo.modelData.r.x * mi.width; y: fo.modelData.r.y * mi.height; width: fo.modelData.r.width * mi.width; height: fo.modelData.r.height * mi.height; radius: 6; color: "#d8ffffff" } }
                    Letra { anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom } text: fo.modelData.d; font.pixelSize: 13 }
                    MouseArea { id: fm; anchors.fill: parent; onClicked: t.c.forma = fo.modelData.v } } } }
        Item { width: 1; height: 12 }
        Pasos { readonly property int i: Math.max(0, t.tamanos.findIndex(x => x.v === t.c.icono)); dice: "Iconos"; valor: t.tamanos[i].d; menos: i > 0; mas: i < 2; onCambia: d => t.c.icono = t.tamanos[i + d].v }
        Pasos { visible: t.c.forma !== "lista"; dice: "Columnas"; valor: t.c.columnas; menos: t.c.columnas > 4; mas: t.c.columnas < 10; onCambia: d => t.c.columnas = t.c.columnas + d }
        Llave { dice: "Carpetas"; clave: "carpetas" }
        Llave { dice: "Recientes"; clave: "recientes" }
        Llave { dice: "Sugerencias"; clave: "sugerencias" }
        Llave { visible: t.c.forma !== "lista"; dice: "Celular al lado"; clave: "celular" }
        Llave { dice: "Buscar en la barra"; clave: "buscar" }
        Linea { id: lo; dice: "Ordenar"; readonly property bool gusto: t.c.ordenar === "gusto"
            Rectangle { anchors { right: parent.right; verticalCenter: parent.verticalCenter } width: og.implicitWidth + 26; height: 29; radius: 14; color: om.containsMouse ? "#50ffffff" : "#2effffff"; border.width: 1; border.color: "#50ffffff"; Letra { id: og; anchors.centerIn: parent; text: lo.gusto ? "A mi gusto" : "Por nombre"; font.pixelSize: 14 }
                Accessible.role: Accessible.Button; Accessible.name: "Ordenar: " + og.text; Accessible.onPressAction: t.c.ordenar = lo.gusto ? "nombre" : "gusto"
                MouseArea { id: om; anchors.fill: parent; hoverEnabled: true; onClicked: t.c.ordenar = lo.gusto ? "nombre" : "gusto" } } }
        Item { width: 1; height: 8 }
        Letra { width: parent.width; wrapMode: Text.WordWrap; elide: Text.ElideNone; font.pixelSize: 13; opacity: 0.9; text: t.c.carpetas ? "Arrastra para mover. Suelta una app encima de otra y se vuelven carpeta." : "Arrastra para mover las apps." } }
}
