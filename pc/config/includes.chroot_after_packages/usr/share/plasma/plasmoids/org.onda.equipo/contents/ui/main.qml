import QtQuick
import QtCore
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.ksysguard.sensors as Sensores

// Las dos tarjetas del escritorio: la hora grande y el uso del equipo.
PlasmoidItem {
    id: raiz
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    property date ahora: new Date()
    // 24 horas: se elige en Ajustes, en Fecha y hora. Se relee con cada minuto.
    property string formato: "h:mm ap"
    Settings { id: gustoHora; location: StandardPaths.writableLocation(StandardPaths.GenericConfigLocation) + "/ondarc"; category: "Hora" }
    property bool puesta: false
    Timer { interval: 4000; running: true; repeat: true; triggeredOnStart: true
        onTriggered: { const n = new Date(); if (Math.floor(n / 60000) === Math.floor(raiz.ahora / 60000) && raiz.puesta) return; raiz.puesta = true; raiz.ahora = n; gustoHora.sync(); raiz.formato = String(gustoHora.value("h24", false)) === "true" ? "HH:mm" : "h:mm ap" } }
    component Tarjeta: Rectangle {
        radius: 26; border.width: 1.2; border.color: "#70ffffff"
        gradient: Gradient { GradientStop { position: 0; color: "#4affffff" } GradientStop { position: 0.35; color: "#26ffffff" } GradientStop { position: 1; color: "#38ffffff" } }
        Rectangle { anchors.fill: parent; radius: parent.radius; color: "#3a4a1846"; z: -1 }
    }
    component Medida: Item {
        id: m; property string dice; property alias sensor: s.sensorId; property real tope: 100
        readonly property real v: s.value !== undefined && !isNaN(s.value) ? Math.max(0, Math.min(1, s.value / tope)) : 0
        width: parent ? parent.width : 0; height: 29; visible: s.status !== Sensores.Sensor.Unknown && s.status !== Sensores.Sensor.Removed
        Sensores.Sensor { id: s; updateRateLimit: 2000 }
        Letra { text: m.dice; font.pixelSize: 14; anchors.verticalCenter: parent.verticalCenter }
        Rectangle { x: 94; width: parent.width - 94; height: 5; radius: 2.5; color: "#48ffffff"; anchors.verticalCenter: parent.verticalCenter
            Rectangle { height: parent.height; radius: parent.radius; color: "#ffffff"; width: Math.max(5, parent.width * m.v); Behavior on width { NumberAnimation { duration: 500; easing.type: Easing.OutCubic } } } }
    }
    fullRepresentation: Item {
        Layout.minimumWidth: 250; Layout.minimumHeight: 344; Layout.preferredWidth: 250; Layout.preferredHeight: 344
        Column { spacing: 18
            Tarjeta { width: 250; height: 172
                Column { x: 24; anchors.verticalCenter: parent.verticalCenter; spacing: 2
                    Letra { font.pixelSize: 16; text: { const t = raiz.ahora.toLocaleDateString(Qt.locale(), "dddd"); return t.charAt(0).toUpperCase() + t.slice(1) } }
                    Letra { text: raiz.ahora.toLocaleTimeString(Qt.locale(), raiz.formato).replace(/\s?[ap]\.?\s?m\.?/i, ""); font.pixelSize: 66; font.weight: Font.DemiBold; lineHeight: 0.95 }
                    Letra { font.pixelSize: 14; text: { const h = raiz.ahora.getHours(); return h < 5 ? "Buenas noches" : h < 12 ? "Buenos días" : h < 19 ? "Buenas tardes" : "Buenas noches" } } } }
            Tarjeta { width: 250; height: 42 + medidas.implicitHeight + 24
                Letra { x: 24; y: 20; text: "Tu notebook"; font.pixelSize: 15; font.weight: Font.DemiBold }
                Column { id: medidas; x: 24; y: 46; width: 202
                    Medida { dice: "Procesador"; sensor: "cpu/all/usage" }
                    Medida { dice: "Gráfica"; sensor: "gpu/all/usage" }
                    Medida { dice: "Memoria"; sensor: "memory/physical/usedPercent" } } }
        }
    }
}
