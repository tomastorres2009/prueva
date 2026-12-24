import QtQuick
Item { id: w; property date hoy: new Date(); Timer { interval: 60000; repeat: true; running: true; onTriggered: { const n = new Date(); if (n.getDate() !== w.hoy.getDate()) w.hoy = n } }
    readonly property bool chico: height < 300
    Column { visible: w.chico; anchors.centerIn: parent; spacing: -4; Letra { anchors.horizontalCenter: parent.horizontalCenter; text: w.hoy.toLocaleDateString(Qt.locale(), "dddd"); font.pixelSize: 16; color: "#ffc2b0" } Letra { anchors.horizontalCenter: parent.horizontalCenter; text: w.hoy.getDate(); font.pixelSize: 68; font.weight: Font.DemiBold } Letra { anchors.horizontalCenter: parent.horizontalCenter; text: w.hoy.toLocaleDateString(Qt.locale(), "MMMM"); font.pixelSize: 15 } }
    Calendario { visible: !w.chico; anchors { fill: parent; margins: 18 } hoy: w.hoy; idioma: Qt.locale(); abierto: true } }
