import QtQuick
import QtQuick.Layouts
import QtCore
Hoja { id: h
    property var b: JSON.parse(sis.sabido("PDock.b") || "null") || ({ lugar: "bottom", oculta: "none", alto: 64, ancho: "fill", crece: true, cuanto: 70, rebota: true, vista: true }); onBChanged: sis.anota("PDock.b", JSON.stringify(b))
    property bool avisos: String(sis.lee("plasmanotifyrc", "Badges", "InTaskManager", true)) === "true"
    readonly property string busca: "var P = panels().filter(function(p) { return p.widgets('org.kde.plasma.icontasks').length })[0], T = P ? P.widgets('org.kde.plasma.icontasks')[0] : null; if (T) T.currentConfigGroup = ['General']; "
    readonly property var claves: ({ crece: "ondaCrece", cuanto: "ondaCuanto", rebota: "ondaRebota", vista: "showToolTips" })
    function anota(que, v) { const n = Object.assign({}, b); n[que] = v; b = n }
    function icono(que, v) { anota(que, v); sis.plasma(busca + "if (T) { T.writeConfig('" + claves[que] + "', " + JSON.stringify(v) + "); T.reloadConfig() }") }
    function panel(que, v) { anota(que, v); sis.plasma(busca + "if (P) P." + { lugar: "location", oculta: "hiding", alto: "height" }[que] + " = " + JSON.stringify(v)) }
    function forma(v) { anota("ancho", v); sis.plasma(busca + "if (P) { " + (v === "fill" ? "P.lengthMode = 'fill'" : "P.lengthMode = 'custom'; P.alignment = 'center'; P.minimumLength = P.maximumLength = Math.min(1040, screenGeometry(P.screen).width)") + " }") }
    function lee() { sis.plasma(busca + "if (T) print(JSON.stringify({ lugar: P.location, oculta: P.hiding, alto: P.height, ancho: P.lengthMode, crece: String(T.readConfig('ondaCrece', true)) === 'true', cuanto: Number(T.readConfig('ondaCuanto', 70)), rebota: String(T.readConfig('ondaRebota', true)) === 'true', vista: String(T.readConfig('showToolTips', true)) === 'true', buscar: (function(w) { if (!w) return true; w.currentConfigGroup = ['General']; return String(w.readConfig('buscar', true)) === 'true' })(P.widgets('org.onda.cajon')[0]) }))", t => { try { h.b = JSON.parse(t) } catch (e) { console.warn("Plasma no respondió", t) } }) }
    property var ba: JSON.parse(sis.sabido("PDock.ba") || "null") || ({ pantallas: [], todas: false, carpetas: [] }); onBaChanged: sis.anota("PDock.ba", JSON.stringify(ba)); property bool anda: false; property string nota: ""
    property bool sabe: false
    function barra(a) { const antes = ba, n = Object.assign({}, ba); anda = a[0] !== "estado"; nota = ""
        if (a[0] === "carpeta") n.carpetas = ba.carpetas.filter(x => x !== a[1]).concat(a[2] === "si" ? [a[1]] : []); else if (anda) n[a[0]] = a[1] === "si"; ba = n      // se ve al tocar
        sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/barra.py"].concat(a), t => { anda = false; sabe = true; try { const o = JSON.parse(t.trim().split("\n").pop()); if (o.error) { nota = o.error; ba = antes } else ba = o } catch (e) { ba = antes } }) }
    readonly property var sitios: [{ id: "DownloadLocation", dice: "Descargas" }, { id: "DocumentsLocation", dice: "Documentos" }, { id: "PicturesLocation", dice: "Imágenes" }].map(s => ({ dice: s.dice, ruta: decodeURIComponent(StandardPaths.writableLocation(StandardPaths[s.id]).toString().replace("file://", "")) }))
    Component.onCompleted: { lee(); barra(["estado"]) }
    izquierda: [
        Tarjeta { titulo: "Iconos"
            FilaSi { dice: "Agrandar al pasar"; puesto: h.b.crece; onCambia: v => h.icono("crece", v) }
            Fila { visible: h.b.crece; dice: "Cuánto crece"; Deslizador { dice: "Cuánto crecen los iconos"; pasos: 10; valor: (h.b.cuanto - 20) / 100; onSuelta: v => h.icono("cuanto", Math.round(20 + v * 100)) } }
            FilaSi { dice: "El icono respira al abrir"; puesto: h.b.rebota; onCambia: v => h.icono("rebota", v) }
            FilaSi { dice: "Ver la ventana antes de abrirla"; puesto: h.b.vista; onCambia: v => h.icono("vista", v) }
            FilaSi { dice: "Avisos y progreso en el icono"; puesto: h.avisos; onCambia: v => { h.avisos = v; sis.pon("plasmanotifyrc", "Badges", "InTaskManager", v); sis.pon("plasmanotifyrc", "Jobs", "InTaskManager", v) } } },
        Tarjeta { titulo: "Carpetas en la barra"
            Repeater { model: h.sitios; FilaSi { required property var modelData; required property int index; enabled: h.sabe && !h.anda; dice: modelData.dice; abajo: index ? "" : "Un toque la abre encima de la barra, con lo nuevo primero"; linea: index < 2; puesto: h.ba.carpetas.includes(modelData.ruta); onCambia: v => h.barra(["carpeta", modelData.ruta, v ? "si" : "no"]) } }
            Letra { visible: h.nota !== "" || h.anda; Layout.bottomMargin: 10; Layout.fillWidth: true; wrapMode: Text.Wrap; font.pixelSize: 14; text: h.nota || "Un momento, la barra parpadea y vuelve…" } } ]
    derecha: [
        Tarjeta { titulo: "Forma"
            FilaSi { dice: "Caja de buscar"; abajo: "Al lado del botón de inicio"; puesto: h.b.buscar !== false; onCambia: v => { h.anota("buscar", v); sis.plasma("panels().forEach(function(p) { p.widgets('org.onda.cajon').forEach(function(w) { w.currentConfigGroup = ['General']; w.writeConfig('buscar', " + v + "); w.reloadConfig() }) })") } }
            component Pone: FilaSi { property string pieza; property string clave2; Component.onCompleted: sis.plasma("var v = true; panels().forEach(function(p) { p.widgets('" + pieza + "').forEach(function(w) { w.currentConfigGroup = ['General']; v = String(w.readConfig('" + clave2 + "', true)) === 'true' }) }); print(v)", t => puesto = t.trim() !== "false"); onCambia: v => { puesto = v; sis.plasma("panels().forEach(function(p) { p.widgets('" + pieza + "').forEach(function(w) { w.currentConfigGroup = ['General']; w.writeConfig('" + clave2 + "', " + v + "); w.reloadConfig() }) })") } }
            Pone { pieza: "org.onda.cajon"; clave2: "ventanas"; dice: "Ver las ventanas abiertas"; abajo: "El botón al lado de Buscar" }
            Pone { pieza: "org.onda.estado"; clave2: "emojis"; dice: "Emojis" }
            Pone { pieza: "org.onda.estado"; clave2: "idioma"; dice: "Idioma del teclado" }
            FilaSi { enabled: h.sabe && !h.anda; dice: "El tiempo en la esquina"; puesto: !!h.ba.clima; onCambia: v => h.barra(["clima", v ? "si" : "no"]) }
            FilaMenu { dice: "Largo"; opciones: [{ id: "fill", dice: "De lado a lado" }, { id: "custom", dice: "Isla corta" }]; elegida: h.b.ancho; onElige: v => h.forma(v) }
            Fila { dice: "Tamaño"; Deslizador { dice: "Tamaño del dock"; pasos: 10; valor: (h.b.alto - 44) / 40; onSuelta: v => h.panel("alto", Math.round(44 + v * 40)) } }
            FilaMenu { dice: "Lugar"; opciones: [{ id: "bottom", dice: "Abajo" }, { id: "top", dice: "Arriba" }]; elegida: h.b.lugar; onElige: v => h.panel("lugar", v) }
            FilaMenu { dice: "Esconderse"; opciones: [{ id: "none", dice: "Nunca" }, { id: "dodgewindows", dice: "Si una ventana lo tapa" }, { id: "autohide", dice: "Siempre" }]; elegida: h.b.oculta; onElige: v => h.panel("oculta", v) } },
        Tarjeta { visible: h.ba.pantallas.length > 1; titulo: "Otras pantallas"
            FilaSi { linea: false; enabled: h.sabe && !h.anda; dice: "Barra en todas"; abajo: "En cada una se ven solo sus ventanas"; puesto: h.ba.todas; onCambia: v => h.barra(["todas", v ? "si" : "no"]) } },
        Tarjeta { titulo: "Tus apps"
            Fila { dice: "Fijar una app"; abajo: "Arrástrala desde el menú de inicio hasta el dock" }
            Fila { dice: "Cambiar el orden"; abajo: "Arrastra un icono hacia los lados" } } ]
}
