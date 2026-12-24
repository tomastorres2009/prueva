import QtQuick
import org.kde.bluezqt as BluezQt
import "file:///usr/share/onda/aparatos/aparatos.js" as Cual
Item { id: m; property var hoja; property var pares: ({})
    readonly property var radio: BluezQt.Manager.usableAdapter
    readonly property var glifos: ({ "audio-headset": ["audifono", "#6b45a8"], "audio-headphones": ["audifono", "#6b45a8"], "audio-card": ["bocina", "#6b45a8"], "phone": ["celular", "#d9432f"], "computer": ["equipo", "#1787a8"], "input-keyboard": ["teclado", "#50627e"], "input-mouse": ["raton", "#50627e"], "input-gaming": ["juego", "#d02a78"], "input-tablet": ["raton", "#50627e"], "printer": ["impresora", "#1787a8"] })
    // Los que no dicen su nombre son sensores y balizas del vecindario: solo estorban.
    readonly property var equipos: BluezQt.Manager.devices.filter(d => !d.paired && d.name && d.name.replace(/[-:]/g, "") !== d.address.replace(/:/g, "")).sort((a, b) => (b.rssi || -200) - (a.rssi || -200)).slice(0, 8).map(d => ({ id: d.address, nombre: d.name, modelo: Cual.cual(d.icon, d.name), glifo: (glifos[d.icon] || ["bt", "#2f73c4"])[0], tono: (glifos[d.icon] || ["bt", "#2f73c4"])[1] }))
    function busca(si) { if (!radio) { hoja.nota = "Prende el Bluetooth primero"; return } if (si && !radio.discovering) radio.startDiscovery(); else if (!si && radio.discovering) radio.stopDiscovery() }
    onHojaChanged: busca(true)
    Component.onDestruction: if (radio && radio.discovering) radio.stopDiscovery()
    function porque(e) { const P = BluezQt.PendingCall; return e === P.AuthenticationTimeout ? "Nadie aceptó a tiempo" : e === P.AuthenticationRejected || e === P.AuthenticationCanceled ? "En el aparato dijeron que no" : e === P.AuthenticationFailed ? "El código no coincidió" : e === P.ConnectionAttemptFailed ? "Está lejos o apagado" : "Acércalo, déjalo en modo de emparejar y prueba otra vez" }
    function une(id) { const d = BluezQt.Manager.deviceForAddress(id); if (!d) { hoja.termina(false, "Ya no lo veo cerca"); return }
        busca(false)
        const fin = () => { d.trusted = true; const c = d.connectToDevice(); c.finished.connect(x => { if (m.hoja) m.hoja.termina(true, x.error ? "Quedó emparejado. Se conecta cuando lo uses" : "") }) }
        if (d.paired) { fin(); return }
        const c = d.pair(); c.finished.connect(x => { if (!m.hoja) return; if (x.error && !d.paired) m.hoja.termina(false, m.porque(x.error)); else fin() }) }
}
