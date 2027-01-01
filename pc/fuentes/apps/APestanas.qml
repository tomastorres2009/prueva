import QtQuick
// Las pestanas, arriba. Soltar algo encima lo manda a esa carpeta.
Item {
    ListView { id: li; height: 36; width: Math.min(contentWidth, parent.width - 46); orientation: ListView.Horizontal; spacing: 8; clip: true; model: app.tabs.length; boundsBehavior: Flickable.StopAtBounds; currentIndex: app.cual; highlightMoveDuration: 180; onCurrentIndexChanged: positionViewAtIndex(currentIndex, ListView.Contain)
        delegate: Rectangle { id: p; required property int index; readonly property bool es: index === app.cual; readonly property var t: app.tabs[index]; readonly property string r: t ? app.rutaP(t.l[t.doble ? t.foco : 0]) : ""; readonly property var s: app.secciones.find(x => x.ruta === r)
            width: Math.min(210, tx.implicitWidth + 78); height: 36; radius: 12; color: es ? "#59ffffff" : z.containsMouse ? "#33ffffff" : "#1fffffff"; border.width: 1; border.color: es || c.containsDrag ? "#99ffffff" : "#40ffffff"; Behavior on color { ColorAnimation { duration: 130 } }
            Accessible.role: Accessible.PageTab; Accessible.name: tx.text; Accessible.onPressAction: app.cual = index
            Loseta { x: 9; lado: 22; glifo: p.s ? p.s.glifo : p.r.startsWith("@busca") ? "lupa" : "carpeta"; tono: p.s ? p.s.tono : "#d08a16"; anchors.verticalCenter: parent.verticalCenter } Letra { id: tx; x: 40; width: Math.min(implicitWidth, 134); text: app.titulo(p.r); anchors.verticalCenter: parent.verticalCenter }
            MouseArea { id: z; anchors.fill: parent; hoverEnabled: true; acceptedButtons: Qt.LeftButton | Qt.MiddleButton; onClicked: m => m.button === Qt.MiddleButton ? app.cierraPestana(p.index) : app.cual = p.index }
            Rectangle { anchors { right: parent.right; rightMargin: 7; verticalCenter: parent.verticalCenter } width: 24; height: 24; radius: 12; color: x.containsMouse ? "#40ffffff" : "transparent"; Glifo { anchors.centerIn: parent; nombre: "x"; tam: 12; grosor: 2.6 } MouseArea { id: x; anchors.fill: parent; hoverEnabled: true; onClicked: app.cierraPestana(p.index) } Accessible.role: Accessible.Button; Accessible.name: "Cerrar pestaña" }
            DropArea { id: c; anchors.fill: parent; onEntered: salta.restart(); onExited: salta.stop(); onDropped: d => { salta.stop(); const v = app.rutasDe(d); if (v.length && p.r[0] === "/") { d.accept(Qt.CopyAction); app.llega(d, p.r, v) } } Timer { id: salta; interval: 650; onTriggered: app.cual = p.index } } } }
    Botoncito { x: li.width + 8; anchors.verticalCenter: li.verticalCenter; glifo: "mas"; dice: "Otra pestaña"; onToque: app.abrePestana("@inicio") }
    Shortcut { sequence: "Ctrl+W"; onActivated: app.cierraPestana(app.cual) }
}
