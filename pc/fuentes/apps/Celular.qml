import QtQuick
import QtQuick.Window
import QtQuick.Shapes
// El telefono de Android: su cuerpo y sus botones. La pantalla es la ventana de Android, que KWin mantiene en el hueco (fuentes/dedos).
Window { id: ventana
    title: "Android"; color: "transparent"; flags: Qt.Window | Qt.FramelessWindowHint; visible: true
    property color acento: "#e2503a"; property bool quieto: false
    readonly property int lado: 12; readonly property int arriba: 16; readonly property int abajo: 16; readonly property int tira: 62
    // Lo mas grande que entra en la pantalla, con la forma de un telefono de hoy
    readonly property real alto0: Math.round(Math.min(Screen.desktopAvailableHeight - 40 - arriba - abajo, 900)); property bool acostado: false; property bool enorme: false
    width: 2 * lado + tira + Math.round(alto0 * 0.462); height: alto0 + arriba + abajo; minimumWidth: 250 + 2 * lado + tira; minimumHeight: 250 + arriba + abajo
    property bool listo: false; property string paso: "Despertando Android"; property string error: ""; property int van: 0
    readonly property var py: ["/usr/bin/python3", "-I", "/usr/lib/onda/android.py"]
    readonly property rect hueco: Qt.rect(lado, arriba, width - 2 * lado - tira, height - arriba - abajo)
    function dile(met, args, cb) { sis.llama("org.kde.KWin", "/org/onda/Dedos", "org.onda.Dedos", met, args || [], cb || (() => { })) }
    function acomoda() { dile("CelularHueco", [[hueco.x, hueco.y, hueco.width, hueco.height].join(",")], t => { const si = t === "true"
        // Mientras despierta, Android abre y cierra ventanas propias: solo cuando termino, que falte quiere decir que lo cerraron
        if (obra) return
        if (si) { listo = true; faltas = 0; paso = ""; error = "" } else if (listo && ++faltas > 2) ventana.close() }) }
    property bool obra: false; property int faltas: 0; property string remedio: ""; property int espera: 0; property int intentos: 0; property string pidio: ""
    // Android dijo que esta listo y su ventana no aparece: se intenta una vez mas desde cero, y si no, se dice por que.
    Timer { interval: 1000; repeat: true; running: !ventana.obra && !ventana.listo && !ventana.error && ventana.paso !== ""; onTriggered: { if (++ventana.espera === 12) ventana.paso = "Esperando su pantalla"; if (ventana.espera < 30) return; ventana.espera = 0; if (ventana.intentos++ < 1) { ventana.paso = "Empezando otra vez"; ventana.obra = true; sis.sigue("cel", ["env", "ONDA_DE_NUEVO=1"].concat(ventana.py, ["celular"], ventana.pidio ? [ventana.pidio] : [])) } else ventana.pregunta() } }
    function pregunta() { paso = ""; sis.ejecuta(py.concat(["porque"]), t => { let r = {}; try { r = JSON.parse(t.trim().split("\n").pop()) } catch (e) { } ventana.error = r.error || "Android no pudo abrir"; ventana.remedio = r.arregla === undefined ? "arregla" : r.arregla }) }
    function repara() { if (remedio === "nucleo") { sis.abre(["onda-ajustes", "b-nucleo"]); return } error = ""; paso = "Esperando tu clave"; obra = true; sis.sigue("rep", ["pkexec", "/usr/lib/onda/android_raiz.py"].concat(remedio === "nvidia" ? ["nvidia", "otra"] : ["arregla"])) }
    onHuecoChanged: mira.restart()
    Timer { id: mira; interval: 40; onTriggered: ventana.acomoda() }
    Timer { interval: 1000; repeat: true; running: true; onTriggered: { ventana.van++; ventana.acomoda() } }
    function empieza(app) { error = ""; remedio = ""; paso = "Despertando Android"; obra = true; listo = false; espera = 0; intentos = 0; pidio = app || ""; sis.sigue("cel", py.concat(["celular"], app ? [app] : [])) }
    Component.onCompleted: empieza(paginaInicial)
    onClosing: sis.abre(py.concat(["descansa"]))
    Connections { target: puerta; function onPide(p) { if (p) ventana.empieza(p); ventana.requestActivate() } }
    Connections { target: sis
        function onLinea(id, t) { if (id === "rep") { const m = t.match(/^(fase|error): (.*)$/); if (m && m[1] === "fase") ventana.paso = m[2]; else if (m) ventana.error = m[2]; return } if (id !== "cel" && id !== "apk") return; let r; try { r = JSON.parse(t) } catch (e) { return } if (r.fase) ventana.paso = r.fase; if (r.error) { ventana.paso = ""; ventana.error = r.error; if (r.arregla !== undefined) ventana.remedio = r.arregla } if (id === "apk" && r.instalada) { ventana.paso = ""; ventana.dice = "Lista: " + r.instalada.nombre; borra.restart() } }
        function onTermino(id, c) { if (id === "cel") { ventana.obra = false; if (c && !ventana.error) ventana.pregunta() } else if (id === "rep") { ventana.obra = false; if (c === 0) ventana.empieza(ventana.pidio); else { ventana.paso = ""; if (!ventana.error) ventana.error = c === 126 || c === 127 ? "Sin tu clave no lo puedo arreglar" : "No se pudo arreglar" } } } }
    property string dice: ""; Timer { id: borra; interval: 3500; onTriggered: ventana.dice = "" }
    function gira() { const a = hueco.width, b = hueco.height, an = Math.min(b, Screen.desktopAvailableWidth - 2 * lado - tira - 20), al = Math.min(a, Screen.desktopAvailableHeight - arriba - abajo - 20); acostado = !acostado; quiere = Qt.size(Math.round(an + 2 * lado + tira), Math.round(al + arriba + abajo)); veces = 0; aplica() }
    // El ancho y el alto viajan por separado, y KWin puede contestar con la medida vieja entre uno y otro: se insiste hasta que quede
    property size quiere: Qt.size(0, 0); property int veces: 0
    function aplica() { width = quiere.width; height = quiere.height; insiste.restart() }
    Timer { id: insiste; interval: 220; onTriggered: if ((Math.abs(ventana.width - ventana.quiere.width) > 2 || Math.abs(ventana.height - ventana.quiere.height) > 2) && ++ventana.veces < 8) ventana.aplica() }
    function pone(f) { paso = "Instalando la app"; sis.sigue("apk", py.concat(["instala", f])) }

    // --- cuerpo ---
    Rectangle { id: cuerpo; width: ventana.width - ventana.tira; height: ventana.height; radius: 40; color: "#0b0910"; border.width: 1.5; border.color: "#5a5266"
        Rectangle { anchors.fill: parent; anchors.margins: 3; radius: 37; color: "transparent"; border.width: 1; border.color: "#1fffffff" }
        DragHandler { target: null; onActiveChanged: if (active) ventana.startSystemMove() }
        // Mientras Android despierta se ve esto; despues queda tapado por su pantalla
        Rectangle { x: ventana.lado; y: ventana.arriba; width: ventana.hueco.width; height: ventana.hueco.height; radius: 26; gradient: Gradient { GradientStop { position: 0; color: "#1c0f2b" } GradientStop { position: 1; color: "#3a1530" } }
            Column { anchors.centerIn: parent; spacing: 20; width: parent.width - 48
                Image { anchors.horizontalCenter: parent.horizontalCenter; source: "image://icono/onda-android"; sourceSize: Qt.size(92, 92); SequentialAnimation on scale { running: ventana.paso !== ""; loops: Animation.Infinite; NumberAnimation { to: 1.07; duration: 900; easing.type: Easing.InOutSine } NumberAnimation { to: 1; duration: 900; easing.type: Easing.InOutSine } } }
                Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap; elide: Text.ElideNone; font.pixelSize: 17; text: ventana.error || ventana.paso }
                Rectangle { visible: ventana.paso !== ""; anchors.horizontalCenter: parent.horizontalCenter; width: 150; height: 5; radius: 2.5; color: "#33ffffff"; clip: true
                    Rectangle { width: 54; height: 5; radius: 2.5; color: ventana.acento; SequentialAnimation on x { running: ventana.paso !== ""; loops: Animation.Infinite; NumberAnimation { from: -54; to: 150; duration: 1200; easing.type: Easing.InOutQuad } } } }
                Boton { visible: ventana.error !== "" && ventana.remedio !== ""; anchors.horizontalCenter: parent.horizontalCenter; dice: ventana.remedio === "nucleo" ? "Ir a esa página" : "Arreglar Android"; fuerte: true; onToque: ventana.repara() }
                Boton { visible: ventana.error !== ""; anchors.horizontalCenter: parent.horizontalCenter; dice: "Probar otra vez"; fuerte: ventana.remedio === ""; onToque: ventana.empieza(ventana.pidio) }
                Letra { visible: ventana.error !== "" && ventana.remedio === "arregla"; width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap; elide: Text.ElideNone; font.pixelSize: 13; opacity: 0.9; text: "Arreglarlo no borra tus apps ni sus datos" } } }
        // Orillas para cambiarle el tamaño
        MouseArea { anchors { right: parent.right; bottom: parent.bottom } width: 34; height: 34; cursorShape: Qt.SizeFDiagCursor; onPressed: ventana.startSystemResize(Qt.RightEdge | Qt.BottomEdge) }
        MouseArea { anchors { left: parent.left; bottom: parent.bottom } width: 34; height: 34; cursorShape: Qt.SizeBDiagCursor; onPressed: ventana.startSystemResize(Qt.LeftEdge | Qt.BottomEdge) }
        MouseArea { anchors { left: parent.left; right: parent.right; bottom: parent.bottom; leftMargin: 40; rightMargin: 40 } height: 7; cursorShape: Qt.SizeVerCursor; onPressed: ventana.startSystemResize(Qt.BottomEdge) }
        DropArea { anchors.fill: parent; onDropped: e => { const u = e.urls.length ? decodeURIComponent(e.urls[0].toString().replace("file://", "")) : ""; if (u.endsWith(".apk")) ventana.pone(u) } } }

    // --- botones ---
    component Tecla: Item { id: k; property string dibujo; property string dice; property bool rojo: false; signal toque(); width: 46; height: 42
        Rectangle { anchors.fill: parent; radius: 14; color: k.rojo && ma.containsMouse ? "#d0c42b1c" : ma.pressed ? "#4dffffff" : ma.containsMouse ? "#2effffff" : "transparent"; Behavior on color { ColorAnimation { duration: 120 } } }
        scale: ma.pressed ? 0.9 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } }
        Shape { anchors.centerIn: parent; width: 24; height: 24; scale: 0.92; preferredRendererType: Shape.CurveRenderer; ShapePath { strokeColor: "#ffffff"; strokeWidth: 1.8; fillColor: "transparent"; capStyle: ShapePath.RoundCap; joinStyle: ShapePath.RoundJoin; PathSvg { path: k.dibujo } } }
        Accessible.role: Accessible.Button; Accessible.name: dice; Accessible.onPressAction: if (enabled) toque()
        MouseArea { id: ma; anchors.fill: parent; hoverEnabled: true; onClicked: k.toque(); onContainsMouseChanged: ventana.sobre = containsMouse ? k.dice : ventana.sobre === k.dice ? "" : ventana.sobre } }
    property string sobre: ""
    Rectangle { id: regla; x: ventana.width - 54; y: Math.max(0, Math.min(18, ventana.height - height)); width: 54; height: Math.min(ventana.height, bs.implicitHeight + 16); radius: 22; color: "#f01c1424"; border.width: 1; border.color: "#4dffffff"
        Flickable { anchors.fill: parent; anchors.margins: 8; anchors.leftMargin: 4; contentHeight: bs.implicitHeight; clip: true; interactive: contentHeight > height
            Column { id: bs; spacing: 2
                Tecla { dice: "Cerrar"; rojo: true; dibujo: "M7 7l10 10M17 7L7 17"; onToque: ventana.close() }
                Tecla { dice: "Minimizar"; dibujo: "M6 12h12"; onToque: ventana.showMinimized() }
                Rectangle { width: 26; height: 1; x: 10; color: "#33ffffff" }
                Tecla { dice: "Subir el volumen"; dibujo: "M4 10v4h3l5 4V6L7 10zM15.500 12h5M18 9.500v5"; onToque: sis.abre(["wpctl", "set-volume", "-l", "1.0", "@DEFAULT_AUDIO_SINK@", "5%+"]) }
                Tecla { dice: "Bajar el volumen"; dibujo: "M4 10v4h3l5 4V6L7 10zM15.500 12h5"; onToque: sis.abre(["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", "5%-"]) }
                Tecla { dice: ventana.acostado ? "Ponerlo derecho" : "Girar"; dibujo: "M9 3.500h6a1.500 1.500 0 0 1 1.500 1.500v14a1.500 1.500 0 0 1-1.500 1.500H9A1.500 1.500 0 0 1 7.500 19V5A1.500 1.500 0 0 1 9 3.500M3.500 9A9 9 0 0 1 5 5M20.500 15a9 9 0 0 1-1.500 4"; onToque: ventana.gira() }
                Tecla { dice: "Capturar"; dibujo: "M4 8h3.500L9 5.500h6L16.500 8H20v11H4zM12 10.200a3.200 3.200 0 1 0 .1 0"; onToque: sis.llama("org.onda.Isla", "/org/onda/Captura", "org.onda.Captura", "Toma", ["ventana"]) }
                Tecla { dice: "Instalar un APK"; dibujo: "M12 4v10M8 10.500l4 4 4-4M5 19h14"; onToque: elige.open() }
                Tecla { dice: "Pantalla completa"; dibujo: "M5 9V5h4M15 5h4v4M19 15v4h-4M9 19H5v-4"; onToque: ventana.dile("CelularEntera") }
                Rectangle { width: 26; height: 1; x: 10; color: "#33ffffff" }
                Tecla { dice: "Atrás"; dibujo: "M15 5.500v13L6.500 12z"; onToque: ventana.dile("CelularTecla", [158]) }
                Tecla { dice: "Inicio"; dibujo: "M12 6a6 6 0 1 0 .1 0"; onToque: ventana.dile("CelularTecla", [172]) }
                Tecla { dice: "Mis apps y ajustes"; dibujo: "M6 6h4v4H6zM14 6h4v4h-4zM6 14h4v4H6zM14 14h4v4h-4z"; onToque: sis.abre(["onda-android"]) } } } }
    // El nombre del boton, sobre el cuerpo: la ventana no puede dibujar fuera de si misma
    Rectangle { visible: (ventana.sobre || ventana.dice) !== ""; anchors { right: regla.left; rightMargin: 14; bottom: parent.bottom; bottomMargin: 1 } height: 15; width: nt.implicitWidth + 20; radius: 7; color: "#0b0910"; Letra { id: nt; anchors.centerIn: parent; font.pixelSize: 12; text: ventana.dice || ventana.sobre } }
    Selector { id: elige; title: "Elegir la app"; nameFilters: ["Apps de Android (*.apk)"]; onAccepted: ventana.pone(decodeURIComponent(selectedFile.toString().replace("file://", ""))) }
}
