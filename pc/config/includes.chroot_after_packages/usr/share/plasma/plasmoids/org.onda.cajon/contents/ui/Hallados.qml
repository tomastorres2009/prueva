import QtQuick
import QtQml
import org.kde.kirigami as Kirigami
// Lo que encontro el buscador: a la izquierda la lista por grupos; a la derecha lo elegido, en grande y con lo que se puede hacer.
Item { id: h
    property var modelo; property string texto; property string cual: "todo"; property bool angosta: false
    readonly property var ve: lista.currentItem
    property var diario
    signal abre(int i); signal hace(var accion); signal web(); signal orden(string que, string donde, string id); signal programa(var que)
    onTextoChanged: { if (texto === "") cual = "todo"; movio = false; junta.restart() }
    onModeloChanged: junta.restart()
    onCualChanged: { movio = false; arma() }
    // El buscador entrega todo mezclado y a su manera. Aqui se copia a una lista propia: primero lo que se llama como lo que se escribio, sin repetidos.
    property var todas: []; property bool movio: false; property var salen: []
    Instantiator { id: filas; model: h.modelo; delegate: QtObject { required property int index; required property var model }
        onObjectAdded: junta.restart(); onObjectRemoved: junta.restart() }
    Timer { id: junta; interval: 45; onTriggered: h.recoge() }
    function plano(t) { return String(t).toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "") }
    function recoge() {
        const l = [], q = plano(texto), vistos = {}
        for (let i = 0; i < filas.count; i++) { const o = filas.objectAt(i); if (!o || !o.model) continue
            const m = o.model, n = String(m.display || ""), k = clase(m), t = plano(n); if (!n) continue
            // «Red y Bluetooth - Ajustes» es la misma pagina que ya sale en Ajustes
            if (/ [-–—] Ajustes$/.test(n)) continue
            const id = k + "|" + t + "|" + (k === "doc" ? m.url : ""); if (vistos[id]) continue; vistos[id] = true
            l.push({ o: o, clase: k, grupo: k === "app" ? "Apps" : k === "ajuste" ? "Ajustes" : k === "tienda" ? "En la Tienda" : String(m.group || "Más"), puntos: (t === q ? 4 : t.startsWith(q) ? 3 : t.split(/[^a-z0-9ñ]+/).some(x => x.startsWith(q)) ? 2 : t.includes(q) ? 1 : 0) - (k === "otro" || k === "tienda" ? 2 : 0), nombre: n, que: String(m.description || ""), icono: m.decoration, fid: String(m.favoriteId || ""), url: String(m.url || ""), acciones: m.actionList || [] }) }
        todas = l; arma()
    }
    function arma() {
        let l = todas.filter(x => cual === "todo" || x.clase === cual)
        if (l.length) { let b = 0; for (let i = 1; i < l.length; i++) if (l[i].puntos > l[b].puntos) b = i
            const mejor = l[b]; l.splice(b, 1)
            const g = []; l.forEach(x => { if (g.indexOf(x.grupo) < 0) g.push(x.grupo) })
            l = [mejor].concat(...g.map(n => l.filter(x => x.grupo === n))) }
        const antes = movio && ve ? ve.f.clase + ve.f.nombre + ve.f.url : ""; salen = l
        const i = antes ? l.findIndex(x => x.clase + x.nombre + x.url === antes) : 0; lista.currentIndex = Math.max(0, i); if (i <= 0) lista.positionViewAtBeginning()
    }
    readonly property var clases: [{ v: "todo", d: "Todo" }, { v: "app", d: "Apps" }, { v: "doc", d: "Documentos" }, { v: "ajuste", d: "Ajustes" }, { v: "web", d: "Web" }]
    function clase(m) {
        const u = String(m.url || ""), g = String(m.group || "")
        return /\.desktop$/.test(String(m.favoriteId || "")) || /^applications:/.test(u) ? "app" : /^Onda|Ajustes/.test(g) ? "ajuste" : /software/i.test(g) ? "tienda" : /^(Remotos|Lugares|Dispositivos|Recientes)$/.test(g) || /^(remote|recentlyused|trash|network):/.test(u) ? "otro" : /^https?:/.test(u) || /web|marcador/i.test(g) ? "web" : /^file:/.test(u) || /archivo|carpeta|documento|lugar/i.test(g) ? "doc" : "otro"
    }
    function mueve(d) { movio = true; lista.currentIndex = Math.max(0, Math.min(lista.count - 1, lista.currentIndex + d)) }
    function entrar() { if (hay) abre(ve.f.o.index); else web() }
    function pasa(d) { const i = clases.findIndex(x => x.v === cual); cual = clases[(i + d + clases.length) % clases.length].v }

    ListView { id: chips; width: parent.width; height: 36; orientation: ListView.Horizontal; spacing: 8; clip: true; model: h.clases; boundsBehavior: Flickable.StopAtBounds
        delegate: Rectangle { id: f; required property var modelData; readonly property bool es: h.cual === modelData.v; height: 36; width: ft.implicitWidth + 30; radius: 18; color: es ? "#66ffffff" : fm.containsMouse ? "#30ffffff" : "#1cffffff"; border.width: 1; border.color: es ? "#8cffffff" : "#40ffffff"; Behavior on color { ColorAnimation { duration: 140 } }
            Accessible.role: Accessible.RadioButton; Accessible.name: modelData.d; Accessible.checked: es; Accessible.onPressAction: h.cual = modelData.v
            Letra { id: ft; anchors.centerIn: parent; text: f.modelData.d; font.pixelSize: 14; font.weight: f.es ? Font.DemiBold : Font.Medium } MouseArea { id: fm; anchors.fill: parent; hoverEnabled: true; onClicked: h.cual = f.modelData.v } } }

    ListView { id: lista; anchors { top: chips.bottom; topMargin: 14; left: parent.left; bottom: parent.bottom } width: h.angosta ? parent.width : Math.round(parent.width * 0.5); clip: true; boundsBehavior: Flickable.StopAtBounds; model: h.salen; currentIndex: 0; highlightMoveDuration: 0
        delegate: Item { id: r; required property int index; required property var modelData; readonly property var f: modelData; readonly property bool mejor: index === 0 && h.cual === "todo"
            readonly property bool cabeza: h.cual === "todo" && (index < 2 || h.salen[index - 1].grupo !== f.grupo); readonly property bool es: ListView.isCurrentItem
            readonly property string idApp: /\.desktop$/.test(f.fid) ? f.fid.replace(/^applications:/, "") : ""
            width: ListView.view.width; height: (cabeza ? 30 : 0) + (mejor ? 66 : 46)
            Accessible.role: Accessible.ListItem; Accessible.name: f.nombre; Accessible.selected: es; Accessible.onPressAction: h.abre(f.o.index)
            Letra { visible: r.cabeza; x: 6; y: 6; text: r.mejor ? "Mejor coincidencia" : r.f.grupo; font.weight: Font.DemiBold; opacity: 0.92 }
            Rectangle { y: r.cabeza ? 30 : 0; width: parent.width - 10; height: parent.height - y - 3; radius: 14; color: r.es ? "#42ffffff" : rm.containsMouse ? "#24ffffff" : "#00ffffff"; Behavior on color { ColorAnimation { duration: 100 } }
                Rectangle { visible: r.es; width: 3; height: parent.height * 0.42; radius: 1.5; color: "#ff8a66"; x: 1; anchors.verticalCenter: parent.verticalCenter }
                Kirigami.Icon { id: ri; x: 13; width: r.mejor ? 40 : 28; height: width; anchors.verticalCenter: parent.verticalCenter; source: r.f.icono; animated: false; roundToIconSize: false }
                Column { anchors { left: ri.right; leftMargin: 13; right: parent.right; rightMargin: 12; verticalCenter: parent.verticalCenter }
                    Letra { width: parent.width; text: r.f.nombre; font.pixelSize: r.mejor ? 16 : 14; font.weight: r.mejor ? Font.DemiBold : Font.Medium; elide: Text.ElideMiddle }
                    Letra { visible: r.mejor; width: parent.width; text: h.dice(r); opacity: 0.85 } }
                MouseArea { id: rm; anchors.fill: parent; hoverEnabled: true
                    // En la lista angosta no hay lado derecho donde ver: un toque abre.
                    onClicked: { if (h.angosta || r.es) h.abre(r.f.o.index); else { h.movio = true; lista.currentIndex = r.index } } } } }
        footer: Item { width: lista.width; height: h.texto && (h.cual === "todo") ? 82 : 0; visible: height > 0
            Letra { x: 6; y: 10; text: "Buscar en internet"; font.weight: Font.DemiBold; opacity: 0.92 }
            Rectangle { y: 34; width: parent.width - 10; height: 44; radius: 14; color: wm.containsMouse ? "#24ffffff" : "#00ffffff"; Accessible.role: Accessible.Button; Accessible.name: "Buscar «" + h.texto + "» en internet"; Accessible.onPressAction: h.web()
                Glifo { x: 16; nombre: "lupa"; tam: 21; anchors.verticalCenter: parent.verticalCenter } Letra { x: 54; width: parent.width - 66; anchors.verticalCenter: parent.verticalCenter; text: h.texto; font.pixelSize: 14 } MouseArea { id: wm; anchors.fill: parent; hoverEnabled: true; onClicked: h.web() } } } }
    Rectangle { visible: lista.contentHeight > lista.height + 4; width: 4; radius: 2; color: "#70ffffff"; x: lista.width - 4; y: lista.y + lista.visibleArea.yPosition * lista.height; height: Math.max(30, lista.visibleArea.heightRatio * lista.height) }

    function dice(r) { return r.f.clase === "app" ? "Aplicación" : r.f.clase === "ajuste" ? "Ajuste de Onda" : r.f.que || r.f.grupo }
    function ruta(r) { const u = r.f.url; return /^file:/.test(u) ? decodeURIComponent(u.replace(/^file:\/\//, "")) : "" }
    readonly property bool hay: !!ve
    readonly property bool fijo: hay && diario ? (diario.count, diario.isFavorite(ve.f.fid)) : false
    readonly property var acciones: {
        if (!hay) return []
        const r = ve, l = [{ g: "flecha", d: "Abrir", f: () => h.abre(r.f.o.index) }]
        if (r.idApp) {
            const L = r.f.acciones; for (let i = 0; i < L.length && l.length < 4; i++) { const a = L[i]; if (a && a.text && a.actionId && !/favorit|properties|editApplication|manageApplication|addTo|hide|appstream/i.test(a.actionId + (a.icon || ""))) l.push({ g: "flecha", d: a.text, f: () => h.hace({ i: r.f.o.index, a: a.actionId, v: a.actionArgument }) }) }
            l.push({ g: "pin", d: fijo ? "Quitar de Diario" : "Poner en Diario", f: () => { if (h.fijo) h.diario.removeFavorite(r.f.fid); else h.diario.addFavorite(r.f.fid) } })
            l.push({ g: "barra", d: "Fijar en la barra", f: () => h.orden("poner", "barra", r.idApp) }, { g: "pantalla", d: "Añadir a la pantalla de inicio", f: () => h.orden("poner", "inicio", r.idApp) }, { g: "papelera", d: "Desinstalar", f: () => h.programa(["onda-ajustes", "apps"]) })
        } else if (ruta(r)) { const p = ruta(r); l.push({ g: "carpeta", d: "Abrir su carpeta", f: () => h.programa(["onda-archivos", p.replace(/\/[^\/]*$/, "") || "/"]) }) }
        return l
    }
    Rectangle { id: lado; visible: !h.angosta; anchors { top: lista.top; bottom: parent.bottom; bottomMargin: 8; right: parent.right; left: lista.right; leftMargin: 14 } radius: 22; color: "#1cffffff"; border.width: 1; border.color: "#33ffffff"
        Column { visible: h.hay; width: parent.width - 40; x: 20; y: Math.max(18, Math.min(34, (parent.height - implicitHeight) / 2)); spacing: 0
            Kirigami.Icon { id: grande; width: lado.height < 400 ? 60 : 84; height: width; anchors.horizontalCenter: parent.horizontalCenter; source: h.hay ? h.ve.f.icono : ""; animated: false; roundToIconSize: false }
            Item { width: 1; height: 12 }
            Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; text: h.hay ? h.ve.f.nombre : ""; font.pixelSize: 20; font.weight: Font.DemiBold; wrapMode: Text.Wrap; maximumLineCount: 2 }
            Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; text: h.hay ? h.dice(h.ve) : ""; font.pixelSize: 14; opacity: 0.88; elide: Text.ElideMiddle }
            Item { width: 1; height: 16 } Rectangle { width: parent.width; height: 1; color: "#33ffffff" } Item { width: 1; height: 8 }
            Repeater { model: h.acciones
                Rectangle { id: ac; required property var modelData; width: lado.width - 40; height: lado.height < 400 ? 34 : 40; radius: 12; color: am.containsMouse ? "#33ffffff" : "#00ffffff"; Accessible.role: Accessible.Button; Accessible.name: modelData.d; Accessible.onPressAction: modelData.f()
                    Glifo { x: 11; nombre: ac.modelData.g; tam: 18; anchors.verticalCenter: parent.verticalCenter } Letra { x: 42; width: parent.width - 52; anchors.verticalCenter: parent.verticalCenter; text: ac.modelData.d; font.pixelSize: 14 } MouseArea { id: am; anchors.fill: parent; hoverEnabled: true; onClicked: ac.modelData.f() } } } }
        Column { visible: !h.hay; anchors.centerIn: parent; width: parent.width - 50; spacing: 12
            Glifo { nombre: "lupa"; tam: 46; anchors.horizontalCenter: parent.horizontalCenter }
            Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap; maximumLineCount: 3; font.pixelSize: 16; font.weight: Font.DemiBold; text: h.cual === "web" ? "Buscar «" + h.texto + "» en internet" : "No encontré nada con «" + h.texto + "»" }
            Rectangle { width: bt.implicitWidth + 40; height: 42; radius: 21; color: bm.containsMouse ? "#f0634c" : "#e2503a"; border.width: 1; border.color: "#80ffffff"; anchors.horizontalCenter: parent.horizontalCenter; Accessible.role: Accessible.Button; Accessible.name: bt.text; Accessible.onPressAction: h.web()
                Letra { id: bt; anchors.centerIn: parent; text: "Buscar en internet"; color: "white"; font.pixelSize: 14; font.weight: Font.DemiBold } MouseArea { id: bm; anchors.fill: parent; hoverEnabled: true; onClicked: h.web() } } } }
    Letra { anchors.centerIn: lista; visible: h.angosta && lista.count === 0; text: "No encontré nada"; font.pixelSize: 15 }
}
