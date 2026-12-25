import QtQuick
// Un ventilador que gira de verdad: mas vueltas, mas rapido.
Item { id: a; property real vueltas: 0; property color tono: "#f0c25a"; property bool ronda: true
    width: 120; height: width
    Rectangle { anchors.fill: parent; radius: width / 2; color: "#8c140a1e"; border.width: 1; border.color: "#80ffffff" }
    Image { id: i; anchors.fill: parent; anchors.margins: 3; sourceSize: Qt.size(Math.ceil(width * 2), Math.ceil(width * 2)); smooth: true; property string c: String(a.tono)
        source: { let s = ""; for (let k = 0; k < 13; k++) s += '<path transform="rotate(' + (k * 360 / 13) + ' 50 50)" d="M50 38C52 28 62 24 58 6" fill="none" stroke="' + c + '" stroke-width="3.6" stroke-linecap="round"/>'; return "data:image/svg+xml;utf8," + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">' + s + '<circle cx="50" cy="50" r="13" fill="' + c + '"/></svg>') }
        property real g: 0; rotation: g; property real paso: a.vueltas > 0 && !ventana.quieto && a.ronda ? 40 + a.vueltas / 14 : 0; Behavior on paso { NumberAnimation { duration: 900 } } FrameAnimation { running: i.visible && i.paso > 0.5; onTriggered: i.g = (i.g + i.paso * Math.min(0.05, frameTime)) % 360 } }
}
