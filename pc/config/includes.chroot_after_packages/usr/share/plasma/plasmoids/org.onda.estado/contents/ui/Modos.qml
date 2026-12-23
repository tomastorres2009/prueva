import QtQuick
// Silencioso, Equilibrado o Turbo: la marca se desliza hasta el elegido.
Item {
    id: s; property var modos: []; property string activo; signal toque(string m)
    readonly property int cual: modos.indexOf(activo); readonly property real ancho: width / Math.max(1, modos.length)
    readonly property var datos: ({ "power-saver": ["Silencioso", "hoja"], "balanced": ["Equilibrado", "monitor"], "performance": ["Turbo", "rayo"] })
    Rectangle { visible: s.cual >= 0; x: Math.max(0, s.cual) * s.ancho; width: s.ancho; height: s.height; radius: 16; color: "#70ffffff"; border.width: 1; border.color: "#80ffffff"; Behavior on x { SpringAnimation { spring: 4.6; damping: 0.38; epsilon: 0.3 } } }
    Repeater { model: s.modos
        Item { id: o; required property string modelData; required property int index; x: index * s.ancho; width: s.ancho; height: s.height; scale: z.pressed ? 0.93 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } }
            readonly property var d: s.datos[modelData] || [modelData, "rayo"]
            Accessible.role: Accessible.RadioButton; Accessible.name: d[0]; Accessible.checked: s.activo === modelData; Accessible.onPressAction: s.toque(modelData)
            Row { anchors.centerIn: parent; spacing: 6; Glifo { nombre: o.d[1]; tam: 16; anchors.verticalCenter: parent.verticalCenter } Letra { text: o.d[0]; font.weight: s.activo === o.modelData ? Font.DemiBold : Font.Medium } }
            MouseArea { id: z; anchors.fill: parent; onClicked: s.toque(o.modelData) } } }
}
