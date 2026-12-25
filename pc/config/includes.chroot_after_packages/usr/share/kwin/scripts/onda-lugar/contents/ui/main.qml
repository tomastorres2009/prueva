import QtQuick
import QtCore
import org.kde.kwin
// Cada programa vuelve al sitio y tamaño donde se dejo. Y Windows + Mayus + P: la ventana queda pequeña, encima, en una esquina.
Item { id: raiz
    Settings { id: memo; location: StandardPaths.writableLocation(StandardPaths.GenericConfigLocation) + "/onda-lugares.ini"; property string todo: "{}" }
    property var sitios: ({}); property var chicas: []
    Component.onCompleted: { try { sitios = JSON.parse(memo.todo) } catch (e) { sitios = {} } }
    function activo() { return String(KWin.readConfig("Recuerda", true)) === "true" }
    function sirve(v) { return v && v.normalWindow && v.resizeable && !v.transient && !v.specialWindow && !v.skipTaskbar && v.resourceClass && v.resourceClass !== "plasmashell" }
    // El sitio se guarda por programa y por tamaño de pantalla: conectar un monitor no revuelve nada
    function llave(v) { const a = Workspace.clientArea(KWin.ScreenArea, v); return v.resourceClass + "|" + a.width + "x" + a.height }
    function anota(v) { if (!activo() || !sirve(v) || v.fullScreen || v.minimized || chicas.some(c => c.v === v)) return
        const a = Workspace.clientArea(KWin.PlacementArea, v), g = v.frameGeometry, n = Object.assign({}, sitios), max = v.maximizeMode === 3
        const k = llave(v), ya = n[k] || {}
        n[k] = max ? { x: ya.x, y: ya.y, w: ya.w, h: ya.h, m: true } : { x: Math.round(g.x - a.x), y: Math.round(g.y - a.y), w: Math.round(g.width), h: Math.round(g.height), m: false }
        const l = Object.keys(n); if (l.length > 150) delete n[l[0]]
        sitios = n; guarda.restart() }
    Timer { id: guarda; interval: 1500; onTriggered: memo.todo = JSON.stringify(raiz.sitios) }
    function devuelve(v) { if (!activo() || !sirve(v)) return; const s = sitios[llave(v)]; if (!s) return
        const a = Workspace.clientArea(KWin.PlacementArea, v)
        if (s.w && s.h) { const w = Math.min(s.w, a.width), h = Math.min(s.h, a.height); let x = a.x + Math.max(0, Math.min(a.width - w, s.x)), y = a.y + Math.max(0, Math.min(a.height - h, s.y))
            // Una segunda ventana del mismo programa sale un poco corrida, no encima
            const otras = Workspace.stackingOrder.filter(o => o !== v && o.resourceClass === v.resourceClass && o.normalWindow && Math.abs(o.frameGeometry.x - x) < 12 && Math.abs(o.frameGeometry.y - y) < 12).length
            if (otras) { x = Math.min(a.x + a.width - w, x + 36 * otras); y = Math.min(a.y + a.height - h, y + 36 * otras) }
            v.frameGeometry = Qt.rect(x, y, w, h) }
        if (s.m) v.setMaximize(true, true) }
    function sigue(v) { if (!sirve(v)) return; v.interactiveMoveResizeFinished.connect(() => raiz.anota(v)); v.maximizedChanged.connect(() => raiz.anota(v)) }
    function chica(v) { if (!v || !v.normalWindow || !v.resizeable) return
        const c = chicas.find(z => z.v === v); if (c) { chicas = chicas.filter(z => z !== c); v.keepAbove = c.encima; v.onAllDesktops = c.todos; v.frameGeometry = c.g; if (c.max) v.setMaximize(true, true); return }
        const g = v.frameGeometry, max = v.maximizeMode === 3; const n = { v: v, encima: v.keepAbove, todos: v.onAllDesktops, max: max, g: Qt.rect(g.x, g.y, g.width, g.height) }
        chicas = chicas.concat([n]); if (v.fullScreen) v.fullScreen = false; if (max) v.setMaximize(false, false)
        const a = Workspace.clientArea(KWin.PlacementArea, v), w = Math.max(v.minSize.width, Math.round(a.width * 0.26)), h = Math.max(v.minSize.height, Math.round(w * 9 / 16) + 8)
        v.keepAbove = true; v.onAllDesktops = true; v.frameGeometry = Qt.rect(a.x + a.width - w - 18, a.y + a.height - h - 18 - 46 * chicas.length + 46, w, h) }
    ShortcutHandler { name: "Ventana flotante pequeña"; text: "Ventana flotante pequeña"; sequence: "Meta+Shift+P"; onActivated: raiz.chica(Workspace.activeWindow) }
    Connections { target: Workspace
        function onWindowAdded(v) { raiz.devuelve(v); raiz.sigue(v) }
        function onWindowRemoved(v) { raiz.chicas = raiz.chicas.filter(c => c.v !== v) } }
}
