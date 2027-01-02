import QtQuick
import QtQuick.Layouts
// El chat. Lo que se escribe se contesta escrito; la voz es solo para quien habla, o si se toca «Oír».
ColumnLayout { id: h; spacing: 10
    readonly property bool piensa: app.fase === "piensa"; property int oye: -1
    function manda(t) { t = t.trim(); if (!t) return; app.dile("Escribe", [t]); caja.text = ""; l.pegada = true }
    function hora(s) { const d = new Date(s * 1000), n = new Date(); return (d.toDateString() === n.toDateString() ? "" : d.toLocaleDateString(Qt.locale("es_CO"), "d MMM") + ", ") + d.toLocaleTimeString(Qt.locale("es_CO"), "h:mm ap") }
    // Negritas, listas y codigo se ven como tales. Nada de etiquetas ni de fotos traidas de internet.
    function bonito(t) { return t.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/!\[/g, "[").replace(/\n(?!\n|[-*#>\d`|])/g, "  \n") }
    RowLayout { Layout.fillWidth: true; spacing: 8; visible: l.count > 0
        Letra { Layout.fillWidth: true; font.pixelSize: 13; opacity: 0.9; text: app.estado.frecuencia && !app.cerebro ? "Conectado con tu cuenta de Frecuencia" : app.cerebro ? "Piensa con " + app.cerebro : "Solo entiende órdenes. Dale un modelo para conversar" }
        Boton { visible: !app.cerebro && !app.estado.frecuencia; dice: "Elegir"; onToque: app.irA("modelos") }
        Boton { dice: "Anteriores"; onToque: app.irA("charlas") }
        Boton { dice: "Nueva"; onToque: { app.dile("Nueva", [], () => app.refresca(true)); caja.forceActiveFocus() } } }
    ListView { id: l; property bool pegada: true; Layout.fillWidth: true; Layout.fillHeight: true; clip: true; spacing: 6; model: app.charla; boundsBehavior: Flickable.StopAtBounds
        // Sigue lo nuevo, menos cuando se esta leyendo mas arriba
        onMovementEnded: pegada = atYEnd; onContentHeightChanged: if (pegada) Qt.callLater(positionViewAtEnd); onHeightChanged: if (pegada) Qt.callLater(positionViewAtEnd)
        add: Transition { NumberAnimation { property: "opacity"; from: 0; to: 1; duration: 200 } }
        delegate: Item { id: m; required property string quien; required property string texto; required property int hora; required property int index; readonly property bool mia: quien === "tu"; width: l.width; height: g.height + 26; readonly property real cabe: l.width * (mia ? 0.72 : 0.84)
            HoverHandler { id: enc }
            Image { visible: !m.mia; width: 30; height: 30; y: 4; source: "file:///usr/share/icons/Onda/scalable/apps/onda-esparki.svg"; sourceSize: Qt.size(60, 60) }
            Rectangle { id: g; width: Math.min(mide.implicitWidth + 33, m.cabe); height: tx.implicitHeight + 20; radius: 18; x: m.mia ? l.width - width - 8 : 40
                color: m.mia ? Qt.alpha(app.acento, 0.85) : "#2effffff"; border.width: m.mia ? 0 : 1; border.color: "#38ffffff"
                Text { id: mide; visible: false; text: m.texto; font: tx.font; textFormat: Text.PlainText }
                TextEdit { id: tx; x: 16; y: 10; width: parent.width - 32; text: m.mia ? m.texto : h.bonito(m.texto); textFormat: m.mia ? TextEdit.PlainText : TextEdit.MarkdownText; readOnly: true; selectByMouse: true; wrapMode: TextEdit.Wrap; color: "#fff"; font.family: "Onest"; font.pixelSize: 15; selectionColor: "#80000000"; selectedTextColor: "#fff"
                    onLinkActivated: u => { if (/^https?:/.test(u)) sis.abre(["xdg-open", u]) } HoverHandler { cursorShape: tx.hoveredLink ? Qt.PointingHandCursor : Qt.IBeamCursor } } }
            TextEdit { id: porta; visible: false; text: m.texto; textFormat: TextEdit.PlainText }
            Row { anchors { top: g.bottom; topMargin: 3 } x: m.mia ? l.width - width - 12 : 46; spacing: 12; height: 20; opacity: enc.hovered || oir.suena || m.index === l.count - 1 ? 1 : 0; Behavior on opacity { NumberAnimation { duration: 140 } }
                Letra { text: h.hora(m.hora); font.pixelSize: 12; opacity: 0.85; anchors.verticalCenter: parent.verticalCenter }
                component Chico: Letra { id: ch; signal toque(); font.pixelSize: 12; font.underline: cm.containsMouse; anchors.verticalCenter: parent.verticalCenter; Accessible.role: Accessible.Button; Accessible.name: text; Accessible.onPressAction: if (enabled) toque(); MouseArea { id: cm; anchors { fill: parent; margins: -5 } hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: ch.toque() } }
                Chico { id: cop; text: ya.running ? "Copiado" : "Copiar"; onToque: { porta.selectAll(); porta.copy(); ya.restart() } Timer { id: ya; interval: 1400 } }
                Chico { id: oir; readonly property bool suena: h.oye === m.index; visible: !m.mia && app.estado.voz; text: suena ? "Callar" : "Oír"; onToque: { if (suena) { h.oye = -1; app.dile("Lee", [""]) } else { h.oye = m.index; app.dile("Lee", [m.texto]); calla.interval = 1500 + m.texto.length * 75; calla.restart() } } Timer { id: calla; onTriggered: if (oir.suena) h.oye = -1 } } } }
        // Mientras piensa, los tres puntos de cualquier chat
        footer: Item { width: l.width; height: h.piensa ? 48 : 0; visible: h.piensa
            Image { width: 30; height: 30; y: 8; source: "file:///usr/share/icons/Onda/scalable/apps/onda-esparki.svg"; sourceSize: Qt.size(60, 60) }
            Rectangle { x: 40; y: 4; width: 66; height: 38; radius: 18; color: "#2effffff"; border.width: 1; border.color: "#38ffffff"; Accessible.role: Accessible.StaticText; Accessible.name: "Esparki está pensando"
                Row { anchors.centerIn: parent; spacing: 6
                    Repeater { model: 3; Rectangle { required property int index; width: 8; height: 8; radius: 4; color: "#fff"; opacity: 0.45
                        SequentialAnimation on opacity { running: h.piensa && !app.quieto; loops: Animation.Infinite; PauseAnimation { duration: index * 160 } NumberAnimation { to: 1; duration: 260 } NumberAnimation { to: 0.45; duration: 260 } PauseAnimation { duration: 480 - index * 160 } } } } } } }
        Column { visible: l.count === 0 && !h.piensa; anchors.centerIn: parent; spacing: 14; width: Math.min(520, l.width - 40)
            Image { source: "file:///usr/share/icons/Onda/scalable/apps/onda-esparki.svg"; sourceSize: Qt.size(220, 220); width: 96; height: 96; anchors.horizontalCenter: parent.horizontalCenter }
            Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; text: "¿Qué hacemos?"; font.pixelSize: 24; font.weight: Font.DemiBold }
            Flow { anchors.horizontalCenter: parent.horizontalCenter; width: parent.width; spacing: 8
                Repeater { model: ["Abre Chrome", "¿Cuánto espacio me queda?", "Pon música tranquila", "Busca virus", "Baja el brillo a 40"].concat(app.cerebro || app.estado.frecuencia ? ["Ayúdame a escribir un correo", "Explícame algo fácil"] : [])
                    Boton { required property string modelData; dice: modelData; onToque: h.manda(modelData) } } }
            Boton { anchors.horizontalCenter: parent.horizontalCenter; dice: "Conversaciones anteriores"; onToque: app.irA("charlas") } } }
    Rectangle { visible: app.fase === "pregunta"; Layout.fillWidth: true; Layout.preferredHeight: 62; radius: 18; color: "#30ffffff"; border.width: 1; border.color: "#59ffffff"
        RowLayout { anchors { fill: parent; leftMargin: 18; rightMargin: 14 } spacing: 10
            Letra { Layout.fillWidth: true; text: app.dicho; font.weight: Font.DemiBold }
            Boton { dice: "Cancelar"; onToque: app.dile("Confirma", [false]) }
            Boton { dice: "Sí, hazlo"; fuerte: true; onToque: app.dile("Confirma", [true]) } } }
    RowLayout { Layout.fillWidth: true; Layout.bottomMargin: 16; spacing: 10
        Rectangle { Layout.fillWidth: true; Layout.preferredHeight: Math.min(150, caja.implicitHeight + 24); radius: 23; color: "#24ffffff"; border.width: 1; border.color: caja.activeFocus ? "#b0ffffff" : "#40ffffff"; Behavior on Layout.preferredHeight { NumberAnimation { duration: 120; easing.type: Easing.OutCubic } }
            Flickable { id: rueda; anchors { fill: parent; leftMargin: 18; rightMargin: 18; topMargin: 12; bottomMargin: 12 } contentHeight: caja.implicitHeight; clip: true; boundsBehavior: Flickable.StopAtBounds
                TextEdit { id: caja; width: rueda.width; wrapMode: TextEdit.Wrap; textFormat: TextEdit.PlainText; color: "#fff"; font.family: "Onest"; font.pixelSize: 15; selectByMouse: true; selectionColor: app.acento; Accessible.name: "Mensaje para Esparki"; Component.onCompleted: forceActiveFocus()
                    onCursorRectangleChanged: { const y = cursorRectangle.y; if (y < rueda.contentY) rueda.contentY = y; else if (y + cursorRectangle.height > rueda.contentY + rueda.height) rueda.contentY = y + cursorRectangle.height - rueda.height }
                    Keys.onPressed: e => { if ((e.key === Qt.Key_Return || e.key === Qt.Key_Enter) && !(e.modifiers & Qt.ShiftModifier)) { e.accepted = true; h.manda(text) } else if (e.key === Qt.Key_Escape && h.piensa) { e.accepted = true; app.dile("Para") } } } }
            Letra { visible: !caja.text && !caja.preeditText; x: 18; anchors.verticalCenter: parent.verticalCenter; font.pixelSize: 15; opacity: 0.94; text: app.fase === "oye" ? "Te escucho…" : "Escríbele a Esparki" } }
        Rectangle { id: mi; readonly property string hace: h.piensa ? "Parar" : caja.text.trim() ? "Enviar" : "Hablar"; Layout.alignment: Qt.AlignBottom; Layout.preferredWidth: 46; Layout.preferredHeight: 46; radius: 23; color: app.fase === "oye" && hace === "Hablar" ? "#ff6a4a" : app.acento; scale: mz.pressed ? 0.9 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.32 } }
            function toca() { if (hace === "Parar") app.dile("Para"); else if (hace === "Enviar") h.manda(caja.text); else app.dile("Escucha") }
            Accessible.role: Accessible.Button; Accessible.name: hace; Accessible.onPressAction: toca()
            Rectangle { anchors.centerIn: parent; width: 46; height: 46; radius: 23; color: "transparent"; border.width: 2; border.color: "#ff9a80"; visible: app.fase === "oye"
                SequentialAnimation on scale { running: app.fase === "oye"; loops: Animation.Infinite; NumberAnimation { from: 1; to: 1.35; duration: 900 } } }
            Rectangle { visible: mi.hace === "Parar"; anchors.centerIn: parent; width: 15; height: 15; radius: 3; color: "#fff" }
            Glifo { visible: mi.hace !== "Parar"; anchors.centerIn: parent; nombre: mi.hace === "Enviar" ? "arriba" : "mic"; tam: 22 }
            MouseArea { id: mz; anchors.fill: parent; hoverEnabled: true; onClicked: mi.toca() } } }
}
