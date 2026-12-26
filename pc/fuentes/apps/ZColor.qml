import QtQuick
import QtQuick.Layouts
// Cuentagotas: la ventana se esconde, tocas un punto de la pantalla y queda copiado.
Hoja { id: h
    property var l: []; property string c: ""; property string dijo: ""
    readonly property color t: c || "#7a4bb0"
    Component.onCompleted: app.hace(["colores"], r => { h.l = r.l || []; if (!h.c && h.l.length) h.c = h.l[0] })
    function saca() { ventana.showMinimized(); va.start() }
    Timer { id: va; interval: 450; onTriggered: app.hace(["color"], r => { ventana.showNormal(); ventana.raise(); ventana.requestActivate(); if (r.color) { h.c = r.color; h.l = r.l; h.dijo = r.color } }) }
    function copia(x) { sis.ponTexto(x); dijo = x }
    readonly property var formas: { const r = Math.round(t.r * 255), g = Math.round(t.g * 255), b = Math.round(t.b * 255), n = x => Math.round(x * 100); return [["Para la web", c], ["RGB", "rgb(" + r + ", " + g + ", " + b + ")"], ["HSL", "hsl(" + Math.round(Math.max(0, t.hslHue) * 360) + ", " + n(t.hslSaturation) + "%, " + n(t.hslLightness) + "%)"]] }
    arriba: Rectangle { Layout.fillWidth: true; implicitHeight: 150; radius: 24; color: h.c ? h.t : "#1affffff"; border.width: 1; border.color: "#60ffffff"; Behavior on color { ColorAnimation { duration: 260 } }
        readonly property color tinta: 0.299 * h.t.r + 0.587 * h.t.g + 0.114 * h.t.b > 0.6 && h.c ? "#1c0f28" : "#ffffff"
        Column { x: 26; anchors.verticalCenter: parent.verticalCenter; spacing: 4; Letra { text: h.c || "Saca un color de la pantalla"; color: parent.parent.tinta; font.pixelSize: 32; font.weight: Font.DemiBold } Letra { text: h.dijo ? "Copiado, pégalo con Ctrl + V" : "Una foto, una página, un programa: lo que se vea"; color: parent.parent.tinta; font.pixelSize: 14 } }
        Boton { anchors { right: parent.right; rightMargin: 24; verticalCenter: parent.verticalCenter } dice: "Sacar un color"; fuerte: true; onToque: h.saca() } }
    izquierda: Tarjeta { visible: h.c !== ""; titulo: "Como código"; Repeater { model: h.formas; Fila { id: f; required property var modelData; required property int index; linea: index > 0; dice: modelData[0]; valor: modelData[1]; Botoncito { glifo: h.dijo === f.modelData[1] ? "si" : "copiar"; dice: "Copiar"; onToque: h.copia(f.modelData[1]) } } } }
    derecha: Tarjeta { visible: h.l.length > 0; titulo: "Los que has sacado"
        Flow { Layout.fillWidth: true; Layout.bottomMargin: 14; spacing: 10; Repeater { model: h.l; Rectangle { required property string modelData; width: 44; height: 44; radius: 14; color: modelData; border.width: h.c === modelData ? 3 : 1; border.color: h.c === modelData ? "#ffffff" : "#60ffffff"; scale: mc.pressed ? 0.9 : 1; Accessible.role: Accessible.Button; Accessible.name: modelData; activeFocusOnTab: true; Keys.onSpacePressed: { h.c = modelData; h.copia(modelData) } Behavior on scale { SpringAnimation { spring: 5; damping: 0.4 } } MouseArea { id: mc; anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: { h.c = parent.modelData; h.copia(parent.modelData) } } } } } }
}
