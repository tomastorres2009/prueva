import QtQuick
// Deslizador grueso, como el de macOS: el relleno llega hasta el dedo y la capsula se estira al pasarse del borde.
Item {
    id: b
    property string glifo; property string dice; property real valor: 0
    signal mueve(real v); signal icono()
    implicitHeight: 34; opacity: enabled ? 1 : 0.45
    property real jala: 0          // cuanto se paso del borde, de -1 a 1
    Behavior on jala { enabled: !r.pressed; SpringAnimation { spring: 4; damping: 0.28; epsilon: 0.003 } }
    Accessible.role: Accessible.Slider; Accessible.name: dice
    activeFocusOnTab: true
    Keys.onLeftPressed: mueve(Math.max(0, valor - 0.05)); Keys.onRightPressed: mueve(Math.min(1, valor + 0.05))
    Rectangle {
        id: via; anchors.fill: parent; radius: height / 2; color: "#38ffffff"; border.width: 1; border.color: b.activeFocus ? "#c0ffffff" : "#40ffffff"
        transform: Scale { origin.x: b.jala > 0 ? 0 : via.width; origin.y: via.height / 2; xScale: 1 + Math.abs(b.jala) * 0.05; yScale: (r.pressed ? 1.07 : 1) - Math.abs(b.jala) * 0.12
            Behavior on yScale { SpringAnimation { spring: 5; damping: 0.35; epsilon: 0.002 } } }
        Rectangle { id: lleno; height: parent.height; radius: parent.radius; color: "#f4ffffff"; width: parent.height + (parent.width - parent.height) * Math.max(0, Math.min(1, b.valor))
            Behavior on width { enabled: !r.pressed; NumberAnimation { duration: 220; easing.type: Easing.OutCubic } } }
        Glifo { nombre: b.glifo; tam: 19; tinta: "#4a2a55"; x: 8; anchors.verticalCenter: parent.verticalCenter; scale: r.pressed ? 1.12 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.3 } } }
    }
    MouseArea { id: r; anchors.fill: parent; anchors.topMargin: -4; anchors.bottomMargin: -4; hoverEnabled: true; preventStealing: true
        property real desde: 0; property bool movio: false
        function pon(x) { const v = (x - via.height / 2) / (via.width - via.height); b.jala = v > 1 ? Math.min(1, (v - 1) * 3) : v < 0 ? Math.max(-1, v * 3) : 0; b.mueve(Math.max(0, Math.min(1, v))) }
        // Un toque sobre el dibujo silencia; en cualquier otra parte, o al arrastrar, mueve.
        onPressed: m => { desde = m.x; movio = false; if (m.x > via.height) { movio = true; pon(m.x) } }
        onPositionChanged: m => { if (pressed && (movio || Math.abs(m.x - desde) > 4)) { movio = true; pon(m.x) } }
        onReleased: { b.jala = 0; if (!movio) b.icono() }
        onWheel: w => b.mueve(Math.max(0, Math.min(1, b.valor + (w.angleDelta.y > 0 ? 0.05 : -0.05)))) }
}
