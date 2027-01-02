import QtQuick
import QtQuick.Window
// Minimizar, agrandar y cerrar, donde estan en Windows: anchos, pegados a la esquina y con la equis roja. Son los mismos dibujos del marco (fuentes/marco).
Row { id: q; property bool fija: false; property bool sola: false; property var de; signal agranda()
    readonly property bool llena: de.visibility === Window.Maximized || de.visibility === Window.FullScreen
    readonly property bool sobre: mi.encima || ma.encima || ce.encima; property real esquina: llena ? 0 : 23; property color tinta: "#ffffff"; height: 36
    component Mando: Rectangle { id: b; property string dice; property bool cierra: false; signal toque()
        readonly property bool encima: m.containsMouse; readonly property bool viva: cierra && (m.containsMouse || m.pressed); readonly property color raya: viva ? "white" : q.tinta; default property alias dibujo: d.data
        width: 46; height: q.height; topRightRadius: cierra ? q.esquina : 0; color: cierra ? (m.pressed ? "#ffb3271b" : m.containsMouse ? "#ffc42b1c" : "#00c42b1c") : m.pressed ? "#45ffffff" : m.containsMouse ? "#2affffff" : "#00ffffff"
        Behavior on color { ColorAnimation { duration: 110 } }
        activeFocusOnTab: true; Keys.onReturnPressed: toque(); Keys.onSpacePressed: toque()
        Accessible.role: Accessible.Button; Accessible.name: dice; Accessible.onPressAction: if (enabled) toque()
        Rectangle { anchors.fill: parent; anchors.margins: 3; radius: 8; color: "transparent"; border.width: 2; border.color: "#c0ffffff"; visible: b.activeFocus }
        Item { id: d; width: 10; height: 10; anchors.centerIn: parent }
        MouseArea { id: m; anchors.fill: parent; hoverEnabled: true; onClicked: b.toque() } }
    Mando { id: mi; visible: !q.sola; dice: "Minimizar"; onToque: q.de.showMinimized()
        Rectangle { width: 10; height: 1; y: 5; color: mi.raya } }
    Mando { id: ma; visible: !q.fija && !q.sola; dice: q.llena ? "Volver al tamaño de antes" : "Agrandar"; onToque: q.agranda()
        Rectangle { visible: !q.llena; anchors.fill: parent; radius: 1.5; color: "transparent"; border.width: 1; border.color: ma.raya }
        Rectangle { visible: q.llena; y: 2; width: 8; height: 8; radius: 1.5; color: "transparent"; border.width: 1; border.color: ma.raya }
        Item { visible: q.llena; x: 2; width: 8; height: 8; clip: true
            Rectangle { x: 0; width: 7; height: 1; color: ma.raya } Rectangle { x: 7; y: 1; width: 1; height: 7; color: ma.raya } } }
    Mando { id: ce; dice: "Cerrar"; cierra: true; onToque: q.de.close()
        Rectangle { width: 13; height: 1.1; rotation: 45; anchors.centerIn: parent; antialiasing: true; color: ce.raya } Rectangle { width: 13; height: 1.1; rotation: -45; anchors.centerIn: parent; antialiasing: true; color: ce.raya } }
}
