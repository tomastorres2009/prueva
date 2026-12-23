import QtQuick
import QtQuick.Shapes
Item { id: r
    property bool nuevo: true
    // Entra desde la isla la primera vez y se desliza de un punto al siguiente.
    function va(x, y, t) { if (nuevo) { p.x = width / 2; p.y = 30; nuevo = false } globo.text = t; ax.to = x; ay.to = y; viaje.restart(); fin.restart(); p.opacity = 1 }
    ParallelAnimation { id: viaje; onFinished: toque.restart()
        NumberAnimation { id: ax; target: p; property: "x"; duration: 620; easing.type: Easing.InOutCubic } NumberAnimation { id: ay; target: p; property: "y"; duration: 620; easing.type: Easing.InOutQuad } }
    Timer { id: fin; interval: 3200; onTriggered: { p.opacity = 0; apaga.restart() } }
    Timer { id: apaga; interval: 350; onTriggered: if (!fin.running) { r.nuevo = true; capa.guarda() } }
    Item { id: p; Behavior on opacity { NumberAnimation { duration: 260 } }
        Rectangle { id: aro; width: 44; height: 44; radius: 22; x: -22; y: -22; color: "#38ff6a4a"; border.width: 2.5; border.color: "#ffb79c"
            SequentialAnimation { id: toque; ParallelAnimation { NumberAnimation { target: aro; property: "scale"; from: 1; to: 0.6; duration: 110 } } NumberAnimation { target: aro; property: "scale"; to: 1.5; duration: 200; easing.type: Easing.OutCubic } NumberAnimation { target: aro; property: "scale"; to: 1; duration: 160 } } }
        Shape { width: 30; height: 34; x: -3; y: -2; preferredRendererType: Shape.CurveRenderer
            ShapePath { fillColor: "#ff6a4a"; strokeColor: "#ffffff"; strokeWidth: 2; joinStyle: ShapePath.RoundJoin; PathSvg { path: "M2 1.500v24l6.500-5.700 4.200 9.500 4.800-2.100-4.200-9.300h8.700z" } } }
        Rectangle { visible: globo.text !== ""; x: 34; y: 16; width: globo.implicitWidth + 28; height: 34; radius: 17; color: "#e6c8372a"; border.width: 1; border.color: "#80ffffff"
            Text { id: globo; anchors.centerIn: parent; color: "#ffffff"; font.family: "Onest"; font.pixelSize: 14; font.weight: Font.Medium } } }
}
