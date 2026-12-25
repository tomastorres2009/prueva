import QtQuick
// Varias opciones en una pastilla; la elegida se desliza.
Rectangle {
    id: s
    property var opciones: []     // [{ id, dice }]
    property string elegida; signal toque(string id)
    readonly property int cual: opciones.findIndex(o => o.id === elegida)
    implicitHeight: 42; radius: 13; color: "#33000000"
    Rectangle { visible: s.cual >= 0; width: (s.width - 8) / Math.max(1, s.opciones.length); height: s.height - 8; y: 4; x: 4 + Math.max(0, s.cual) * width; radius: 10; color: Application.styleHints.colorScheme === 1 ? "white" : "\x2373ffffff"; border.width: 1; border.color: "#80ffffff"
        Behavior on x { SpringAnimation { spring: 4.5; damping: 0.4; epsilon: 0.3 } } }
    Row { x: 4; y: 4
        Repeater { model: s.opciones
            Item { required property var modelData; width: (s.width - 8) / s.opciones.length; height: s.height - 8
                Accessible.role: Accessible.RadioButton; Accessible.name: modelData.dice; Accessible.onPressAction: s.toque(modelData.id)
                activeFocusOnTab: true; Keys.onSpacePressed: s.toque(modelData.id)
                Rectangle { anchors.fill: parent; radius: 10; color: "transparent"; border.width: 2; border.color: "#c0ffffff"; visible: parent.activeFocus }
                Letra { anchors.centerIn: parent; text: modelData.dice; font.pixelSize: 14; font.weight: modelData.id === s.elegida ? Font.DemiBold : Font.Medium }
                MouseArea { anchors.fill: parent; onClicked: s.toque(modelData.id) } } } }
}
