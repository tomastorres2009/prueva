import QtQuick
import QtQuick.Layouts
import QtQml.Models
import org.kde.plasma.private.volume as Sonido
import org.kde.plasma.private.brightnesscontrolplugin as Brillo
Hoja {
    id: h
    property var pantallas: []
    readonly property var pan: pantallas.find(p => p.enabled) || null
    readonly property var modo: pan ? pan.modes.find(m => m.id === pan.currentModeId) : null
    function leePantallas() { sis.corre("kscreen-doctor -j", t => { try { h.pantallas = JSON.parse(t.slice(t.indexOf("{"))).outputs.filter(o => o.connected) } catch (e) { h.pantallas = [] } }) }
    // El nombre sale de la lista del sistema y se manda como argumento suelto, sin pasar por la consola.
    function ajusta(que) { sis.abre(["kscreen-doctor", "output." + pan.name + "." + que]); luego.restart() }
    Timer { id: luego; interval: 1500; onTriggered: h.leePantallas() }
    Component.onCompleted: { leePantallas(); juntaSalidas() }
    readonly property var salida: Sonido.PreferredDevice.sink; readonly property var micro: Sonido.PreferredDevice.source
    readonly property int lleno: Sonido.PulseAudio.NormalVolume
    property var salidas: []; property var micros: []
    function junta(i) { const l = []; for (let k = 0; k < i.count; k++) { const o = i.objectAt(k); if (o && o.po && !(o.po.monitorOf >= 0 && i === cap)) l.push({ id: String(o.po.index), dice: o.po.description, po: o.po }) } return l }
    function juntaSalidas() { salidas = junta(par); micros = junta(cap) }
    Instantiator { id: par; model: Sonido.SinkModel {} delegate: QtObject { required property var model; readonly property var po: model.PulseObject } onCountChanged: Qt.callLater(h.juntaSalidas) }
    Instantiator { id: cap; model: Sonido.SourceModel {} delegate: QtObject { required property var model; readonly property var po: model.PulseObject } onCountChanged: Qt.callLater(h.juntaSalidas) }
    Brillo.ScreenBrightnessControl { id: brillo; isSilent: true }
    Brillo.NightLightControl { id: noche }
    izquierda: [
        Tarjeta { titulo: "Pantalla"
            Repeater { model: brillo.isBrightnessAvailable ? brillo.displays : null
                Fila { required property string displayName; required property int brightness; required property int maxBrightness; dice: "Brillo"
                    Deslizador { dice: "Brillo"; valor: maxBrightness > 0 ? brightness / maxBrightness : 0; onMueve: v => brillo.setBrightness(displayName, Math.max(1, Math.round(v * maxBrightness))) } } }
            Fila { visible: h.pantallas.some(p => /^(eDP|LVDS|DSI)/.test(p.name)); dice: "El brillo no cambia"; abajo: "Pruebo otra forma de manejar la luz"; flecha: true; onToque: sis.abre(["onda-herramientas", "arregla:brillo"]) }
            FilaMenu { visible: !!h.modo; dice: "Frecuencia"; elegida: h.modo ? h.modo.id : ""
                opciones: { if (!h.modo) return []; const v = {}; h.pan.modes.filter(m => m.size.width === h.modo.size.width && m.size.height === h.modo.size.height).forEach(m => { const z = Math.round(m.refreshRate); if (!v[z] || m.id === h.modo.id) v[z] = m }); return Object.keys(v).sort((a, b) => b - a).map(z => ({ id: v[z].id, dice: z + " Hz" })) }
                onElige: v => h.ajusta("mode." + v) }
            FilaMenu { visible: !!h.modo; dice: "Resolución"; elegida: h.modo ? h.modo.size.width + "x" + h.modo.size.height : ""
                opciones: { if (!h.modo) return []; const v = {}; h.pan.modes.slice().sort((a, b) => b.refreshRate - a.refreshRate).forEach(m => { const k = m.size.width + "x" + m.size.height; if (!v[k]) v[k] = m }); return Object.keys(v).sort((a, b) => b.split("x")[0] - a.split("x")[0]).map(k => ({ id: k, dice: k.replace("x", " × "), modo: v[k].id })) }
                onElige: v => h.ajusta("mode." + opciones.find(o => o.id === v).modo) }
            FilaMenu { visible: !!h.pan; dice: "Escala"; elegida: h.pan ? String(h.pan.scale) : "1"; opciones: [1, 1.25, 1.5, 1.75, 2].map(e => ({ id: String(e), dice: e * 100 + " %" })); onElige: v => h.ajusta("scale." + v) }
            FilaSi { dice: "Luz nocturna"; abajo: "Colores más cálidos"; puesto: noche.running
                onCambia: v => { sis.pon("kwinrc", "NightColor", "Mode", "Constant"); sis.pon("kwinrc", "NightColor", "NightTemperature", 4000); sis.pon("kwinrc", "NightColor", "Active", v); sis.kwin() } }
            Fila { dice: "Horario de la luz nocturna"; flecha: true; onToque: ventana.abreKde("kcm_nightlight") }
            Fila { dice: "Pantalla externa"; valor: h.pantallas.length > 1 ? h.pantallas.length - 1 + " conectada" : "No conectada"; flecha: true; onToque: ventana.abreKde("kcm_kscreen") } }
    ]
    derecha: [
        Tarjeta { titulo: "Sonido"
            Fila { dice: "Volumen"; Deslizador { dice: "Volumen"; enabled: !!h.salida; valor: h.salida ? Math.min(1, h.salida.volume / h.lleno) : 0; onMueve: v => { h.salida.volume = Math.round(v * h.lleno); h.salida.muted = false } } }
            FilaMenu { dice: "Salida"; opciones: h.salidas; valor: h.salida ? h.salida.description : "Ninguna"; elegida: h.salida ? String(h.salida.index) : ""; onElige: v => { h.salidas.find(x => x.id === v).po.default = true } }
            FilaMenu { dice: "Micrófono"; opciones: h.micros; valor: h.micro ? h.micro.description : "Ninguno"; elegida: h.micro ? String(h.micro.index) : ""; onElige: v => { h.micros.find(x => x.id === v).po.default = true } }
            Fila { dice: "Volumen del micrófono"; Deslizador { dice: "Volumen del micrófono"; enabled: !!h.micro; valor: h.micro ? Math.min(1, h.micro.volume / h.lleno) : 0; onMueve: v => { h.micro.volume = Math.round(v * h.lleno); h.micro.muted = false } } }
            Fila { dice: "Volumen por app"; flecha: true; onToque: ventana.abreKde("kcm_pulseaudio") } }
    ]
}
