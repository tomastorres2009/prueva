import QtQuick
import QtQuick.Layouts
// Tarjeta de una app: se instala con un clic desde Flathub, o se abre si ya esta.
Rectangle { id: t
    property string flat: ""; property var abre: []; property string dice; property string sub; property string glifo: "apps"; property color tono: "#2f73c4"; property bool esta: flat !== "" && app.tiene(flat)
    property string oficial: ""; readonly property string id1: oficial ? "oficial:" + oficial : flat      // «oficial»: se baja del sitio de su dueño y pide la clave
    readonly property bool va: t.id1 !== "" && app.motor.cual === t.id1
    Layout.fillWidth: true; Layout.preferredWidth: 100; implicitHeight: 76; clip: true; radius: 18; color: "#1affffff"; border.width: 1; border.color: "#38ffffff"
    Loseta { id: lo; x: 15; glifo: t.glifo; tono: t.tono; scale: 1.35; anchors.verticalCenter: parent.verticalCenter }
    Column { anchors { left: lo.right; leftMargin: 18; right: bo.left; rightMargin: 10; verticalCenter: parent.verticalCenter } spacing: 1
        Letra { width: parent.width; text: t.dice; font.weight: Font.DemiBold }
        Letra { width: parent.width; text: t.va ? app.motor.paso + (app.motor.va >= 0 ? " " + Math.round(app.motor.va * 100) + " %" : "") + (app.motor.baja ? ", " + app.motor.baja : "") : app.andan[t.id1] || t.sub; font.pixelSize: 13; opacity: 0.94 } }
    Boton { id: bo; anchors { right: parent.right; rightMargin: 14; verticalCenter: parent.verticalCenter } dice: app.andan[t.id1] ? "…" : t.esta ? "Abrir" : "Instalar"; fuerte: !t.esta; enabled: !app.andan[t.id1] && app.pc !== null; onToque: t.esta ? sis.abre(t.abre.length ? t.abre : ["flatpak", "run", t.id1]) : app.instala(t.id1) }
    Rectangle { visible: t.va; anchors { left: parent.left; bottom: parent.bottom; leftMargin: 18; bottomMargin: 7 } height: 4; radius: 2; color: ventana.acento; width: (parent.width - 36) * Math.max(0.03, app.motor.va); Behavior on width { NumberAnimation { duration: 260 } } }
}
