import QtQuick
import QtCore
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasma5support as P5
import org.kde.plasma.plasmoid

FocusScope {
    id: caja
    property var categorias: []; property var runner; property var diario; property int cual: 0
    readonly property bool buscando: campo.text.trim() !== ""
    readonly property var modelo: buscando ? (runner.count > 0 ? runner.modelForRow(0) : null) : (categorias[cual] ? categorias[cual].modelo : null)
    signal cierra()
    // Abierto desde la caja Buscar de la barra: se escribe alli mismo, y arriba no va nada
    property bool soloBusca: false; readonly property alias escrito: campo.text; property int marcaB: -1
    readonly property var ajuste: Plasmoid.configuration
    readonly property bool enLista: ajuste.forma === "lista"; readonly property bool enDiario: !buscando && cual === 0
    property bool editando: false; property var recientes; property var usadas
    function edita(si) { if (si) { campo.text = ""; cual = 0; menu.visible = false; grande = false } editando = si; if (!si) { carpeta.cierra(); campo.forceActiveFocus() } }
    readonly property Item vista: enDiario ? fijas : reja
    readonly property real justo: 26 + 50 + 18 + 38 + 20 + fijas.contentHeight + 10 + (abajo.implicitHeight > 0 ? abajo.implicitHeight + 24 : 12)
    readonly property int cuantos: enDiario ? fijas.cuantas : reja.count
    // A pantalla completa, como el cajon de un celular: todas las apps, con aire a los lados.
    property bool grande: false; readonly property real orilla: grande ? Math.max(40, Math.round(width * 0.09)) : 26
    readonly property int tamano: grande ? Math.round(ajuste.icono * 1.15) : ajuste.icono
    readonly property int cols: enLista ? 1 : grande ? Math.max(ajuste.columnas, Math.floor((width - orilla * 2) / (tamano + 62))) : ajuste.columnas
    function agranda(si) { grande = si; if (si && cual === 0 && !buscando && categorias.length > 1) cual = 1; marca = 0; reja.positionViewAtBeginning(); campo.forceActiveFocus(); crece.restart() }
    NumberAnimation { id: crece; target: caja; property: "scale"; from: caja.grande ? 0.94 : 1.03; to: 1; duration: Kirigami.Units.longDuration * 1.3; easing.type: Easing.OutCubic }
    readonly property bool conCelu: !grande && ajuste.celular && !enLista && !editando && !buscando && !soloBusca
    property int marca: 0; onMarcaChanged: { reja.currentIndex = marca; if (enDiario && marca >= 0) { const y = Math.floor(marca / fijas.columnas) * fijas.celdaH; if (y < fijas.contentY) fijas.contentY = y; else if (y + fijas.celdaH > fijas.contentY + fijas.height) fijas.contentY = y + fijas.celdaH - fijas.height } }
    property string llevando: ""
    function suelta() { if (llevando) orden.connectSource("python3 -I /usr/lib/onda/anclar.py poner inicio '" + llevando.replace(/[^\w.+-]/g, "") + "'") }
    signal aparta(bool si)       // mientras se arrastra, el cajon deja ver el escritorio
    P5.DataSource { id: orden; engine: "executable"; onNewData: s => disconnectSource(s) }

    function entra() { campo.text = ""; cual = 0; marca = 0; marcaB = -1; editando = false; grande = false; tecleo = false; carpeta.cierra(); menu.visible = false; apagado.visible = false; reja.positionViewAtBeginning(); fijas.contentY = 0; fijas.movio = false; fijas.quieto = 0; campo.forceActiveFocus(); llega.restart() }
    property bool tecleo: false          // la marca se ve desde que se usan las flechas
    function lanza(que) { orden.connectSource(que.map(x => "'" + String(x).replace(/'/g, "'\\''") + "'").join(" ")); cierra() }
    function enWeb() { lanza(["xdg-open", "https://www.google.com/search?q=" + encodeURIComponent(campo.text.trim())]) }
    function abre(i) { if (buscando) { if (modelo && i >= 0) { modelo.trigger(i, "", null); cierra() } return } if (enDiario) return fijas.abre(i); if (modelo && i >= 0 && i < reja.count) { modelo.trigger(i, "", null); cierra() } }
    ParallelAnimation { id: llega
        NumberAnimation { target: caja; property: "opacity"; from: 0; to: 1; duration: 170 }
        NumberAnimation { target: caja; property: "scale"; from: 0.94; to: 1; duration: 260; easing.type: Easing.OutBack; easing.overshoot: 1.1 } }

    RowLayout {
        id: arriba; opacity: caja.soloBusca ? 0 : carpeta.abierta ? 0.32 : 1; Behavior on opacity { NumberAnimation { duration: 160 } } anchors { left: parent.left; right: lado.left; top: parent.top; margins: 26; leftMargin: caja.orilla; rightMargin: caja.editando ? 22 : caja.orilla; topMargin: caja.soloBusca ? 8 : caja.grande ? 40 : 26 } height: caja.soloBusca ? 0 : 50; spacing: 12; clip: caja.soloBusca
        Rectangle { Layout.fillWidth: true; Layout.fillHeight: true; radius: 25; color: campo.activeFocus ? "#30ffffff" : "#22ffffff"; border.width: 1; border.color: "#70ffffff"
            Glifo { id: lupa; nombre: "lupa"; tam: 21; x: 18; anchors.verticalCenter: parent.verticalCenter }
            TextInput {
                id: campo; focus: true; anchors { left: lupa.right; leftMargin: 14; right: parent.right; rightMargin: 20; verticalCenter: parent.verticalCenter }
                color: "#ffffff"; font.family: "Onest"; font.pixelSize: 15; clip: true; selectByMouse: true; selectionColor: "#d9432f"
                Accessible.role: Accessible.EditableText; Accessible.name: "Buscar"
                onTextChanged: { caja.runner.query = text; caja.marca = 0; caja.marcaB = -1; if (text !== "" && caja.editando) caja.edita(false) }
                Keys.onPressed: e => {
                    const n = caja.enDiario ? fijas.columnas : reja.columnas, i = caja.marca, t = caja.cuantos - 1
                    if (carpeta.abierta) { if (e.key === Qt.Key_Escape) { carpeta.cierra(); e.accepted = true } return }
                    if (apagado.visible) { apagado.tecla(e); return }
                    if (caja.buscando && e.key !== Qt.Key_Escape) {
                        if (e.key === Qt.Key_Down) hallados.mueve(1); else if (e.key === Qt.Key_Up) hallados.mueve(-1); else if (e.key === Qt.Key_Return || e.key === Qt.Key_Enter) hallados.entrar(); else if (e.key === Qt.Key_Tab) hallados.pasa(1); else if (e.key === Qt.Key_Backtab) hallados.pasa(-1); else return
                        e.accepted = true; return
                    }
                    if (caja.soloBusca) { if (e.key === Qt.Key_Escape) { if (text !== "") text = ""; else caja.cierra() } else if (e.key === Qt.Key_Down || e.key === Qt.Key_Tab) caja.marcaB = Math.min(sugiere.cuantos - 1, caja.marcaB + 1); else if (e.key === Qt.Key_Up || e.key === Qt.Key_Backtab) caja.marcaB = Math.max(0, caja.marcaB - 1); else if (e.key === Qt.Key_Return || e.key === Qt.Key_Enter) sugiere.abre(caja.marcaB); else return; e.accepted = true; return }
                    if (e.key === Qt.Key_Escape) { if (caja.editando) caja.edita(false); else if (text !== "") text = ""; else if (caja.grande) caja.agranda(false); else caja.cierra() }
                    else if (e.key === Qt.Key_Return || e.key === Qt.Key_Enter) caja.abre(i)
                    else if (e.key === Qt.Key_Down) { if (caja.enDiario && !caja.tecleo) caja.tecleo = true; else caja.marca = Math.min(t, i + n) }
                    else if (e.key === Qt.Key_Up) caja.marca = Math.max(0, i - n)
                    else if (e.key === Qt.Key_Right && cursorPosition === text.length) { caja.tecleo = true; caja.marca = Math.min(t, i + 1) }
                    else if (e.key === Qt.Key_Left && text === "") caja.marca = Math.max(0, i - 1)
                    else if (e.key === Qt.Key_Tab && caja.categorias.length) caja.cual = (caja.cual + 1) % caja.categorias.length
                    else return
                    e.accepted = true
                }
                Letra { visible: campo.text === ""; text: "Buscar apps, archivos o en la web"; font.pixelSize: 15; color: "#f0e4f0" }
            } }
        Redondo { visible: !caja.editando && !caja.enLista && !caja.buscando && !caja.grande; glifo: "celular"; dice: caja.ajuste.celular ? "Ocultar el celular" : "Mostrar el celular"; opacity: caja.ajuste.celular ? 1 : 0.7; implicitWidth: 50; implicitHeight: 50; radius: 25; onToque: caja.ajuste.celular = !caja.ajuste.celular }
        Redondo { visible: !caja.editando && !caja.enLista; glifo: caja.grande ? "copiar" : "maxi"; dice: caja.grande ? "Volver al tamaño normal" : "Ver a pantalla completa"; implicitWidth: 50; implicitHeight: 50; radius: 25; onToque: caja.agranda(!caja.grande) }
        Redondo { visible: !caja.editando; glifo: "pincel"; dice: "Cambiar el inicio a tu gusto"; implicitWidth: 50; implicitHeight: 50; radius: 25; onToque: caja.edita(true) }
        Rectangle { id: listo; visible: caja.editando; implicitWidth: 92; implicitHeight: 50; radius: 25; color: lm.containsMouse ? "#f0634c" : "#e2503a"; border.width: 1; border.color: "#80ffffff"; scale: lm.pressed ? 0.94 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } }
            Accessible.role: Accessible.Button; Accessible.name: "Listo"; Accessible.onPressAction: caja.edita(false)
            Letra { anchors.centerIn: parent; text: "Listo"; font.weight: Font.DemiBold; font.pixelSize: 15 } MouseArea { id: lm; anchors.fill: parent; hoverEnabled: true; onClicked: caja.edita(false) } }
        Redondo { id: bApaga; visible: !caja.editando; glifo: "apagar"; dice: "Apagar o reiniciar"; implicitWidth: 50; implicitHeight: 50; radius: 25; onToque: apagado.sale() }
    }
    ListView {
        id: fichas; opacity: carpeta.abierta ? 0.32 : 1; Behavior on opacity { NumberAnimation { duration: 160 } } anchors { left: arriba.left; right: arriba.right; top: arriba.bottom; topMargin: 18 } height: caja.buscando || caja.editando || caja.soloBusca ? 0 : 38; visible: height > 0; clip: true
        orientation: ListView.Horizontal; spacing: 9; model: caja.categorias
        delegate: Rectangle { id: f; required property int index; required property var modelData
            height: 38; width: ft.implicitWidth + 32; radius: 14; color: caja.cual === index ? "#66ffffff" : fm.containsMouse ? "#30ffffff" : "#1cffffff"; border.width: 1; border.color: caja.cual === index ? "#8cffffff" : "#40ffffff"
            Behavior on color { ColorAnimation { duration: 140 } }
            Letra { id: ft; anchors.centerIn: parent; text: f.modelData.nombre; font.pixelSize: 14; font.weight: caja.cual === f.index ? Font.DemiBold : Font.Medium }
            MouseArea { id: fm; anchors.fill: parent; hoverEnabled: true; onClicked: { caja.cual = f.index; caja.marca = 0; reja.positionViewAtBeginning(); campo.forceActiveFocus() } } }
    }
    Fijadas { id: fijas; opacity: carpeta.abierta ? 0.32 : 1; Behavior on opacity { NumberAnimation { duration: 160 } } parent: caja; visible: caja.enDiario && !caja.soloBusca; diario: caja.diario; editando: caja.editando; enLista: caja.enLista; columnas: caja.cols; tam: caja.tamano
        elegida: caja.tecleo && !caja.editando ? caja.marca : -1
        anchors { left: arriba.left; right: arriba.right; top: fichas.bottom; topMargin: 20; bottom: abajo.top; bottomMargin: 10 }
        onAbrio: caja.cierra(); onPideMenu: (q, p) => menu.sale(q, p); onAbreCarpeta: i => carpeta.muestra(i)
        onLleva: (q, si) => { if (si) { caja.llevando = q; caja.aparta(true) } else { caja.llevando = ""; caja.aparta(false); caja.cierra() } } }
    // Lo ultimo que abriste y lo que mas usas. Sale de la libreta de actividad de Plasma, que no sale de la PC.
    Column { id: abajo; opacity: carpeta.abierta ? 0.32 : 1; Behavior on opacity { NumberAnimation { duration: 160 } } anchors { left: arriba.left; right: arriba.right; bottom: parent.bottom; bottomMargin: height > 0 ? 24 : 12 } spacing: 14; visible: caja.enDiario && !caja.soloBusca
        component Tira: Column { id: ti; property string titulo; property var de; property bool quiere; readonly property int caben: caja.enLista ? 2 : Math.max(2, Math.floor(abajo.width / 245)); visible: quiere && tr.count > 0; width: abajo.width; spacing: 10
            Letra { text: ti.titulo; font.pixelSize: 15; font.weight: Font.DemiBold }
            Grid { columns: caja.enLista ? 1 : ti.caben; spacing: 10; width: parent.width
                Repeater { id: tr; model: ti.quiere ? ti.de : null
                    Rectangle { id: q; required property int index; required property var model; visible: index < ti.caben; width: caja.enLista ? abajo.width : (abajo.width - 10 * (ti.caben - 1)) / ti.caben; height: 48; radius: 16; color: qm.containsMouse ? "#38ffffff" : "#1cffffff"; border.width: 1; border.color: "#33ffffff"; Behavior on color { ColorAnimation { duration: 120 } }
                        Accessible.role: Accessible.Button; Accessible.name: model.display || ""; Accessible.onPressAction: abre()
                        function abre() { ti.de.trigger(index, "", null); caja.cierra() }
                        Kirigami.Icon { x: 11; width: 30; height: 30; anchors.verticalCenter: parent.verticalCenter; source: q.model.decoration; animated: false }
                        Letra { x: 52; width: parent.width - 64; anchors.verticalCenter: parent.verticalCenter; text: q.model.display || ""; font.pixelSize: 14; elide: Text.ElideMiddle }
                        MouseArea { id: qm; anchors.fill: parent; hoverEnabled: true; enabled: !caja.editando; onClicked: q.abre() } } } } }
        Tira { titulo: "Sugerencias"; de: caja.usadas; quiere: caja.ajuste.sugerencias }
        Tira { titulo: "Recientes"; de: caja.recientes; quiere: caja.ajuste.recientes } }
    Item { id: lado; opacity: carpeta.abierta ? 0.32 : 1; Behavior on opacity { NumberAnimation { duration: 160 } } anchors { right: parent.right; top: parent.top; bottom: parent.bottom } width: caja.editando ? 300 : caja.conCelu ? 244 : 0; clip: true; visible: width > 0; Behavior on width { NumberAnimation { duration: Kirigami.Units.longDuration; easing.type: Easing.OutCubic } }
        Rectangle { width: 1; height: parent.height - 52; y: 26; color: "#33ffffff" }
        TuInicio { visible: caja.editando; x: 24; y: 28; width: 250; height: parent.height - 40 }
        Celu { visible: caja.conCelu; x: 20; y: 28; width: 204; height: parent.height - 52; onPrograma: q => caja.lanza(q); onOculta: caja.ajuste.celular = false } }
    Busqueda { id: sugiere; visible: caja.soloBusca && !caja.buscando; usadas: caja.usadas; recientes: caja.recientes; diario: caja.diario; marca: caja.marcaB; anchors { left: arriba.left; right: arriba.right; top: arriba.bottom; topMargin: 18; bottom: parent.bottom; bottomMargin: 16 } onAbrio: caja.cierra(); onLanza: q => caja.lanza(q) }
    Hallados { id: hallados; visible: caja.buscando; angosta: caja.enLista; modelo: caja.buscando ? caja.modelo : null; texto: caja.buscando ? campo.text.trim() : ""; diario: caja.diario
        anchors { left: arriba.left; right: arriba.right; top: arriba.bottom; topMargin: 16; bottom: parent.bottom; bottomMargin: 16 }
        onAbre: i => caja.abre(i); onWeb: caja.enWeb(); onPrograma: q => caja.lanza(q); onHace: a => { caja.modelo.trigger(a.i, a.a, a.v); caja.cierra() }
        onOrden: (que, donde, id) => { orden.connectSource("python3 -I /usr/lib/onda/anclar.py " + que + " " + donde + " '" + id.replace(/[^\w.+-]/g, "") + "'"); caja.cierra() } }
    GridView {
        id: reja; visible: !caja.enDiario && !caja.buscando
        readonly property int columnas: Math.max(1, Math.floor(width / cellWidth))
        anchors { left: arriba.left; right: arriba.right; top: fichas.bottom; topMargin: 20; bottom: parent.bottom; bottomMargin: 12 }
        cellWidth: width / caja.cols; cellHeight: caja.enLista ? Math.max(48, tam * 0.7) : tam + 49; readonly property int tam: caja.tamano; clip: true; model: caja.buscando ? null : caja.modelo; boundsBehavior: Flickable.StopAtBounds
        delegate: Item {
            id: app
            required property int index; required property var model
            width: reja.cellWidth; height: reja.cellHeight
            Accessible.role: Accessible.Button; Accessible.name: model.display || ""; Accessible.onPressAction: caja.abre(index)
            Rectangle { anchors.fill: parent; anchors.margins: 3; radius: 20; color: "#ffffff"; opacity: am.containsMouse ? 0.15 : (caja.marca === app.index && (caja.buscando || caja.tecleo)) ? 0.2 : 0; Behavior on opacity { NumberAnimation { duration: 120 } } }
            Kirigami.Icon { id: ico; width: caja.enLista ? reja.tam * 0.5 : reja.tam; height: width; x: caja.enLista ? 14 : (parent.width - width) / 2; y: caja.enLista ? (parent.height - height) / 2 : 9; source: app.model.decoration; animated: false; scale: am.pressed ? 0.88 : am.containsMouse ? 1.05 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } } }
            Letra { x: caja.enLista ? ico.x + ico.width + 14 : 6; width: parent.width - x - 6; y: caja.enLista ? (parent.height - height) / 2 : ico.y + ico.height + 7; text: app.model.display || ""; horizontalAlignment: caja.enLista ? Text.AlignLeft : Text.AlignHCenter; font.pixelSize: caja.enLista ? 14 : 13 }
            readonly property string fid: model.favoriteId || ""
            readonly property string idApp: /\.desktop$/.test(fid) ? fid.replace(/^applications:/, "") : ""
            // Arrastrar a la pantalla de inicio o a la barra. Solo se ofrece enlazar, asi KDE no pregunta que hacer.
            Drag.active: am.drag.active && idApp !== ""; Drag.dragType: Drag.Automatic; Drag.supportedActions: Qt.LinkAction; Drag.proposedAction: Qt.LinkAction
            Drag.mimeData: ({ "text/uri-list": [app.model.url] }); Drag.hotSpot: Qt.point(35, 35)
            Drag.onActiveChanged: if (Drag.active) { caja.llevando = app.idApp; caja.aparta(true) }
            Drag.onDragFinished: { caja.llevando = ""; caja.aparta(false); caja.cierra() }
            MouseArea { id: am; anchors.fill: parent; hoverEnabled: true; acceptedButtons: Qt.LeftButton | Qt.RightButton
                drag.target: app.idApp !== "" ? fantasma : null; drag.threshold: 12; preventStealing: true
                onPressed: e => { if (e.button === Qt.LeftButton) ico.grabToImage(r => app.Drag.imageSource = r.url) }
                onClicked: e => { if (e.button === Qt.RightButton) { if (app.fid !== "") menu.sale(app, mapToItem(caja, e.x, e.y)) } else caja.abre(app.index) } }
            Item { id: fantasma }
        }
    }
    Rectangle { readonly property Item v: caja.vista; visible: !caja.buscando && v.contentHeight > v.height + 4; width: 4; radius: 2; color: "#70ffffff"; x: v.x + v.width + 9; y: v.y + v.visibleArea.yPosition * v.height; height: Math.max(30, v.visibleArea.heightRatio * v.height) }
    // Una carpeta abierta. Sale de donde esta el icono.
    MouseArea { visible: carpeta.abierta; anchors.fill: parent; z: 6; acceptedButtons: Qt.AllButtons; hoverEnabled: true; onPressed: carpeta.cierra(); onWheel: e => e.accepted = true }
    Rectangle { id: carpeta; property int fila: -1; property var ids: []; readonly property bool abierta: fila >= 0; readonly property int cols: caja.enLista ? 3 : Math.min(4, Math.max(2, ids.length)); readonly property real cel: Math.min(112, (caja.width - 90) / cols)
        z: 7; visible: opacity > 0; opacity: abierta ? 1 : 0; scale: abierta ? 1 : 0.7; width: cols * cel + 40; height: Math.min(caja.height - 60, 88 + Math.ceil(ids.length / cols) * 112); x: fijas.x + (fijas.width - width) / 2; y: (caja.height - height) / 2; radius: 28; color: "transparent"
        Behavior on opacity { NumberAnimation { duration: 140 } } Behavior on scale { NumberAnimation { duration: Kirigami.Units.longDuration * 1.2; easing.type: Easing.OutBack; easing.overshoot: 1.2 } }
        function muestra(i) { const o = fijas.carpeta(i); if (!o) return; ids = o.ids.split("\n"); nom.text = o.nombre; fila = i; if (caja.editando) { nom.forceActiveFocus(); nom.selectAll() } }
        function cierra() { if (fila >= 0) { fijas.renombra(fila, nom.text); fila = -1; campo.forceActiveFocus() } }
        Esmerilado { width: carpeta.width; height: carpeta.height; radio: 28; detras: fijas }
        MouseArea { anchors.fill: parent }
        TextInput { id: nom; anchors { top: parent.top; topMargin: 20; horizontalCenter: parent.horizontalCenter } width: parent.width - 50; horizontalAlignment: TextInput.AlignHCenter; color: "#fff"; font.family: "Onest"; font.pixelSize: 18; font.weight: Font.DemiBold; maximumLength: 24; selectByMouse: true; selectionColor: "#d9432f"; Accessible.role: Accessible.EditableText; Accessible.name: "Nombre de la carpeta"; Keys.onReturnPressed: carpeta.cierra(); Keys.onEscapePressed: carpeta.cierra() }
        Flickable { x: 20; y: 62; width: parent.width - 40; height: parent.height - 76; contentHeight: cg.height; clip: true; boundsBehavior: Flickable.StopAtBounds
            Grid { id: cg; columns: carpeta.cols
                Repeater { model: carpeta.ids
                    Item { id: ca; required property string modelData; readonly property var app: fijas.apps[modelData] || null; width: carpeta.cel; height: 112; Accessible.role: Accessible.Button; Accessible.name: app ? app.nombre : ""; Accessible.onPressAction: fijas.lanza(modelData)
                        Kirigami.Icon { width: 62; height: 62; y: 10; anchors.horizontalCenter: parent.horizontalCenter; source: ca.app ? ca.app.icono : ""; animated: false; scale: cm.pressed ? 0.88 : cm.containsMouse ? 1.05 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } } }
                        Letra { x: 4; width: parent.width - 8; y: 79; horizontalAlignment: Text.AlignHCenter; text: ca.app ? ca.app.nombre : ""; font.pixelSize: 13 }
                        MouseArea { id: cm; anchors.fill: parent; hoverEnabled: true; onClicked: if (!caja.editando) { carpeta.cierra(); fijas.lanza(ca.modelData) } }
                        Rectangle { visible: caja.editando; width: 24; height: 24; radius: 12; x: parent.width / 2 - 42; y: 3; color: "#f2f0ecf4"; border.width: 1; border.color: "#40000000"; Rectangle { anchors.centerIn: parent; width: 11; height: 2.4; radius: 1; color: "#3a1b4a" }
                            Accessible.role: Accessible.Button; Accessible.name: "Sacar de la carpeta"; Accessible.onPressAction: sm.clicked(null)
                            MouseArea { id: sm; anchors.fill: parent; anchors.margins: -5; onClicked: { const i = carpeta.fila; fijas.renombra(i, nom.text); if (fijas.saca(i, ca.modelData)) carpeta.ids = carpeta.ids.filter(x => x !== ca.modelData); else { carpeta.fila = -1; campo.forceActiveFocus() } } } } } } } } }
    DropArea { anchors.fill: parent; enabled: caja.llevando !== ""; z: 7; onDropped: e => { caja.suelta(); e.accept(Qt.LinkAction) } }
    // Clic derecho sobre una app.
    MouseArea { visible: menu.visible; anchors.fill: parent; z: 8; acceptedButtons: Qt.AllButtons; onPressed: menu.visible = false }
    Rectangle { id: menu; property var app: null; property bool deFijas: false; property bool diaria: false; visible: false; z: 9; width: 246; height: mc.implicitHeight + 14; radius: 18; color: "transparent"
        Esmerilado { width: menu.width; height: menu.height; radio: 18; detras: caja.vista }
        function sale(a, p) { app = a; deFijas = caja.enDiario; diaria = caja.diario.isFavorite(a.fid); x = Math.min(p.x, caja.width - width - 12); y = Math.min(p.y, caja.height - height - 12); visible = true; entraM.restart() }
        function ancla(que, donde) { orden.connectSource("python3 -I /usr/lib/onda/anclar.py " + que + " " + donde + " '" + app.idApp.replace(/[^\w.+-]/g, "") + "'"); visible = false; caja.cierra() }
        NumberAnimation { id: entraM; target: menu; property: "opacity"; from: 0; to: 1; duration: 130 }
        Column { id: mc; x: 7; y: 7; width: parent.width - 14
            Repeater { model: menu.app === null ? [] : [{ d: "Abrir", f: () => { menu.visible = false; caja.abre(menu.app.index) } }, { d: menu.diaria ? "Quitar de Diario" : "Poner en Diario", f: () => { if (menu.diaria) caja.diario.removeFavorite(menu.app.fid); else caja.diario.addFavorite(menu.app.fid); menu.visible = false } }]
                    .concat(menu.app.idApp !== "" ? [{ d: "Añadir a la pantalla de inicio", f: () => menu.ancla("poner", "inicio") }, { d: "Fijar en la barra", f: () => menu.ancla("poner", "barra") }, { d: "Quitar de la barra", f: () => menu.ancla("quitar", "barra") }] : []).concat(menu.deFijas ? [{ d: "Mover y hacer carpetas", f: () => caja.edita(true) }] : [])
                Rectangle { id: op; required property var modelData; width: mc.width; height: 38; radius: 12; color: oz.containsMouse ? "#38ffffff" : "transparent"; Accessible.role: Accessible.MenuItem; Accessible.name: modelData.d; Accessible.onPressAction: modelData.f()
                    Letra { x: 13; anchors.verticalCenter: parent.verticalCenter; text: op.modelData.d; font.pixelSize: 14 }
                    MouseArea { id: oz; anchors.fill: parent; hoverEnabled: true; onClicked: op.modelData.f() } } } } }
    // Apagar: sale pegado a su boton, al instante. Las apps con algo sin guardar igual preguntan antes de cerrarse.
    MouseArea { visible: apagado.visible; anchors.fill: parent; z: 10; acceptedButtons: Qt.AllButtons; onPressed: apagado.visible = false }
    Rectangle { id: apagado; property int cual: -1; visible: false; z: 11; width: 214; height: ac.implicitHeight + 14; radius: 18; color: "transparent"; transformOrigin: Item.TopRight
        x: arriba.x + arriba.width - width; y: arriba.y + arriba.height + 8
        readonly property var cosas: [{ g: "candado", d: "Bloquear", o: "loginctl lock-session" }, { g: "luna", d: "Suspender", o: "/usr/bin/python3 -I /usr/lib/onda/duerme.py ya" }, { g: "salir", d: "Cerrar sesión", o: "qdbus6 org.kde.Shutdown /Shutdown logout" }, { g: "reinicia", d: "Reiniciar", o: "qdbus6 org.kde.Shutdown /Shutdown logoutAndReboot" }, { g: "apagar", d: "Apagar", o: "qdbus6 org.kde.Shutdown /Shutdown logoutAndShutdown" }].concat(equipo.windows ? [{ g: "reinicia", d: "Reiniciar en Windows", o: "/usr/bin/python3 -I /usr/lib/onda/encendido.py windows" }] : [])
        Settings { id: equipo; location: "file:///run/onda/equipo.ini"; property bool windows: false }
        function sale() { cual = -1; visible = !visible; if (visible) entraA.restart(); campo.forceActiveFocus() }
        function haz(i) { if (i < 0) return; visible = false; caja.cierra(); orden.connectSource(cosas[i].o) }
        function tecla(e) { if (e.key === Qt.Key_Down) cual = (cual + 1) % cosas.length; else if (e.key === Qt.Key_Up) cual = (cual + cosas.length - (cual < 0 ? 0 : 1)) % cosas.length; else if (e.key === Qt.Key_Return || e.key === Qt.Key_Enter) haz(cual); else visible = false; e.accepted = true }
        Esmerilado { width: apagado.width; height: apagado.height; radio: 18; detras: caja.vista }
        ParallelAnimation { id: entraA; NumberAnimation { target: apagado; property: "opacity"; from: 0; to: 1; duration: 90 } NumberAnimation { target: apagado; property: "scale"; from: 0.92; to: 1; duration: 150; easing.type: Easing.OutCubic } }
        Column { id: ac; x: 7; y: 7; width: parent.width - 14
            Repeater { model: apagado.cosas
                Rectangle { id: ap; required property int index; required property var modelData; width: ac.width; height: 42; radius: 12; color: apagado.cual === index ? "#38ffffff" : "transparent"; Accessible.role: Accessible.MenuItem; Accessible.name: modelData.d; Accessible.onPressAction: apagado.haz(index)
                    Glifo { nombre: ap.modelData.g; tam: 19; x: 13; anchors.verticalCenter: parent.verticalCenter }
                    Letra { x: 44; anchors.verticalCenter: parent.verticalCenter; text: ap.modelData.d; font.pixelSize: 14 }
                    MouseArea { anchors.fill: parent; hoverEnabled: true; onEntered: apagado.cual = ap.index; onClicked: apagado.haz(ap.index) } } } } }
}
