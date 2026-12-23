import QtQuick
import QtQuick.Layouts
ColumnLayout { id: h; spacing: 12
    ListView { id: l; Layout.fillWidth: true; Layout.fillHeight: true; clip: true; spacing: 10; model: app.charla; boundsBehavior: Flickable.StopAtBounds
        onCountChanged: Qt.callLater(positionViewAtEnd); Component.onCompleted: positionViewAtEnd()
        add: Transition { NumberAnimation { property: "opacity"; from: 0; to: 1; duration: 200 } }
        delegate: Item { id: m; required property string quien; required property string texto; width: l.width; height: g.height
            Rectangle { id: g; readonly property bool mia: m.quien === "tu"; width: Math.min(tx.implicitWidth + 32, l.width * 0.78); height: tx.implicitHeight + 22; radius: 18; x: mia ? l.width - width - 6 : 0
                color: mia ? "#cce2503a" : "#26ffffff"; border.width: 1; border.color: "#40ffffff"
                TextEdit { id: tx; x: 16; y: 11; width: Math.min(implicitWidth, l.width * 0.78 - 32); text: m.texto; textFormat: TextEdit.PlainText; readOnly: true; selectByMouse: true; wrapMode: TextEdit.Wrap; color: "#fff"; font.family: "Onest"; font.pixelSize: 15; selectionColor: "#80000000" } } }
        Column { visible: l.count === 0; anchors.centerIn: parent; spacing: 14; width: 460
            Image { source: "file:///usr/share/icons/Onda/scalable/apps/onda-esparki.svg"; sourceSize: Qt.size(220, 220); width: 110; height: 110; anchors.horizontalCenter: parent.horizontalCenter }
            Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; text: "Pídeme algo"; font.pixelSize: 24; font.weight: Font.DemiBold }
            Flow { width: parent.width; spacing: 8
                Repeater { model: ["Abre Chrome", "¿Cuánto espacio me queda?", "Pon música tranquila", "Busca virus", "Baja el brillo a 40"]
                    Boton { required property string modelData; dice: modelData; onToque: app.dile("Texto", [modelData]) } } } } }
    Rectangle { visible: app.fase === "pregunta"; Layout.fillWidth: true; Layout.preferredHeight: 62; radius: 18; color: "#30ffffff"; border.width: 1; border.color: "#59ffffff"
        RowLayout { anchors { fill: parent; leftMargin: 18; rightMargin: 14 } spacing: 10
            Letra { Layout.fillWidth: true; text: app.dicho; font.weight: Font.DemiBold }
            Boton { dice: "Cancelar"; onToque: app.dile("Confirma", [false]) }
            Boton { dice: "Sí, hazlo"; fuerte: true; onToque: app.dile("Confirma", [true]) } } }
    RowLayout { Layout.fillWidth: true; Layout.bottomMargin: 16; spacing: 10
        Campo { id: c; Layout.fillWidth: true; pista: app.fase === "oye" ? "Te escucho…" : app.fase === "piensa" ? "Pensando…" : "Escribe o toca el micrófono"; onAcepta: t => { if (t) { app.dile("Texto", [t]); text = "" } } Component.onCompleted: enfoca() }
        Rectangle { id: mi; Layout.preferredWidth: 46; Layout.preferredHeight: 46; radius: 23; color: c.text ? app.acento : app.fase === "oye" ? "#ff6a4a" : app.acento; scale: mz.pressed ? 0.9 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.32 } }
            Accessible.role: Accessible.Button; Accessible.name: c.text ? "Enviar" : "Hablar"
            Rectangle { anchors.centerIn: parent; width: 46; height: 46; radius: 23; color: "transparent"; border.width: 2; border.color: "#ff9a80"; visible: app.fase === "oye"
                SequentialAnimation on scale { running: app.fase === "oye"; loops: Animation.Infinite; NumberAnimation { from: 1; to: 1.35; duration: 900 } } }
            Glifo { anchors.centerIn: parent; nombre: c.text ? "enviar" : "mic"; tam: 22 }
            MouseArea { id: mz; anchors.fill: parent; hoverEnabled: true; onClicked: { if (c.text.trim()) { app.dile("Texto", [c.text.trim()]); c.text = "" } else app.dile("Escucha") } } } }
}
