import QtQuick
// Lista de opciones que sale del renglon tocado.
Item {
    id: n
    anchors.fill: parent; visible: hoja.opacity > 0.01; z: 50
    property Item detras: null
    property var opciones: []; property string elegida; property var listo: null; property bool abierto: false
    function abre(quien, ops, el, cb) {
        opciones = ops; elegida = String(el); listo = cb
        const p = quien.mapToItem(n, quien.width, quien.height)
        hoja.x = Math.max(12, p.x - hoja.width + 9); const alto = Math.min(340, ops.length * 38 + 14)
        const cabe = p.y + alto < n.height - 12
        hoja.y = cabe ? p.y : Math.max(12, p.y - quien.height - alto); hoja.origen = cabe ? Item.TopRight : Item.BottomRight
        abierto = true; vista.currentIndex = Math.max(0, ops.findIndex(o => String(o.id) === elegida)); vista.forceLayout(); vista.positionViewAtIndex(vista.currentIndex, ListView.Center); vista.forceActiveFocus()
    }
    // Menu del clic derecho: donde esta el puntero.
    function abreEn(quien, x, y, ops, cb) {
        opciones = ops; elegida = ""; listo = cb; const p = quien.mapToItem(n, x, y), alto = Math.min(tope, ops.length * 38 + 14); const cabe = p.y + alto < n.height - 10
        hoja.x = Math.max(10, Math.min(n.width - hoja.width - 10, p.x)); hoja.y = cabe ? p.y : Math.max(10, Math.min(p.y, n.height - 10) - alto); hoja.origen = cabe ? Item.TopLeft : Item.BottomLeft
        abierto = true; vista.currentIndex = -1; vista.forceActiveFocus() }
    readonly property bool conGlifo: opciones.some(o => o.glifo || o.tinta); readonly property real tope: conGlifo ? Math.max(340, n.height - 24) : 340
    function cierra() { abierto = false; vista.focus = false }
    function toma(o) { const f = listo; listo = null; if (!abierto || !o) return; cierra(); if (f) f(o.id) }
    MouseArea { anchors.fill: parent; enabled: n.abierto; onClicked: n.cierra(); onWheel: w => w.accepted = true }
    Rectangle { id: hoja
        property int origen: Item.TopRight
        width: 280; height: Math.min(n.tope, n.opciones.length * 38 + 14); radius: 17; color: "transparent"; transformOrigin: origen
        opacity: n.abierto ? 1 : 0; scale: n.abierto ? 1 : 0.9
        Behavior on opacity { NumberAnimation { duration: n.abierto ? 130 : 110 } }
        Behavior on scale { SpringAnimation { spring: 5; damping: 0.42; epsilon: 0.002 } }
        Esmerilado { width: hoja.width; height: hoja.height; detras: n.detras }
        ListView { id: vista; anchors.fill: parent; anchors.margins: 7; clip: true; model: n.opciones; boundsBehavior: Flickable.StopAtBounds
            highlightMoveDuration: 0      // sin esto una lista larga se deslizaba hasta 3 segundos al abrir, y lo que uno tocaba mientras tanto se perdia
            Keys.onEscapePressed: n.cierra(); Keys.onReturnPressed: n.toma(n.opciones[currentIndex])
            delegate: Rectangle { required property var modelData; required property int index
                width: vista.width; height: 38; radius: 11; color: q.containsMouse || ListView.isCurrentItem && vista.activeFocus ? "#33ffffff" : "transparent"
                Accessible.role: Accessible.MenuItem; Accessible.name: modelData.dice; Accessible.onPressAction: n.toma(modelData)
                Rectangle { visible: !!parent.modelData.linea; width: parent.width; height: 1; color: "#30ffffff" }
                Glifo { visible: !!parent.modelData.glifo; x: 12; nombre: parent.modelData.glifo || ""; tam: 18; anchors.verticalCenter: parent.verticalCenter } Rectangle { visible: !!parent.modelData.tinta; x: 13; width: 15; height: 15; radius: 8; color: parent.modelData.tinta || "transparent"; anchors.verticalCenter: parent.verticalCenter }
                Letra { x: n.conGlifo ? 42 : 13; width: parent.width - x - 33; text: parent.modelData.dice; anchors.verticalCenter: parent.verticalCenter; font.pixelSize: 14 }
                Glifo { visible: String(parent.modelData.id) === n.elegida; nombre: "si"; tam: 17; grosor: 2.6; anchors { right: parent.right; rightMargin: 11; verticalCenter: parent.verticalCenter } }
                MouseArea { id: q; anchors.fill: parent; hoverEnabled: true; onClicked: n.toma(parent.modelData) } } } }
}
