import QtQuick
import QtQuick.Layouts
import QtQuick.Dialogs
// Formatear una memoria o grabarle un sistema. Solo salen las que se pueden desconectar: nunca el disco de la PC.
Hoja { id: h
    property var l: []; property bool listo: false; property string cual: ""; property string como: "todo"; property bool seguro: false
    property bool anda: false; property string paso: ""; property real parte: 0; property string dijo: ""; property bool mal: false; property string ruta: ""
    readonly property var d: l.find(x => x.id === cual) || null; readonly property bool graba: app.imagen !== ""
    function mide(b) { return b >= 1e9 ? (b / 1e9).toLocaleString(Qt.locale(), "f", b < 1e10 ? 1 : 0) + " GB" : Math.round(b / 1e6) + " MB" }
    function mira() { if (anda) return; app.hace(["usb"], r => { listo = true; if (!r.l) return; l = r.l; if (!l.some(x => x.id === cual)) { cual = l.length === 1 ? l[0].id : ""; seguro = false } }) }
    function empieza() { if (!d) return; if (!seguro) { seguro = true; duda.restart(); return } seguro = false; dijo = ""; ruta = ""; mal = false; anda = true; parte = 0; paso = "Empezando"; sis.sigue("usb", app.py.concat(graba ? ["graba", cual, app.imagen] : ["formatea", cual, como, nom.text.trim() || "Mi USB"])) }
    Timer { id: duda; interval: 6000; onTriggered: h.seguro = false }
    Timer { interval: 2500; running: app.active; repeat: true; triggeredOnStart: true; onTriggered: h.mira() }
    onComoChanged: seguro = false; onCualChanged: seguro = false
    Connections { target: sis
        function onLinea(id, t) { if (id !== "usb") return; let r; try { r = JSON.parse(t) } catch (e) { return } if (r.paso) { h.paso = r.paso; h.parte = r.parte || 0 } else if (r.error) { h.mal = true; h.dijo = r.error } else if (r.listo) { h.dijo = h.graba ? "Lista para encender una PC con ella. Ya la puedes sacar" : "«" + r.nombre + "» quedó lista"; h.ruta = r.ruta || ""; app.imagen = "" } }
        function onTermino(id, c) { if (id !== "usb") return; h.anda = false; if (c !== 0 && !h.dijo) { h.mal = true; h.dijo = "No se terminó. Vuelve a probar" } h.mira() } }
    FileDialog { id: elige; title: "Elige la imagen del sistema"; nameFilters: ["Imágenes de disco (*.iso *.img)"]; onAccepted: app.imagen = sis.ruta(selectedFile) }
    arriba: Rectangle { visible: h.anda || h.dijo !== ""; Layout.fillWidth: true; implicitHeight: 92; radius: 22; color: h.mal ? "#40b8461a" : "#1affffff"; border.width: 1; border.color: "#40ffffff"
        Loseta { id: lo; x: 20; lado: 46; anchors.verticalCenter: parent.verticalCenter; glifo: h.anda ? "usb" : h.mal ? "alerta" : "si"; tono: h.anda ? "#3f77a6" : h.mal ? "#b8461a" : "#1f8a66" }
        Column { anchors { left: lo.right; leftMargin: 16; right: ab.visible ? ab.left : parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter } spacing: 7
            Letra { width: parent.width; wrapMode: Text.WordWrap; maximumLineCount: 2; font.pixelSize: 17; font.weight: Font.DemiBold; text: h.anda ? h.paso + (h.graba ? ", " + Math.floor(h.parte * 100) + " %" : "") : h.dijo }
            Rectangle { visible: h.anda; width: parent.width; height: 7; radius: 3.5; color: "#30ffffff"; Rectangle { height: 7; radius: 3.5; color: app.acento; width: parent.width * h.parte; Behavior on width { NumberAnimation { duration: 300 } } } }
            Letra { visible: h.anda; width: parent.width; font.pixelSize: 13; opacity: 0.94; text: "No la saques ni apagues la PC" } }
        Boton { id: ab; visible: !h.anda && h.ruta !== ""; anchors { right: parent.right; rightMargin: 20; verticalCenter: parent.verticalCenter } dice: "Abrirla"; fuerte: true; onToque: sis.abre(["onda-archivos", h.ruta]) } }
    izquierda: Tarjeta { titulo: "¿Cuál memoria?"
        Repeater { model: h.l
            Item { id: u; required property var modelData; readonly property bool esta: h.cual === modelData.id; Layout.fillWidth: true; implicitHeight: 66; enabled: !h.anda
                Rectangle { anchors { fill: parent; topMargin: 4; bottomMargin: 4 } radius: 16; color: u.esta ? "#40ffffff" : mu.containsMouse ? "#24ffffff" : "#12ffffff"; border.width: 1; border.color: u.esta ? "#90ffffff" : "#30ffffff" }
                Loseta { id: lu; x: 12; lado: 36; anchors.verticalCenter: parent.verticalCenter; glifo: "usb"; tono: "#3f77a6" }
                Column { anchors { left: lu.right; leftMargin: 12; right: parent.right; rightMargin: 14; verticalCenter: parent.verticalCenter } Letra { width: parent.width; text: u.modelData.nombres.join(", ") || u.modelData.modelo; font.weight: Font.DemiBold } Letra { width: parent.width; font.pixelSize: 13; opacity: 0.94; text: h.mide(u.modelData.tam) + (u.modelData.nombres.length ? ", " + u.modelData.modelo : "") + (u.modelData.candado ? ", protegida" : "") } }
                Accessible.role: Accessible.RadioButton; Accessible.name: u.modelData.modelo; Accessible.checked: esta; activeFocusOnTab: true; Keys.onSpacePressed: h.cual = modelData.id
                MouseArea { id: mu; anchors.fill: parent; hoverEnabled: true; onClicked: h.cual = u.modelData.id } } }
        Letra { visible: !h.l.length; Layout.fillWidth: true; Layout.bottomMargin: 14; wrapMode: Text.WordWrap; opacity: 0.94; text: h.listo ? "Conecta una memoria USB, un disco externo o una tarjeta" : "Buscando…" }
        Letra { visible: h.l.length > 0; Layout.fillWidth: true; Layout.topMargin: 4; Layout.bottomMargin: 12; wrapMode: Text.WordWrap; font.pixelSize: 13; opacity: 0.94; text: "El disco de tu PC no sale aquí, para que no lo borres por error." } }
    derecha: Tarjeta { titulo: "¿Qué hago con ella?"
        Segmentos { Layout.fillWidth: true; Layout.bottomMargin: 8; enabled: !h.anda; opciones: [{ id: "f", dice: "Formatear" }, { id: "g", dice: "Grabar un sistema" }]; elegida: h.graba ? "g" : "f"; onToque: v => { h.seguro = false; if (v === "g") elige.open(); else app.imagen = "" } }
        Repeater { model: h.graba ? [] : [["todo", "Para todo", "Windows, Mac, Linux, celulares y teles nuevas"], ["fat", "Para aparatos viejos", "Radios de carro, consolas. Archivos de hasta 4 GB"], ["linux", "Solo para Linux", "Guarda permisos. Windows no la abre"]]
            Fila { id: q; required property var modelData; required property int index; linea: index > 0; dice: modelData[1]; abajo: modelData[2]; flecha: true; onToque: if (!h.anda) h.como = modelData[0]; Glifo { visible: h.como === q.modelData[0]; nombre: "si"; tam: 17; grosor: 2.8; tinta: "#7be3b4"; anchors.verticalCenter: parent ? parent.verticalCenter : undefined } } }
        Campo { id: nom; visible: !h.graba; Layout.fillWidth: true; Layout.topMargin: 8; pista: "Nombre: Mi USB"; enabled: !h.anda }
        Fila { visible: h.graba; linea: false; dice: app.imagen.split("/").pop(); abajo: "La PC podrá encender con esta memoria"; Boton { dice: "Cambiar"; enabled: !h.anda; onToque: elige.open() } }
        Letra { visible: h.d !== null; Layout.fillWidth: true; Layout.topMargin: 8; wrapMode: Text.WordWrap; font.pixelSize: 14; text: h.d ? "Se borra todo lo que hay en «" + (h.d.nombres.join(", ") || h.d.modelo) + "», y no se puede recuperar." : "" }
        Boton { Layout.topMargin: 6; Layout.bottomMargin: 14; Layout.alignment: Qt.AlignRight; enabled: !h.anda && h.d !== null && !h.d.candado; fuerte: true; color: h.seguro ? "#c8372a" : app.acento; dice: h.seguro ? "Sí, borrarla" : h.graba ? "Grabar" : "Formatear"; onToque: h.empieza() } }
}
