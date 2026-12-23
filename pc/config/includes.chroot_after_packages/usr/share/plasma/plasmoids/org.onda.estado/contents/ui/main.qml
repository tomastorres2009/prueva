import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.plasma.networkmanagement as Red
import org.kde.bluezqt as BluezQt
import org.kde.plasma.private.volume as Sonido
import org.kde.plasma.private.battery as Bateria
import org.kde.plasma.private.batterymonitor as Energia
import org.kde.plasma.private.brightnesscontrolplugin as Brillo
import org.kde.notificationmanager as Avisos
import org.kde.plasma.plasma5support as P5

PlasmoidItem {
    id: raiz
    toolTipMainText: "Internet, sonido y batería"
    toolTipSubText: red.nombre + (bat.hasBatteries ? "\nBatería " + bat.percent + " %" : "")

    // --- datos ---
    Red.NetworkStatus {
        id: red
        readonly property bool wifi: icono.connectionIcon.indexOf("wireless") >= 0 || icono.connectionIcon.indexOf("wifi") >= 0
        readonly property bool hay: activeConnections !== "" && icono.connectionIcon.indexOf("unavailable") < 0 && icono.connectionIcon.indexOf("disconnected") < 0
        readonly property string nombre: hay ? limpio(activeConnections) : "Sin internet"
        // Plasma arma «Wi-Fi: Connected to Casa»; aca solo interesa el nombre de la red.
        function limpio(t) { const l = String(t).split("\n")[0].replace(/<[^>]*>/g, ""); const m = l.match(/(?:to|a|en)\s+(.+)$/i); return m ? m[1] : l }
    }
    Red.ConnectionIcon { id: icono; connectivity: red.connectivity }
    Red.EnabledConnections { id: radios }
    Red.Handler { id: manejo }
    readonly property var mando: manejo
    readonly property var salida: Sonido.PreferredDevice.sink
    readonly property real volumen: salida ? salida.volume / Sonido.PulseAudio.NormalVolume : 0
    readonly property bool mudo: !salida || salida.muted || volumen <= 0
    Bateria.BatteryControlModel { id: bat }
    Energia.PowerProfilesControl { id: perfil; isSilent: raiz.expanded }
    Brillo.ScreenBrightnessControl { id: brillo; isSilent: raiz.expanded }
    Brillo.NightLightControl { id: noche }
    Avisos.Settings { id: avisos }
    readonly property bool callado: !isNaN(avisos.notificationsInhibitedUntil.getTime()) && avisos.notificationsInhibitedUntil > new Date()
    readonly property bool bt: BluezQt.Manager.bluetoothOperational
    P5.DataSource { id: orden; engine: "executable"; onNewData: s => disconnectSource(s); function corre(c) { connectSource(c) } }

    function cambiaBt() {
        const si = !bt
        BluezQt.Manager.bluetoothBlocked = !si
        BluezQt.Manager.adapters.forEach(a => a.powered = si)
    }
    function cambiaNoche() {
        const si = !noche.running
        orden.corre("kwriteconfig6 --file kwinrc --group NightColor --key Mode Constant; kwriteconfig6 --file kwinrc --group NightColor --key NightTemperature 4000; kwriteconfig6 --file kwinrc --group NightColor --key Active " + si + "; qdbus6 org.kde.KWin /KWin org.kde.KWin.reconfigure")
    }
    function cambiaAvisos() {
        const d = new Date(); if (callado) d.setFullYear(d.getFullYear() - 1); else d.setFullYear(d.getFullYear() + 1)
        avisos.notificationsInhibitedUntil = d; avisos.save()
    }
    function cambiaPerfil() {
        const l = perfil.profiles; if (!l || !l.length) return
        perfil.setProfile(l[(l.indexOf(perfil.activeProfile) + 1) % l.length])
    }
    // La lista de redes se cierra sola cada vez que se guarda el panel.
    property bool verRedes: false
    onExpandedChanged: abierto => { if (!abierto) verRedes = false }
    function cierra() { raiz.expanded = false }
    function dura(ms) { const m = Math.round(ms / 60000), h = Math.floor(m / 60); return h > 0 ? h + " h " + (m % 60) + " min" : m + " min" }

    // --- en la barra ---
    compactRepresentation: MouseArea {
        id: compacto
        Layout.minimumWidth: fila.implicitWidth + 22; Layout.preferredWidth: Layout.minimumWidth
        hoverEnabled: true
        onClicked: raiz.expanded = !raiz.expanded
        onWheel: w => { if (raiz.salida) { raiz.salida.volume = Math.max(0, Math.min(Sonido.PulseAudio.NormalVolume, raiz.salida.volume + (w.angleDelta.y > 0 ? 1 : -1) * Sonido.PulseAudio.NormalVolume * 0.05)); raiz.salida.muted = false } }
        Accessible.role: Accessible.Button; Accessible.name: raiz.toolTipMainText
        Rectangle { anchors.fill: parent; anchors.margins: 5; radius: 13; color: "#ffffff"; opacity: raiz.expanded ? 0.2 : compacto.containsMouse ? 0.12 : 0; Behavior on opacity { NumberAnimation { duration: 140 } } }
        Row {
            id: fila; anchors.centerIn: parent; spacing: 12
            Glifo { nombre: !red.hay ? "sinred" : red.wifi ? "wifi" : "cable"; anchors.verticalCenter: parent.verticalCenter }
            Glifo { nombre: raiz.mudo ? "mudo" : "sonido"; anchors.verticalCenter: parent.verticalCenter }
            Pila { visible: bat.hasBatteries; carga: bat.percent; enchufada: bat.pluggedIn; anchors.verticalCenter: parent.verticalCenter }
            Letra { visible: bat.hasBatteries; text: bat.percent + " %"; font.weight: Font.DemiBold; anchors.verticalCenter: parent.verticalCenter }
        }
    }

    // --- panel ---
    fullRepresentation: Item {
        Layout.preferredWidth: 404; Layout.minimumWidth: 404; Layout.maximumWidth: 404
        Layout.preferredHeight: (raiz.verRedes ? redes.implicitHeight : col.implicitHeight) + 16; Layout.minimumHeight: Layout.preferredHeight; Layout.maximumHeight: Layout.preferredHeight
        Redes { id: redes; visible: raiz.verRedes; anchors { left: parent.left; right: parent.right; top: parent.top; margins: 8 }
            manejo: raiz.mando; prendido: radios.wirelessEnabled
            onVolver: raiz.verRedes = false; onEnciende: si => manejo.enableWireless(si); onAjustes: { orden.corre("systemsettings kcm_networkmanagement"); raiz.cierra() } }
        ColumnLayout {
            visible: !raiz.verRedes
            id: col; anchors { left: parent.left; right: parent.right; top: parent.top; margins: 8 } spacing: 16
            GridLayout {
                columns: 3; rowSpacing: 10; columnSpacing: 10; Layout.fillWidth: true; uniformCellWidths: true
                Loseta { glifo: red.hay && !red.wifi ? "cable" : "wifi"; dice: red.hay ? red.nombre : "Wifi"; puesta: red.hay && !red.wifi || radios.wirelessEnabled; onToque: manejo.enableWireless(!radios.wirelessEnabled); flecha: true; onMas: raiz.verRedes = true }
                Loseta { glifo: "bt"; dice: "Bluetooth"; puesta: raiz.bt; onToque: raiz.cambiaBt(); onMas: { orden.corre("systemsettings kcm_bluetooth"); raiz.cierra() } }
                Loseta { glifo: "campana"; dice: "No molestar"; puesta: raiz.callado; onToque: raiz.cambiaAvisos(); onMas: { orden.corre("systemsettings kcm_notifications"); raiz.cierra() } }
                Loseta { glifo: "luz"; dice: "Luz nocturna"; puesta: noche.running; onToque: raiz.cambiaNoche(); onMas: { orden.corre("systemsettings kcm_nightlight"); raiz.cierra() } }
                Loseta { glifo: "rayo"; dice: ({ "power-saver": "Silencioso", "balanced": "Equilibrado", "performance": "Turbo" })[perfil.activeProfile] || "Energía"; puesta: perfil.activeProfile === "performance" || perfil.activeProfile === "balanced"; onToque: raiz.cambiaPerfil(); onMas: { orden.corre("systemsettings kcm_powerdevilprofilesconfig"); raiz.cierra() } }
                Loseta { glifo: "camara"; dice: "Capturar"; onToque: { raiz.cierra(); orden.corre("sleep 0.5; spectacle") } onMas: toque() }
            }
            Repeater {
                model: brillo.isBrightnessAvailable ? brillo.displays : null
                Barra { required property string displayName; required property int brightness; required property int maxBrightness
                    Layout.fillWidth: true; glifo: "sol"; dice: "Brillo"; valor: maxBrightness > 0 ? brightness / maxBrightness : 0
                    onMueve: v => brillo.setBrightness(displayName, Math.max(1, Math.round(v * maxBrightness))) }
            }
            Barra { Layout.fillWidth: true; glifo: raiz.mudo ? "mudo" : "sonido"; dice: "Volumen"; valor: Math.min(1, raiz.volumen); enabled: !!raiz.salida
                onMueve: v => { raiz.salida.volume = Math.round(v * Sonido.PulseAudio.NormalVolume); raiz.salida.muted = false }
                onIcono: if (raiz.salida) raiz.salida.muted = !raiz.salida.muted }
            RowLayout {
                Layout.fillWidth: true; spacing: 10
                Pila { visible: bat.hasBatteries; carga: bat.percent; enchufada: bat.pluggedIn }
                Letra { Layout.fillWidth: true; font.pixelSize: 14
                    text: !bat.hasBatteries ? "Conectada a la corriente" : bat.percent + " %" + (bat.pluggedIn ? (bat.percent >= 99 ? ", completa" : ", cargando") : bat.smoothedRemainingMsec > 0 ? ", quedan " + raiz.dura(bat.smoothedRemainingMsec) : "") }
                Redondo { glifo: "ajustes"; dice: "Ajustes"; onToque: { orden.corre("systemsettings"); raiz.cierra() } }
                Redondo { glifo: "candado"; dice: "Bloquear"; onToque: { raiz.cierra(); orden.corre("loginctl lock-session") } }
            }
        }
    }
}
