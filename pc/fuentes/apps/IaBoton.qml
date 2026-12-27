import QtQuick
// El botón de un modelo: descargar, seguir la descarga, conversar o explicar por qué no.
Item { id: b; property var m; property bool ancho: false
    readonly property bool baja: app.baja === m.id; readonly property bool ocupado: app.ocupa === m.id
    implicitWidth: baja ? 236 : f.width; implicitHeight: 38
    Row { id: f; visible: !b.baja; spacing: 8; anchors.right: parent.right
        Boton { id: p; height: 38; width: b.ancho ? b.width - (mas.visible ? 46 : 0) : implicitWidth; enabled: !b.ocupado; fuerte: b.m.esta || app.d.recomendados.equilibrio === b.m.id && b.m.entra
            dice: b.ocupado ? "Un momento…" : b.m.esta ? "Conversar" : b.m.cabe === "no" ? "Ver por qué" : !b.m.entra ? "No cabe en el disco" : "Descargar"
            onToque: b.m.esta ? app.habla(b.m.id) : b.m.cabe === "no" ? app.nota = app.porque(b.m) : !b.m.entra ? app.nota = b.m.nombre + " pesa " + app.gb(b.m.peso) + " y te quedan " + Math.round(app.d.pc.libre) + " GB libres" : app.trae(b.m.id) }
        Rectangle { id: mas; visible: b.m.esta; width: 38; height: 38; radius: 12; color: z.containsMouse ? "#4dffffff" : "#30ffffff"; border.width: 1; border.color: "#40ffffff"; Accessible.role: Accessible.Button; Accessible.name: "Más opciones de " + b.m.nombre; Accessible.onPressAction: abre()
            function abre() { app.despliega(mas, app.opciones(b.m), "", id => app.hace(b.m, id)) } activeFocusOnTab: true; Keys.onReturnPressed: abre(); Keys.onSpacePressed: abre()
            Row { anchors.centerIn: parent; spacing: 4; Repeater { model: 3; Rectangle { width: 4; height: 4; radius: 2; color: "#ffffff" } } }
            MouseArea { id: z; anchors.fill: parent; hoverEnabled: true; onClicked: mas.abre() } } }
    Item { visible: b.baja; anchors.fill: parent
        Letra { width: parent.width - 42; text: app.paso; font.pixelSize: 13 }
        Rectangle { y: 25; width: parent.width - 48; height: 6; radius: 3; color: "#33ffffff"; clip: true
            Rectangle { id: r; readonly property bool sin: app.va.paso !== "motor" && app.va.paso !== "modelo"; height: 6; radius: 3; color: "#ff8a6a"; width: parent.width * (sin ? 0.35 : app.va.va); Behavior on width { enabled: !r.sin; NumberAnimation { duration: 380 } }
                NumberAnimation on x { running: b.baja && r.sin && !ventana.quieto; loops: Animation.Infinite; from: -80; to: 240; duration: 1300; onRunningChanged: if (!running) r.x = 0 } } }
        Botoncito { anchors { right: parent.right; verticalCenter: parent.verticalCenter } glifo: "x"; dice: "Pausar la descarga"; onToque: app.deja() } }
}
