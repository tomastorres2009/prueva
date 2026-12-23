import QtQuick
import QtQuick.Shapes
// Escudo grande de estado: 0 bien, 1 cuidado, 2 peligro. Respira despacio; con peligro late.
Item { id: e; property int nivel: 0; property bool gira: false; property real lado: 96
    width: lado; height: lado
    readonly property color tono: nivel === 2 ? "#ff5a4a" : nivel === 1 ? "#f2a53a" : "#3cc48f"
    Rectangle { anchors.centerIn: parent; width: e.lado; height: width; radius: width / 2; color: e.tono; opacity: 0.22
        SequentialAnimation on scale { running: e.visible && !e.gira; loops: Animation.Infinite; NumberAnimation { to: 1.1; duration: e.nivel === 2 ? 420 : 1700; easing.type: Easing.InOutSine } NumberAnimation { to: 0.94; duration: e.nivel === 2 ? 420 : 1700; easing.type: Easing.InOutSine } } }
    Shape { visible: e.gira; anchors.fill: parent; preferredRendererType: Shape.CurveRenderer; RotationAnimator on rotation { running: e.gira; from: 0; to: 360; duration: 1100; loops: Animation.Infinite }
        ShapePath { strokeColor: "#ffffff"; strokeWidth: 4; fillColor: "transparent"; capStyle: ShapePath.RoundCap; PathAngleArc { centerX: e.lado / 2; centerY: e.lado / 2; radiusX: e.lado / 2 - 3; radiusY: radiusX; startAngle: 0; sweepAngle: 80 } } }
    Rectangle { anchors.centerIn: parent; width: e.lado * 0.74; height: width; radius: width / 2; color: e.tono; Behavior on color { ColorAnimation { duration: 300 } }
        Glifo { anchors.centerIn: parent; nombre: e.nivel === 0 ? "escudo" : "alerta"; tam: e.lado * 0.42; grosor: 1.8 } }
}
