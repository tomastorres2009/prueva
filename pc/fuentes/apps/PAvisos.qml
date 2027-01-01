import QtQuick
import QtQuick.Layouts
import org.kde.notificationmanager as Avisos
Hoja {
    id: h
    Avisos.Settings { id: a; live: true }
    readonly property bool callado: !isNaN(a.notificationsInhibitedUntil.getTime()) && a.notificationsInhibitedUntil > new Date()
    izquierda: [
        Tarjeta { titulo: "No molestar"
            FilaSi { dice: "Activar ahora"; puesto: h.callado; onCambia: v => { const d = new Date(); d.setFullYear(d.getFullYear() + (v ? 1 : -1)); a.notificationsInhibitedUntil = d; a.save() } }
            FilaMenu { dice: "Callar por un rato"; valor: "Elegir"; opciones: [{ id: "1", dice: "Una hora" }, { id: "3", dice: "Tres horas" }, { id: "12", dice: "Hasta mañana" }]; onElige: v => { a.notificationsInhibitedUntil = new Date(Date.now() + Number(v) * 3600000); a.save() } }
            FilaSi { dice: "Dejar pasar los urgentes"; puesto: a.criticalPopupsInDoNotDisturbMode; onCambia: v => { a.criticalPopupsInDoNotDisturbMode = v; a.save() } } },
        Tarjeta { titulo: "Cómo aparecen"
            FilaMenu { dice: "Lugar"; opciones: [{ id: "0", dice: "Junto a la hora" }, { id: "2", dice: "Arriba al centro" }, { id: "3", dice: "Arriba a la derecha" }, { id: "1", dice: "Arriba a la izquierda" }, { id: "6", dice: "Abajo a la derecha" }]; elegida: String(a.popupPosition); onElige: v => { a.popupPosition = Number(v); a.save() } }
            FilaMenu { dice: "Duración"; opciones: [{ id: "3000", dice: "3 segundos" }, { id: "5000", dice: "5 segundos" }, { id: "8000", dice: "8 segundos" }, { id: "15000", dice: "15 segundos" }]; elegida: String(a.popupTimeout); onElige: v => { a.popupTimeout = Number(v); a.save() } }
            FilaSi { dice: "Numerito en los íconos"; puesto: a.badgesInTaskManager; onCambia: v => { a.badgesInTaskManager = v; a.save() } }
            Fila { dice: "Probar un aviso"; Boton { dice: "Probar"; onToque: sis.llama("org.freedesktop.Notifications", "/org/kde/osdService", "org.kde.osdService", "showText", ["preferences-system", "Así se ven los avisos de Onda"]) } } }
    ]
    Pide { id: p; que: "avisos" } property string abierta: ""
    derecha: [ Tarjeta { titulo: "Qué apps pueden avisar"
        Repeater { model: p.d ? p.d.l : []
            ColumnLayout { id: f; required property var modelData; required property int index; Layout.fillWidth: true; spacing: 0; readonly property bool abre: h.abierta === modelData.id
                Item { Layout.fillWidth: true; implicitHeight: 46
                    Rectangle { visible: f.index > 0; width: parent.width; height: 1; color: "#1cffffff" }
                    MouseArea { anchors.fill: parent; onClicked: h.abierta = f.abre ? "" : f.modelData.id; Accessible.role: Accessible.Button; Accessible.name: f.modelData.dice + ", más opciones"; Accessible.onPressAction: clicked(null) }
                    Image { id: ic; width: 28; height: 28; sourceSize: Qt.size(56, 56); source: "image://icono/" + f.modelData.icono; anchors.verticalCenter: parent.verticalCenter }
                    Letra { anchors { left: ic.right; leftMargin: 12; right: inte.left; rightMargin: 10; verticalCenter: parent.verticalCenter } text: f.modelData.dice }
                    Interruptor { id: inte; anchors { right: parent.right; verticalCenter: parent.verticalCenter } dice: f.modelData.dice; puesto: f.modelData.globo; onToque: v => p.manda([f.modelData.id, "globo", v ? "si" : "no"]) } }
                Pliegue { abierto: f.abre
                    FilaSi { dice: "Aunque esté en No molestar"; puesto: f.modelData.callado; onCambia: v => p.manda([f.modelData.id, "callado", v ? "si" : "no"]) }
                    FilaSi { dice: "Guardar en la lista de avisos"; puesto: f.modelData.lista; onCambia: v => p.manda([f.modelData.id, "lista", v ? "si" : "no"]) }
                    FilaSi { dice: "Numerito en el ícono"; puesto: f.modelData.numero; onCambia: v => p.manda([f.modelData.id, "numero", v ? "si" : "no"]) } } } } },
      Tarjeta { titulo: "Otros avisos"
        FilaSi { dice: "Copias y descargas"; abajo: "Muestra cómo van"; puesto: a.jobsInNotifications; onCambia: v => { a.jobsInNotifications = v; a.save() } }
        FilaSi { dice: "Avisos poco importantes"; puesto: a.lowPriorityPopups; onCambia: v => { a.lowPriorityPopups = v; a.save() } }
        Fila { dice: "Sonidos del sistema"; flecha: true; onToque: ventana.pagina = "estilo" } } ]
}
