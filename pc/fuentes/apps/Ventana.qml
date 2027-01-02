import QtQuick
import QtQuick.Window
import QtQuick.Layouts

Window {
    id: ventana
    function colorPuesto() { const p = String(sis.lee("kdeglobals", "Colors:Window", "DecorationFocus", "226,80,58")).split(","); return Qt.rgba(p[0] / 255, p[1] / 255, p[2] / 255, 1) }
    function leeColor() { acento = colorPuesto() }
    property color acento: colorPuesto()
    // Sin el efecto de KWin no hay desenfoque: el fondo pasa a ser solido para que se lea.
    property bool vidrio: String(sis.lee("kwinrc", "Plugins", "forceblurEnabled", true)) === "true"
    // Cuanto se ve a traves de la ventana: 50 es lo de fabrica (transparencia.py hace lo mismo con la barra y los demas programas).
    property real transp: Number(sis.lee("ondarc", "Vidrio", "transparencia", 50))
    function tenue(c) { const a = c.a, n = transp, min = c.hslLightness > 0.5 ? 0.72 : 0.3; /* en claro el texto es oscuro: con menos fondo no se lee */ return Qt.rgba(c.r, c.g, c.b, n <= 50 ? 0.97 + (a - 0.97) * n / 50 : a + (a * min - a) * (n - 50) / 50) }
    property real curva: Number(sis.lee("kwinrc", "Round-Corners", "Size", 24))   // las mismas esquinas que las demas ventanas
    function ponVidrio(si) { vidrio = si; sis.abre(["/usr/lib/onda/vidrio.sh", si ? "si" : "no"]) }
    property bool tapa: false                    // algo ocupa toda la ventana: lo de abajo se va
    property string inicio: ""                   // a donde lleva «Volver»; ahi no se muestra
    property string pagina: inicio
    property string venia: ""; property var historia: []     // por donde se paso, para «Volver»
    onPaginaChanged: { menu.cierra(); enlazar.cierra(); if (!volviendo && venia !== pagina) historia = historia.concat([venia]).slice(-30); volviendo = false; venia = pagina; const s = secciones.find(x => x.id === pagina); if (s && s.mod) partes.usa(s.mod) }
    property bool volviendo: false
    function vuelve() { const a = historia.length ? historia[historia.length - 1] : actual && actual.en || inicio; historia = historia.slice(0, -1); if (a === pagina) return; volviendo = true; pagina = a }
    // «pagina» o «pagina:dato». Si esa pagina es de otra ventana de Onda, abre aquella.
    readonly property var deBienvenida: ["b-inicio", "b-juegos", "b-corre", "b-apps", "b-vienes", "b-programar"]
    function irA(p) { const i = p.indexOf(":"), dato = i < 0 ? "" : p.slice(i + 1); let id = i < 0 ? p : p.slice(0, i)
        if (id && !secciones.some(s => s.id === id)) { const corta = id.replace(/^[a-z]-/, ""), larga = ["k-", "d-", "z-", "b-", "n-"].map(x => x + id).find(x => secciones.some(s => s.id === x)); if (secciones.some(s => s.id === corta)) id = corta; else if (larga) id = larga; else { if (/^[a-z]-/.test(id)) sis.abre([deBienvenida.indexOf(id) >= 0 ? "onda-bienvenida" : "onda-ajustes", p]); return false } }
        pagina = id; if (dato) { const s = secciones.find(x => x.id === id); if (s && s.mod) partes.dale(s.mod, dato) } return true }
    property var secciones: []
    property string nombre: "Ajustes"; property string alLado: nombre
    property string prefijo: "P"                 // los archivos de pagina se llaman prefijo + Pagina.qml
    property string buscador: "Buscar un ajuste" // vacio: sin buscador
    property Component pieLado: null
    property Component topeLado: null            // arriba de la barra lateral, siempre a la vista (quien eres, en Ajustes)
    property Component cabeza: null              // en vez del titulo (pestanas, por ejemplo)
    property string hojaFija: ""                 // la app maneja sola lo del centro
    property var acepta: null                    // (seccion) => si se puede soltar algo encima
    function vaA(id) { pagina = id }
    function suelta(id, d) { }
    property bool lado: true                     // sin barra lateral, para apps de una sola pagina
    property real altoFila: 39
    readonly property bool angosta: width < 860   // en media pantalla o menos, la barra lateral queda en iconos
    readonly property var actual: secciones.find(s => s.id === pagina)
    function despliega(quien, opciones, elegida, listo) { menu.abre(quien, opciones, elegida, listo) }
    function menuea(quien, x, y, l, cb) { menu.abreEn(quien, x, y, l, cb) }
    function enlaza(clase) { enlazar.abre(clase) }
    // Con «Reducir movimiento» nada da vueltas ni salta.
    property bool quieto: Number(sis.lee("kdeglobals", "KDE", "AnimationDurationFactor", 1)) === 0
    function plano(t) { return t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "") }

    property bool sola: false      // la que otra app abrio para preguntar algo: solo se cierra
    title: nombre; visible: true; color: "transparent"; flags: Qt.Window | Qt.FramelessWindowHint
    width: Math.min(1220, Screen.desktopAvailableWidth - 60); height: Math.min(672, Screen.desktopAvailableHeight - 90); minimumWidth: 580; minimumHeight: 340
    Component.onCompleted: { if (paginaInicial && secciones.length) irA(paginaInicial); entrada.start(); sis.atentos() }
    Connections { target: sis; function onGusto() { transp = Number(sis.lee("ondarc", "Vidrio", "transparencia", 50)); vidrio = String(sis.lee("kwinrc", "Plugins", "forceblurEnabled", true)) === "true"; curva = Number(sis.lee("kwinrc", "Round-Corners", "Size", 24)); leeColor() } }
    Connections { target: puerta; function onPide(p) { if (p && ventana.secciones.length) ventana.irA(p); ventana.raise(); ventana.requestActivate() } }

    Rectangle {
        id: marco
        anchors.fill: parent; radius: ventana.visibility === Window.Maximized ? 0 : ventana.curva; color: ventana.tapa ? (ventana.vidrio ? ventana.tenue(Qt.color("#a61c0f28")) : "#ff1c0f28") : ventana.vidrio ? ventana.tenue(Qt.color("#8f2c1038")) : "#ff2a1634"; Behavior on color { ColorAnimation { duration: 220 } } border.width: 1; border.color: "#59ffffff"; clip: true
        ParallelAnimation { id: entrada; NumberAnimation { target: marco; property: "opacity"; from: 0; to: 1; duration: 180 } NumberAnimation { target: cuerpo; property: "scale"; from: 0.975; to: 1; duration: 320; easing.type: Easing.OutCubic } }
        // Mover la ventana desde cualquier zona libre; doble clic la agranda.
        DragHandler { target: null; onActiveChanged: if (active) ventana.startSystemMove() }
        TapHandler { gesturePolicy: TapHandler.ReleaseWithinBounds; onDoubleTapped: if (point.position.y < 64) botones.agranda() }

        RowLayout {
            id: cuerpo; anchors.fill: parent; spacing: 0; opacity: ventana.tapa ? 0 : 1; visible: opacity > 0; Behavior on opacity { NumberAnimation { duration: 170 } }
            Rectangle { visible: ventana.lado // barra lateral
                Layout.preferredWidth: ventana.angosta ? 62 : 262; Behavior on Layout.preferredWidth { NumberAnimation { duration: 200; easing.type: Easing.OutCubic } } Layout.fillHeight: true; Layout.margins: 8; radius: 18; color: "#1fffffff"; border.width: 1; border.color: "#40ffffff"
                Letra { id: rotulo; visible: ventana.buscador === "" && !ventana.angosta; x: 19; y: 15; text: ventana.alLado; font.pixelSize: 19; font.weight: Font.DemiBold }
                Loader { id: tope; x: 8; y: active ? 8 : 0; width: parent.width - 16; height: item ? item.implicitHeight : 0; active: !!ventana.topeLado; sourceComponent: ventana.topeLado }
                Rectangle { id: caja; visible: ventana.buscador !== "" && !ventana.angosta; x: 10; y: 10 + (tope.active ? tope.height + 2 : 0); width: parent.width - 20; height: 38; radius: 19; color: "#24ffffff"; border.width: 1; border.color: busca.activeFocus ? "#b0ffffff" : "#40ffffff"; Behavior on border.color { ColorAnimation { duration: 140 } }
                    Glifo { x: 13; nombre: "lupa"; tam: 18; anchors.verticalCenter: parent.verticalCenter }
                    TextInput { id: busca; anchors { fill: parent; leftMargin: 41; rightMargin: 14 } verticalAlignment: TextInput.AlignVCenter; color: "#fff"; font.family: "Onest"; font.pixelSize: 14; clip: true; selectionColor: ventana.acento
                        Accessible.name: ventana.buscador
                        onAccepted: { const s = lista.model[0]; if (s) { ventana.pagina = s.id; text = "" } } Keys.onEscapePressed: { text = ""; focus = false } }
                    Letra { visible: !busca.text; x: 41; anchors.verticalCenter: parent.verticalCenter; text: ventana.buscador; font.pixelSize: 14; opacity: 0.94 } }
                Component { id: renglon
                    Rectangle { id: fila
                        required property var modelData; readonly property bool esta: ventana.pagina === modelData.id; readonly property bool hija: !!modelData.en && !lista.palabras.length
                        readonly property int mete: hija && !ventana.angosta ? 15 : 0
                        width: lista.width; height: ventana.altoFila; radius: 12; color: esta ? "#59ffffff" : z.containsMouse ? "#1fffffff" : "transparent"; border.width: esta ? 1 : 0; border.color: "#73ffffff"
                        Behavior on color { ColorAnimation { duration: 150 } }
                        Accessible.role: Accessible.PageTab; Accessible.name: modelData.dice; Accessible.selected: esta; Accessible.onPressAction: ventana.vaA(modelData.id)
                        activeFocusOnTab: true; Keys.onReturnPressed: ventana.vaA(modelData.id); Keys.onSpacePressed: ventana.vaA(modelData.id)
                        Rectangle { anchors.fill: parent; radius: 12; color: "transparent"; border.width: 2; border.color: "#c0ffffff"; visible: fila.activeFocus || cae.containsDrag }
                        Loseta { x: Math.min(9, (parent.width - width) / 2) + fila.mete; lado: fila.hija ? 23 : 27; glifo: fila.modelData.glifo; tono: fila.modelData.tono; anchors.verticalCenter: parent.verticalCenter; scale: z.pressed ? 0.88 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.3 } } }
                        Letra { visible: !ventana.angosta; x: 47 + fila.mete; width: parent.width - 56 - fila.mete; text: fila.modelData.dice; font.pixelSize: fila.hija ? 14 : 15; anchors.verticalCenter: parent.verticalCenter }
                        MouseArea { id: z; anchors.fill: parent; hoverEnabled: true; acceptedButtons: Qt.LeftButton | Qt.MiddleButton; onClicked: m => ventana.vaA(fila.modelData.id, m.button === Qt.MiddleButton) }
                        Glifo { visible: !!fila.modelData.expulsa && !ventana.angosta; nombre: "expulsar"; tam: 16; anchors { right: parent.right; rightMargin: 12; verticalCenter: parent.verticalCenter } MouseArea { anchors.fill: parent; anchors.margins: -8; onClicked: fila.modelData.expulsa() } }
                        DropArea { id: cae; anchors.fill: parent; enabled: !!ventana.acepta && ventana.acepta(fila.modelData.id); onDropped: d => ventana.suelta(fila.modelData.id, d) } } }
                // Las fijas no se van al bajar por la lista: desde cualquier pagina se vuelve con un toque
                ListView { id: fijas; interactive: false; anchors { left: parent.left; right: parent.right; top: ventana.angosta ? (tope.active ? tope.bottom : parent.top) : caja.bottom; leftMargin: 10; rightMargin: 10; topMargin: count ? 8 : 0 } height: count * ventana.altoFila; model: lista.palabras.length ? [] : ventana.secciones.filter(s => s.fija); delegate: renglon }
                ListView { id: lista; anchors { left: parent.left; right: parent.right; top: fijas.bottom; bottom: parent.bottom; margins: 10; topMargin: fijas.count ? 4 : 8 } clip: true; boundsBehavior: Flickable.StopAtBounds
                    readonly property var palabras: ventana.plano(busca.text).split(" ").filter(x => x)
                    // Las que viven dentro de otra (en) salen al buscar, y debajo de la suya cuando se esta ahi.
                    readonly property var rama: { const r = []; let s = ventana.actual; while (s) { r.push(s.id); s = s.en ? ventana.secciones.find(x => x.id === s.en) : null } return r }
                    model: ventana.secciones.filter(s => (palabras.length || !s.fija) && (palabras.length || !s.en || rama.indexOf(s.en) >= 0) && palabras.every(p => ventana.plano(s.dice + " " + s.sub + " " + s.busca).indexOf(p) >= 0))
                    onModelChanged: Qt.callLater(muestra); function muestra() { if (palabras.length) return; const i = model.findIndex(s => s.id === ventana.pagina); if (i < 0) return; let f = i; while (f + 1 < model.length && model[f + 1].en === ventana.pagina) f++; positionViewAtIndex(f, ListView.Contain); positionViewAtIndex(i, ListView.Contain) }
                    delegate: renglon }
                Loader { visible: !ventana.angosta; sourceComponent: ventana.pieLado; anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 10 } }
                Letra { visible: lista.count === 0; anchors.centerIn: parent; text: "No encontré nada con eso"; opacity: 0.94 }
            }
            ColumnLayout {
                Layout.fillWidth: true; Layout.fillHeight: true; Layout.leftMargin: ventana.lado ? 16 : 24; Layout.rightMargin: ventana.lado ? 18 : 24; Layout.topMargin: 14; spacing: 14
                RowLayout { Layout.fillWidth: true; Layout.preferredHeight: 36; spacing: 10
                    Botoncito { visible: !ventana.cabeza && ventana.pagina !== ventana.inicio; glifo: "atras"; dice: "Volver"; onToque: ventana.vuelve() }
                    Loader { visible: !!ventana.cabeza; Layout.fillWidth: true; Layout.preferredHeight: 36; sourceComponent: ventana.cabeza }
                    Letra { visible: !ventana.cabeza; Layout.fillWidth: true; text: ventana.actual ? ventana.actual.dice : ventana.nombre; font.pixelSize: 26; font.weight: Font.DemiBold }
                    Item { Layout.preferredWidth: botones.width - (ventana.lado ? 18 : 24) } }   // el lugar de los botones de la ventana
                Item { Layout.fillWidth: true; Layout.fillHeight: true
                    Loader { id: hoja; anchors.fill: parent; readonly property bool deParte: !!ventana.actual && !!ventana.actual.mod
                        source: ventana.hojaFija ? ventana.hojaFija : deParte ? "" : ventana.pagina === "" ? ventana.prefijo + "Inicio.qml" : ventana.prefijo + ventana.pagina.charAt(0).toUpperCase() + ventana.pagina.slice(1) + ".qml"
                        onLoaded: cambioHoja.restart()
                        transform: Translate { id: corre }
                        ParallelAnimation { id: cambioHoja; NumberAnimation { target: hoja; property: "opacity"; from: 0; to: 1; duration: 200 } NumberAnimation { target: corre; property: "y"; from: 16; to: 0; duration: 280; easing.type: Easing.OutCubic } } }
                    // Las partes con estado propio se quedan cargadas despues del primer uso.
                    Repeater { id: partes; model: ListModel { id: usadas }
                        property var guardado: ({})
                        function usa(c) { for (let i = 0; i < usadas.count; i++) if (usadas.get(i).clase === c) return; usadas.append({ clase: c }) }
                        function dale(c, dato) { for (let i = 0; i < count; i++) { const l = itemAt(i); if (l && l.clase === c && l.item) { l.item.pedido(dato); return } } guardado[c] = dato }
                        Loader { id: pa; required property string clase; readonly property bool es: !!ventana.actual && ventana.actual.mod === clase; anchors.fill: parent; visible: es; source: "Mod" + clase + ".qml"
                            onLoaded: { item.hoja = Qt.binding(() => pa.es ? ventana.actual.id.slice(2) : ""); if (partes.guardado[clase]) { item.pedido(partes.guardado[clase]); delete partes.guardado[clase] } } } } }
            }
        }
        Mandos { id: botones; de: ventana; sola: ventana.sola; anchors { top: parent.top; right: parent.right; margins: 1 }
            onAgranda: if (ventana.visibility === Window.Maximized) ventana.showNormal(); else ventana.showMaximized() }
        Enlazar { id: enlazar; detras: cuerpo }
        Menu { id: menu; detras: cuerpo }
    }
    // Bordes para cambiar el tamaño, ya que la ventana no lleva marco.
    Repeater { model: [[Qt.LeftEdge, 0, 1], [Qt.RightEdge, 2, 1], [Qt.TopEdge, 1, 0], [Qt.BottomEdge, 1, 2], [Qt.BottomEdge | Qt.RightEdge, 2, 2], [Qt.BottomEdge | Qt.LeftEdge, 0, 2], [Qt.TopEdge | Qt.LeftEdge, 0, 0], [Qt.TopEdge | Qt.RightEdge, 2, 0]]
        MouseArea { required property var modelData; readonly property int g: modelData[1] !== 1 && modelData[2] !== 1 ? 14 : 5
            x: modelData[1] === 0 ? 0 : modelData[1] === 2 ? ventana.width - g : 14; y: modelData[2] === 0 ? 0 : modelData[2] === 2 ? ventana.height - g : 14
            width: modelData[1] === 1 ? ventana.width - 28 : g; height: modelData[2] === 1 ? ventana.height - 28 : g
            cursorShape: modelData[2] === 1 ? Qt.SizeHorCursor : modelData[1] === 1 ? Qt.SizeVerCursor : modelData[1] === modelData[2] ? Qt.SizeFDiagCursor : Qt.SizeBDiagCursor
            onPressed: ventana.startSystemResize(modelData[0]) } }
    property bool pestanas: false      // con pestañas, Ctrl + W cierra la pestaña
    Shortcut { sequences: ventana.pestanas ? [StandardKey.Quit] : [StandardKey.Close, StandardKey.Quit]; onActivated: ventana.close() }
    Shortcut { enabled: ventana.buscador !== ""; sequence: StandardKey.Find; onActivated: busca.forceActiveFocus() }
}
