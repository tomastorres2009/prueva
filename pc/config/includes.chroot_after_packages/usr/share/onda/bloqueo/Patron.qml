// Los nueve puntos. Lo usan la pantalla de bloqueo y Ajustes. Al soltar avisa con «p» y los puntos en orden (0 a 8).
import QtQuick
import QtQuick.Shapes
Item {
    id: p
    property var pasos: []; property bool mal: false; property bool oculto: false; property color tono: "#ffffff"; property point dedo: Qt.point(0, 0); property bool dibuja: false
    readonly property real celda: width / 3
    signal empieza(); signal listo(string clave)
    function limpia() { pasos = []; mal = false }
    function centro(i) { return Qt.point((i % 3 + 0.5) * celda, (Math.floor(i / 3) + 0.5) * celda) }
    function suma(x, y) {
        for (let i = 0; i < 9; i++) { const c = centro(i); if (Math.hypot(x - c.x, y - c.y) > celda * 0.32 || pasos.includes(i)) continue
            const v = pasos.slice(), u = v[v.length - 1]
            // Al saltar un punto en linea recta, ese tambien cuenta: igual que en el celular.
            if (v.length) { const f = Math.floor(u / 3) + Math.floor(i / 3), k = u % 3 + i % 3; if (f % 2 === 0 && k % 2 === 0) { const m = f / 2 * 3 + k / 2; if (!v.includes(m) && m !== u && m !== i) v.push(m) } }
            v.push(i); pasos = v; return } }
    implicitWidth: 264; implicitHeight: implicitWidth
    Accessible.role: Accessible.Pane; Accessible.name: "Patrón de nueve puntos"
    Shape { anchors.fill: parent; visible: !p.oculto && p.pasos.length > 0; preferredRendererType: Shape.CurveRenderer
        ShapePath { strokeColor: p.mal ? "#ff8a7a" : Qt.alpha(p.tono, 0.85); strokeWidth: 5; fillColor: "transparent"; capStyle: ShapePath.RoundCap; joinStyle: ShapePath.RoundJoin
            PathPolyline { path: { const l = p.pasos.map(i => p.centro(i)); if (p.dibuja) l.push(p.dedo); return l.length > 1 ? l : l.concat(l) } } } }
    Repeater { model: 9
        Item { id: b; required property int index; readonly property bool va: !p.oculto && p.pasos.includes(index); x: p.centro(index).x; y: p.centro(index).y
            Rectangle { anchors.centerIn: parent; width: p.celda * 0.62; height: width; radius: width / 2; color: Qt.alpha(p.mal ? "#ff8a7a" : p.tono, 0.24); scale: b.va ? 1 : 0.3; opacity: b.va ? 1 : 0; Behavior on scale { SpringAnimation { spring: 5; damping: 0.32 } } Behavior on opacity { NumberAnimation { duration: 130 } } }
            Rectangle { anchors.centerIn: parent; width: 15; height: 15; radius: 7.5; color: p.mal && b.va ? "#ff8a7a" : p.tono; scale: b.va ? 1.25 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.32 } } } } }
    MouseArea { anchors.fill: parent; preventStealing: true; enabled: p.enabled
        onPressed: e => { p.limpia(); p.dibuja = true; p.dedo = Qt.point(e.x, e.y); p.empieza(); p.suma(e.x, e.y) }
        onPositionChanged: e => { if (p.dibuja) { p.dedo = Qt.point(e.x, e.y); p.suma(e.x, e.y) } }
        onReleased: { p.dibuja = false; if (p.pasos.length) p.listo("p" + p.pasos.join("")) }
        onCanceled: { p.dibuja = false; p.limpia() } }
}
