import QtQuick
import org.kde.kwin
// Ventana con una mano (Windows + Z). Cada ventana puesta en este modo tiene su Agarre; el sistema sigue igual para las demas.
Suelto { id: raiz
    property var agarres: []
    property bool zurdo: false
    function de(v) { return agarres.find(a => a.ventana === v) || null }
    function pon(v) {
        if (!v || !v.normalWindow || !v.resizeable || v.fullScreen) return
        zurdo = KWin.readConfig("Mano", "derecha") === "izquierda"   // se lee cada vez: el cambio en Ajustes vale enseguida
        const ya = de(v); if (ya) { ya.vuelve(); return }
        const area = Workspace.clientArea(KWin.PlacementArea, v), antes = Qt.rect(v.frameGeometry.x, v.frameGeometry.y, v.frameGeometry.width, v.frameGeometry.height)
        v.setMaximize(false, false)
        const g = molde.createObject(raiz, { ventana: v, antes: antes, encima: v.keepAbove, zurdo: zurdo })
        agarres = agarres.concat([g]); v.keepAbove = true
        const razon = Math.max(0.6, Math.min(2.2, antes.width / antes.height)), an = Math.round(Math.max(v.minSize.width, area.width * 0.36)), al = Math.round(Math.min(area.height * 0.8, an / razon))
        v.frameGeometry = Qt.rect(raiz.zurdo ? area.x + 24 : area.x + area.width - an - 24, area.y + area.height - al - 24, an, al)
    }
    function saca(g) { agarres = agarres.filter(a => a !== g); g.destroy() }
    ShortcutHandler { name: "Ventana con una mano"; text: "Ventana con una mano"; sequence: "Meta+Shift+Z"; onActivated: raiz.pon(Workspace.activeWindow) }
    Connections { target: Workspace; function onWindowRemoved(v) { const g = raiz.de(v); if (g) raiz.saca(g) } }
    Component { id: molde; Agarre { onFuera: raiz.saca(this) } }
}
