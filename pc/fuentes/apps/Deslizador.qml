import QtQuick
Item {
    id: d
    property real valor: 0; property string dice; property int pasos: 0
    signal mueve(real v); signal suelta(real v)
    implicitWidth: 150; implicitHeight: 26; opacity: enabled ? 1 : 0.45
    // Se queda donde lo dejaron; solo sigue al sistema si alla cambia el valor.
    property real mio: 0
    onValorChanged: if (!r.pressed) mio = valor
    Component.onCompleted: mio = valor
    Accessible.role: Accessible.Slider; Accessible.name: dice
    activeFocusOnTab: true
    function va(v) { v = Math.max(0, Math.min(1, v)); if (pasos > 0) v = Math.round(v * pasos) / pasos; mio = v; mueve(v) }
    Keys.onLeftPressed: { va(mio - 0.05); suelta(mio) } Keys.onRightPressed: { va(mio + 0.05); suelta(mio) }
    Rectangle { id: via; width: parent.width; height: 6; radius: 3; color: "#33ffffff"; anchors.verticalCenter: parent.verticalCenter
        Rectangle { height: 6; radius: 3; color: ventana.acento; width: perilla.x + perilla.width / 2 } }
    Rectangle { id: perilla; width: 18; height: 18; radius: 9; color: "white"; border.width: d.activeFocus ? 2 : 1; border.color: d.activeFocus ? ventana.acento : Qt.rgba(0.16, 0.09, 0.2, 0.35)
        anchors.verticalCenter: parent.verticalCenter; x: d.mio * (d.width - width); scale: r.pressed ? 1.22 : r.containsMouse ? 1.1 : 1
        Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } }
        Behavior on x { enabled: !r.pressed; NumberAnimation { duration: 180; easing.type: Easing.OutCubic } } }
    MouseArea { id: r; anchors.fill: parent; preventStealing: true; anchors.margins: -4; hoverEnabled: true
        onPressed: m => d.va((m.x - 13) / (d.width - 18)); onPositionChanged: m => { if (pressed) d.va((m.x - 13) / (d.width - 18)) } onReleased: d.suelta(d.mio) }
}
