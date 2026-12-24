import QtQuick
// La cuenta la lleva la isla: asi sigue aunque se quite el widget, y suena en un solo lugar.
Item { id: w; property int m: 15; property double fin: 0; property int resta: 0; Orden { id: o }
    Timer { interval: 250; repeat: true; running: w.fin > 0; onTriggered: { w.resta = Math.max(0, Math.ceil((w.fin - Date.now()) / 1000)); if (!w.resta) w.fin = 0 } }
    function va() { o.corre("busctl --user call org.onda.Isla /org/onda/Isla org.onda.Isla Tiempo d " + m); fin = Date.now() + m * 60000 }
    Letra { x: 20; y: 16; text: "Temporizador"; font.pixelSize: 16; font.weight: Font.DemiBold }
    Row { anchors { horizontalCenter: parent.horizontalCenter; verticalCenter: parent.verticalCenter; verticalCenterOffset: -6 } spacing: 14
        Redondo { visible: !w.fin; anchors.verticalCenter: parent.verticalCenter; glifo: "atras"; dice: "Menos"; onToque: w.m = Math.max(1, w.m > 5 ? w.m - 5 : w.m - 1) }
        Letra { width: w.fin ? implicitWidth : 74; horizontalAlignment: Text.AlignHCenter; text: w.fin ? Math.floor(w.resta / 60) + ":" + String(w.resta % 60).padStart(2, "0") : w.m; font.pixelSize: 50; font.weight: Font.DemiBold; font.features: ({ "tnum": 1 }) }
        Redondo { visible: !w.fin; anchors.verticalCenter: parent.verticalCenter; glifo: "adelante"; dice: "Más"; onToque: w.m = Math.min(180, w.m >= 5 ? w.m + 5 : w.m + 1) } }
    Rectangle { visible: !w.fin; anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: 16 } width: 118; height: 36; radius: 18; color: "#ff5a3c"; scale: z.pressed ? 0.94 : 1; Behavior on scale { NumberAnimation { duration: 110 } } Letra { anchors.centerIn: parent; text: "Empezar"; font.pixelSize: 14; font.weight: Font.DemiBold } MouseArea { id: z; anchors.fill: parent; onClicked: w.va() } }
    Letra { visible: w.fin > 0; anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: 24 } text: "También lo ves en la isla"; font.pixelSize: 13 } }
