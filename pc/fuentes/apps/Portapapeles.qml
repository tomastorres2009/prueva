import QtQuick
import QtQuick.Window
import QtQuick.Layouts
// Lo copiado (Windows + V) y el texto recogido de la pantalla (Windows + Mayús + T). Una hoja que se va sola al tocar afuera.
Window { id: ventana
    function colorPuesto() { const p = String(sis.lee("kdeglobals", "Colors:Window", "DecorationFocus", "226,80,58")).split(","); return Qt.rgba(p[0] / 255, p[1] / 255, p[2] / 255, 1) }
    property color acento: colorPuesto(); readonly property bool vidrio: String(sis.lee("kwinrc", "Plugins", "forceblurEnabled", true)) === "true"
    readonly property bool quieto: Number(sis.lee("kdeglobals", "KDE", "AnimationDurationFactor", 1)) === 0
    readonly property string py: "/usr/bin/python3 -I /usr/lib/onda/portapapeles.py "
    property var todo: []; property bool guarda: true; property bool listo: false; property int elegida: 0; property string recien: ""; property bool seguro: false
    readonly property var leido: recien ? todo.find(x => x.id === recien) || null : null
    readonly property var l: { const q = plano(b.text).split(" ").filter(x => x); return todo.filter(x => q.every(p => plano((x.t || "foto imagen") + " " + rotulo(x)).indexOf(p) >= 0)) }
    function plano(t) { return t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "") }
    readonly property var clases: ({ texto: ["Texto", "nota", "#a58320"], enlace: ["Enlace", "globo", "#2f6fc4"], color: ["Color", "gota", "#d9432f"], pantalla: ["Texto de la pantalla", "recoge", "#1787a8"], imagen: ["Imagen", "foto", "#3f77a6"], archivos: ["Archivos", "carpeta", "#d08a16"], codigo: ["Código", "codigo", "#4a5fa8"] })
    function rotulo(x) { const n = x.que === "archivos" ? x.t.split("\n").length : 0; return x.que === "archivos" ? n === 1 ? "Archivo" : n + " archivos" : (clases[x.que] || clases.texto)[0] }
    function dice(x) { return x.que === "imagen" ? x.an + " × " + x.al : x.que === "archivos" ? x.t.split("\n").map(r => r.split("/").pop()).join(", ") : x.t.trim().replace(/\s+/g, " ").slice(0, 300) }
    function trae(cb) { sis.corre(py + "lista", t => { try { const d = JSON.parse(t); todo = d.l; guarda = d.guarda } catch (e) { } listo = true; if (cb) cb() }) }
    function usa(x) { if (!x) return; sis.corre(py + "pon " + x.id, t => { let r = {}; try { r = JSON.parse(t) } catch (e) { } if (r.error) { trae(); return } sis.llama("org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Alerta", [JSON.stringify({ tipo: "bien", titulo: "Copiado", texto: "Pégalo con Ctrl + V" })]); close() }) }
    function hace(que) { sis.corre(py + que, () => trae()) }
    // Lo que Esparki piensa sobre un texto: resumen, correccion, significado o una pregunta. «piensa:» y la orden, separada por renglones
    property var piensa: null; readonly property var esperas: ({ resume: "Leyendo y resumiendo", corrige: "Corrigiendo", significa: "Buscando en el diccionario", pantalla: "Mirando la ventana", pregunta: "Buscando en tus archivos" })
    function pide(o) { piensa = { titulo: esperas[o[0]] || "Un momento", texto: "", anda: true, de: [] }; sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/pensar.py"].concat(o), t => { let r = {}; try { r = JSON.parse(t.trim().split("\n").pop()) } catch (e) { r = { error: "Esa parte de Onda no contestó" } } piensa = { titulo: r.titulo || "No se pudo", texto: r.texto || r.error || "", de: r.de || [], mal: !!r.error, copiado: !!r.copiado, anda: false } }) }
    onClosing: sis.para("dice")
    function pagina(p) { if (p.startsWith("piensa:")) { pide(p.slice(7).split("\n")); return } piensa = null; recien = p.startsWith("texto-") ? p.slice(6) : ""; trae(() => { elegida = 0; recien ? copia.forceActiveFocus() : b.enfoca() }) }
    title: "Portapapeles"; visible: true; color: "transparent"; flags: Qt.Window | Qt.FramelessWindowHint; width: 470; height: Math.min(620, Screen.desktopAvailableHeight - 60); minimumWidth: width; maximumWidth: width; minimumHeight: height; maximumHeight: height
    Component.onCompleted: { pagina(paginaInicial); sale.start() }
    // El mismo atajo la abre y la cierra
    Connections { target: puerta; function onPide(p) { if (!p && ventana.active) ventana.close(); else { ventana.pagina(p); ventana.raise(); ventana.requestActivate() } } }
    onActiveChanged: if (active) estuvo = true; else if (estuvo) seVa.restart()
    property bool estuvo: false
    Timer { id: seVa; interval: 180; onTriggered: if (!ventana.active) ventana.close() }
    Shortcut { sequences: ["Escape", StandardKey.Close]; onActivated: ventana.close() }
    Shortcut { sequence: "Down"; onActivated: { ventana.elegida = Math.min(ventana.l.length - 1, ventana.elegida + 1); li.positionViewAtIndex(ventana.elegida, ListView.Contain) } } Shortcut { sequence: "Up"; onActivated: { ventana.elegida = Math.max(0, ventana.elegida - 1); li.positionViewAtIndex(ventana.elegida, ListView.Contain) } }
    Rectangle { id: marco; anchors.fill: parent; radius: 28; color: ventana.vidrio ? "#7a2a1440" : "#ff2a1634"; border.width: 1; border.color: "#66ffffff"; transformOrigin: Item.Center
        ParallelAnimation { id: sale; NumberAnimation { target: marco; property: "opacity"; from: 0; to: 1; duration: ventana.quieto ? 0 : 150 } NumberAnimation { target: marco; property: "scale"; from: 0.94; to: 1; duration: ventana.quieto ? 0 : 260; easing.type: Easing.OutBack; easing.overshoot: 0.9 } }
        ColumnLayout { anchors { fill: parent; margins: 20; bottomMargin: 14 } spacing: 12
            RowLayout { Layout.fillWidth: true; Letra { Layout.fillWidth: true; text: ventana.piensa ? ventana.piensa.titulo : ventana.leido ? "Texto de la pantalla" : "Portapapeles"; font.pixelSize: 23; font.weight: Font.DemiBold }
                Botoncito { visible: !ventana.leido && !ventana.piensa; glifo: "recoge"; dice: "Recoger texto de la pantalla"; onToque: { sis.abre(["/usr/bin/python3", "-I", "/usr/lib/onda/portapapeles.py", "recoge"]); ventana.close() } } Botoncito { glifo: "x"; dice: "Cerrar"; onToque: ventana.close() } }
            ColumnLayout { visible: !!ventana.piensa; Layout.fillWidth: true; Layout.fillHeight: true; spacing: 12
                Rectangle { Layout.fillWidth: true; Layout.fillHeight: true; radius: 18; color: "#24ffffff"; border.width: 1; border.color: "#40ffffff"
                    Row { visible: !!ventana.piensa && ventana.piensa.anda; anchors.centerIn: parent; spacing: 9; Repeater { model: 3; Rectangle { required property int index; width: 11; height: 11; radius: 6; color: "#fdf6f2"; opacity: 0.35; SequentialAnimation on opacity { running: !!ventana.piensa && ventana.piensa.anda && !ventana.quieto; loops: Animation.Infinite; PauseAnimation { duration: index * 160 } NumberAnimation { to: 1; duration: 260 } NumberAnimation { to: 0.35; duration: 420 } PauseAnimation { duration: 480 - index * 160 } } } } }
                    Flickable { id: fp; anchors { fill: parent; margins: 16 } clip: true; contentHeight: ep.height; boundsBehavior: Flickable.StopAtBounds
                        TextEdit { id: ep; width: fp.width; readOnly: true; selectByMouse: true; wrapMode: TextEdit.Wrap; textFormat: TextEdit.PlainText; text: ventana.piensa ? ventana.piensa.texto : ""; color: "#fff"; font.family: "Onest"; font.pixelSize: 16; selectionColor: ventana.acento; Accessible.name: "Respuesta" } } }
                Letra { visible: !!ventana.piensa && ventana.piensa.de && ventana.piensa.de.length > 0; Layout.fillWidth: true; wrapMode: Text.Wrap; maximumLineCount: 2; font.pixelSize: 13; opacity: 0.85; text: ventana.piensa && ventana.piensa.de ? "De " + ventana.piensa.de.map(x => x.split("/").pop()).join(", ") : "" }
                Flow { visible: !!ventana.piensa && !ventana.piensa.anda && !ventana.piensa.mal; Layout.fillWidth: true; spacing: 8
                    Boton { id: cp; dice: ventana.piensa && ventana.piensa.copiado ? "Ya está copiado" : "Copiar"; fuerte: true; onToque: { sis.ponTexto(ep.selectedText || ep.text); cp.dice = "Copiado" } } Boton { id: oi; property bool lee: false; dice: lee ? "Callar" : "Oír"; onToque: { if (lee) sis.para("dice"); else sis.entrega("dice", ["/usr/bin/python3", "-I", "/usr/lib/onda/traductor.py", "dice"], ep.selectedText || ep.text); lee = !lee } Connections { target: sis; function onTermino(id, c) { if (id === "dice") oi.lee = false } } }
                    Boton { dice: "Guardar en Notas"; onToque: { sis.ejecuta(["onda", "nota", ventana.piensa.titulo + ": " + ep.text]); dice = "Guardado" } } }
                Boton { visible: !!ventana.piensa && !!ventana.piensa.mal && ventana.piensa.texto.indexOf("modelo de IA") >= 0; dice: "Elegir un modelo"; fuerte: true; onToque: { sis.abre(["onda-esparki", "modelos"]); ventana.close() } } }
            // Lo que se acaba de leer
            ColumnLayout { visible: !!ventana.leido && !ventana.piensa; Layout.fillWidth: true; Layout.fillHeight: true; spacing: 12
                Rectangle { Layout.fillWidth: true; Layout.fillHeight: true; radius: 18; color: "#24ffffff"; border.width: 1; border.color: ed.activeFocus ? "#b0ffffff" : "#40ffffff"
                    Flickable { id: fl; anchors { fill: parent; margins: 14 } clip: true; contentHeight: ed.height; boundsBehavior: Flickable.StopAtBounds
                        TextEdit { id: ed; width: fl.width; text: ventana.leido ? ventana.leido.t : ""; color: "#fff"; font.family: "Onest"; font.pixelSize: 16; wrapMode: TextEdit.Wrap; selectByMouse: true; selectionColor: ventana.acento; Accessible.name: "Texto leído. Puedes corregirlo"
                            onCursorRectangleChanged: { if (cursorRectangle.y < fl.contentY) fl.contentY = cursorRectangle.y; else if (cursorRectangle.y + cursorRectangle.height > fl.contentY + fl.height) fl.contentY = cursorRectangle.y + cursorRectangle.height - fl.height } } } }
                Letra { Layout.fillWidth: true; wrapMode: Text.Wrap; font.pixelSize: 13; opacity: 0.85; text: "Ya está copiado. Si algo quedó mal leído, corrígelo aquí y vuelve a copiar." }
                Flow { id: hace; Layout.fillWidth: true; spacing: 8; readonly property string que: ed.selectedText || ed.text; readonly property var enlace: que.match(/https?:\/\/[^\s]+|www\.[^\s]+/)
                    Boton { id: copia; dice: ed.selectedText ? "Copiar lo marcado" : "Copiar"; fuerte: true; onToque: { sis.ponTexto(hace.que); hecho.start() } SequentialAnimation { id: hecho; ScriptAction { script: copia.dice = "Copiado" } PauseAnimation { duration: 1400 } ScriptAction { script: copia.dice = Qt.binding(() => ed.selectedText ? "Copiar lo marcado" : "Copiar") } } }
                    Boton { dice: "Buscar en la web"; onToque: { Qt.openUrlExternally("https://www.google.com/search?q=" + encodeURIComponent(hace.que.slice(0, 400))); ventana.close() } }
                    Boton { dice: "Traducir"; onToque: { sis.abre(["onda-traductor", hace.que.slice(0, 5000)]); ventana.close() } }
                    Boton { visible: !!hace.enlace; dice: "Abrir el enlace"; onToque: { const u = hace.enlace[0].replace(/[).,;]+$/, ""); Qt.openUrlExternally(u.startsWith("http") ? u : "https://" + u); ventana.close() } }
                    Boton { dice: "Todo lo copiado"; onToque: ventana.pagina("") } } }
            Campo { id: b; visible: !ventana.leido && !ventana.piensa; Layout.fillWidth: true; pista: "Buscar en lo copiado"; onTextChanged: ventana.elegida = 0; onAcepta: ventana.usa(ventana.l[ventana.elegida]) }
            ListView { id: li; visible: !ventana.leido && !ventana.piensa; Layout.fillWidth: true; Layout.fillHeight: true; clip: true; spacing: 8; model: ventana.l; boundsBehavior: Flickable.StopAtBounds
                delegate: Rectangle { id: f; required property var modelData; required property int index; readonly property bool esta: index === ventana.elegida; readonly property var c: ventana.clases[modelData.que] || ventana.clases.texto; readonly property bool encima: z.containsMouse || h1.hovered
                    width: li.width; height: modelData.que === "imagen" ? 104 : 72; radius: 18; color: esta ? "#59ffffff" : encima ? "#30ffffff" : "#1fffffff"; border.width: 1; border.color: esta ? "#80ffffff" : "#33ffffff"; Behavior on color { ColorAnimation { duration: 120 } }
                    Accessible.role: Accessible.ListItem; Accessible.name: ventana.rotulo(modelData) + ": " + ventana.dice(modelData); Accessible.onPressAction: ventana.usa(modelData)
                    HoverHandler { id: h1 } MouseArea { id: z; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onEntered: ventana.elegida = f.index; onClicked: ventana.usa(f.modelData) }
                    Loseta { x: 14; anchors.verticalCenter: parent.verticalCenter; lado: 42; glifo: f.c[1]; tono: f.modelData.que === "color" ? f.modelData.t.trim() : f.c[2] }
                    Column { x: 70; width: parent.width - 70 - (f.encima || f.modelData.fijo ? 92 : 16); anchors.verticalCenter: parent.verticalCenter; spacing: 3
                        Letra { width: parent.width; text: ventana.rotulo(f.modelData); font.pixelSize: 13; opacity: 0.85 }
                        Letra { visible: f.modelData.que !== "imagen"; width: parent.width; text: ventana.dice(f.modelData); font.pixelSize: 15; font.weight: Font.DemiBold; textFormat: Text.PlainText }
                        Image { visible: f.modelData.que === "imagen"; height: 58; width: Math.min(parent.width, 58 * f.modelData.an / Math.max(1, f.modelData.al)); source: f.modelData.f ? sis.direccion(f.modelData.f) : ""; sourceSize.height: 116; fillMode: Image.PreserveAspectCrop; asynchronous: true } }
                    Row { anchors { right: parent.right; rightMargin: 12; verticalCenter: parent.verticalCenter } spacing: 6
                        Botoncito { visible: f.encima || !!f.modelData.fijo; glifo: "pin"; dice: f.modelData.fijo ? "Dejar de fijar" : "Fijar"; color: f.modelData.fijo ? ventana.acento : "#2affffff"; tinta: f.modelData.fijo ? "white" : "#ffffff"; onToque: ventana.hace("fija " + f.modelData.id + (f.modelData.fijo ? " no" : " si")) } Botoncito { visible: f.encima; glifo: "papelera"; dice: "Quitar"; onToque: ventana.hace("borra " + f.modelData.id) } } }
                Letra { visible: ventana.listo && !ventana.l.length; anchors.centerIn: parent; width: parent.width - 60; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap; text: b.text ? "No encontré nada con eso" : ventana.guarda ? "Copia algo y aparece aquí" : "No estoy guardando lo que copias"; opacity: 0.85 } }
            RowLayout { visible: !ventana.leido && !ventana.piensa; Layout.fillWidth: true; spacing: 8
                Rectangle { implicitWidth: ta.implicitWidth + 20; implicitHeight: 28; radius: 9; color: "#33ffffff"; Letra { id: ta; anchors.centerIn: parent; text: "Windows + V"; font.pixelSize: 13; font.weight: Font.DemiBold } }
                Letra { Layout.fillWidth: true; text: ventana.guarda ? "Las claves no se guardan" : "Guardar lo copiado"; font.pixelSize: 13; opacity: 0.85; horizontalAlignment: Text.AlignRight }
                Boton { visible: ventana.guarda && ventana.todo.some(x => !x.fijo); dice: ventana.seguro ? "¿Vaciar?" : "Vaciar"; fuerte: ventana.seguro; onToque: if (ventana.seguro) { ventana.seguro = false; ventana.hace("vacia") } else { ventana.seguro = true; duda.restart() } Timer { id: duda; interval: 2600; onTriggered: ventana.seguro = false } }
                Interruptor { puesto: ventana.guarda; dice: "Guardar lo que copio"; onToque: v => ventana.hace("guarda " + (v ? "si" : "no")) } } } }
}
