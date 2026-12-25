import QtQuick
// Subtitulos en vivo: dos renglones abajo al centro. No reciben clics ni quitan el teclado.
Item { id: r
    property string previa: ""; property string esta: ""; property bool nota: false
    function pon(json) { let d = {}; try { d = JSON.parse(json) } catch (e) { return }
        if (!d.t) { vete.restart(); caja.opacity = 0; return }
        vete.stop(); if (cerrada) { previa = nota || d.nota ? "" : esta; cerrada = false } nota = !!d.nota; esta = d.t; cerrada = !!d.ya || nota; caja.opacity = 1; calla.restart() }
    property bool cerrada: false
    Timer { id: calla; interval: 6000; onTriggered: { caja.opacity = 0; vete.restart() } }
    Timer { id: vete; interval: 400; onTriggered: { r.previa = ""; r.esta = ""; r.cerrada = false; capa.guarda() } }
    Rectangle { id: caja; anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom } opacity: 0; Behavior on opacity { NumberAnimation { duration: 220 } }
        width: Math.min(r.width, Math.max(ta.implicitWidth, tp.visible ? tp.implicitWidth : 0) + 52); height: co.height + 26; radius: 20; color: "#d9140a1e"; border.width: 1; border.color: "#40ffffff"; Behavior on width { NumberAnimation { duration: 160; easing.type: Easing.OutCubic } }
        Column { id: co; anchors.centerIn: parent; width: parent.width - 48; spacing: 4
            Text { id: tp; visible: text !== ""; width: Math.min(implicitWidth, parent.width); anchors.horizontalCenter: parent.horizontalCenter; text: r.previa; color: "#ffffff"; opacity: 0.62; font.family: "Onest"; font.pixelSize: 19; elide: Text.ElideLeft; maximumLineCount: 1; textFormat: Text.PlainText }
            Text { id: ta; width: Math.min(implicitWidth, r.width - 52); anchors.horizontalCenter: parent.horizontalCenter; horizontalAlignment: Text.AlignHCenter; text: r.esta; color: "#ffffff"; font.family: "Onest"; font.pixelSize: r.nota ? 18 : 25; font.weight: Font.DemiBold; wrapMode: Text.Wrap; textFormat: Text.PlainText } } }
}
