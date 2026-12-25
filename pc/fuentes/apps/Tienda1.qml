import QtQuick
import QtQuick.Layouts
// Tarjeta de una app: se instala con un clic desde Flathub, o se abre si ya esta.
Rectangle { id: t
    property string flat: ""; property var abre: []; property string dice; property string sub; property string glifo: "apps"; property color tono: "#2f73c4"; property bool esta: flat !== "" && app.tiene(flat)
    Layout.fillWidth: true; Layout.preferredWidth: 100; implicitHeight: 76; radius: 18; color: "#1affffff"; border.width: 1; border.color: "#38ffffff"
    Loseta { id: lo; x: 15; glifo: t.glifo; tono: t.tono; scale: 1.35; anchors.verticalCenter: parent.verticalCenter }
    Column { anchors { left: lo.right; leftMargin: 18; right: bo.left; rightMargin: 10; verticalCenter: parent.verticalCenter } spacing: 1
        Letra { width: parent.width; text: t.dice; font.weight: Font.DemiBold }
        Letra { width: parent.width; text: app.andan[t.flat] || t.sub; font.pixelSize: 13; opacity: 0.94 } }
    Boton { id: bo; anchors { right: parent.right; rightMargin: 14; verticalCenter: parent.verticalCenter } dice: app.andan[t.flat] ? "…" : t.esta ? "Abrir" : "Instalar"; fuerte: !t.esta; enabled: !app.andan[t.flat] && app.pc !== null; onToque: t.esta ? sis.abre(t.abre.length ? t.abre : ["flatpak", "run", t.flat]) : app.instala(t.flat) }
}
