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
        abierto = true; vista.currentIndex = Math.max(0, ops.findIndex(o => String(o.id) === elegida)); vista.forceActiveFocus()
    }
    function cierra() { abierto = false; vista.focus = false }
    function toma(o) { const f = listo; listo = null; if (!abierto || !o) return; cierra(); if (f) f(o.id) }
    MouseArea { anchors.fill: parent; enabled: n.abierto; onClicked: n.cierra(); onWheel: w => w.accepted = true }
    Rectangle { id: hoja
        property int origen: Item.TopRight
        width: 280; height: Math.min(340, n.opciones.length * 38 + 14); radius: 17; color: "transparent"; transformOrigin: origen
        opacity: n.abierto ? 1 : 0; scale: n.abierto ? 1 : 0.9
        Behavior on opacity { NumberAnimation { duration: n.abierto ? 130 : 110 } }
        Behavior on scale { SpringAnimation { spring: 5; damping: 0.42; epsilon: 0.002 } }
        Esmerilado { width: hoja.width; height: hoja.height; detras: n.detras }
        ListView { id: vista; anchors.fill: parent; anchors.margins: 7; clip: true; model: n.opciones; boundsBehavior: Flickable.StopAtBounds
            Keys.onEscapePressed: n.cierra(); Keys.onReturnPressed: n.toma(n.opciones[currentIndex])
            delegate: Rectangle { required property var modelData; required property int index
                width: vista.width; height: 38; radius: 11; color: q.containsMouse || ListView.isCurrentItem && vista.activeFocus ? "#33ffffff" : "transparent"
                Accessible.role: Accessible.MenuItem; Accessible.name: modelData.dice; Accessible.onPressAction: n.toma(modelData)
                Letra { x: 13; width: parent.width - 46; text: parent.modelData.dice; anchors.verticalCenter: parent.verticalCenter; font.pixelSize: 14 }
                Glifo { visible: String(parent.modelData.id) === n.elegida; nombre: "si"; tam: 17; grosor: 2.6; anchors { right: parent.right; rightMargin: 11; verticalCenter: parent.verticalCenter } }
                MouseArea { id: q; anchors.fill: parent; hoverEnabled: true; onClicked: n.toma(parent.modelData) } } } }
}
