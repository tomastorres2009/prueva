import QtQuick
// Un programa en la Tienda: se abre su pagina al tocarlo, o se instala desde aqui
Rectangle { id: c
    property var que: null; readonly property string i: que ? que.i : ""; readonly property bool va: app.motor.cual === i && i !== ""; readonly property bool espera: app.cola.indexOf(i) >= 0; readonly property bool esta: { app.hay; return app.instalada(i) }
    onIChanged: if (que && que.f) app.falta(i); Component.onCompleted: if (que && que.f) app.falta(i)
    height: 84; radius: 20; color: m.containsMouse ? "#33ffffff" : "#1affffff"; border.width: 1; border.color: "#38ffffff"; clip: true; Behavior on color { ColorAnimation { duration: 130 } }
    Accessible.role: Accessible.Button; Accessible.name: que ? que.n : ""; Accessible.onPressAction: app.ve = c.i; activeFocusOnTab: true; Keys.onReturnPressed: app.ve = c.i
    Rectangle { anchors { fill: parent; margins: 1 } radius: 19; color: "transparent"; border.width: 2; border.color: "#c0ffffff"; visible: c.activeFocus }
    MouseArea { id: m; anchors.fill: parent; hoverEnabled: true; onClicked: app.ve = c.i }
    TiendaIcono { x: 14; i: c.i; lado: 52; anchors.verticalCenter: parent.verticalCenter }
    Column { anchors { left: parent.left; leftMargin: 80; right: bo.left; rightMargin: 10; verticalCenter: parent.verticalCenter } spacing: 1
        Letra { width: parent.width; text: c.que ? c.que.n : ""; font.weight: Font.DemiBold } Letra { width: parent.width; font.pixelSize: 13; maximumLineCount: 2; wrapMode: Text.Wrap; lineHeight: 0.95; text: { app.toque; return c.va ? app.motor.paso + (app.motor.va >= 0 ? " " + Math.round(app.motor.va * 100) + " %" : "") + (app.motor.baja ? ", " + app.motor.baja : "") : c.espera ? "En espera" : c.que ? c.que.s : "" } } }
    Boton { id: bo; anchors { right: parent.right; rightMargin: 14; verticalCenter: parent.verticalCenter } dice: c.va || c.espera ? "…" : c.esta ? "Abrir" : "Instalar"; fuerte: !c.esta && !c.va && !c.espera; enabled: !c.va && !c.espera; onToque: c.esta ? app.abre(c.i) : app.instala(c.i) }
    Rectangle { visible: c.va; anchors { left: parent.left; bottom: parent.bottom; leftMargin: 18; bottomMargin: 6 } height: 4; radius: 2; color: ventana.acento; width: (parent.width - 36) * Math.max(0.03, app.motor.va); Behavior on width { NumberAnimation { duration: 250 } } }
}
