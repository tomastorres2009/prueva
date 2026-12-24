import QtQuick
import QtQuick.Shapes
// Visto bueno que se dibuja solo, con un anillo que se abre. «mal» lo cambia por una equis.
Item {
    id: t; property bool mal: false; property real lado: 64; property color tono: mal ? "#e2503a" : "#2fae7d"; property real va: 0; property bool puesto: false
    width: lado; height: lado; visible: puesto
    onPuestoChanged: if (puesto) sale.restart()
    Component.onCompleted: if (puesto) sale.restart()
    SequentialAnimation { id: sale
        PropertyAction { target: t; property: "va"; value: 0 } PropertyAction { target: disco; property: "scale"; value: 0 } PropertyAction { target: anillo; property: "scale"; value: 0.8 } PropertyAction { target: anillo; property: "opacity"; value: 0.8 }
        ParallelAnimation {
            NumberAnimation { target: disco; property: "scale"; to: 1; duration: 420; easing.type: Easing.OutBack; easing.overshoot: 1.9 }
            NumberAnimation { target: anillo; property: "scale"; to: 1.75; duration: 760; easing.type: Easing.OutCubic }
            NumberAnimation { target: anillo; property: "opacity"; to: 0; duration: 760 }
            SequentialAnimation { PauseAnimation { duration: 170 } NumberAnimation { target: t; property: "va"; to: 1; duration: 330; easing.type: Easing.InOutQuad } } } }
    Rectangle { id: anillo; anchors.fill: parent; radius: width / 2; color: "transparent"; border.width: 3; border.color: t.tono }
    Rectangle { id: disco; anchors.fill: parent; radius: width / 2; color: t.tono; border.width: 1; border.color: "#73ffffff"
        Shape { id: sh; anchors.fill: parent; preferredRendererType: Shape.CurveRenderer; readonly property real u: width / 24
            // El trazo crece con «va»: primero un tramo y despues el otro.
            function entre(a, b, k) { k = Math.max(0, Math.min(1, k)); return Qt.point((a[0] + (b[0] - a[0]) * k) * u, (a[1] + (b[1] - a[1]) * k) * u) }
            ShapePath { strokeColor: t.va > 0 ? "#ffffff" : "transparent"; strokeWidth: 2.4 * sh.u; fillColor: "transparent"; capStyle: ShapePath.RoundCap; joinStyle: ShapePath.RoundJoin
                PathPolyline { path: t.mal ? [sh.entre([8, 8], [8, 8], 1), sh.entre([8, 8], [16, 16], t.va * 2)] : [Qt.point(6.8 * sh.u, 12.6 * sh.u), sh.entre([6.8, 12.6], [10.4, 16.2], t.va * 2.6), sh.entre([10.4, 16.2], [17.4, 8.6], (t.va - 0.385) * 1.63)].slice(0, t.va < 0.385 ? 2 : 3) } }
            ShapePath { strokeColor: t.mal && t.va > 0.5 ? "#ffffff" : "transparent"; strokeWidth: 2.4 * sh.u; fillColor: "transparent"; capStyle: ShapePath.RoundCap
                PathPolyline { path: [Qt.point(16 * sh.u, 8 * sh.u), sh.entre([16, 8], [8, 16], (t.va - 0.5) * 2)] } } } }
}
