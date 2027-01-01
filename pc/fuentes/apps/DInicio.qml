import QtQuick
import QtQuick.Layouts
Flickable { id: h; contentHeight: c.implicitHeight + 20; clip: true; boundsBehavior: Flickable.StopAtBounds
    readonly property var e: app.estado
    ColumnLayout { id: c; width: h.width - 6; spacing: 14
        Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 136; radius: 24; color: "#1affffff"; border.width: 1; border.color: "#40ffffff"
            Escudo { id: es; x: 22; nivel: app.nivel; gira: app.analizando || (h.e.bajando && !h.e.sin); anchors.verticalCenter: parent.verticalCenter }
            Column { anchors { left: es.right; leftMargin: 20; right: bo.left; rightMargin: 14; verticalCenter: parent.verticalCenter } spacing: 3
                Letra { width: parent.width; font.pixelSize: 24; font.weight: Font.DemiBold; text: app.nivel === 2 ? "Hay algo que resolver" : h.e.bajando ? "Preparando la protección" : app.nivel === 1 ? "Falta prender algo" : "Tu PC está protegida" }
                Letra { width: parent.width; font.pixelSize: 14; opacity: 0.9; wrapMode: Text.WordWrap; maximumLineCount: 2
                    text: app.nivel === 2 ? app.pendientes.length + " amenaza" + (app.pendientes.length > 1 ? "s" : "") + " sin apartar" : h.e.bajando ? "Se están bajando las firmas de virus. Necesita internet." : !h.e.motor ? "El motor está despertando, tarda unos segundos" : !h.e.vivo ? "La vigilancia en vivo está apagada" : !app.muro ? "El cortafuegos está apagado" : "Firmas al día: " + app.cuando(h.e.firmas).toLowerCase() } }
            Boton { id: bo; anchors { right: parent.right; rightMargin: 22; verticalCenter: parent.verticalCenter } fuerte: true; enabled: h.e.motor || app.analizando
                dice: app.nivel === 2 ? "Apartar todo" : app.analizando ? "Ver análisis" : "Análisis rápido"
                onToque: app.nivel === 2 ? app.apartaTodo() : (app.analizando || app.analiza(["rapido"]), app.vaA("antivirus")) } }
        GridLayout { Layout.fillWidth: true; columns: width > 780 ? 3 : 2; rowSpacing: 10; columnSpacing: 10; uniformCellWidths: true
            Repeater { model: app.secciones
                Rectangle { id: k; required property var modelData; Layout.fillWidth: true; Layout.preferredHeight: 92; radius: 18; color: z.containsMouse ? "#33ffffff" : "#1affffff"; border.width: 1; border.color: "#38ffffff"; scale: z.pressed ? 0.97 : 1
                    readonly property string est: ({ antivirus: h.e.vigilando ? "Vigilando en vivo" : h.e.motor ? "A pedido" : "Esperando", cuarentena: h.e.cuarentena === 0 ? "Vacía" : h.e.cuarentena + (h.e.cuarentena === 1 ? " archivo" : " archivos"), red: app.muro ? "Prendido" : "Apagado" })[modelData.id.slice(2)] || modelData.sub
                    Behavior on color { ColorAnimation { duration: 150 } }
                    Behavior on scale { SpringAnimation { spring: 5; damping: 0.4 } }
                    activeFocusOnTab: true; Keys.onReturnPressed: ventana.irA(modelData.id); Accessible.role: Accessible.Button; Accessible.name: modelData.dice + ", " + est; Accessible.onPressAction: ventana.irA(modelData.id)
                    Rectangle { anchors.fill: parent; radius: 18; color: "transparent"; border.width: 2; border.color: "#c0ffffff"; visible: k.activeFocus }
                    Loseta { id: l; x: 15; lado: 46; glifo: k.modelData.glifo; tono: k.modelData.tono; anchors.verticalCenter: parent.verticalCenter }
                    Column { anchors { left: l.right; leftMargin: 13; right: parent.right; rightMargin: 10; verticalCenter: parent.verticalCenter } spacing: 2
                        Letra { width: parent.width; text: k.modelData.dice; font.weight: Font.DemiBold }
                        Letra { width: parent.width; text: k.est; font.pixelSize: 13; font.weight: Font.Normal; opacity: 0.94 } }
                    MouseArea { id: z; anchors.fill: parent; hoverEnabled: true; onClicked: ventana.irA(k.modelData.id) } } } }
    }
}
