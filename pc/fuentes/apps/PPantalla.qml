import QtQuick
import QtQuick.Layouts
import QtQml.Models
import org.kde.plasma.private.volume as Sonido
import org.kde.plasma.private.brightnesscontrolplugin as Brillo
Hoja {
    id: h
    property var pantallas: []
    property string cual: ""; readonly property var pan: pantallas.find(p => p.enabled && p.name === cual) || pantallas.find(p => p.enabled) || null
    readonly property var modo: pan ? pan.modes.find(m => m.id === pan.currentModeId) : null
    function leePantallas() { sis.corre("kscreen-doctor -j", t => { try { h.pantallas = JSON.parse(t.slice(t.indexOf("{"))).outputs.filter(o => o.connected) } catch (e) { h.pantallas = [] } }) }
    // El nombre sale de la lista del sistema y se manda como argumento suelto, sin pasar por la consola.
    function ajusta(que) { sis.abre(["kscreen-doctor", "output." + pan.name + "." + que]); luego.restart() }
    Timer { id: luego; interval: 1500; onTriggered: h.leePantallas() }
    Component.onCompleted: { leePantallas(); juntaSalidas(); pideLuz(["estado"]) }
    Timer { interval: 4000; repeat: true; running: ventana.active && !varias.yendo; onTriggered: varias.manda([]) }
    readonly property var salida: Sonido.PreferredDevice.sink; readonly property var micro: Sonido.PreferredDevice.source
    readonly property int lleno: Sonido.PulseAudio.NormalVolume
    property var salidas: []; property var micros: []
    function junta(i) { const l = []; for (let k = 0; k < i.count; k++) { const o = i.objectAt(k); if (o && o.po && !(o.po.monitorOf >= 0 && i === cap)) l.push({ id: String(o.po.index), dice: o.po.description, po: o.po }) } return l }
    function juntaSalidas() { salidas = junta(par); micros = junta(cap) }
    Instantiator { id: par; model: Sonido.SinkModel {} delegate: QtObject { required property var model; readonly property var po: model.PulseObject } onCountChanged: Qt.callLater(h.juntaSalidas) }
    Instantiator { id: cap; model: Sonido.SourceModel {} delegate: QtObject { required property var model; readonly property var po: model.PulseObject } onCountChanged: Qt.callLater(h.juntaSalidas) }
    Brillo.ScreenBrightnessControl { id: brillo; isSilent: true }
    // La luz calida: se pregunta a KWin si de verdad la puso. Otro boton (barra, isla, voz) tambien puede cambiarla.
    property var luz: ({ si: false, ahora: false, tono: 4000, horario: false, desde: "18:00", hasta: "06:00" })
    function pideLuz(a) { sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/noche.py"].concat(a), t => { try { h.luz = JSON.parse(t) } catch (e) { } }) }
    Brillo.NightLightControl { id: noche; onRunningChanged: esperaLuz.restart() } Timer { id: esperaLuz; interval: 400; onTriggered: h.pideLuz(["estado"]) }
    readonly property var horas: { const l = []; for (let i = 0; i < 48; i++) { const a = Math.floor(i / 2), m = i % 2 ? "30" : "00"; l.push({ id: String(a).padStart(2, "0") + ":" + m, dice: (a % 12 || 12) + ":" + m + (a < 12 ? " a. m." : " p. m.") }) } return l }
    Pide { id: varias; que: "pantallas"; onHecho: h.leePantallas() }
    readonly property var otra: varias.d && varias.d.l.length > 1 ? varias.d.l[1] : null
    readonly property string lado: !otra ? "" : otra.y < 0 || varias.d.l[0].y > 0 ? "arriba" : otra.x < varias.d.l[0].x ? "izquierda" : "derecha"
    izquierda: [
        Tarjeta { titulo: "Pantalla"
            Repeater { model: brillo.isBrightnessAvailable ? brillo.displays : null
                Fila { required property string displayName; required property int brightness; required property int maxBrightness; dice: "Brillo"
                    Deslizador { dice: "Brillo"; valor: maxBrightness > 0 ? brightness / maxBrightness : 0; onMueve: v => brillo.setBrightness(displayName, Math.max(1, Math.round(v * maxBrightness))) } } }
            Fila { visible: h.pantallas.some(p => /^(eDP|LVDS|DSI)/.test(p.name)); dice: "El brillo no cambia"; abajo: "Pruebo otra forma de manejar la luz"; flecha: true; onToque: ventana.irA("z-arregla:brillo") }
            FilaMenu { visible: !!h.modo; dice: "Frecuencia"; elegida: h.modo ? h.modo.id : ""
                opciones: { if (!h.modo) return []; const v = {}; h.pan.modes.filter(m => m.size.width === h.modo.size.width && m.size.height === h.modo.size.height).forEach(m => { const z = Math.round(m.refreshRate); if (!v[z] || m.id === h.modo.id) v[z] = m }); return Object.keys(v).sort((a, b) => b - a).map(z => ({ id: v[z].id, dice: z + " Hz" })) }
                onElige: v => h.ajusta("mode." + v) }
            FilaMenu { visible: !!h.modo; dice: "Resolución"; elegida: h.modo ? h.modo.size.width + "x" + h.modo.size.height : ""
                opciones: { if (!h.modo) return []; const v = {}; h.pan.modes.slice().sort((a, b) => b.refreshRate - a.refreshRate).forEach(m => { const k = m.size.width + "x" + m.size.height; if (!v[k]) v[k] = m }); return Object.keys(v).sort((a, b) => b.split("x")[0] - a.split("x")[0]).map(k => ({ id: k, dice: k.replace("x", " × "), modo: v[k].id })) }
                onElige: v => h.ajusta("mode." + opciones.find(o => o.id === v).modo) }
            FilaMenu { visible: !!h.pan; dice: "Escala"; elegida: h.pan ? String(h.pan.scale) : "1"; opciones: [1, 1.25, 1.5, 1.75, 2].concat(h.pan && [1, 1.25, 1.5, 1.75, 2].indexOf(h.pan.scale) < 0 ? [h.pan.scale] : []).sort((a, b) => a - b).map(e => ({ id: String(e), dice: Math.round(e * 100) + " %" })); onElige: v => h.ajusta("scale." + v) }
            FilaMenu { visible: h.pantallas.filter(p => p.enabled).length > 1; dice: "Estos ajustes son de"; elegida: h.pan ? h.pan.name : ""; opciones: h.pantallas.filter(p => p.enabled).map(p => ({ id: p.name, dice: /^(eDP|LVDS|DSI)/.test(p.name) ? "La de la PC" : (varias.d && (varias.d.l.find(x => x.n === p.name) || {}).dice) || p.name })); onElige: v => h.cual = v } },
        Tarjeta { titulo: "Luz cálida"
            FilaSi { dice: "Luz cálida"; abajo: !h.luz.si ? "Cansa menos la vista de noche" : h.luz.ahora ? "Puesta ahora" : "Se pone a las " + (h.horas.find(x => x.id === h.luz.desde) || { dice: h.luz.desde }).dice; puesto: h.luz.si; onCambia: v => h.pideLuz([v ? "si" : "no"]) }
            Fila { dice: "Qué tan cálida"; Deslizador { dice: "Qué tan cálida"; valor: 1 - (h.luz.tono - 2000) / 4000; onSuelta: v => h.pideLuz(["tono", String(Math.round((6000 - v * 4000) / 100) * 100)]) } }
            FilaSi { dice: "Solo a ciertas horas"; puesto: h.luz.horario; onCambia: v => h.pideLuz(v ? ["cuando", h.luz.desde, h.luz.hasta] : ["cuando", "siempre"]) }
            Pliegue { abierto: h.luz.horario
                FilaMenu { dice: "Desde las"; opciones: h.horas; elegida: h.luz.desde; onElige: v => h.pideLuz(["cuando", v, h.luz.hasta]) }
                FilaMenu { dice: "Hasta las"; opciones: h.horas; elegida: h.luz.hasta; onElige: v => h.pideLuz(["cuando", h.luz.desde, v]) } } },
        Tarjeta { titulo: "Otra pantalla"
            Fila { visible: !h.otra; linea: false; dice: "No hay ninguna conectada"; abajo: "Conecta un televisor o un monitor y aparece aquí" }
            Letra { visible: !!h.otra; Layout.fillWidth: true; Layout.bottomMargin: 8; text: h.otra ? h.otra.dice : ""; opacity: 0.94 }
            Segmentos { visible: !!h.otra; Layout.fillWidth: true; Layout.bottomMargin: 8; elegida: varias.d ? varias.d.como : ""; opciones: [{ id: "solo", dice: "Solo la PC" }, { id: "duplica", dice: "Duplicar" }, { id: "amplia", dice: "Ampliar" }, { id: "otra", dice: "Solo la otra" }]; onToque: v => varias.manda([v]) }
            FilaMenu { visible: !!h.otra && varias.d.como === "amplia"; dice: "Dónde está la otra"; elegida: h.lado; opciones: [{ id: "derecha", dice: "A la derecha" }, { id: "izquierda", dice: "A la izquierda" }, { id: "arriba", dice: "Arriba" }]; onElige: v => varias.manda([v]) }
            Letra { visible: varias.error !== "" && !!h.otra; Layout.fillWidth: true; Layout.bottomMargin: 8; text: varias.error; font.pixelSize: 14; color: "#ffb4a8" } }
    ]
    derecha: [
        Tarjeta { titulo: "Sonido"
            Fila { dice: "Volumen"; Deslizador { dice: "Volumen"; enabled: !!h.salida; valor: h.salida ? Math.min(1, h.salida.volume / h.lleno) : 0; onMueve: v => { h.salida.volume = Math.round(v * h.lleno); h.salida.muted = false } } }
            FilaMenu { dice: "Salida"; opciones: h.salidas; valor: h.salida ? h.salida.description : "Ninguna"; elegida: h.salida ? String(h.salida.index) : ""; onElige: v => { h.salidas.find(x => x.id === v).po.default = true } }
            FilaMenu { dice: "Micrófono"; opciones: h.micros; valor: h.micro ? h.micro.description : "Ninguno"; elegida: h.micro ? String(h.micro.index) : ""; onElige: v => { h.micros.find(x => x.id === v).po.default = true } }
            Fila { dice: "Volumen del micrófono"; Deslizador { dice: "Volumen del micrófono"; enabled: !!h.micro; valor: h.micro ? Math.min(1, h.micro.volume / h.lleno) : 0; onMueve: v => { h.micro.volume = Math.round(v * h.lleno); h.micro.muted = false } } }
            Fila { dice: "Sonido envolvente y ecualizador"; flecha: true; onToque: ventana.irA("k-sonido") } },
        Tarjeta { titulo: "Volumen de cada app"
            Letra { visible: apps.count === 0; Layout.fillWidth: true; Layout.bottomMargin: 10; text: "Aquí salen las apps que están sonando"; font.pixelSize: 14; opacity: 0.94 }
            Repeater { id: apps; model: Sonido.SinkInputModel {}
                Fila { id: fa; required property var model; required property int index; readonly property var po: model.PulseObject; linea: index > 0; dice: po && po.client && po.client.name || po && po.name || "Una app"; abajo: po && po.client && po.name !== po.client.name ? po.name : ""
                    Deslizador { dice: "Volumen de " + fa.dice; valor: fa.po ? Math.min(1, fa.po.volume / h.lleno) : 0; onMueve: v => { fa.po.volume = Math.round(v * h.lleno); fa.po.muted = false } } } } }
    ]
}
