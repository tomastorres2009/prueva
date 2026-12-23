// Trae los widgets de las apps. Va aparte y con Loader: si algo de esto fallara, la pantalla de bloqueo sigue entera.
import QtQuick
import org.kde.plasma.workspace.dbus as DBus
Item {
    id: e
    property var widgets: []; property string version: ""
    function pide(met, args, firma, listo) {
        const r = DBus.SessionBus.asyncCall({ service: "org.onda.Tarjetas", path: "/org/onda/Tarjetas", iface: "org.onda.Tarjetas", member: met, arguments: args, signature: firma })
        r.finished.connect(() => { if (listo) listo(r.isError ? "" : String(r.value && r.value.value !== undefined ? r.value.value : r.value)); r.destroy() })
    }
    // El servicio contesta cuando hay algo nuevo, asi que no hay que andar preguntando.
    function sigue() { pide("Bloqueo", [version], "(s)", t => { let d = null; try { d = JSON.parse(t) } catch (x) {} if (d) { if (d.version !== version) { version = d.version; widgets = d.widgets } otra.interval = 50 } else otra.interval = 8000; otra.restart() }) }
    function toca(app, id, accion, listo) { pide("Toca", [app, id, accion], "(sss)", t => listo(t === "true")) }
    Timer { id: otra; onTriggered: e.sigue() }
    Component.onCompleted: sigue()
}
