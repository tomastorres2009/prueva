import QtQuick
Item {
    id: b
    property string glifo; property string dice; property real valor: 0
    signal mueve(real v); signal icono()
    implicitHeight: 24; opacity: enabled ? 1 : 0.45
    Accessible.role: Accessible.Slider; Accessible.name: dice
    Glifo { id: g; nombre: b.glifo; tam: 22; anchors.verticalCenter: parent.verticalCenter; MouseArea { anchors.fill: parent; anchors.margins: -6; onClicked: b.icono() } }
    Rectangle {
        id: via; anchors { left: g.right; leftMargin: 14; right: parent.right; verticalCenter: parent.verticalCenter } height: r.pressed || r.containsMouse ? 13 : 10; radius: height / 2; color: "#40ffffff"
        Behavior on height { NumberAnimation { duration: 130 } }
        Rectangle { height: parent.height; radius: parent.radius; color: "#ffffff"; width: Math.max(height, parent.width * b.valor); visible: b.valor > 0; Behavior on width { enabled: !r.pressed; NumberAnimation { duration: 160; easing.type: Easing.OutCubic } } }
        MouseArea { id: r; anchors.fill: parent; anchors.margins: -9; hoverEnabled: true
            function pon(x) { b.mueve(Math.max(0, Math.min(1, (x - 9) / via.width))) }
            onPressed: m => pon(m.x); onPositionChanged: m => { if (pressed) pon(m.x) }
            onWheel: w => b.mueve(Math.max(0, Math.min(1, b.valor + (w.angleDelta.y > 0 ? 0.05 : -0.05)))) }
    }
}
