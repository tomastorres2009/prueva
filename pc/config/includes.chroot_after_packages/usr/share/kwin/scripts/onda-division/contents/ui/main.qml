import QtQuick
import QtQuick.Window
import org.kde.kwin
import org.kde.kirigami as Kirigami
// Division de pantalla: al llevar una ventana hacia arriba salen las formas de repartirla; se suelta en un cuadro y Onda pregunta que va en los demas.
Suelto { id: raiz
    readonly property int aire: 12
    readonly property int isla: 46   // lo que se deja arriba para que la isla no tape los botones
    // Cada forma es una lista de partes: x, y, ancho, alto, de 0 a 1.
    readonly property var formas: [ [[0, 0, .5, 1], [.5, 0, .5, 1]], [[0, 0, .66, 1], [.66, 0, .34, 1]], [[0, 0, 1 / 3, 1], [1 / 3, 0, 1 / 3, 1], [2 / 3, 0, 1 / 3, 1]],
        [[0, 0, .6, 1], [.6, 0, .4, .5], [.6, .5, .4, .5]], [[0, 0, .5, .5], [.5, 0, .5, .5], [0, .5, .5, .5], [.5, .5, .5, .5]] ]
    property var llevada: null; property bool cerca: false; property int forma: -1; property int parte: -1
    property var grupo: []           // las ventanas repartidas: { v, antes, r }
    property var libres: []          // las partes que faltan por llenar
    readonly property bool pregunta: libres.length > 0
    property rect lugar              // la zona util de la pantalla
    property var base: null          // como estaba todo al empezar a cambiar un tamaño

    function sirve(v) { return !!v && v.normalWindow && v.moveable && v.resizeable && !v.fullScreen && !v.skipTaskbar }
    function cuadro(p) { const r = Qt.rect(lugar.x, lugar.y + isla, lugar.width, lugar.height - isla), a = aire, x = r.x + a + p[0] * (r.width - a), y = r.y + a + p[1] * (r.height - a); return Qt.rect(Math.round(x), Math.round(y), Math.round(p[2] * (r.width - a) - a), Math.round(p[3] * (r.height - a) - a)) }
    function de(v) { return grupo.find(g => g.v === v) || null }
    function saca(v) { if (de(v)) grupo = grupo.filter(g => g.v !== v) }
    function pon(v, p) {
        const ya = de(v), r = cuadro(p), antes = ya ? ya.antes : Qt.size(v.frameGeometry.width, v.frameGeometry.height)
        saca(v); v.tile = null; if (v.maximizeMode) v.setMaximize(false, false); v.frameGeometry = r; grupo = grupo.concat([{ v: v, antes: antes, p: p }])
    }
    // Windows + flecha, o llevarla a un borde: KWin la acomoda por su cuenta. Aca pasa a ser parte de la division: deja lugar a la isla y pregunta que va al lado.
    function encaja(v) {
        if (!v.tile || !sirve(v)) return
        const t = v.tile.relativeGeometry, p = [t.x, t.y, t.width, t.height], choca = q => q[0] < p[0] + p[2] - .02 && p[0] < q[0] + q[2] - .02 && q[1] < p[1] + p[3] - .02 && p[1] < q[1] + q[3] - .02
        if (p[2] > .98) return
        lugar = Workspace.clientArea(KWin.MaximizeArea, v); libres = []; grupo = grupo.filter(g => g.v !== v && !choca(g.p)); pon(v, p)
        grupo = grupo.map(g => g.v === v ? { v: v, p: p, antes: Qt.size(Math.round(lugar.width * .74), Math.round(lugar.height * .78)) } : g)
        if (p[3] > .98 && Math.abs(p[2] - .5) < .02 && grupo.length === 1) { libres = [[p[0] < .1 ? .5 : 0, 0, .5, 1]]; sigue() }
    }
    function candidatas() { const l = [], w = Workspace.stackingOrder; for (let i = w.length - 1; i >= 0; i--) if (sirve(w[i]) && !de(w[i]) && w[i].output === Workspace.activeScreen && (!w[i].desktops.length || w[i].desktops.indexOf(Workspace.currentDesktop) >= 0)) l.push(w[i]); return l }
    property var opciones: []
    function sigue() { opciones = pregunta ? candidatas().slice(0, 6) : []; if (!opciones.length) libres = [] }
    function elige(v) { const p = libres[0]; v.minimized = false; pon(v, p); libres = libres.slice(1); Workspace.activeWindow = v; sigue() }

    // --- el espacio entre dos ventanas repartidas se arrastra: { v: vertical, p: donde empieza, a, b: desde y hasta, antes: [], despues: [] }
    property var lineas: []
    property var activa: Workspace.activeWindow   // la ultima ventana de verdad: al tocar el divisor, KWin se queda un instante sin ninguna
    property bool jala: false
    // En Wayland cada app tarda un instante en tomar su medida: se traza cuando dejan de moverse.
    onGrupoChanged: asienta.restart()
    Timer { id: asienta; interval: 220; onTriggered: raiz.traza() }
    readonly property bool conLineas: !llevada && !pregunta && grupo.length > 1 && !!de(activa) && grupo.every(g => !g.v.minimized && !g.v.fullScreen && (!g.v.desktops.length || g.v.desktops.indexOf(Workspace.currentDesktop) >= 0))
    function traza() {
        if (jala) return
        const l = [], c = grupo.map(g => ({ v: g.v, r: copia(g.v.frameGeometry) })), casi = (p, q) => Math.abs(p - q) < 4
        for (const ver of [true, false]) { const f = ver ? "x2" : "y2", i = ver ? "x" : "y", d = ver ? "y" : "x", h = ver ? "y2" : "x2", vistos = []
            for (const w of c) { const p = w.r[f]; if (vistos.some(q => casi(q, p))) continue
                const an = c.filter(o => casi(o.r[f], p)), de = c.filter(o => casi(o.r[i], p + aire)); if (!de.length) continue
                vistos.push(p); const t = an.concat(de); l.push({ ver: ver, p: p, a: Math.min(...t.map(o => o.r[d])), b: Math.max(...t.map(o => o.r[h])), an: an.map(o => o.v), de: de.map(o => o.v) }) } }
        lineas = l
    }
    function corre(l, d) {
        const m = (v, k) => Math.max(l.ver ? 240 : 160, v.minSize[k]), k = l.ver ? "width" : "height"
        for (const o of l.g) d = o.antes ? Math.max(d, m(o.v, k) - (l.ver ? o.r.x2 - o.r.x : o.r.y2 - o.r.y)) : Math.min(d, (l.ver ? o.r.x2 - o.r.x : o.r.y2 - o.r.y) - m(o.v, k))
        d = Math.round(d)
        for (const o of l.g) { const r = Object.assign({}, o.r); if (o.antes) { if (l.ver) r.x2 += d; else r.y2 += d } else if (l.ver) r.x += d; else r.y += d
            o.v.frameGeometry = Qt.rect(r.x, r.y, r.x2 - r.x, r.y2 - r.y) }
        return d
    }

    // --- sin raton: la ventana activa va primero y las demas llenan los huecos, de la mas reciente a la mas vieja
    function reparte(f) {
        const v = sirve(Workspace.activeWindow) ? Workspace.activeWindow : candidatas()[0]; if (!v) return
        lugar = Workspace.clientArea(KWin.MaximizeArea, v); libres = []; grupo = []
        const l = [v].concat(candidatas().filter(w => w !== v)), p = formas[f < 0 || l.length < formas[f].length ? [0, 0, 0, 3, 4][Math.min(4, l.length)] : f]   // si faltan ventanas, sin huecos
        l.slice(0, p.length).forEach((w, i) => { w.minimized = false; pon(w, p[i]) }); Workspace.activeWindow = v
    }
    ShortcutHandler { name: "Repartir ventanas"; text: "Repartir ventanas"; sequence: "Meta+Alt+0"; onActivated: raiz.reparte(-1) }
    ShortcutHandler { name: "Dividir en dos"; text: "Dividir en dos"; sequence: "Meta+Alt+1"; onActivated: raiz.reparte(0) }
    ShortcutHandler { name: "Dividir con una grande"; text: "Dividir con una grande"; sequence: "Meta+Alt+2"; onActivated: raiz.reparte(1) }
    ShortcutHandler { name: "Dividir en tres"; text: "Dividir en tres"; sequence: "Meta+Alt+3"; onActivated: raiz.reparte(2) }
    ShortcutHandler { name: "Dividir en una y dos"; text: "Dividir en una y dos"; sequence: "Meta+Alt+4"; onActivated: raiz.reparte(3) }
    ShortcutHandler { name: "Dividir en cuatro"; text: "Dividir en cuatro"; sequence: "Meta+Alt+5"; onActivated: raiz.reparte(4) }

    // Windows + Z: la misma barrita, pero se toca con el raton en vez de soltar la ventana encima
    property bool aMano: false
    function muestra() { if (aMano) { aMano = false; return } const v = sirve(Workspace.activeWindow) ? Workspace.activeWindow : candidatas()[0]; if (!v) return; activa = v; lugar = Workspace.clientArea(KWin.MaximizeArea, v); libres = []; aMano = true; seva.restart() }
    function toca(f, q) { const v = activa; aMano = false; forma = parte = -1; Workspace.hideOutline(); if (!sirve(v)) return; grupo = []; const l = formas[f].filter((p, i) => i !== q); pon(v, formas[f][q]); libres = l; sigue() }
    Timer { id: seva; interval: 7000; onTriggered: { raiz.aMano = false; raiz.forma = raiz.parte = -1; Workspace.hideOutline() } }
    ShortcutHandler { name: "Elegir división"; text: "Elegir cómo dividir la pantalla"; sequence: "Meta+Z"; onActivated: raiz.muestra() }

    // --- mientras se arrastra
    function mira() {
        if (!llevada || !llevada.move) return
        const c = Workspace.cursorPos; lugar = Workspace.clientArea(KWin.MaximizeArea, llevada); cerca = c.y < lugar.y + lugar.height * 0.26
        if (!cerca) { forma = parte = -1; Workspace.hideOutline(); return }
        const x = c.x - barra.x - 24, y = c.y - barra.y - 18; let f = -1, q = -1
        if (y > -18 && y < 78) { const i = Math.floor((x + 12) / 144), u = (x - i * 144) / 120, w = Math.max(0, Math.min(0.999, y / 60)); if (i >= 0 && i < formas.length) { f = i; const z = Math.max(0, Math.min(0.999, u)); q = formas[i].findIndex(p => z >= p[0] - .001 && z < p[0] + p[2] && w >= p[1] - .001 && w < p[1] + p[3]) } }
        if (f === forma && q === parte) return
        forma = f; parte = q; if (q >= 0) Workspace.showOutline(cuadro(formas[f][q])); else Workspace.hideOutline()
    }
    function suelta(v) {
        const f = forma, q = parte; llevada = null; cerca = false; forma = parte = -1; Workspace.hideOutline()
        if (q >= 0) { grupo = []; const l = formas[f].filter((p, i) => i !== q), p = formas[f][q]; Qt.callLater(() => { raiz.pon(v, p); raiz.libres = l; raiz.sigue() }); return }
        // Sacada de su lugar: recupera el tamaño que tenia.
        const g = de(v); if (!g) return; saca(v); const c = Workspace.cursorPos, a = g.antes, y = v.frameGeometry.y; Qt.callLater(() => { if (!v.tile && !v.maximizeMode) v.frameGeometry = Qt.rect(Math.round(c.x - a.width / 2), y, a.width, a.height) })
    }
    // --- cambiar el tamaño de una acomoda a sus vecinas
    function empieza(v) {
        if (v.move) { libres = []; if (sirve(v)) llevada = v; mira(); return }
        if (v.resize && de(v) && grupo.length > 1) base = { v: v, r: copia(v.frameGeometry), l: grupo.filter(g => g.v !== v).map(g => ({ v: g.v, r: copia(g.v.frameGeometry) })) }
    }
    function copia(r) { return { x: r.x, y: r.y, x2: r.x + r.width, y2: r.y + r.height } }
    function estira(v, g) {
        if (!base || base.v !== v) return
        const a = base.r, n = copia(g), d = aire + 4, igual = (p, q) => Math.abs(p - q) < 4, junto = (p, q) => Math.abs(p - q) < d
        for (const o of base.l) { const r = Object.assign({}, o.r)
            if (igual(r.x, a.x)) r.x = n.x; else if (junto(r.x, a.x2)) r.x += n.x2 - a.x2
            if (igual(r.x2, a.x2)) r.x2 = n.x2; else if (junto(r.x2, a.x)) r.x2 += n.x - a.x
            if (igual(r.y, a.y)) r.y = n.y; else if (junto(r.y, a.y2)) r.y += n.y2 - a.y2
            if (igual(r.y2, a.y2)) r.y2 = n.y2; else if (junto(r.y2, a.y)) r.y2 += n.y - a.y
            // Ninguna baja de su tamaño minimo: se queda pegada a su borde de afuera.
            const m = o.v.minSize; if (r.x2 - r.x < m.width) { if (r.x !== o.r.x) r.x = r.x2 - m.width; else r.x2 = r.x + m.width } if (r.y2 - r.y < m.height) { if (r.y !== o.r.y) r.y = r.y2 - m.height; else r.y2 = r.y + m.height }
            if (r.x2 - r.x > 160 && r.y2 - r.y > 120) o.v.frameGeometry = Qt.rect(r.x, r.y, r.x2 - r.x, r.y2 - r.y) }
    }
    // Si una vecina ya no podia achicarse, la que se estiro vuelve hasta su borde.
    function ajusta(v) {
        if (!base) return
        const a = base.r, n = copia(v.frameGeometry)
        for (const o of base.l) { const r = copia(o.v.frameGeometry); if (r.x >= n.x2 || r.x2 <= n.x || r.y >= n.y2 || r.y2 <= n.y) continue
            if (o.r.x >= a.x2) n.x2 = r.x - aire; else if (o.r.x2 <= a.x) n.x = r.x2 + aire; else if (o.r.y >= a.y2) n.y2 = r.y - aire; else if (o.r.y2 <= a.y) n.y = r.y2 + aire }
        Qt.callLater(() => v.frameGeometry = Qt.rect(n.x, n.y, n.x2 - n.x, n.y2 - n.y))
    }
    function sigueA(v) { if (!v || !v.normalWindow) return
        v.tileChanged.connect(() => { if (v.tile) Qt.callLater(() => raiz.encaja(v)) })
        v.interactiveMoveResizeStarted.connect(() => raiz.empieza(v)); v.interactiveMoveResizeStepped.connect(g => { if (v.move) raiz.mira(); else raiz.estira(v, g) }); v.interactiveMoveResizeFinished.connect(() => { if (raiz.llevada === v) raiz.suelta(v); else if (raiz.base) { raiz.estira(v, v.frameGeometry); raiz.ajusta(v) } raiz.base = null; asienta.restart() }); v.frameGeometryChanged.connect(() => { if (!raiz.jala && raiz.de(v)) asienta.restart() }) }
    Component.onCompleted: Workspace.stackingOrder.forEach(sigueA)
    Connections { target: Workspace
        function onWindowAdded(v) { if (!v || !v.normalWindow) return; raiz.sigueA(v); if (raiz.pregunta && raiz.sirve(v) && !v.transient) Qt.callLater(() => { if (raiz.pregunta) raiz.elige(v) }) }   // una app recien abierta cae en el hueco
        function onWindowRemoved(v) { if (raiz.activa === v) raiz.activa = null; raiz.saca(v); if (raiz.llevada === v) { raiz.llevada = null; raiz.cerca = false; Workspace.hideOutline() } if (raiz.pregunta && raiz.opciones.indexOf(v) >= 0) raiz.sigue() }
        function onWindowActivated(v) { if (v && v.normalWindow) raiz.activa = v; if (raiz.pregunta && v && !raiz.de(v) && v.normalWindow && raiz.opciones.indexOf(v) >= 0) raiz.libres = [] }
        function onCurrentDesktopChanged() { raiz.libres = [] } }

    component Texto: Text { color: "#ffffff"; font.family: "Onest"; font.pixelSize: 15; style: Text.Raised; styleColor: "#40000000"; elide: Text.ElideRight }
    Window { id: barra; readonly property bool sale: raiz.cerca && !!raiz.llevada || raiz.aMano
        title: "División de Onda"; color: "transparent"; flags: Qt.X11BypassWindowManagerHint | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.WindowDoesNotAcceptFocus | (raiz.aMano ? 0 : Qt.WindowTransparentForInput)
        width: 744; height: 96; x: raiz.lugar.x + (raiz.lugar.width - width) / 2; y: raiz.lugar.y + 62; visible: sale || caja.opacity > 0.01
        Rectangle { id: caja; anchors.fill: parent; radius: 30; color: "#d92a1840"; border.width: 1; border.color: "#73ffffff"; opacity: barra.sale ? 1 : 0; scale: barra.sale ? 1 : 0.94; Behavior on opacity { NumberAnimation { duration: 150 } } Behavior on scale { NumberAnimation { duration: 240; easing.type: Easing.OutBack } }
            Row { x: 24; y: 18; spacing: 24
                Repeater { model: raiz.formas; Item { id: fo; required property var modelData; required property int index; width: 120; height: 60
                    Repeater { model: fo.modelData; Rectangle { required property var modelData; required property int index; readonly property bool es: raiz.forma === fo.index && raiz.parte === index; MouseArea { anchors.fill: parent; enabled: raiz.aMano; hoverEnabled: true; onEntered: { seva.restart(); raiz.forma = fo.index; raiz.parte = parent.index; Workspace.showOutline(raiz.cuadro(raiz.formas[fo.index][parent.index])) } onClicked: raiz.toca(fo.index, parent.index) }
                        x: modelData[0] * 124 + (modelData[0] ? 2 : 0); y: modelData[1] * 64 + (modelData[1] ? 2 : 0); width: modelData[2] * 124 - 6; height: modelData[3] * 64 - (modelData[3] < 1 ? 6 : 4); radius: 8; color: es ? "#ff7d5c" : raiz.forma === fo.index ? "#b3ffffff" : "#4dffffff"; Behavior on color { ColorAnimation { duration: 110 } } } } } } } } }

    Instantiator { model: raiz.lineas
        delegate: Window { id: li; required property var modelData; property real va: 0; readonly property bool ver: modelData.ver; readonly property int g: raiz.aire
            title: "Divisor de Onda"; color: "transparent"; flags: Qt.X11BypassWindowManagerHint | Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus; visible: raiz.conLineas || raiz.jala
            x: ver ? modelData.p + va : modelData.a; y: ver ? modelData.a : modelData.p + va; width: ver ? g : modelData.b - modelData.a; height: ver ? modelData.b - modelData.a : g
            Rectangle { anchors.centerIn: parent; width: li.ver ? 5 : raya.pressed ? 90 : 56; height: li.ver ? (raya.pressed ? 90 : 56) : 5; radius: 2.5; color: raya.pressed ? "#ff7d5c" : "#ffffff"; opacity: raya.pressed ? 1 : raya.containsMouse ? 0.95 : 0.4; Behavior on opacity { NumberAnimation { duration: 130 } } Behavior on width { NumberAnimation { duration: 130 } } Behavior on height { NumberAnimation { duration: 130 } } }
            MouseArea { id: raya; anchors.fill: parent; hoverEnabled: true; cursorShape: li.ver ? Qt.SplitHCursor : Qt.SplitVCursor; property point p0; property var l: null
                onPressed: { raiz.jala = true; p0 = Workspace.cursorPos; l = { ver: li.ver, g: li.modelData.an.map(v => ({ v: v, antes: true, r: raiz.copia(v.frameGeometry) })).concat(li.modelData.de.map(v => ({ v: v, antes: false, r: raiz.copia(v.frameGeometry) }))) } }
                onPositionChanged: if (pressed && l) li.va = raiz.corre(l, li.ver ? Workspace.cursorPos.x - p0.x : Workspace.cursorPos.y - p0.y)
                onReleased: { l = null; raiz.jala = false; asienta.restart() } onCanceled: { l = null; raiz.jala = false; asienta.restart() } } } }

    Window { id: elegir; readonly property rect r: raiz.pregunta ? raiz.cuadro(raiz.libres[0]) : Qt.rect(0, 0, 400, 300)
        title: "Qué va aquí"; color: "transparent"; flags: Qt.X11BypassWindowManagerHint | Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus; visible: raiz.pregunta && raiz.opciones.length > 0; x: r.x; y: r.y; width: r.width; height: r.height
        Rectangle { anchors.fill: parent; radius: 24; color: "#c42a1840"; border.width: 1; border.color: "#66ffffff"
            Texto { x: 24; y: 20; text: "¿Qué va aquí?"; font.pixelSize: 19; font.weight: Font.DemiBold }
            Rectangle { anchors { right: parent.right; top: parent.top; margins: 14 } width: 34; height: 34; radius: 17; color: zx.containsMouse ? "#66ffffff" : "#33ffffff"; border.width: 1; border.color: "#59ffffff"; Texto { anchors.centerIn: parent; text: "×"; font.pixelSize: 22 } MouseArea { id: zx; anchors.fill: parent; hoverEnabled: true; onClicked: raiz.libres = [] } }
            Grid { id: re; anchors { fill: parent; margins: 24; topMargin: 66 } spacing: 16; readonly property int n: raiz.opciones.length; readonly property int col: Math.max(1, Math.min(n, Math.floor((width + 16) / 210))); readonly property int fil: Math.max(1, Math.ceil(n / col)); columns: col; readonly property real an: Math.min(340, (width - 16 * (col - 1)) / col); readonly property real al: Math.min(an * 0.72 + 44, (height - 16 * (fil - 1)) / fil)
                Repeater { model: raiz.opciones; Rectangle { id: op; required property var modelData; width: re.an; height: re.al; radius: 16; color: zo.containsMouse ? "#40ffffff" : "#1fffffff"; border.width: 1; border.color: zo.containsMouse ? "#a6ffffff" : "#33ffffff"; scale: zo.pressed ? 0.97 : 1; Behavior on scale { NumberAnimation { duration: 110 } } Behavior on color { ColorAnimation { duration: 120 } }
                    WindowThumbnail { anchors { fill: parent; margins: 10; bottomMargin: 46 } client: op.modelData; visible: op.height > 100 }
                    Kirigami.Icon { x: 12; anchors { bottom: parent.bottom; bottomMargin: 10 } width: 26; height: 26; source: op.modelData.icon } Texto { anchors { left: parent.left; right: parent.right; bottom: parent.bottom; leftMargin: 46; rightMargin: 10; bottomMargin: 13 } text: op.modelData.caption }
                    MouseArea { id: zo; anchors.fill: parent; hoverEnabled: true; onClicked: raiz.elige(op.modelData) } } } } } }
}
