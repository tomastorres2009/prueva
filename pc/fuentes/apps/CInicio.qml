import QtQuick
import QtQuick.Layouts
import QtQuick.Dialogs
Item { id: h
    property string por: "wifi"
    readonly property var lista: por === "wifi" ? app.cerca.wifi : por === "bt" ? app.cerca.bt : por === "cable" ? app.cerca.cable : []
    readonly property var filas: app.cola.length ? app.cola : app.elegidos.map(r => ({ nombre: r.replace(/\/$/, "").split("/").pop(), total: 0, hecho: 0, fase: "espera", ruta: r }))
    function dibujo(n) { return /\.(mp4|mkv|mov|avi|webm)$/i.test(n) ? ["camara", "#6b45a8"] : /\.(jpe?g|png|webp|gif|heic|svg)$/i.test(n) ? ["foto", "#3f77a6"] : /\.(mp3|ogg|flac|wav|m4a|opus)$/i.test(n) ? ["musica", "#c23a58"] : /\.(zip|rar|7z|tar|gz|xz)$/i.test(n) ? ["caja", "#a58320"] : /\.[a-z0-9]+$/i.test(n) ? ["nota", "#2f73c4"] : ["carpeta", "#d08a16"] }
    function detalle(f) { if (f.texto) return f.texto; if (f.fase === "revisa") return "Defensa lo está revisando"; if (f.fase === "listo") return (f.llega ? "Recibido, " : "") + app.tam(f.total); if (f.fase === "error") return "No se pudo"
        const s = (Date.now() - f.desde) / 1000; return f.fase === "va" && s > 0.6 ? app.tam(f.total) + ", a " + app.tam(f.hecho / s) + " por segundo" : f.total ? app.tam(f.total) : "En espera" }
    FileDialog { id: elige; title: "Elige qué compartir"; fileMode: FileDialog.OpenFiles; onAccepted: app.suma(selectedFiles.map(app.ruta)) }
    DropArea { id: cae; anchors.fill: parent; keys: ["text/uri-list"]; onDropped: d => { app.suma(d.urls.map(app.ruta)); d.accept(Qt.CopyAction) } }
    RowLayout { anchors.fill: parent; anchors.bottomMargin: 22; spacing: 18
        ColumnLayout { Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 62; spacing: 14
            Segmentos { Layout.fillWidth: true; elegida: h.por; opciones: [{ id: "wifi", dice: "Wifi" }, { id: "bt", dice: "Bluetooth" }, { id: "cable", dice: "Cable" }, { id: "qr", dice: "Código QR" }]; onToque: id => { h.por = id; if (id === "qr" && !app.enlace) app.abreQr() } }
            RowLayout { visible: h.lista.length > 0; Layout.fillWidth: true; spacing: 12; uniformCellSizes: true
                Repeater { model: h.lista.slice(0, 4)
                    Rectangle { id: eq; required property var modelData; Layout.fillWidth: true; implicitHeight: 132; radius: 20; color: z.containsMouse ? "#40ffffff" : "#1fffffff"; border.width: activeFocus ? 2 : 1; border.color: activeFocus ? "#ffffff" : "#40ffffff"; scale: z.pressed ? 0.96 : 1; opacity: app.enviando ? 0.6 : 1
                        Behavior on color { ColorAnimation { duration: 140 } } Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } }
                        function va() { app.manda(h.por, modelData.id) }
                        activeFocusOnTab: true; Keys.onReturnPressed: va(); Keys.onSpacePressed: va(); Accessible.role: Accessible.Button; Accessible.name: "Enviar a " + modelData.nombre; Accessible.onPressAction: va()
                        Rectangle { id: bola; y: 16; anchors.horizontalCenter: parent.horizontalCenter; width: 54; height: 54; radius: 27; border.width: 1; border.color: "#73ffffff"; readonly property color tono: h.por === "cable" ? "#c98414" : h.por === "bt" ? "#2f73c4" : "#d9432f"
                            gradient: Gradient { GradientStop { position: 0; color: Qt.lighter(bola.tono, 1.3) } GradientStop { position: 0.7; color: bola.tono } }
                            Glifo { anchors.centerIn: parent; tam: 27; nombre: h.por === "cable" ? "usb" : h.por === "bt" ? "bt" : "equipo" } }
                        Letra { anchors { top: bola.bottom; topMargin: 9; left: parent.left; right: parent.right; margins: 8 } horizontalAlignment: Text.AlignHCenter; text: eq.modelData.nombre; font.weight: Font.DemiBold }
                        Letra { anchors { bottom: parent.bottom; bottomMargin: 10; left: parent.left; right: parent.right } horizontalAlignment: Text.AlignHCenter; text: eq.modelData.sub || "Toca para enviar"; font.pixelSize: 13; opacity: 0.85 }
                        MouseArea { id: z; anchors.fill: parent; hoverEnabled: true; enabled: !app.enviando; onClicked: eq.va() } } } }
            Tarjeta { visible: h.lista.length === 0 && h.por !== "qr"
                Letra { Layout.fillWidth: true; wrapMode: Text.Wrap; font.weight: Font.DemiBold; text: h.por === "wifi" ? "Aún no hay equipos conectados" : h.por === "bt" ? (app.cerca.bluetooth ? "No hay celulares emparejados" : "No veo Bluetooth en esta PC") : app.cerca.celular ? "Tu celular está conectado" : "No hay memorias conectadas" }
                Letra { Layout.fillWidth: true; Layout.topMargin: 4; wrapMode: Text.Wrap; font.pixelSize: 14; font.weight: Font.Normal; opacity: 0.88; text: h.por === "wifi" ? "Empareja tu celular con la app KDE Connect, o usa el código QR: no hay que instalar nada." : h.por === "bt" ? "Empareja el celular una vez y después aparece aquí." : "Conecta una memoria, o el celular con su cable y elige «Transferir archivos»." }
                Boton { Layout.topMargin: 12; Layout.bottomMargin: 12; dice: h.por === "wifi" ? "Emparejar" : h.por === "bt" ? "Emparejar" : "Abrir el celular"; onToque: sis.abre(h.por === "wifi" ? ["kdeconnect-app"] : h.por === "bt" ? ["kcmshell6", "kcm_bluetooth"] : ["dolphin", "mtp:/"]) } }
            Rectangle { Layout.fillWidth: true; Layout.fillHeight: true; radius: 20; color: cae.containsDrag ? "#40ffffff" : "#14ffffff"; border.width: cae.containsDrag ? 2 : 1; border.color: cae.containsDrag ? "#ffffff" : "#38ffffff"; clip: true; Behavior on color { ColorAnimation { duration: 140 } }
                ListView { id: ls; anchors { fill: parent; margins: 10; bottomMargin: 58 } spacing: 8; clip: true; model: h.filas; boundsBehavior: Flickable.StopAtBounds
                    delegate: Rectangle { id: fi; required property var modelData; readonly property var d: h.dibujo(modelData.nombre); width: ls.width; height: 62; radius: 16; color: "#1fffffff"; border.width: 1; border.color: "#33ffffff"
                        readonly property real parte: modelData.total ? modelData.hecho / modelData.total : 0
                        Loseta { x: 12; lado: 38; glifo: fi.d[0]; tono: fi.d[1]; anchors.verticalCenter: parent.verticalCenter }
                        Column { anchors { left: parent.left; leftMargin: 62; right: parent.right; rightMargin: 74; verticalCenter: parent.verticalCenter } spacing: 2
                            Letra { width: parent.width; text: fi.modelData.nombre.split("/").pop(); font.weight: Font.DemiBold; elide: Text.ElideMiddle }
                            Letra { width: parent.width; text: h.detalle(fi.modelData); font.pixelSize: 13; font.weight: Font.Normal; opacity: 0.88 }
                            Rectangle { visible: fi.modelData.fase === "va"; width: parent.width; height: 5; radius: 2.5; color: "#40ffffff"; Rectangle { width: parent.width * fi.parte; height: 5; radius: 2.5; color: "#ff8a66"; Behavior on width { NumberAnimation { duration: 200 } } } } }
                        Letra { visible: fi.modelData.fase === "va"; anchors { right: parent.right; rightMargin: 16; verticalCenter: parent.verticalCenter } text: Math.round(fi.parte * 100) + " %"; font.weight: Font.DemiBold }
                        Glifo { visible: fi.modelData.fase === "listo" || fi.modelData.fase === "error"; anchors { right: parent.right; rightMargin: 20; verticalCenter: parent.verticalCenter } nombre: fi.modelData.fase === "listo" ? "si" : "alerta"; tam: 22; grosor: 2.3 }
                        Botoncito { visible: !app.cola.length; anchors { right: parent.right; rightMargin: 12; verticalCenter: parent.verticalCenter } glifo: "x"; dice: "Quitar " + fi.modelData.nombre; onToque: app.elegidos = app.elegidos.filter(r => r !== fi.modelData.ruta) } } }
                Letra { visible: !h.filas.length; anchors { centerIn: parent; verticalCenterOffset: -22 } text: "Arrastra aquí lo que quieras enviar"; opacity: 0.88 }
                Letra { anchors { left: parent.left; leftMargin: 18; right: bots.left; rightMargin: 12; bottom: parent.bottom; bottomMargin: 20 } text: app.nota; font.pixelSize: 14 }
                Row { id: bots; spacing: 10; anchors { right: parent.right; bottom: parent.bottom; margins: 12 }
                    Boton { visible: app.enviando; dice: "Detener"; onToque: sis.para("envio") }
                    Boton { visible: !app.enviando && app.elegidos.length > 0; dice: "Quitar todo"; onToque: { app.elegidos = []; app.cola = []; if (app.enlace) app.abreQr() } }
                    Boton { visible: !app.enviando; dice: "Elegir archivos"; fuerte: !app.elegidos.length; onToque: elige.open() } } } }
        ColumnLayout { Layout.fillWidth: true; Layout.preferredWidth: 38; Layout.alignment: Qt.AlignTop; spacing: 14
            Tarjeta { titulo: "Sin app en el otro equipo"
                RowLayout { visible: !!app.enlace; Layout.fillWidth: true; Layout.bottomMargin: 12; spacing: 16
                    Rectangle { implicitWidth: 172; implicitHeight: 172; radius: 14; color: "#ffffff"; Accessible.role: Accessible.Graphic; Accessible.name: "Código QR del enlace"
                        Canvas { id: qr; anchors.fill: parent; anchors.margins: 13; property var m: app.enlace ? app.enlace.qr : []; onMChanged: requestPaint()
                            onPaint: { const c = getContext("2d"); c.reset(); if (!m.length) return; const k = Math.floor(width / m.length), o = Math.floor((width - k * m.length) / 2); c.fillStyle = "#1b1030"; for (let y = 0; y < m.length; y++) for (let x = 0; x < m.length; x++) if (m[y][x] === "1") c.fillRect(o + x * k, o + y * k, k, k) } } }
                    ColumnLayout { Layout.fillWidth: true; spacing: 5
                        Letra { Layout.fillWidth: true; wrapMode: Text.Wrap; text: app.elegidos.length ? "Escanea y descarga" : "Escanea y envía"; font.pixelSize: 17; font.weight: Font.DemiBold }
                        Letra { Layout.fillWidth: true; wrapMode: Text.Wrap; font.pixelSize: 14; font.weight: Font.Normal; opacity: 0.88; text: "Los dos en el mismo wifi. Se apaga solo a los 10 minutos sin uso." }
                        Boton { Layout.topMargin: 4; dice: "Apagar"; onToque: app.cierraQr() } } }
                Letra { visible: !app.enlace; Layout.fillWidth: true; wrapMode: Text.Wrap; font.pixelSize: 14; font.weight: Font.Normal; opacity: 0.88; text: "Un código para bajar o subir archivos desde el navegador de cualquier celular en tu wifi." }
                Boton { visible: !app.enlace; Layout.topMargin: 12; Layout.bottomMargin: 12; dice: "Crear código"; onToque: { h.por = "qr"; app.abreQr() } } }
            Tarjeta { titulo: "Recibir"
                Fila { dice: "Guardar en"; valor: app.enlace ? app.enlace.destino.split("/").pop() : "Descargas"; flecha: true; onToque: sis.corre('xdg-open "$(xdg-user-dir DOWNLOAD)"') }
                Fila { dice: "Revisar con Defensa"; valor: sis.existe("/usr/bin/clamdscan") ? "Siempre" : "Sin antivirus" }
                Fila { dice: "Celulares emparejados"; flecha: true; onToque: sis.abre(["kdeconnect-app"]) }
                Fila { dice: "Tu dirección"; valor: app.cerca.ip || "Sin red" } } } }
}
