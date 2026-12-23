import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasma5support as P5

FocusScope {
    id: caja
    property var categorias: []; property var runner; property var diario; property int cual: 0
    readonly property bool buscando: campo.text.trim() !== ""
    readonly property var modelo: buscando ? (runner.count > 0 ? runner.modelForRow(0) : null) : (categorias[cual] ? categorias[cual].modelo : null)
    signal cierra()
    property string llevando: ""
    function suelta() { if (llevando) orden.connectSource("python3 -I /usr/lib/onda/anclar.py poner inicio '" + llevando.replace(/[^\w.+-]/g, "") + "'") }
    signal aparta(bool si)       // mientras se arrastra, el cajon deja ver el escritorio
    P5.DataSource { id: orden; engine: "executable"; onNewData: s => disconnectSource(s) }

    function entra() { campo.text = ""; cual = 0; reja.currentIndex = 0; reja.positionViewAtBeginning(); campo.forceActiveFocus(); llega.restart() }
    function abre(i) { if (modelo && i >= 0 && i < reja.count) { modelo.trigger(i, "", null); cierra() } }
    ParallelAnimation { id: llega
        NumberAnimation { target: caja; property: "opacity"; from: 0; to: 1; duration: 170 }
        NumberAnimation { target: caja; property: "scale"; from: 0.94; to: 1; duration: 260; easing.type: Easing.OutBack; easing.overshoot: 1.1 } }

    RowLayout {
        id: arriba; anchors { left: parent.left; right: parent.right; top: parent.top; margins: 26 } height: 50; spacing: 12
        Rectangle { Layout.fillWidth: true; Layout.fillHeight: true; radius: 25; color: campo.activeFocus ? "#30ffffff" : "#22ffffff"; border.width: 1; border.color: "#70ffffff"
            Glifo { id: lupa; nombre: "lupa"; tam: 21; x: 18; anchors.verticalCenter: parent.verticalCenter }
            TextInput {
                id: campo; focus: true; anchors { left: lupa.right; leftMargin: 14; right: parent.right; rightMargin: 20; verticalCenter: parent.verticalCenter }
                color: "#ffffff"; font.family: "Onest"; font.pixelSize: 15; clip: true; selectByMouse: true; selectionColor: "#d9432f"
                Accessible.role: Accessible.EditableText; Accessible.name: "Buscar"
                onTextChanged: { caja.runner.query = text; reja.currentIndex = 0 }
                Keys.onPressed: e => {
                    const n = reja.columnas; let i = reja.currentIndex
                    if (e.key === Qt.Key_Escape) { if (text !== "") text = ""; else caja.cierra() }
                    else if (e.key === Qt.Key_Return || e.key === Qt.Key_Enter) caja.abre(i)
                    else if (e.key === Qt.Key_Down) reja.currentIndex = Math.min(reja.count - 1, i + n)
                    else if (e.key === Qt.Key_Up) reja.currentIndex = Math.max(0, i - n)
                    else if (e.key === Qt.Key_Right && cursorPosition === text.length) reja.currentIndex = Math.min(reja.count - 1, i + 1)
                    else if (e.key === Qt.Key_Left && text === "") reja.currentIndex = Math.max(0, i - 1)
                    else if (e.key === Qt.Key_Tab && caja.categorias.length) caja.cual = (caja.cual + 1) % caja.categorias.length
                    else return
                    e.accepted = true
                }
                Letra { visible: campo.text === ""; text: "Buscar apps, archivos o en la web"; font.pixelSize: 15; color: "#f0e4f0" }
            } }
        Redondo { glifo: "apagar"; dice: "Apagar o reiniciar"; implicitWidth: 50; implicitHeight: 50; radius: 25; onToque: { caja.cierra(); orden.connectSource("qdbus6 org.kde.LogoutPrompt /LogoutPrompt org.kde.LogoutPrompt.promptAll") } }
    }
    ListView {
        id: fichas; anchors { left: arriba.left; right: arriba.right; top: arriba.bottom; topMargin: 18 } height: caja.buscando ? 0 : 38; visible: !caja.buscando; clip: true
        orientation: ListView.Horizontal; spacing: 9; model: caja.categorias
        delegate: Rectangle { id: f; required property int index; required property var modelData
            height: 38; width: ft.implicitWidth + 32; radius: 14; color: caja.cual === index ? "#66ffffff" : fm.containsMouse ? "#30ffffff" : "#1cffffff"; border.width: 1; border.color: caja.cual === index ? "#8cffffff" : "#40ffffff"
            Behavior on color { ColorAnimation { duration: 140 } }
            Letra { id: ft; anchors.centerIn: parent; text: f.modelData.nombre; font.pixelSize: 14; font.weight: caja.cual === f.index ? Font.DemiBold : Font.Medium }
            MouseArea { id: fm; anchors.fill: parent; hoverEnabled: true; onClicked: { caja.cual = f.index; reja.currentIndex = 0; reja.positionViewAtBeginning(); campo.forceActiveFocus() } } }
    }
    GridView {
        id: reja
        readonly property int columnas: Math.max(1, Math.floor(width / cellWidth))
        anchors { left: arriba.left; right: arriba.right; top: fichas.bottom; topMargin: 20; bottom: parent.bottom; bottomMargin: 12 }
        cellWidth: width / 7; cellHeight: 119; clip: true; model: caja.modelo; boundsBehavior: Flickable.StopAtBounds
        delegate: Item {
            id: app
            required property int index; required property var model
            width: reja.cellWidth; height: reja.cellHeight
            Accessible.role: Accessible.Button; Accessible.name: model.display || ""; Accessible.onPressAction: caja.abre(index)
            Rectangle { anchors.fill: parent; anchors.margins: 3; radius: 20; color: "#ffffff"; opacity: am.containsMouse ? 0.15 : (reja.currentIndex === app.index && caja.buscando) ? 0.2 : 0; Behavior on opacity { NumberAnimation { duration: 120 } } }
            Kirigami.Icon { id: ico; width: 70; height: 70; anchors.horizontalCenter: parent.horizontalCenter; y: 9; source: app.model.decoration; animated: false; scale: am.pressed ? 0.88 : am.containsMouse ? 1.05 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } } }
            Letra { anchors { left: parent.left; right: parent.right; margins: 6; top: ico.bottom; topMargin: 7 } text: app.model.display || ""; horizontalAlignment: Text.AlignHCenter; font.pixelSize: 13 }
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
        Letra { anchors.centerIn: parent; visible: caja.buscando && reja.count === 0; text: "No encontré nada con «" + campo.text + "»"; font.pixelSize: 15; color: "#e6d8e6" }
    }
    Rectangle { visible: reja.contentHeight > reja.height + 4; width: 4; radius: 2; color: "#70ffffff"; anchors.right: parent.right; anchors.rightMargin: 9; y: reja.y + reja.visibleArea.yPosition * reja.height; height: Math.max(30, reja.visibleArea.heightRatio * reja.height) }
    DropArea { anchors.fill: parent; enabled: caja.llevando !== ""; z: 7; onDropped: e => { caja.suelta(); e.accept(Qt.LinkAction) } }
    // Clic derecho sobre una app.
    MouseArea { visible: menu.visible; anchors.fill: parent; z: 8; acceptedButtons: Qt.AllButtons; onPressed: menu.visible = false }
    Rectangle { id: menu; property var app: null; property bool diaria: false; visible: false; z: 9; width: 246; height: mc.implicitHeight + 14; radius: 18; color: "transparent"
        Esmerilado { width: menu.width; height: menu.height; radio: 18; detras: reja }
        function sale(a, p) { app = a; diaria = caja.diario.isFavorite(a.fid); x = Math.min(p.x, caja.width - width - 12); y = Math.min(p.y, caja.height - height - 12); visible = true; entraM.restart() }
        function ancla(que, donde) { orden.connectSource("python3 -I /usr/lib/onda/anclar.py " + que + " " + donde + " '" + app.idApp.replace(/[^\w.+-]/g, "") + "'"); visible = false; caja.cierra() }
        NumberAnimation { id: entraM; target: menu; property: "opacity"; from: 0; to: 1; duration: 130 }
        Column { id: mc; x: 7; y: 7; width: parent.width - 14
            Repeater { model: menu.app === null ? [] : [{ d: "Abrir", f: () => { menu.visible = false; caja.abre(menu.app.index) } }, { d: menu.diaria ? "Quitar de Diario" : "Poner en Diario", f: () => { if (menu.diaria) caja.diario.removeFavorite(menu.app.fid); else caja.diario.addFavorite(menu.app.fid); menu.visible = false } }]
                    .concat(menu.app.idApp !== "" ? [{ d: "Añadir a la pantalla de inicio", f: () => menu.ancla("poner", "inicio") }, { d: "Fijar en la barra", f: () => menu.ancla("poner", "barra") }, { d: "Quitar de la barra", f: () => menu.ancla("quitar", "barra") }] : [])
                Rectangle { id: op; required property var modelData; width: mc.width; height: 38; radius: 12; color: oz.containsMouse ? "#38ffffff" : "transparent"; Accessible.role: Accessible.MenuItem; Accessible.name: modelData.d; Accessible.onPressAction: modelData.f()
                    Letra { x: 13; anchors.verticalCenter: parent.verticalCenter; text: op.modelData.d; font.pixelSize: 14 }
                    MouseArea { id: oz; anchors.fill: parent; hoverEnabled: true; onClicked: op.modelData.f() } } } } }
}
