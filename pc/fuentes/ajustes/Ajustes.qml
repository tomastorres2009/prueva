import QtQuick
import QtQuick.Window
import QtQuick.Layouts

Window {
    id: ventana
    property color acento: { const p = String(sis.lee("kdeglobals", "Colors:Window", "DecorationFocus", "226,80,58")).split(","); return Qt.rgba(p[0] / 255, p[1] / 255, p[2] / 255, 1) }
    // Sin el efecto de KWin no hay desenfoque: el fondo pasa a ser solido para que se lea.
    property bool vidrio: String(sis.lee("kwinrc", "Plugins", "forceblurEnabled", true)) === "true"
    function ponVidrio(si) { vidrio = si; sis.efecto("forceblur", si); sis.pon("plasmarc", "Theme", "name", si ? "onda" : "onda-solido") }
    property string pagina: ""
    onPaginaChanged: menu.cierra()
    readonly property var secciones: [
        { id: "red", dice: "Red y Bluetooth", glifo: "wifi", tono: "#2f73c4", sub: "Wifi, dispositivos, datos", busca: "internet wifi clave vpn avion compartir celular bluetooth auriculares proxy" },
        { id: "apariencia", dice: "Apariencia", glifo: "gota", tono: "#a8407f", sub: "Vidrio, colores, fondos", busca: "tema fondo video wallpaper color vidrio desenfoque esquinas barra tamaño ocultar transparencia" },
        { id: "isla", dice: "Isla flotante", glifo: "isla", tono: "#33303f", sub: "Qué muestra y cuándo", busca: "isla musica bateria temporizador tamaño" },
        { id: "bloqueo", dice: "Bloqueo y seguridad", glifo: "candado", tono: "#1f8a66", sub: "Clave, permisos, protección", busca: "clave contraseña bloquear cortafuegos firewall permisos camara microfono disco cifrado" },
        { id: "avisos", dice: "Avisos", glifo: "campana", tono: "#d9432f", sub: "No molestar, lugar, apps", busca: "notificaciones no molestar sonido lugar duracion" },
        { id: "pantalla", dice: "Pantalla y sonido", glifo: "pantalla", tono: "#6b45a8", sub: "Brillo, frecuencia, parlantes", busca: "brillo hz frecuencia resolucion escala luz nocturna monitor volumen microfono parlantes auriculares" },
        { id: "rendimiento", dice: "Rendimiento y juegos", glifo: "rayo", tono: "#c9661a", sub: "Modos, gráfica, teclado", busca: "turbo silencioso equilibrado fps nvidia grafica temperatura ram juegos steam luces teclado" },
        { id: "bateria", dice: "Batería", glifo: "pila", tono: "#4b8f2f", sub: "Ahorro, límite de carga", busca: "energia carga limite suspender tapa ahorro" },
        { id: "apps", dice: "Apps", glifo: "apps", tono: "#1787a8", sub: "Predeterminadas, al encender", busca: "aplicaciones navegador predeterminado inicio espacio instalar" },
        { id: "teclado", dice: "Teclado y panel", glifo: "teclado", tono: "#6c6a7c", sub: "Atajos, gestos, idioma", busca: "atajos distribucion español touchpad tocar mouse raton idioma" },
        { id: "cuenta", dice: "Tu cuenta", glifo: "persona", tono: "#b0394f", sub: "Usuario, copias", busca: "usuario foto contraseña persona copia respaldo backup" },
        { id: "acceso", dice: "Accesibilidad", glifo: "acceso", tono: "#2370a0", sub: "Letra, movimiento, puntero", busca: "letra tamaño zoom contraste movimiento daltonismo puntero animaciones teclas" },
        { id: "actualizar", dice: "Actualizaciones", glifo: "vuelta", tono: "#d9432f", sub: "Versiones y seguridad", busca: "actualizar version nueva seguridad errores" },
        { id: "acerca", dice: "Acerca de", glifo: "info", tono: "#50505e", sub: "Equipo, ayuda, errores", busca: "equipo modelo procesador memoria disco nucleo ayuda" }
    ]
    readonly property var actual: secciones.find(s => s.id === pagina)
    function abreKde(m) { sis.abre(["kcmshell6", m]) }
    function despliega(quien, opciones, elegida, listo) { menu.abre(quien, opciones, elegida, listo) }
    function plano(t) { return t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "") }

    title: "Ajustes"; visible: true; color: "transparent"; flags: Qt.Window | Qt.FramelessWindowHint
    width: Math.min(1220, Screen.desktopAvailableWidth - 60); height: Math.min(672, Screen.desktopAvailableHeight - 90); minimumWidth: 900; minimumHeight: 520
    Component.onCompleted: { if (secciones.some(s => s.id === paginaInicial)) pagina = paginaInicial; entrada.start() }
    Connections { target: puerta; function onPide(p) { if (ventana.secciones.some(s => s.id === p)) ventana.pagina = p; ventana.raise(); ventana.requestActivate() } }

    Rectangle {
        id: marco
        anchors.fill: parent; radius: ventana.visibility === Window.Maximized ? 0 : 24; color: ventana.vidrio ? "#663a1545" : "#ff2a1634"; Behavior on color { ColorAnimation { duration: 220 } } border.width: 1; border.color: "#59ffffff"; clip: true
        ParallelAnimation { id: entrada; NumberAnimation { target: marco; property: "opacity"; from: 0; to: 1; duration: 180 } NumberAnimation { target: cuerpo; property: "scale"; from: 0.975; to: 1; duration: 320; easing.type: Easing.OutCubic } }
        // Mover la ventana desde cualquier zona libre; doble clic la agranda.
        DragHandler { target: null; onActiveChanged: if (active) ventana.startSystemMove() }
        TapHandler { gesturePolicy: TapHandler.ReleaseWithinBounds; onDoubleTapped: if (point.position.y < 64) botones.agranda() }

        RowLayout {
            id: cuerpo; anchors.fill: parent; spacing: 0
            Rectangle { // barra lateral
                Layout.preferredWidth: 262; Layout.fillHeight: true; Layout.margins: 8; radius: 18; color: "#1fffffff"; border.width: 1; border.color: "#40ffffff"
                Rectangle { id: caja; x: 10; y: 10; width: parent.width - 20; height: 38; radius: 19; color: "#24ffffff"; border.width: 1; border.color: busca.activeFocus ? "#b0ffffff" : "#40ffffff"; Behavior on border.color { ColorAnimation { duration: 140 } }
                    Glifo { x: 13; nombre: "lupa"; tam: 18; anchors.verticalCenter: parent.verticalCenter }
                    TextInput { id: busca; anchors { fill: parent; leftMargin: 41; rightMargin: 14 } verticalAlignment: TextInput.AlignVCenter; color: "#fff"; font.family: "Onest"; font.pixelSize: 14; clip: true; selectionColor: ventana.acento
                        Accessible.name: "Buscar un ajuste"
                        onAccepted: { const s = lista.model[0]; if (s) { ventana.pagina = s.id; text = "" } } Keys.onEscapePressed: { text = ""; focus = false } }
                    Letra { visible: !busca.text; x: 41; anchors.verticalCenter: parent.verticalCenter; text: "Buscar un ajuste"; font.pixelSize: 14; opacity: 0.75 } }
                ListView { id: lista; anchors { left: parent.left; right: parent.right; top: caja.bottom; bottom: parent.bottom; margins: 10; topMargin: 8 } clip: true; boundsBehavior: Flickable.StopAtBounds
                    readonly property var palabras: ventana.plano(busca.text).split(" ").filter(x => x)
                    model: ventana.secciones.filter(s => palabras.every(p => ventana.plano(s.dice + " " + s.sub + " " + s.busca).indexOf(p) >= 0))
                    delegate: Rectangle { id: fila
                        required property var modelData; readonly property bool esta: ventana.pagina === modelData.id
                        width: lista.width; height: 39; radius: 12; color: esta ? "#59ffffff" : z.containsMouse ? "#1fffffff" : "transparent"; border.width: esta ? 1 : 0; border.color: "#73ffffff"
                        Behavior on color { ColorAnimation { duration: 150 } }
                        Accessible.role: Accessible.PageTab; Accessible.name: modelData.dice; Accessible.selected: esta; Accessible.onPressAction: ventana.pagina = modelData.id
                        activeFocusOnTab: true; Keys.onReturnPressed: ventana.pagina = modelData.id; Keys.onSpacePressed: ventana.pagina = modelData.id
                        Rectangle { anchors.fill: parent; radius: 12; color: "transparent"; border.width: 2; border.color: "#c0ffffff"; visible: fila.activeFocus }
                        Loseta { x: 9; glifo: fila.modelData.glifo; tono: fila.modelData.tono; anchors.verticalCenter: parent.verticalCenter; scale: z.pressed ? 0.88 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.3 } } }
                        Letra { x: 47; width: parent.width - 56; text: fila.modelData.dice; anchors.verticalCenter: parent.verticalCenter }
                        MouseArea { id: z; anchors.fill: parent; hoverEnabled: true; onClicked: ventana.pagina = fila.modelData.id } } }
                Letra { visible: lista.count === 0; anchors.centerIn: parent; text: "No encontré ese ajuste"; opacity: 0.8 }
            }
            ColumnLayout {
                Layout.fillWidth: true; Layout.fillHeight: true; Layout.leftMargin: 16; Layout.rightMargin: 18; Layout.topMargin: 14; spacing: 14
                RowLayout { Layout.fillWidth: true; Layout.preferredHeight: 36; spacing: 10
                    Botoncito { visible: ventana.pagina !== ""; glifo: "atras"; dice: "Volver al inicio de Ajustes"; onToque: ventana.pagina = "" }
                    Letra { Layout.fillWidth: true; text: ventana.actual ? ventana.actual.dice : "Ajustes"; font.pixelSize: 26; font.weight: Font.DemiBold }
                    RowLayout { id: botones; spacing: 10
                        function agranda() { if (ventana.visibility === Window.Maximized) ventana.showNormal(); else ventana.showMaximized() }
                        Botoncito { glifo: "mini"; dice: "Minimizar"; onToque: ventana.showMinimized() }
                        Botoncito { glifo: "maxi"; dice: "Agrandar"; onToque: botones.agranda() }
                        Botoncito { glifo: "x"; dice: "Cerrar"; onToque: ventana.close() } } }
                Loader { id: hoja; Layout.fillWidth: true; Layout.fillHeight: true
                    source: ventana.pagina === "" ? "PInicio.qml" : "P" + ventana.pagina.charAt(0).toUpperCase() + ventana.pagina.slice(1) + ".qml"
                    onLoaded: cambioHoja.restart()
                    transform: Translate { id: corre }
                    ParallelAnimation { id: cambioHoja; NumberAnimation { target: hoja; property: "opacity"; from: 0; to: 1; duration: 200 } NumberAnimation { target: corre; property: "y"; from: 16; to: 0; duration: 280; easing.type: Easing.OutCubic } } }
            }
        }
        Menu { id: menu }
    }
    // Bordes para cambiar el tamaño, ya que la ventana no lleva marco.
    Repeater { model: [[Qt.LeftEdge, 0, 1], [Qt.RightEdge, 2, 1], [Qt.TopEdge, 1, 0], [Qt.BottomEdge, 1, 2], [Qt.BottomEdge | Qt.RightEdge, 2, 2], [Qt.BottomEdge | Qt.LeftEdge, 0, 2], [Qt.TopEdge | Qt.LeftEdge, 0, 0], [Qt.TopEdge | Qt.RightEdge, 2, 0]]
        MouseArea { required property var modelData; readonly property int g: modelData[1] !== 1 && modelData[2] !== 1 ? 14 : 5
            x: modelData[1] === 0 ? 0 : modelData[1] === 2 ? ventana.width - g : 14; y: modelData[2] === 0 ? 0 : modelData[2] === 2 ? ventana.height - g : 14
            width: modelData[1] === 1 ? ventana.width - 28 : g; height: modelData[2] === 1 ? ventana.height - 28 : g
            cursorShape: modelData[2] === 1 ? Qt.SizeHorCursor : modelData[1] === 1 ? Qt.SizeVerCursor : modelData[1] === modelData[2] ? Qt.SizeFDiagCursor : Qt.SizeBDiagCursor
            onPressed: ventana.startSystemResize(modelData[0]) } }
    Shortcut { sequences: [StandardKey.Close, StandardKey.Quit]; onActivated: ventana.close() }
    Shortcut { sequence: StandardKey.Find; onActivated: busca.forceActiveFocus() }
}
