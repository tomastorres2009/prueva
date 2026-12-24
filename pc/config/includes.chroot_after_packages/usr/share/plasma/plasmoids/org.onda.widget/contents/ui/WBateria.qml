import QtQuick
import QtQuick.Shapes
import org.kde.plasma.private.battery as Bateria
Item { id: w; Bateria.BatteryControlModel { id: b } readonly property real l: Math.min(width, height) - 44
    Item { anchors.centerIn: parent; width: w.l; height: w.l
        Shape { anchors.fill: parent; preferredRendererType: Shape.CurveRenderer; ShapePath { strokeColor: "#40ffffff"; strokeWidth: 11; fillColor: "transparent"; PathAngleArc { centerX: w.l / 2; centerY: w.l / 2; radiusX: w.l / 2 - 6; radiusY: radiusX; startAngle: 0; sweepAngle: 360 } }
            ShapePath { strokeColor: b.hasBatteries && b.percent <= 20 && !b.pluggedIn ? "#ff7b6b" : "#6fe39a"; strokeWidth: 11; fillColor: "transparent"; capStyle: ShapePath.RoundCap; PathAngleArc { centerX: w.l / 2; centerY: w.l / 2; radiusX: w.l / 2 - 6; radiusY: radiusX; startAngle: -90; sweepAngle: b.hasBatteries ? 3.6 * b.percent : 0 } } }
        Column { anchors.centerIn: parent; spacing: 0; Letra { anchors.horizontalCenter: parent.horizontalCenter; text: b.hasBatteries ? b.percent + " %" : "Sin batería"; font.pixelSize: b.hasBatteries ? 26 : 14; font.weight: Font.DemiBold } Letra { visible: b.hasBatteries; anchors.horizontalCenter: parent.horizontalCenter; text: b.pluggedIn ? "Enchufada" : "Batería"; font.pixelSize: 13 } } } }
