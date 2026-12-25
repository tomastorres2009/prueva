import QtQuick
import QtQuick.Window
// Notas: cada una es un archivo de texto en Documentos/Notas. «Pegar» deja una hojita siempre a la vista.
Ventana { id: app
    readonly property var ventana: app   // lo que se dibuja aqui mismo (botones) la busca con este nombre
    nombre: "Notas"; prefijo: "J"; lado: false; buscador: ""; width: 940; height: 620
    property var l: null; property string cual: ""; property string error: ""; property var pegadas: []; property var pendiente: ({})
    readonly property var esta: (l || []).find(x => x.id === cual) || null
    function manda(a, cb) { sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/notas.py"].concat(a), t => { let r = {}; try { r = JSON.parse(t) } catch (e) { r = { error: "No pude abrir las notas" } } error = r.error || ""; if (cb) cb(r) }) }
    // Lo que se esta escribiendo y aun no llega al disco manda sobre lo que diga la lista
    function trae(cb) { manda(["lista"], r => { if (r.l) { l = r.l.map(x => pendiente[x.id] !== undefined ? Object.assign({}, x, { todo: pendiente[x.id] }) : x); if (!esta) cual = l.length ? l[0].id : "" } if (cb) cb() }) }
    function nueva() { manda(["nueva"], r => { if (r.id) trae(() => { cual = r.id; escribe() }) }) }
    signal escribe()
    function cambia(id, t) { if (!id) return; pendiente[id] = t; const s = t.split("\n").map(x => x.trim()).filter(x => x); l = l.map(x => x.id === id ? Object.assign({}, x, { todo: t, titulo: (s[0] || "Nota nueva").slice(0, 80), resto: s.slice(1).join(" ").slice(0, 140) }) : x); guarda.restart() }
    function baja() { for (const id in pendiente) { const t = pendiente[id]; delete pendiente[id]; sis.entrega("nota-" + id, ["/usr/bin/python3", "-I", "/usr/lib/onda/notas.py", "guarda", id], t) } }
    Timer { id: guarda; interval: 600; onTriggered: app.baja() }
    Connections { target: sis; function onTermino(id, c) { if (id.startsWith("nota-") && c) app.error = "No pude guardar. Revisa que haya espacio en el disco" } }
    function borra(id) { delete pendiente[id]; despega(id); manda(["borra", id], () => trae()) }
    function pega(id) { if (pegadas.indexOf(id) < 0) pegadas = pegadas.concat([id]) } function despega(id) { pegadas = pegadas.filter(x => x !== id) }
    onClosing: baja(); onActiveChanged: if (active) trae(); else baja()
    Component.onCompleted: trae(() => { if (paginaInicial === "nueva") nueva() })
    Connections { target: puerta; function onPide(p) { app.show(); app.trae(() => { if (p === "nueva") app.nueva() }) } }
    Shortcut { sequence: StandardKey.New; onActivated: app.nueva() }
    // Pasa por aqui cada letra: por eso se guarda por indice y no se vuelve a armar la ventana
    Instantiator { model: app.pegadas; delegate: Window { id: w; required property string modelData; readonly property var n: (app.l || []).find(x => x.id === modelData) || null
        title: n ? n.titulo : "Nota"; visible: true; width: 290; height: 260; minimumWidth: 200; minimumHeight: 150; color: "transparent"; flags: Qt.Window | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
        Rectangle { anchors.fill: parent; radius: 22; color: app.vidrio ? "#b38a6a14" : "#ff7a5e14"; border.width: 1; border.color: "#73ffffff"
            DragHandler { target: null; onActiveChanged: if (active) w.startSystemMove() }
            Letra { x: 18; y: 15; width: parent.width - 100; text: w.title; font.pixelSize: 15; font.weight: Font.DemiBold }
            Row { anchors { right: parent.right; top: parent.top; margins: 9 } spacing: 6; Botoncito { glifo: "nota"; dice: "Abrir en Notas"; onToque: { app.cual = w.modelData; app.show(); app.raise(); app.requestActivate() } } Botoncito { glifo: "x"; dice: "Despegar"; onToque: { app.baja(); app.despega(w.modelData) } } }
            Flickable { id: pf; anchors { fill: parent; margins: 18; topMargin: 50 } clip: true; contentHeight: pt.height; boundsBehavior: Flickable.StopAtBounds
                TextEdit { id: pt; width: pf.width; height: Math.max(implicitHeight, pf.height); wrapMode: TextEdit.Wrap; textFormat: TextEdit.PlainText; color: "#fff"; font.family: "Onest"; font.pixelSize: 15; selectByMouse: true; selectionColor: app.acento; Accessible.name: "Nota pegada"; readonly property string fuera: w.n ? w.n.todo : ""; onFueraChanged: if (fuera !== text) text = fuera; Component.onCompleted: text = fuera; onTextChanged: if (activeFocus && w.n && text !== fuera) app.cambia(w.modelData, text)
                    onCursorRectangleChanged: { if (cursorRectangle.y < pf.contentY) pf.contentY = cursorRectangle.y; else if (cursorRectangle.y + cursorRectangle.height > pf.contentY + pf.height) pf.contentY = cursorRectangle.y + cursorRectangle.height - pf.height } } }
            MouseArea { width: 22; height: 22; anchors { right: parent.right; bottom: parent.bottom } cursorShape: Qt.SizeFDiagCursor; onPressed: w.startSystemResize(Qt.RightEdge | Qt.BottomEdge) } }
        onClosing: app.despega(modelData) } }
}
