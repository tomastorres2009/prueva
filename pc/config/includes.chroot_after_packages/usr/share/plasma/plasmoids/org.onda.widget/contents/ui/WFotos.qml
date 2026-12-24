import QtQuick
import QtQuick.Effects
Item { id: w; property var l: []; property int i: 0; property bool a: true; Orden { id: o }
    // Primero tus favoritas; si no hay, las ultimas fotos. Cambia cada media hora o al tocar.
    function lee() { o.corre("/usr/bin/python3 -I /usr/lib/onda/galeria.py lista", t => { try { const f = JSON.parse(t).fotos.filter(x => x.que === "foto" && !x.captura), g = f.filter(x => x.gusta); w.l = (g.length ? g : f.slice(0, 40)).map(x => x.ruta); w.i = Math.floor(Math.random() * Math.max(1, w.l.length)); w.pinta() } catch (e) { } }) }
    function url(r) { return r ? "file://" + r.split("/").map(encodeURIComponent).join("/") : "" }
    function pinta() { if (!l.length) return; const u = url(l[i % l.length]); if (a) { im2.source = u } else im1.source = u; a = !a }
    function otra() { i++; pinta() }
    Component.onCompleted: lee(); Timer { interval: 1800000; repeat: true; running: true; onTriggered: { w.i++; w.lee() } }
    Item { id: fo; anchors { fill: parent; margins: 6 } visible: w.l.length > 0; layer.enabled: true; layer.effect: MultiEffect { maskEnabled: true; maskSource: mo; maskThresholdMin: 0.5; maskSpreadAtMin: 1 }
        Image { id: im1; anchors.fill: parent; autoTransform: true; asynchronous: true; fillMode: Image.PreserveAspectCrop; sourceSize.width: 900; opacity: w.a ? 1 : 0; Behavior on opacity { NumberAnimation { duration: 500 } } } Image { id: im2; anchors.fill: parent; autoTransform: true; asynchronous: true; fillMode: Image.PreserveAspectCrop; sourceSize.width: 900; opacity: w.a ? 0 : 1; Behavior on opacity { NumberAnimation { duration: 500 } } } }
    Rectangle { id: mo; anchors { fill: parent; margins: 6 } radius: 21; visible: false; layer.enabled: true }
    Column { visible: !w.l.length; anchors.centerIn: parent; spacing: 8; Glifo { anchors.horizontalCenter: parent.horizontalCenter; nombre: "foto"; tam: 38 } Letra { text: "Aquí van tus fotos"; font.pixelSize: 14 } }
    MouseArea { anchors.fill: parent; onClicked: w.l.length ? w.otra() : o.corre("onda-galeria"); onDoubleClicked: if (w.l.length) o.corre("onda-galeria '" + w.l[w.i % w.l.length].replace(/'/g, "'\\''") + "'") } }
