import QtQuick
import QtQuick.Layouts
// Con que teclado se escribe: se cambia de un toque.
ColumnLayout { id: p
    property var lista: []; property int cual: 0; signal elige(int i); signal mas(); spacing: 4
    Letra { text: "Idioma del teclado"; font.pixelSize: 17; font.weight: Font.DemiBold; Layout.leftMargin: 10; Layout.topMargin: 6; Layout.bottomMargin: 6 }
    component Ren: Rectangle { id: r; property string sigla; property string dice; property string abajo; property bool es: false; signal toque(); Layout.fillWidth: true; implicitHeight: abajo ? 58 : 46; radius: 16; color: rm.pressed ? "#4dffffff" : es ? "#33ffffff" : rm.containsMouse ? "#1fffffff" : "transparent"; Behavior on color { ColorAnimation { duration: 120 } } Accessible.role: Accessible.Button; Accessible.name: dice + (abajo ? ", " + abajo : ""); Accessible.onPressAction: toque()
        Rectangle { visible: r.es; width: 3.5; height: 24; radius: 2; color: "#ff8f7d"; anchors.verticalCenter: parent.verticalCenter }
        Letra { visible: r.sigla !== ""; x: 16; text: r.sigla; font.pixelSize: 15; font.weight: Font.DemiBold; anchors.verticalCenter: parent.verticalCenter }
        Column { x: r.sigla ? 72 : 16; width: parent.width - x - 14; anchors.verticalCenter: parent.verticalCenter; Letra { width: parent.width; text: r.dice; font.pixelSize: 15 } Letra { visible: r.abajo !== ""; width: parent.width; text: r.abajo; opacity: 0.94 } }
        MouseArea { id: rm; anchors.fill: parent; hoverEnabled: true; onClicked: r.toque() } }
    Repeater { model: p.lista; Ren { required property var modelData; required property int index; sigla: modelData.a; dice: modelData.idioma; abajo: modelData.lugar; es: index === p.cual; onToque: p.elige(index) } }
    Letra { visible: p.lista.length > 1; text: "También con Windows + Espacio"; opacity: 0.94; Layout.leftMargin: 16; Layout.topMargin: 4 }
    Rectangle { Layout.fillWidth: true; Layout.topMargin: 6; Layout.bottomMargin: 2; implicitHeight: 1; color: "#26ffffff" }
    Ren { dice: p.lista.length > 1 ? "Más opciones de teclado" : "Agregar otro idioma"; onToque: p.mas() }
}
