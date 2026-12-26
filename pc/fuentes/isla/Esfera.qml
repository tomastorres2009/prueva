import QtQuick
import QtQuick.Shapes

// La esfera de Esparki. Quieta es el logo; con voz, la ola crece con lo que suena, sea la persona o la misma Esparki.
// Es la misma cuenta que usa la app del celular (Ola.kt): si se cambia una, se cambia la otra.
Item {
    id: e
    property real lado: 104
    property real voz: 0          // qué tan fuerte suena ahora, de 0 a 1
    property string ola: ""       // "" quieta, "mece", "oye", "piensa" o "habla"
    property bool ligera: false   // sin halo ni aros
    width: lado; height: lado

    property real fase: 0
    property real alto: 0
    property real viva: 0
    property var aros: [1, 1, 1]
    property real ultimo: 9
    function paso(t) {
        const meta = ola === "oye" || ola === "habla" ? Math.max(0, Math.min(1, voz)) : 0
        alto += (meta - alto) * (1 - Math.exp(-t * (meta > alto ? 24 : 6.5)))      // sube rápido y baja despacio: si no, tiembla con cada sílaba
        viva += ((ola === "" ? 0 : ola === "mece" ? 0.35 : 1) - viva) * (1 - Math.exp(-t * 7)); if (ola === "" && viva < 0.004) viva = 0
        const v = 2 * Math.PI; let f = fase + t * (ola === "" ? (fase > 0 ? 2 + 3 * (v - fase) : 0) : ola === "mece" ? 1.1 : ola === "oye" ? 2.4 + 6 * alto : ola === "piensa" ? 6.5 : 3 + 7 * alto)
        fase = f < v ? f : ola === "" ? 0 : f - v                                  // quieta termina la vuelta y para justo en el logo
        ultimo += t; const nace = meta > 0.42 && alto > 0.36 && ultimo > 0.42 ? aros.findIndex(x => x >= 1) : -1; if (nace >= 0) ultimo = 0
        if (nace >= 0 || aros.some(x => x < 1)) aros = aros.map((x, i) => i === nace ? 0 : Math.min(1, x + t / 0.95))
    }
    FrameAnimation { running: e.visible && e.opacity > 0 && (e.ola !== "" || e.viva > 0 || e.fase > 0 || e.alto > 0.004); onTriggered: e.paso(Math.min(0.05, frameTime)) }

    function altura(x, f, a, v) {
        const k = Math.PI / 24, l = (x - 32) / 29
        return 32 + (1 - v * 0.55 * l * l) * ((8.2 + (-3.2 + 11 * a) * v) * Math.sin(k * (x - 32) + f) + v * a * 2.6 * Math.sin(2 * k * (x - 32) - 2 * f))
    }
    // La parte de la ola que cae dentro de la bola; «cierra» le suma el borde de abajo para rellenarla.
    function traza(f, a, v, cierra) {
        const r = 27.2; let p = []
        for (let x = 5; x <= 59; x += 1.5) { const h = Math.sqrt(Math.max(0, r * r - (x - 32) * (x - 32))), q = altura(x, f, a, v); if (Math.abs(q - 32) <= h) p.push(Qt.point(x, q)); else if (p.length && x < 50) p.push(Qt.point(x, 32 + Math.sign(q - 32) * h)) }
        if (!cierra || p.length < 2) return p
        const z = p[p.length - 1], o = p[0], de = Math.atan2(z.y - 32, z.x - 32); let a2 = Math.atan2(o.y - 32, o.x - 32); if (a2 < de) a2 += 2 * Math.PI
        for (let i = 1; i < 18; i++) { const g = de + (a2 - de) * i / 18; p.push(Qt.point(32 + 27.6 * Math.cos(g), 32 + 27.6 * Math.sin(g))) }
        p.push(o); return p
    }

    Item {
        width: 64; height: 64; transformOrigin: Item.TopLeft; scale: e.lado / 64
        Shape { // el halo
            visible: !e.ligera && e.viva > 0.4; preferredRendererType: Shape.CurveRenderer; opacity: (e.viva - 0.4) / 0.6
            readonly property real r: 34 + 12 * e.alto
            id: halo
            ShapePath { strokeWidth: -1
                fillGradient: RadialGradient { centerX: 32; centerY: 32; focalX: 32; focalY: 32; centerRadius: halo.r; GradientStop { position: 0.55; color: Qt.rgba(1, 0.54, 0.415, 0.3 + 0.34 * e.alto) } GradientStop { position: 1; color: "#00ff8a6a" } }
                PathAngleArc { centerX: 32; centerY: 32; radiusX: halo.r; radiusY: halo.r; startAngle: 0; sweepAngle: 360 } }
        }
        Repeater { model: e.ligera ? 0 : 3
            Rectangle { required property int index; readonly property real t: e.aros[index]; visible: t < 1 && e.viva > 0.4; readonly property real g: 28 + 15 * (1 - (1 - t) * (1 - t)); x: 32 - g; y: 32 - g; width: 2 * g; height: 2 * g; radius: g; color: "transparent"; border.width: 1.8 * (1 - t) + 0.4; border.color: Qt.rgba(1, 1, 1, 0.5 * (1 - t)) } }
        Item { width: 64; height: 64; scale: 1 + 0.06 * e.alto
            Shape { anchors.fill: parent; preferredRendererType: Shape.CurveRenderer
                ShapePath { strokeWidth: -1
                    fillGradient: RadialGradient { centerX: 24; centerY: 19; focalX: 24; focalY: 19; centerRadius: 48; GradientStop { position: 0; color: "#ffc9b4" } GradientStop { position: 0.28; color: "#ff7a5c" } GradientStop { position: 0.66; color: "#c8372a" } GradientStop { position: 1; color: "#5a1f52" } }
                    PathAngleArc { centerX: 32; centerY: 32; radiusX: 28; radiusY: 28; startAngle: 0; sweepAngle: 360 } }
                // Dos olas de fondo que aparecen con la voz
                ShapePath { strokeWidth: -1; fillColor: Qt.rgba(1, 0.82, 0.76, 0.2 * e.viva); PathPolyline { path: e.viva > 0.02 ? e.traza(e.fase * 2 + 2.1, e.alto * 0.8, e.viva, true) : [] } }
                ShapePath { strokeWidth: 1.7; strokeColor: Qt.rgba(1, 1, 1, 0.42 * e.viva); fillColor: "transparent"; PathPolyline { path: e.viva > 0.02 ? e.traza(4 - e.fase, e.alto * 0.65, e.viva, false) : [] } }
                ShapePath { strokeWidth: -1
                    fillGradient: LinearGradient { x1: 0; y1: 24; x2: 0; y2: 60; GradientStop { position: 0; color: "#008f6fa8" } GradientStop { position: 1; color: "#d98f6fa8" } }
                    PathPolyline { path: e.traza(e.fase, e.alto, e.viva, true) } }
                ShapePath { strokeWidth: 3 + 0.8 * e.alto; strokeColor: "#ffffff"; fillColor: "transparent"; capStyle: ShapePath.RoundCap; joinStyle: ShapePath.RoundJoin; PathPolyline { path: e.traza(e.fase, e.alto, e.viva, false) } }
            }
            Rectangle { x: 4; y: 4; width: 56; height: 56; radius: 28; color: "transparent"; border.width: 1.2; border.color: "#bfffffff" }
            Shape { anchors.fill: parent; visible: e.ola === "piensa"; preferredRendererType: Shape.CurveRenderer; rotation: e.fase * 180 / Math.PI
                ShapePath { strokeWidth: 2.4; strokeColor: "#59ffffff"; fillColor: "transparent"; capStyle: ShapePath.RoundCap; PathAngleArc { centerX: 32; centerY: 32; radiusX: 30.4; radiusY: 30.4; startAngle: 0; sweepAngle: 60 } }
                ShapePath { strokeWidth: 2.4; strokeColor: "#ffffff"; fillColor: "transparent"; capStyle: ShapePath.RoundCap; PathAngleArc { centerX: 32; centerY: 32; radiusX: 30.4; radiusY: 30.4; startAngle: 60; sweepAngle: 62 } } }
        }
    }
}
