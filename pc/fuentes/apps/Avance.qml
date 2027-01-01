import QtQuick
import QtQuick.Layouts
// Barra con lo que va pasando: la frase, cuanto falta y la velocidad.
Item { id: a; property string paso: ""; property real va: -1; property string baja: ""      // va < 0: no se sabe cuanto falta
    Layout.fillWidth: true; implicitHeight: 44; Accessible.role: Accessible.ProgressBar; Accessible.name: paso + (va >= 0 ? ", " + Math.round(va * 100) + " por ciento" : "")
    Letra { id: t; width: parent.width - 120; text: a.paso + (a.baja ? "  ·  " + a.baja : ""); font.pixelSize: 14; elide: Text.ElideRight } Letra { anchors.right: parent.right; visible: a.va >= 0; text: Math.round(a.va * 100) + " %"; font.pixelSize: 14; font.weight: Font.DemiBold }
    Rectangle { y: 26; width: parent.width; height: 8; radius: 4; color: "#38ffffff"; clip: true
        Rectangle { visible: a.va >= 0; height: 8; radius: 4; color: ventana.acento; width: Math.max(8, parent.width * a.va); Behavior on width { NumberAnimation { duration: 260; easing.type: Easing.OutCubic } } }
        Rectangle { visible: a.va < 0; height: 8; width: parent.width * 0.3; radius: 4; color: ventana.acento; SequentialAnimation on x { running: a.visible && a.va < 0; loops: Animation.Infinite; NumberAnimation { from: -a.width * 0.3; to: a.width; duration: 1300; easing.type: Easing.InOutQuad } } } }
}
