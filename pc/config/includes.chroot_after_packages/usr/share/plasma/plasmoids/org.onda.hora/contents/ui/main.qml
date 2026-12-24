import QtQuick
import QtCore
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.kirigami as Kirigami
import org.kde.notificationmanager as Avisos

PlasmoidItem {
    id: raiz
    property date ahora: new Date()
    // 24 horas: se elige en Ajustes, en Fecha y hora. Se relee con cada minuto.
    property string formato: "h:mm ap"
    Settings { id: gustoHora; location: StandardPaths.writableLocation(StandardPaths.GenericConfigLocation) + "/ondarc"; category: "Hora" }
    readonly property var idioma: Qt.locale()
    function mayus(t) { return t.charAt(0).toUpperCase() + t.slice(1) }
    // Un solo despertar por minuto, alineado al cambio de minuto.
    Timer { interval: 60000 - (Date.now() % 60000) + 40; running: true; repeat: true; triggeredOnStart: true
        onTriggered: { raiz.ahora = new Date(); gustoHora.sync(); raiz.formato = String(gustoHora.value("h24", false)) === "true" ? "HH:mm" : "h:mm ap"; interval = 60000 - (Date.now() % 60000) + 40 } }
    toolTipMainText: mayus(ahora.toLocaleDateString(idioma, "dddd, d 'de' MMMM 'de' yyyy"))
    toolTipSubText: ""

    Avisos.Settings { id: ajustes }
    Avisos.Notifications {
        id: avisos
        showExpired: true; showDismissed: true; showJobs: ajustes.jobsInNotifications
        sortMode: Avisos.Notifications.SortByDate; groupMode: Avisos.Notifications.GroupDisabled
        blacklistedDesktopEntries: ajustes.historyBlacklistedApplications; blacklistedNotifyRcNames: ajustes.historyBlacklistedServices
        urgencies: Avisos.Notifications.CriticalUrgency | Avisos.Notifications.NormalUrgency
    }

    compactRepresentation: MouseArea {
        id: c
        Layout.minimumWidth: textos.implicitWidth + 22; Layout.preferredWidth: Layout.minimumWidth
        hoverEnabled: true; onClicked: raiz.expanded = !raiz.expanded
        Accessible.role: Accessible.Button; Accessible.name: "Hora y avisos"
        Rectangle { anchors.fill: parent; anchors.margins: 5; radius: 13; color: "#ffffff"; opacity: raiz.expanded ? 0.2 : c.containsMouse ? 0.12 : 0; Behavior on opacity { NumberAnimation { duration: 140 } } }
        Row { id: textos; anchors.centerIn: parent; spacing: 9
            Column { anchors.verticalCenter: parent.verticalCenter
                Letra { anchors.right: parent.right; text: raiz.ahora.toLocaleTimeString(raiz.idioma, raiz.formato); font.weight: Font.DemiBold; font.pixelSize: 14 }
                Letra { anchors.right: parent.right; text: raiz.ahora.toLocaleDateString(raiz.idioma, "d/MM/yyyy"); font.pixelSize: 12 } }
            Rectangle { visible: avisos.unreadNotificationsCount > 0; anchors.verticalCenter: parent.verticalCenter; width: Math.max(18, n.implicitWidth + 9); height: 18; radius: 9; color: "#e2503a"
                Letra { id: n; anchors.centerIn: parent; text: Math.min(99, avisos.unreadNotificationsCount); font.pixelSize: 11; font.weight: Font.DemiBold } } }
    }
    onExpandedChanged: () => { if (!raiz.expanded) avisos.lastRead = undefined }

    fullRepresentation: Item {
        Layout.preferredWidth: 392; Layout.minimumWidth: 392; Layout.maximumWidth: 392
        Layout.preferredHeight: col.implicitHeight + 16; Layout.minimumHeight: Layout.preferredHeight; Layout.maximumHeight: Layout.preferredHeight
        ColumnLayout {
            id: col; anchors { left: parent.left; right: parent.right; top: parent.top; margins: 8 } spacing: 12
            RowLayout { Layout.fillWidth: true; Layout.preferredHeight: 32
                Letra { text: "Avisos"; font.pixelSize: 17; font.weight: Font.DemiBold; Layout.fillWidth: true }
                Rectangle { visible: lista.count > 0; implicitWidth: 78; implicitHeight: 32; radius: 12; color: lm.containsMouse ? "#40ffffff" : "#22ffffff"; border.width: 1; border.color: "#3cffffff"
                    Letra { anchors.centerIn: parent; text: "Limpiar" }
                    MouseArea { id: lm; anchors.fill: parent; hoverEnabled: true; onClicked: avisos.clear(Avisos.Notifications.ClearExpired | Avisos.Notifications.ClearDismissed) } } }
            Letra { visible: lista.count === 0; text: "No tienes avisos nuevos"; color: "#d9c9da"; font.pixelSize: 14; Layout.bottomMargin: 4 }
            ListView {
                id: lista; model: avisos; clip: true; spacing: 8; visible: count > 0
                Layout.fillWidth: true; Layout.preferredHeight: Math.min(contentHeight, 226)
                delegate: Rectangle {
                    id: a
                    required property int index; required property var model
                    width: ListView.view.width; height: 66; radius: 17; color: am.containsMouse ? "#36ffffff" : "#22ffffff"; border.width: 1; border.color: "#38ffffff"
                    Kirigami.Icon { id: ico; x: 12; width: 40; height: 40; anchors.verticalCenter: parent.verticalCenter; source: a.model.applicationIconName || a.model.iconName || "onda" }
                    Column { anchors { left: ico.right; leftMargin: 12; right: parent.right; rightMargin: 38; verticalCenter: parent.verticalCenter } spacing: 2
                        Letra { width: parent.width; text: a.model.summary || a.model.applicationName || ""; font.weight: Font.DemiBold; font.pixelSize: 14 }
                        Letra { width: parent.width; text: String(a.model.body || a.model.applicationName || "").replace(/<[^>]*>/g, ""); color: "#e6d8e6" } }
                    MouseArea { id: am; anchors.fill: parent; hoverEnabled: true; onClicked: if (a.model.hasDefaultAction) avisos.invokeDefaultAction(avisos.index(a.index, 0)) }
                    MouseArea { width: 34; height: 34; anchors { right: parent.right; top: parent.top } onClicked: avisos.close(avisos.index(a.index, 0)); Glifo { nombre: "x"; tam: 14; anchors.centerIn: parent; opacity: 0.8 } }
                }
            }
            Rectangle { Layout.fillWidth: true; implicitHeight: 1; color: "#30ffffff" }
            Calendario { Layout.fillWidth: true; hoy: raiz.ahora; idioma: raiz.idioma; abierto: raiz.expanded }
        }
    }
}
