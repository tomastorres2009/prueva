import QtQuick
import org.kde.notificationmanager as Avisos
import org.kde.plasma.workspace.dbus as DBus

// Los mensajes que se pueden contestar van a la isla. Vive aca porque solo desde dentro de Plasma se le puede responder a la app de verdad.
// La primera vez que una app manda uno, sus avisos pasan a salir en la isla y no tambien en la esquina; si la isla no los quiere, vuelven a la esquina.
Item {
    id: m
    property var ajustes                 // Avisos.Settings
    property bool callado: false
    property var suyas: []               // apps que ya salen en la isla
    signal guarda(var lista)
    readonly property int popups: Avisos.Settings.ShowPopups

    Avisos.Notifications { id: todos; showExpired: true; showDismissed: true; showJobs: false; groupMode: Avisos.Notifications.GroupDisabled; urgencies: Avisos.Notifications.LowUrgency | Avisos.Notifications.NormalUrgency | Avisos.Notifications.CriticalUrgency }
    readonly property date nace: new Date()
    Instantiator { model: todos
        delegate: QtObject {
            required property var model
            readonly property string cuerpo: (model.summary || "") + "\n" + (model.body || "")
            property bool listo: false
            onCuerpoChanged: if (listo) Qt.callLater(m.lleva, model)      // la misma conversacion sigue: el aviso se reemplaza
            Component.onCompleted: { listo = true; if (!model.expired && !model.dismissed && model.created > m.nace) Qt.callLater(m.lleva, model) }
        }
    }

    function clave(a) { return a.desktopEntry ? "e:" + a.desktopEntry : a.notifyRcName ? "s:" + a.notifyRcName : "" }
    function como(k) { return k[0] === "e" ? ajustes.applicationBehavior(k.slice(2)) : ajustes.serviceBehavior(k.slice(2)) }
    function pon(k, v) { if (k[0] === "e") ajustes.setApplicationBehavior(k.slice(2), v); else ajustes.setServiceBehavior(k.slice(2), v); ajustes.save() }
    function toma(k) { if (!k || suyas.includes(k)) return; suyas = suyas.concat([k]); guarda(suyas); pon(k, como(k) & ~popups) }
    function suelta(k) { if (!suyas.includes(k)) return; suyas = suyas.filter(x => x !== k); guarda(suyas); pon(k, como(k) | popups) }
    function limpio(t, n) { return String(t || "").replace(/<br\s*\/?>/gi, "\n").replace(/<[^>]*>/g, "").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, "\"").replace(/&amp;/g, "&").trim().slice(0, n) }

    function lleva(a) {
        if (!a || a.notificationId === undefined || callado) return
        const k = clave(a), mia = suyas.includes(k)
        if (!mia && (!a.hasReplyAction || k !== "" && !(como(k) & popups))) return     // no se contesta, o la persona ya la habia silenciado
        const d = { id: a.notificationId, app: String(a.applicationName || "").slice(0, 60), icono: String(a.iconName || a.applicationIconName || "").slice(0, 200), titulo: limpio(a.summary, 80), texto: limpio(a.body, 400), contesta: !!a.hasReplyAction, pista: limpio(a.replyPlaceholderText, 60), de: String(a.originName || "").slice(0, 40) }
        llama("Mensaje", [new DBus.string(JSON.stringify(d))], "(s)", v => { if (v === true) { toma(k); escucha() } else suelta(k) })
    }
    function llama(que, args, firma, listo) {
        const r = DBus.SessionBus.asyncCall({ service: "org.onda.Isla", path: "/org/onda/Isla", iface: "org.onda.Isla", member: que, arguments: args, signature: firma })
        r.finished.connect(() => { listo(r.isError ? undefined : (r.value && r.value.value !== undefined ? r.value.value : r.value)); r.destroy() })
    }
    // La isla deja la llamada en espera y contesta cuando hay algo que decir; cada tanto vuelve vacia y se repite.
    property bool oyendo: false
    function escucha() {
        if (oyendo) return
        oyendo = true
        llama("Espera", [], "", v => {
            oyendo = false
            if (v === undefined || v === "fin") return
            let o = null; try { o = JSON.parse(v) } catch (e) { }
            if (o && o.texto) llama("Contestado", [new DBus.bool(contesta(o.id, o.texto))], "(b)", () => {})
            escucha()
        })
    }
    function contesta(id, texto) {
        for (let i = 0; i < todos.count; i++) {
            const x = todos.index(i, 0)
            if (todos.data(x, Avisos.Notifications.IdRole) !== id) continue
            if (!todos.data(x, Avisos.Notifications.HasReplyActionRole) || todos.data(x, Avisos.Notifications.ExpiredRole)) return false
            todos.reply(x, texto, Avisos.Notifications.Close); return true
        }
        return false
    }
}
