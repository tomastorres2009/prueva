import QtQuick
Item { id: w
    property var l: { try { return JSON.parse(raiz.conf.lista) } catch (e) { return [] } }
    function pon(n) { raiz.conf.lista = JSON.stringify(n) }
    Letra { x: 20; y: 16; text: "Pendientes"; font.pixelSize: 16; font.weight: Font.DemiBold } Letra { anchors { right: parent.right; rightMargin: 20 } y: 18; readonly property int q: w.l.filter(x => !x.si).length; text: q ? "Faltan " + q : w.l.length ? "Todo listo" : ""; font.pixelSize: 13; opacity: 0.9 }
    ListView { id: li; anchors { fill: parent; topMargin: 44; bottomMargin: 62; leftMargin: 14; rightMargin: 14 } clip: true; model: w.l; boundsBehavior: Flickable.StopAtBounds
        delegate: Item { id: f; required property var modelData; required property int index; width: li.width; height: 36; Accessible.role: Accessible.CheckBox; Accessible.name: modelData.t; Accessible.checked: modelData.si
            Rectangle { x: 6; width: 22; height: 22; radius: 7; anchors.verticalCenter: parent.verticalCenter; color: f.modelData.si ? "#ff5a3c" : "transparent"; border.width: f.modelData.si ? 0 : 2; border.color: "#c0ffffff"; Glifo { visible: f.modelData.si; anchors.centerIn: parent; nombre: "si"; tam: 15; grosor: 3 } }
            Letra { x: 40; width: parent.width - 74; anchors.verticalCenter: parent.verticalCenter; text: f.modelData.t; font.pixelSize: 15; font.strikeout: f.modelData.si; opacity: f.modelData.si ? 0.65 : 1 }
            MouseArea { id: z; anchors.fill: parent; hoverEnabled: true; onClicked: { const n = w.l.slice(); n[f.index] = { t: f.modelData.t, si: !f.modelData.si }; w.pon(n) } }
            Glifo { visible: z.containsMouse || q.containsMouse; anchors { right: parent.right; rightMargin: 8; verticalCenter: parent.verticalCenter } nombre: "x"; tam: 14; MouseArea { id: q; anchors.fill: parent; anchors.margins: -8; hoverEnabled: true; onClicked: w.pon(w.l.filter((x, i) => i !== f.index)) } } } }
    Letra { visible: !w.l.length; anchors.centerIn: parent; anchors.verticalCenterOffset: -8; text: "Nada pendiente"; font.pixelSize: 14; opacity: 0.9 }
    Campo { anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 14 } pista: "Agregar algo"; onListo: t => w.pon(w.l.filter(x => !x.si).concat([{ t: t.slice(0, 200), si: false }], w.l.filter(x => x.si)).slice(0, 60)) }
}
