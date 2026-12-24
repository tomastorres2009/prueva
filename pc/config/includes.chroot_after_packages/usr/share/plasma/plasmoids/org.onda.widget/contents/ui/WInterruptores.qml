import QtQuick
import org.kde.plasma.networkmanagement as Red
import org.kde.bluezqt as BluezQt
import org.kde.plasma.private.batterymonitor as Energia
import org.kde.plasma.private.brightnesscontrolplugin as Brillo
import org.kde.notificationmanager as Avisos
Item { id: w
    Red.EnabledConnections { id: ra } Red.Handler { id: ma } Energia.PowerProfilesControl { id: pe; isSilent: true } Brillo.NightLightControl { id: no } Avisos.Settings { id: av } Orden { id: o }
    readonly property bool callado: !isNaN(av.notificationsInhibitedUntil.getTime()) && av.notificationsInhibitedUntil > new Date()
    readonly property bool bt: BluezQt.Manager.bluetoothOperational
    component Uno: Column { id: u; property string glifo; property string dice; property bool puesto: false; signal toque(); spacing: 6; width: g.width / 3
        Circulo { anchors.horizontalCenter: parent.horizontalCenter; width: Math.min(52, (w.height - 92) / 2 - 12); height: width; radius: width / 2; glifo: u.glifo; puesto: u.puesto; Accessible.role: Accessible.CheckBox; Accessible.name: u.dice; Accessible.checked: u.puesto; onToque: u.toque() } Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; text: u.dice; font.pixelSize: 13 } }
    Letra { x: 20; y: 16; text: "Interruptores"; font.pixelSize: 16; font.weight: Font.DemiBold }
    Grid { id: g; x: 10; y: 50; width: parent.width - 20; columns: 3; rowSpacing: 12
        Uno { glifo: "wifi"; dice: "Wifi"; puesto: ra.wirelessEnabled; onToque: ma.enableWireless(!puesto) }
        Uno { glifo: "bt"; dice: "Bluetooth"; puesto: w.bt; onToque: { const si = !w.bt; BluezQt.Manager.bluetoothBlocked = !si; BluezQt.Manager.adapters.forEach(a => a.powered = si) } }
        Uno { glifo: "luna"; dice: "Luz cálida"; puesto: no.running; onToque: o.corre("kwriteconfig6 --file kwinrc --group NightColor --key Mode Constant; kwriteconfig6 --file kwinrc --group NightColor --key NightTemperature 4000; kwriteconfig6 --file kwinrc --group NightColor --key Active " + !puesto + "; qdbus6 org.kde.KWin /KWin reconfigure") }
        Uno { glifo: "rayo"; dice: "Turbo"; puesto: pe.activeProfile === "performance"; onToque: pe.setProfile(puesto ? "balanced" : "performance") }
        Uno { glifo: "campana"; dice: "No molestar"; puesto: w.callado; onToque: { const d = new Date(); d.setFullYear(d.getFullYear() + (w.callado ? -1 : 1)); av.notificationsInhibitedUntil = d; av.save() } }
        Uno { glifo: "candado"; dice: "Bloquear"; onToque: o.corre("loginctl lock-session") } } }
