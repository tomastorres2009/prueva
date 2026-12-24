import QtQuick
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid

// Las apps de «Diario»: en orden libre, con carpetas. Editando, se arrastran; sobre otra app se vuelven carpeta.
Flickable {
    id: f
    property var diario; property bool editando: false; property int columnas: 7; property int tam: 70; property bool enLista: false
    property int elegida: -1; property bool movio: false   // al abrir, el puntero quieto no marca nada
    readonly property int cuantas: orden.count; property int quieto: 0
    signal abrio(); signal pideMenu(var app, point donde); signal abreCarpeta(int fila); signal lleva(string app, bool si)
    readonly property real celdaW: width / columnas
    readonly property real celdaH: enLista ? Math.max(48, tam * 0.7) : tam + 49
    contentHeight: Math.ceil(orden.count / columnas) * celdaH; clip: true; boundsBehavior: Flickable.StopAtBounds; interactive: !llevada

    // --- que hay: las favoritas de Plasma, y encima el orden y las carpetas de la persona ---
    property var apps: ({})               // favoriteId -> { nombre, icono, url, fila }
    Instantiator { id: lee; model: f.diario; delegate: QtObject { required property int index; required property var model; readonly property string fid: model.favoriteId || ""; readonly property string nombre: model.display || ""; onNombreChanged: junta.restart() }
        onObjectAdded: junta.restart(); onObjectRemoved: junta.restart() }
    Timer { id: junta; interval: 60; onTriggered: f.arma() }
    ListModel { id: orden }
    function guardado() { try { const o = JSON.parse(Plasmoid.configuration.orden || "[]"); return Array.isArray(o) ? o : [] } catch (e) { return [] } }
    function arma() {
        const a = {}, sigue = []
        for (let i = 0; i < lee.count; i++) { const o = lee.objectAt(i); if (o && o.fid) { a[o.fid] = { nombre: o.nombre, icono: o.model.decoration, url: o.model.url, fila: o.index }; sigue.push(o.fid) } }
        const hechas = {}; let l = []
        guardado().forEach(x => {
            const ids = (x.ids || []).filter(i => a[i] && !hechas[i]); ids.forEach(i => hechas[i] = true)
            if (!ids.length) return
            if (x.nombre && ids.length > 1 && Plasmoid.configuration.carpetas) l.push({ carpeta: true, nombre: x.nombre, ids: ids.join("\n") })
            else ids.forEach(i => l.push({ carpeta: false, nombre: "", ids: i })) })
        sigue.forEach(i => { if (!hechas[i]) l.push({ carpeta: false, nombre: "", ids: i }) })
        if (Plasmoid.configuration.ordenar === "nombre") l.sort((p, q) => (p.carpeta ? p.nombre : a[p.ids].nombre).localeCompare(q.carpeta ? q.nombre : a[q.ids].nombre, "es"))
        apps = a
        // Solo se toca lo que cambio: rehacer la lista entera apagaria las animaciones.
        for (let i = 0; i < l.length; i++) { if (i >= orden.count) orden.append(l[i]); else if (orden.get(i).ids !== l[i].ids || orden.get(i).nombre !== l[i].nombre || orden.get(i).carpeta !== l[i].carpeta) orden.set(i, l[i]) }
        if (orden.count > l.length) orden.remove(l.length, orden.count - l.length)
    }
    function guarda() {
        const antes = guardado(), v = [], hay = {}
        for (let i = 0; i < orden.count; i++) { const o = orden.get(i), ids = o.ids.split("\n"); ids.forEach(x => hay[x] = true); v.push({ nombre: o.carpeta ? o.nombre : "", ids: ids }) }
        // Una app desinstalada conserva su lugar por si vuelve.
        antes.forEach(x => { const faltan = (x.ids || []).filter(i => !hay[i]); if (faltan.length && !x.nombre) v.push({ nombre: "", ids: faltan }) })
        Plasmoid.configuration.orden = JSON.stringify(v) }
    function gusto() { if (Plasmoid.configuration.ordenar !== "gusto") Plasmoid.configuration.ordenar = "gusto" }
    Connections { target: Plasmoid.configuration; function onOrdenarChanged() { f.arma() } function onCarpetasChanged() { f.arma() } }
    function lanza(id) { if (apps[id]) { diario.trigger(apps[id].fila, "", null); abrio() } }
    function abre(i) { if (i < 0 || i >= orden.count) return; const o = orden.get(i); if (o.carpeta) abreCarpeta(i); else lanza(o.ids) }
    function carpeta(i) { return i >= 0 && i < orden.count ? orden.get(i) : null }
    function renombra(i, n) { n = n.trim().slice(0, 24); if (n && carpeta(i)) { orden.setProperty(i, "nombre", n); guarda() } }
    function saca(i, id) { const o = orden.get(i), r = o.ids.split("\n").filter(x => x !== id); gusto()
        if (r.length > 1) orden.setProperty(i, "ids", r.join("\n")); else orden.set(i, { carpeta: false, nombre: "", ids: r[0] })
        orden.insert(i + 1, { carpeta: false, nombre: "", ids: id }); guarda(); return r.length > 1 }
    function nombreNuevo() { const u = []; for (let i = 0; i < orden.count; i++) u.push(orden.get(i).nombre); let n = "Carpeta", k = 2; while (u.indexOf(n) >= 0) n = "Carpeta " + k++; return n }

    // --- mover ---
    property Item llevada: null; property int destino: -1; property string zona: ""
    Timer { id: calma; interval: 230; onTriggered: f.decide() }
    function sobre(x, y) {
        const c = Math.max(0, Math.min(columnas - 1, Math.floor(x / celdaW))), r = Math.max(0, Math.floor(y / celdaH)), i = Math.min(orden.count - 1, r * columnas + c)
        const dx = Math.abs(x - (i % columnas + 0.5) * celdaW), dy = Math.abs(y - (Math.floor(i / columnas) + 0.5) * celdaH)
        const centro = i !== llevada.index && !llevada.carpeta && Plasmoid.configuration.carpetas && (enLista ? dy < celdaH * 0.2 : dx < celdaW * 0.24 && dy < celdaH * 0.3), z = i + (centro ? "c" : "m")
        if (z === zona) return
        zona = z; destino = -1; calma.restart() }
    function decide() { if (!llevada) return; const i = parseInt(zona)
        if (zona.endsWith("c")) destino = i; else if (i !== llevada.index) { gusto(); orden.move(llevada.index, i, 1); zona = "" } }
    function suelta() { const d = destino, q = llevada; calma.stop(); llevada = null; destino = -1; zona = ""
        if (d >= 0 && q && d !== q.index) { gusto(); const o = orden.get(d), nueva = !o.carpeta, i = q.index; orden.set(d, { carpeta: true, nombre: o.carpeta ? o.nombre : nombreNuevo(), ids: o.ids + "\n" + q.ids }); orden.remove(i); guarda(); if (nueva) abreCarpeta(d > i ? d - 1 : d); return }
        guarda() }

    Repeater { model: orden
        Item { id: a
            required property int index; required property bool carpeta; required property string nombre; required property string ids
            readonly property var lista: ids.split("\n"); readonly property var app: f.apps[lista[0]] || null; readonly property bool mia: f.llevada === a
            readonly property string dice: carpeta ? nombre : app ? app.nombre : ""
            readonly property string fid: carpeta ? "" : ids; readonly property string idApp: /\.desktop$/.test(fid) ? fid.replace(/^applications:/, "") : ""
            width: f.celdaW; height: f.celdaH; z: mia ? 5 : 0
            property bool lista0: false; Component.onCompleted: Qt.callLater(() => lista0 = true)
            x: (index % f.columnas) * f.celdaW; y: Math.floor(index / f.columnas) * f.celdaH
            Behavior on x { enabled: a.lista0 && !f.enLista; NumberAnimation { duration: Kirigami.Units.longDuration * 1.2; easing.type: Easing.OutCubic } }
            Behavior on y { enabled: a.lista0; NumberAnimation { duration: Kirigami.Units.longDuration * 1.2; easing.type: Easing.OutCubic } }
            Accessible.role: Accessible.Button; Accessible.name: (carpeta ? "Carpeta " : "") + dice; Accessible.onPressAction: f.abre(index)
            Item { id: cuerpo; width: a.width; height: a.height
                transform: Translate { x: a.mia ? am.dx : 0; y: a.mia ? am.dy : 0 }
                Rectangle { anchors.fill: parent; anchors.margins: 3; radius: 20; color: "#ffffff"; opacity: a.mia ? 0 : am.containsMouse && f.movio ? 0.15 : f.elegida === a.index ? 0.2 : 0; Behavior on opacity { NumberAnimation { duration: 120 } } }
                Item { id: dib; width: f.enLista ? f.tam * 0.5 : f.tam; height: width; x: f.enLista ? 14 : (parent.width - width) / 2; y: f.enLista ? (parent.height - height) / 2 : 9
                    scale: a.mia ? 1.14 : f.destino === a.index ? 1.12 : am.pressed ? 0.88 : am.containsMouse && f.movio && !f.editando ? 1.05 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } }
                    Rectangle { anchors.fill: parent; anchors.margins: -2; radius: width * 0.27; visible: a.carpeta || f.destino === a.index; color: "#40ffffff"; border.width: f.destino === a.index ? 2 : 1; border.color: f.destino === a.index ? "#ffffff" : "#66ffffff" }
                    Grid { visible: a.carpeta; anchors.centerIn: parent; columns: 2; spacing: parent.width * 0.06; Repeater { model: a.carpeta ? a.lista.slice(0, 4) : []; Kirigami.Icon { required property string modelData; width: dib.width * 0.37; height: width; source: f.apps[modelData] ? f.apps[modelData].icono : ""; animated: false } } }
                    Kirigami.Icon { id: ico; visible: !a.carpeta; anchors.fill: parent; anchors.margins: f.destino === a.index ? parent.width * 0.13 : 0; source: a.app ? a.app.icono : ""; animated: false }
                    // Editando, tiemblan un poco. Sin animaciones en el sistema, no.
                    SequentialAnimation on rotation { running: f.editando && !a.mia && f.visible && Kirigami.Units.longDuration > 1; loops: Animation.Infinite; alwaysRunToEnd: true
                        NumberAnimation { to: a.index % 2 ? 1.6 : -1.6; duration: 130 + a.index % 3 * 12 } NumberAnimation { to: a.index % 2 ? -1.6 : 1.6; duration: 260 + a.index % 3 * 24 } NumberAnimation { to: 0; duration: 130 } }
                    Rectangle { visible: f.editando && !a.mia && !a.carpeta; width: 22; height: 22; radius: 11; x: -7; y: -7; color: "#f2f0ecf4"; border.width: 1; border.color: "#40000000"
                        Rectangle { anchors.centerIn: parent; width: 10; height: 2.4; radius: 1; color: "#3a1b4a" }
                        Accessible.role: Accessible.Button; Accessible.name: "Quitar " + a.dice; Accessible.onPressAction: f.diario.removeFavorite(a.fid)
                        MouseArea { anchors.fill: parent; anchors.margins: -5; onClicked: { f.guarda(); f.diario.removeFavorite(a.fid) } } } }
                Letra { visible: !a.mia; x: f.enLista ? dib.x + dib.width + 14 : 6; width: parent.width - x - 6; y: f.enLista ? (parent.height - height) / 2 : dib.y + dib.height + 7; horizontalAlignment: f.enLista ? Text.AlignLeft : Text.AlignHCenter; text: f.destino === a.index ? (a.carpeta ? "Meter aquí" : "Hacer carpeta") : a.dice; font.pixelSize: f.enLista ? 14 : 13 } }
            // Sin editar, arrastrar lleva la app a la pantalla de inicio o a la barra.
            Drag.active: !f.editando && am.drag.active && idApp !== ""; Drag.dragType: Drag.Automatic; Drag.supportedActions: Qt.LinkAction; Drag.proposedAction: Qt.LinkAction
            Drag.mimeData: ({ "text/uri-list": [a.app ? a.app.url : ""] }); Drag.hotSpot: Qt.point(35, 35)
            Drag.onActiveChanged: if (Drag.active) f.lleva(a.idApp, true); Drag.onDragFinished: f.lleva("", false)
            MouseArea { id: am; anchors.fill: parent; hoverEnabled: true; acceptedButtons: Qt.LeftButton | Qt.RightButton; preventStealing: f.editando || drag.active
                property real dx: 0; property real dy: 0; property point desde
                drag.target: !f.editando && a.idApp !== "" ? fantasma : null; drag.threshold: 12
                onPressed: e => { desde = mapToItem(f.contentItem, e.x, e.y); dx = dy = 0; if (e.button === Qt.LeftButton && !f.editando && !a.carpeta) ico.grabToImage(r => a.Drag.imageSource = r.url) }
                onPositionChanged: e => { const q = Math.round(mapToGlobal(e.x, e.y).x + mapToGlobal(e.x, e.y).y); if (f.quieto && q !== f.quieto) f.movio = true; f.quieto = q; if (!f.editando || !(pressedButtons & Qt.LeftButton)) return
                    const p = mapToItem(f.contentItem, e.x, e.y); if (!a.mia && Math.abs(p.x - desde.x) + Math.abs(p.y - desde.y) < 9) return
                    if (!a.mia) { f.llevada = a; agarre = Qt.point(desde.x - a.x, desde.y - a.y) }
                    dx = p.x - agarre.x - a.x; dy = p.y - agarre.y - a.y; f.sobre(p.x, p.y)
                    const v = p.y - f.contentY; if (v < 26) f.contentY = Math.max(0, f.contentY - 9); else if (v > f.height - 26) f.contentY = Math.min(Math.max(0, f.contentHeight - f.height), f.contentY + 9) }
                property point agarre
                onReleased: if (a.mia) f.suelta()
                onCanceled: if (a.mia) f.suelta()
                onPressAndHold: e => { if (!f.editando && e.button === Qt.LeftButton && !drag.active) f.parent.edita(true) }
                onClicked: e => { if (e.button === Qt.RightButton) { if (a.fid !== "" && !f.editando) f.pideMenu(a, mapToItem(f.parent, e.x, e.y)) } else if (a.carpeta || !f.editando) f.abre(a.index) } }
            Connections { target: a; enabled: a.mia; function onXChanged() { a.sigue() } function onYChanged() { a.sigue() } }
            // Al cambiar de casilla la app sigue pegada al puntero.
            property real ax: x; property real ay: y
            function sigue() { am.dx += ax - x; am.dy += ay - y; ax = x; ay = y }
            onMiaChanged: { ax = x; ay = y }
            Item { id: fantasma } } }
}
