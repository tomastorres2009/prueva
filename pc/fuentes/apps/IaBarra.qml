import QtQuick
// Una medida con su nombre: cuánto hay y cuánto queda para la IA.
Column { id: b; property string dice; property string valor; property real v: 0; property color tinta: "#5ad1a0"; spacing: 7
    Item { width: b.width; height: 20; Letra { text: b.dice; width: parent.width - va.width - 8 } Letra { id: va; anchors.right: parent.right; text: b.valor; font.weight: Font.DemiBold } }
    Rectangle { width: b.width; height: 6; radius: 3; color: "#33ffffff"; Rectangle { width: parent.width * Math.max(0, Math.min(1, b.v)); height: 6; radius: 3; color: b.tinta; Behavior on width { NumberAnimation { duration: 420; easing.type: Easing.OutCubic } } } }
}
