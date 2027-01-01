// Lo que la pantalla de bloqueo necesita saber de la sesion. Va aparte y con Loader: si algo de esto fallara, el bloqueo sigue entero.
import QtQuick
import QtCore
import org.kde.plasma.workspace.dbus as DBus
Item { id: e
    // El escritorio esta listo cuando la barra contesta y la isla ya salio (es de lo ultimo en abrir). Si la isla no estuviera, con unos segundos alcanza.
    property bool rato: false; property bool pronto: false
    readonly property bool listo: barra.registered && (rato || isla.registered && pronto)
    // «recien»: todavia nadie entro desde que se encendio, no hay nada abierto que se pueda perder
    property bool recien: false
    DBus.DBusServiceWatcher { id: barra; busType: DBus.BusType.Session; watchedService: "org.kde.plasmashell" }
    DBus.DBusServiceWatcher { id: isla; busType: DBus.BusType.Session; watchedService: "org.onda.Isla" }
    Timer { interval: 5000; running: barra.registered; onTriggered: e.rato = true }
    Timer { interval: 900; running: isla.registered && barra.registered; onTriggered: e.pronto = true }
    Timer { interval: 500; running: true; onTriggered: e.recien = !barra.registered }
    Settings { id: equipo; location: "file:///run/onda/equipo.ini"; property bool windows: false }
    readonly property bool hayWindows: equipo.windows
    function energia(q) {
        if (q === "windows") DBus.SessionBus.asyncCall({ service: "org.onda.Isla", path: "/org/onda/Isla", iface: "org.onda.Isla", member: "Windows", arguments: [], signature: "()" })
        else if (q === "PowerOff" || q === "Reboot") DBus.SystemBus.asyncCall({ service: "org.freedesktop.login1", path: "/org/freedesktop/login1", iface: "org.freedesktop.login1.Manager", member: q, arguments: [false], signature: "(b)" })
    }
}
