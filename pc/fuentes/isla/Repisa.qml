import QtQuick
// La repisa: se sueltan archivos, fotos, enlaces o texto en la isla y se sacan despues en cualquier otra ventana.
Item { id: r
    property var cosas: estante.lee()                     // { u, nombre, icono, foto, texto }
    property bool llega: false                            // hay algo encima, a punto de soltarse
    property bool sale: false                             // se esta llevando algo de aca
    readonly property int n: cosas.length
    onCosasChanged: estante.guarda(cosas)
    signal listo()
    // Lo que ya se solto en otro lado espera un momento, por si en el menu de «mover o copiar» se cancelo.
    // Lo que se movio a otra carpeta o se borro ya no esta aca.
    function repasa() { const l = cosas.filter(x => estante.vive(x.u)); if (l.length !== n) { cosas = l; listo() } }
    onVeChanged: if (ve) repasa()
    Timer { id: luego; property int van: 0; property var fueron: []; interval: 1500; repeat: true; onTriggered: { r.repasa(); if (++van > 11) { stop(); const f = fueron; fueron = []; if (f.length) { r.quita(f); r.listo() } } } function va() { van = 0; restart() } }
    function suma(urls, texto) {
        const l = cosas.slice(), hay = l.map(x => x.u)
        for (const u of urls) { const s = u.toString(); if (hay.indexOf(s) >= 0) continue; hay.push(s); l.push(estante.mira(u)) }
        if (!urls.length && texto) l.push({ u: "", texto: texto.slice(0, 20000), nombre: texto.trim().replace(/\s+/g, " ").slice(0, 60), icono: "text-x-generic", foto: false })
        cosas = l.slice(-40)
    }
    function quita(l) { cosas = cosas.filter(x => l.indexOf(x) < 0) }
    function carga(l) { const u = l.filter(x => x.u).map(x => x.u), t = l.filter(x => !x.u).map(x => x.texto); const m = {}; if (u.length) m["text/uri-list"] = u.join("\r\n") + "\r\n"; else m["text/plain"] = t.join("\n"); return m }
    component Letra: Text { color: "#fdf0ea"; font.family: "Onest"; font.pixelSize: 14; font.weight: Font.Medium; elide: Text.ElideRight; renderType: Text.NativeRendering }
    // Algo que se agarra y se lleva.
    component Lleva: Item { id: lv; property var que: []; property alias encima: lh.containsMouse; property alias toca: lh.pressed; signal toque()
        Drag.dragType: Drag.Automatic; Drag.supportedActions: Qt.CopyAction | Qt.MoveAction; Drag.proposedAction: Qt.CopyAction; Drag.mimeData: r.carga(que); Drag.hotSpot: Qt.point(width / 2, height / 2)
        Drag.onDragStarted: r.sale = true
        Drag.onDragFinished: a => { r.sale = false; lv.Drag.active = false; if (a !== Qt.IgnoreAction && !r.llega) luego.fueron = luego.fueron.concat(que); luego.va(); r.listo() }
        MouseArea { id: lh; anchors.fill: parent; hoverEnabled: true; preventStealing: true; cursorShape: Qt.OpenHandCursor; property point p0; property bool fue: false
            onPressed: m => { p0 = Qt.point(m.x, m.y); fue = false; lv.grabToImage(g => lv.Drag.imageSource = g.url) }
            onPositionChanged: m => { if (pressed && !fue && Math.abs(m.x - p0.x) + Math.abs(m.y - p0.y) > 9) { fue = true; lv.Drag.active = true } }
            onClicked: if (!fue) lv.toque() } }
    component Cosa: Item { id: c; property var c0: ({}); property real lado: 58
        width: lado; height: lado
        Rectangle { anchors.fill: parent; radius: 13; color: "#24ffffff"; border.width: 1; border.color: "#33ffffff" }
        Image { anchors.centerIn: parent; width: c.c0.foto ? parent.width - 6 : parent.width * 0.7; height: width; asynchronous: true; fillMode: c.c0.foto ? Image.PreserveAspectCrop : Image.PreserveAspectFit; clip: true; sourceSize: Qt.size(120, 120); source: c.c0.foto ? c.c0.u : "image://icono/" + (c.c0.icono || "text-x-generic") } }

    // --- cerrada: un abanico chico y cuantas hay
    Item { anchors.fill: parent; visible: !grande.visible
        Item { x: 10; width: 44; height: 28; anchors.verticalCenter: parent.verticalCenter
            Repeater { model: r.cosas.slice(-3); Cosa { required property var modelData; required property int index; c0: modelData; lado: 26; rotation: (index - 1) * 9; transform: Translate { x: index * 9 } } } }
        Letra { x: 28 + Math.min(3, r.n) * 11; anchors.verticalCenter: parent.verticalCenter; text: r.n === 1 ? "1 guardado" : r.n + " guardados" } }

    // --- abierta
    Item { id: grande; property bool ve: false; anchors.fill: parent; visible: ve
        Letra { x: 20; y: 15; text: r.llega ? "Suéltalo aquí" : "Repisa"; font.pixelSize: 16; font.weight: Font.DemiBold }
        Row { visible: r.n > 0 && !r.llega; anchors { right: parent.right; rightMargin: 14; top: parent.top; topMargin: 9 } spacing: 6
            Repeater { model: [["Compartir", 0], ["Vaciar", 1]]; Rectangle { required property var modelData; visible: modelData[1] || r.cosas.some(x => x.u.startsWith("file:")); width: bt.implicitWidth + 24; height: 32; radius: 16; color: bz.containsMouse ? "#40ffffff" : "#24ffffff"; scale: bz.pressed ? 0.94 : 1; Behavior on scale { NumberAnimation { duration: 110 } } Accessible.role: Accessible.Button; Accessible.name: modelData[0]; Letra { id: bt; anchors.centerIn: parent; text: parent.modelData[0] }
                MouseArea { id: bz; anchors.fill: parent; hoverEnabled: true; onClicked: { if (parent.modelData[1]) r.cosas = []; else estante.comparte(r.cosas.filter(x => x.u.startsWith("file:")).map(x => x.u)); r.listo() } } } } }
        // Vacia, o con algo encima: el lugar donde cae.
        Rectangle { visible: r.llega; x: 16; y: 50; width: parent.width - 32; height: parent.height - 66; radius: 18; color: "#2bff7d5c"; border.width: 2; border.color: "#ff8a6b"
            SequentialAnimation on opacity { running: r.llega; loops: Animation.Infinite; NumberAnimation { to: 0.62; duration: 480; easing.type: Easing.InOutSine } NumberAnimation { to: 1; duration: 480; easing.type: Easing.InOutSine } }
            Letra { anchors.centerIn: parent; text: r.n ? "Se suma a los " + r.n + " que ya tienes" : "Lo guardo y lo sacas en otra ventana" } }
        ListView { id: li; visible: !r.llega; x: 16; y: 52; width: parent.width - 32 - (todo.visible ? 96 : 0); height: 92; orientation: ListView.Horizontal; spacing: 10; clip: true; interactive: false; model: r.cosas
            WheelHandler { acceptedDevices: PointerDevice.Mouse | PointerDevice.TouchPad; onWheel: w => li.contentX = Math.max(0, Math.min(Math.max(0, li.contentWidth - li.width), li.contentX - (w.angleDelta.y || w.angleDelta.x))) }
            add: Transition { NumberAnimation { properties: "scale"; from: 0.4; to: 1; duration: 320; easing.type: Easing.OutBack } }
            delegate: Lleva { id: un; required property var modelData; width: 72; height: 90; que: [modelData]; scale: toca ? 0.95 : encima ? 1.05 : 1; Behavior on scale { NumberAnimation { duration: 120 } } onToque: estante.abre(modelData.u)
                Accessible.role: Accessible.ListItem; Accessible.name: modelData.nombre
                Cosa { c0: un.modelData; anchors.horizontalCenter: parent.horizontalCenter } Letra { y: 64; width: parent.width; horizontalAlignment: Text.AlignHCenter; text: un.modelData.nombre; font.pixelSize: 12; elide: Text.ElideMiddle }
                Rectangle { visible: un.encima || qz.containsMouse; x: 54; y: -2; width: 20; height: 20; radius: 10; color: "#e0301a35"; border.width: 1; border.color: "#80ffffff"; Letra { anchors.centerIn: parent; text: "×"; font.pixelSize: 14 } MouseArea { id: qz; anchors.fill: parent; hoverEnabled: true; onClicked: r.quita([un.modelData]) } } } }
        Lleva { id: todo; visible: r.n > 1 && !r.llega; anchors { right: parent.right; rightMargin: 14 } y: 52; width: 86; height: 90; que: r.cosas.some(x => x.u) ? r.cosas.filter(x => x.u) : r.cosas; scale: toca ? 0.95 : encima ? 1.04 : 1; Behavior on scale { NumberAnimation { duration: 120 } } Accessible.name: "Llevar todo"
            Rectangle { anchors.horizontalCenter: parent.horizontalCenter; width: 58; height: 58; radius: 13; color: "#e2503a"; Letra { anchors.centerIn: parent; text: r.n; font.pixelSize: 23; font.weight: Font.DemiBold } } Letra { y: 64; width: parent.width; horizontalAlignment: Text.AlignHCenter; text: "Llevar todo"; font.pixelSize: 12 } } }
    property alias ve: grande.ve
}
