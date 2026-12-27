import QtQuick
import QtQuick.Layouts
Flickable {
    id: h; contentHeight: c.implicitHeight + 20; clip: true; boundsBehavior: Flickable.StopAtBounds
    property string nombre: ""; property string foto: ""; property string equipo: ""; property int pendientes: -1
    Component.onCompleted: {
        sis.corre("n=$(getent passwd $(id -un) | cut -d: -f5 | cut -d, -f1); echo \"${n:-$(id -un)}\"", t => h.nombre = t.charAt(0).toUpperCase() + t.slice(1))
        sis.corre("f=/var/lib/AccountsService/icons/$(id -un); [ -r $f ] && echo $f", t => h.foto = t)
        sis.corre(". /etc/os-release; m=$(cat /sys/class/dmi/id/product_name 2>/dev/null | sed 's/\\([^ _]*\\)_\\1$/\\1/'); echo \"${m:+$m, }Onda ${VERSION%% *}\"", t => h.equipo = t)
        sis.corre("LC_ALL=C apt list --upgradable 2>/dev/null | grep -c /", t => h.pendientes = Number(t))
    }
    ColumnLayout { id: c; width: h.width - 6; spacing: 14
        Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 88; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#40ffffff"
            MouseArea { id: zc; anchors.fill: parent; hoverEnabled: true; onClicked: ventana.pagina = "cuenta"; Accessible.role: Accessible.Button; Accessible.name: "Usuario y contraseña"; Accessible.onPressAction: ventana.pagina = "cuenta"; Rectangle { anchors.fill: parent; radius: 22; color: "#ffffff"; opacity: zc.pressed ? 0.12 : zc.containsMouse ? 0.06 : 0 } }
            Cara { id: cara; x: 18; lado: 58; nombre: h.nombre; foto: h.foto; anchors.verticalCenter: parent.verticalCenter }
            Column { anchors { left: cara.right; leftMargin: 14; right: dia.left; rightMargin: 12; verticalCenter: parent.verticalCenter } spacing: 2
                Letra { width: parent.width; text: h.nombre; font.pixelSize: 19; font.weight: Font.DemiBold }
                Letra { width: parent.width; text: h.equipo; font.pixelSize: 14; opacity: 0.94 } }
            Boton { id: dia; anchors { right: parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter } visible: h.pendientes >= 0
                dice: h.pendientes === 0 ? "Todo al día" : h.pendientes + (h.pendientes === 1 ? " actualización" : " actualizaciones"); fuerte: h.pendientes > 0; onToque: ventana.pagina = "actualizar" } }
        GridLayout { Layout.fillWidth: true; columns: width > 780 ? 3 : 2; rowSpacing: 10; columnSpacing: 10; uniformCellWidths: true
            Repeater { model: ventana.secciones.filter(s => !s.en)
                Rectangle { id: k; required property var modelData; Layout.fillWidth: true; Layout.preferredHeight: 74; radius: 18
                    color: z.containsMouse ? "#33ffffff" : "#1affffff"; border.width: 1; border.color: "#38ffffff"; scale: z.pressed ? 0.97 : 1
                    Behavior on color { ColorAnimation { duration: 150 } }
                    Behavior on scale { SpringAnimation { spring: 5; damping: 0.4 } }
                    activeFocusOnTab: true; Keys.onReturnPressed: ventana.pagina = modelData.id; Accessible.role: Accessible.Button; Accessible.name: modelData.dice; Accessible.onPressAction: ventana.pagina = modelData.id
                    Rectangle { anchors.fill: parent; radius: 18; color: "transparent"; border.width: 2; border.color: "#c0ffffff"; visible: k.activeFocus }
                    Loseta { id: l; x: 14; lado: 44; glifo: k.modelData.glifo; tono: k.modelData.tono; anchors.verticalCenter: parent.verticalCenter }
                    Column { anchors { left: l.right; leftMargin: 12; right: parent.right; rightMargin: 10; verticalCenter: parent.verticalCenter } spacing: 1
                        Letra { width: parent.width; text: k.modelData.dice; font.weight: Font.DemiBold }
                        Letra { width: parent.width; text: k.modelData.sub; font.pixelSize: 13; font.weight: Font.Normal; opacity: 0.94 } }
                    MouseArea { id: z; anchors.fill: parent; hoverEnabled: true; onClicked: ventana.pagina = k.modelData.id } } } }
    }
}
