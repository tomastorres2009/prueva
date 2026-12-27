import QtQuick
import QtQuick.Layouts
import QtQuick.Dialogs
ColumnLayout { id: h; spacing: 12
    readonly property var m: app.modelo(app.elegido); readonly property bool ve: !!m && m.sabe.indexOf("Ve fotos") >= 0; readonly property bool puede: !!m && m.sabe.indexOf("Razona") >= 0
    property bool ocupado: false; property bool razona: false; property var adjuntos: []; property string pensado: ""; property string mal: ""
    ListModel { id: v }
    function guarda() { const l = []; for (let i = 0; i < v.count; i++) { const x = v.get(i); if (x.texto) l.push({ quien: x.quien, texto: x.texto, pie: x.pie }) } sis.entrega("memoria", app.py.concat(["memoria", "guarda"]), JSON.stringify(l.slice(-60))) }
    function manda(t) { if (!t || ocupado || !m) return; mal = ""; pensado = ""; v.append({ quien: "tu", texto: t, pie: adjuntos.map(r => r.split("/").pop()).join(", ") }); const l = []; for (let i = 0; i < v.count; i++) l.push({ quien: v.get(i).quien, texto: v.get(i).texto }); v.append({ quien: "ia", texto: "", pie: "" }); ocupado = true; sis.entrega("charla", app.py.concat(["charla"]), JSON.stringify({ modelo: m.id, mensajes: l, archivos: adjuntos, razona: razona && puede })); adjuntos = []; c.text = "" }
    function para() { sis.para("charla"); acaba("Lo paraste") }
    function acaba(pie) { if (!ocupado) return; ocupado = false; const i = v.count - 1; if (i >= 0 && v.get(i).quien === "ia") { if (!v.get(i).texto) v.remove(i); else if (pie) v.setProperty(i, "pie", pie) } guarda() }
    Component.onCompleted: { sis.ejecuta(app.py.concat(["memoria"]), t => { try { JSON.parse(t).mensajes.forEach(x => v.append({ quien: x.quien, texto: x.texto, pie: x.pie || "" })) } catch (e) { } l.alFinal() }); c.enfoca(); if (app.traigo) { adjuntos = [app.traigo]; app.traigo = "" } }
    Component.onDestruction: sis.para("charla")
    Connections { target: sis
        function onLinea(id, t) { if (id !== "charla" || t[0] !== "{") return; const r = JSON.parse(t), i = v.count - 1; if (r.error) { h.mal = r.error; return } if (i < 0) return
            if (r.piensa) h.pensado += r.piensa; if (r.t) { v.setProperty(i, "texto", v.get(i).texto + r.t); l.alFinal() } if (r.fin) v.setProperty(i, "pie", (h.m ? h.m.nombre + ", " : "") + Math.round(r.vel) + " palabras por segundo" + (r.corto ? ". Se cortó por largo" : "")) }
        function onTermino(id, c) { if (id === "charla") h.acaba("") } }
    FileDialog { id: elige; title: "Elige una foto o un documento"; fileMode: FileDialog.OpenFiles; onAccepted: h.adjuntos = h.adjuntos.concat(selectedFiles.map(u => sis.ruta(u))).slice(0, 4) }
    // Los modelos escriben con Markdown. Las imagenes se apagan: pedir una direccion de internet desde aca seria una fuga.
    function limpio(t) { return t.replace(/!\[/g, "[").replace(/<(?=\s*\/?\s*[a-z!])/gi, "<\u200b") }
    RowLayout { Layout.fillWidth: true; spacing: 10
        Rectangle { id: qu; Layout.preferredWidth: qn.implicitWidth + 58; Layout.preferredHeight: 38; radius: 19; color: qz.containsMouse ? "#3bffffff" : "#26ffffff"; border.width: 1; border.color: "#40ffffff"; visible: !!h.m
            function abre() { app.despliega(qu, app.tengo.map(x => ({ id: x.id, dice: x.nombre + " " + x.tam })), app.elegido, id => app.elegido = id) } Accessible.role: Accessible.ComboBox; Accessible.name: "Modelo: " + qn.text; Accessible.onPressAction: abre(); activeFocusOnTab: true; Keys.onReturnPressed: abre(); Keys.onSpacePressed: abre()
            Letra { id: qn; x: 18; anchors.verticalCenter: parent.verticalCenter; text: h.m ? h.m.nombre + " " + h.m.tam : ""; font.weight: Font.DemiBold } Glifo { anchors { right: parent.right; rightMargin: 14; verticalCenter: parent.verticalCenter } nombre: "adelante"; rotation: 90; tam: 14; grosor: 2.4 }
            MouseArea { id: qz; anchors.fill: parent; hoverEnabled: true; onClicked: qu.abre() } }
        Letra { Layout.fillWidth: true; font.pixelSize: 13; text: h.m ? "Todo se queda en tu PC. " + (h.ve ? "Puede ver fotos" : "Lee documentos, no fotos") : "" }
        Letra { visible: h.puede; text: "Razonar antes"; font.pixelSize: 14 } Interruptor { visible: h.puede; puesto: h.razona; dice: "Razonar antes de contestar"; onToque: si => h.razona = si }
        Boton { visible: v.count > 0; enabled: !h.ocupado; dice: "Nueva"; onToque: { v.clear(); h.mal = ""; h.guarda() } } }
    ListView { id: l; Layout.fillWidth: true; Layout.fillHeight: true; clip: true; spacing: 12; model: v; boundsBehavior: Flickable.StopAtBounds
        property bool pegado: true; function alFinal() { if (pegado) Qt.callLater(positionViewAtEnd) } onMovementEnded: pegado = atYEnd; onContentHeightChanged: alFinal()
        delegate: Item { id: me; required property int index; required property string quien; required property string texto; required property string pie; readonly property bool mia: quien === "tu"; readonly property bool viva: h.ocupado && index === v.count - 1; width: l.width; height: g.height + (pi.visible ? 24 : 0)
            Rectangle { id: g; width: Math.min(Math.max(tx.implicitWidth, 40) + 34, l.width * 0.8); height: (me.texto ? tx.implicitHeight : 24) + 24; radius: 19; x: me.mia ? l.width - width - 6 : 0; color: me.mia ? "#cce2503a" : "#26ffffff"; border.width: 1; border.color: "#40ffffff"
                TextEdit { id: tx; x: 17; y: 12; width: Math.min(implicitWidth, l.width * 0.8 - 34); text: me.mia ? me.texto : h.limpio(me.texto); textFormat: me.mia ? TextEdit.PlainText : TextEdit.MarkdownText; readOnly: true; selectByMouse: true; wrapMode: TextEdit.Wrap; color: me.mia ? "white" : "#fdf6f2"; font.family: "Onest"; font.pixelSize: 15; selectionColor: "#80000000"; onLinkActivated: u => { if (/^https?:/.test(u)) Qt.openUrlExternally(u) } }
                Row { visible: me.viva && !me.texto; anchors.centerIn: parent; spacing: 6; Repeater { model: 3; Rectangle { id: pu; required property int index; width: 7; height: 7; radius: 4; color: "#ffffff"; SequentialAnimation on opacity { running: me.viva && !me.texto; loops: Animation.Infinite; PauseAnimation { duration: pu.index * 160 } NumberAnimation { from: 0.35; to: 1; duration: 260 } NumberAnimation { to: 0.35; duration: 260 } PauseAnimation { duration: 480 - pu.index * 160 } } } } } }
            Row { id: pi; visible: !me.viva && (me.pie !== "" || !me.mia); y: g.height + 5; x: me.mia ? l.width - width - 12 : 8; spacing: 12
                Letra { text: me.pie; visible: text !== ""; font.pixelSize: 12 } Letra { visible: !me.mia; text: cop.running ? "Copiado" : "Copiar"; font.pixelSize: 12; font.underline: cz.containsMouse; Timer { id: cop; interval: 1500 } MouseArea { id: cz; anchors { fill: parent; margins: -5 } hoverEnabled: true; onClicked: { sis.ponTexto(me.texto); cop.restart() } } Accessible.role: Accessible.Button; Accessible.name: "Copiar la respuesta"; Accessible.onPressAction: { sis.ponTexto(me.texto); cop.restart() } } } }
        Column { visible: l.count === 0; anchors.centerIn: parent; spacing: 14; width: Math.min(560, l.width - 40)
            Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap; text: h.m ? "Pregúntale lo que quieras a " + h.m.nombre : "Primero descarga un modelo"; font.pixelSize: 24; font.weight: Font.DemiBold }
            Letra { visible: !!h.m; width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap; font.pixelSize: 14; text: "Un modelo chico se equivoca con fechas, nombres y cuentas. Revisa lo importante." }
            Boton { visible: !h.m; anchors.horizontalCenter: parent.horizontalCenter; dice: "Ver los recomendados"; fuerte: true; onToque: app.vaA("") }
            Flow { visible: !!h.m; width: parent.width; spacing: 8; Repeater { model: ["Explícame la fotosíntesis fácil", "Escríbeme un mensaje para faltar a clase", "Dame ideas para un proyecto web"]; Boton { required property string modelData; dice: modelData; onToque: h.manda(modelData) } } } } }
    Letra { visible: h.ocupado && h.pensado !== "" && v.count > 0 && !v.get(v.count - 1).texto; Layout.fillWidth: true; font.pixelSize: 13; font.italic: true; elide: Text.ElideLeft; text: "Pensando: " + h.pensado.replace(/\s+/g, " ").slice(-160) }
    Letra { visible: h.mal !== ""; Layout.fillWidth: true; wrapMode: Text.Wrap; text: h.mal; color: "#ffd0c4"; font.pixelSize: 14 }
    Flow { visible: h.adjuntos.length > 0; Layout.fillWidth: true; spacing: 8; Repeater { model: h.adjuntos; Rectangle { id: ad; required property string modelData; required property int index; width: an.implicitWidth + 50; height: 32; radius: 16; color: "#30ffffff"; border.width: 1; border.color: "#40ffffff"; Letra { id: an; x: 14; anchors.verticalCenter: parent.verticalCenter; text: ad.modelData.split("/").pop(); width: Math.min(implicitWidth, 260); font.pixelSize: 13 } Glifo { anchors { right: parent.right; rightMargin: 11; verticalCenter: parent.verticalCenter } nombre: "x"; tam: 13; grosor: 2.6 } MouseArea { anchors.fill: parent; onClicked: h.adjuntos = h.adjuntos.filter((x, i) => i !== ad.index) } Accessible.role: Accessible.Button; Accessible.name: "Quitar " + an.text } } }
    RowLayout { Layout.fillWidth: true; Layout.bottomMargin: 16; spacing: 10; enabled: !!h.m; opacity: h.m ? 1 : 0.5
        Botoncito { glifo: "mas"; dice: "Adjuntar una foto o un documento"; Layout.preferredWidth: 44; Layout.preferredHeight: 44; radius: 22; onToque: elige.open() }
        Campo { id: c; Layout.fillWidth: true; pista: h.ocupado ? "Escribiendo…" : "Escribe aquí"; onAcepta: t => h.manda(t)
            DropArea { anchors.fill: parent; onDropped: d => { if (d.hasUrls) h.adjuntos = h.adjuntos.concat(d.urls.map(u => sis.ruta(u)).filter(x => x)).slice(0, 4) } } }
        Rectangle { Layout.preferredWidth: 46; Layout.preferredHeight: 46; radius: 23; color: "#e2503a"; scale: mz.pressed ? 0.9 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.32 } } Accessible.role: Accessible.Button; Accessible.name: h.ocupado ? "Parar" : "Enviar"; Accessible.onPressAction: h.ocupado ? h.para() : h.manda(c.text.trim())
            Glifo { visible: !h.ocupado; anchors.centerIn: parent; nombre: "enviar"; tam: 22 } Rectangle { visible: h.ocupado; anchors.centerIn: parent; width: 15; height: 15; radius: 4; color: "white" }
            MouseArea { id: mz; anchors.fill: parent; onClicked: h.ocupado ? h.para() : h.manda(c.text.trim()) } } }
}
