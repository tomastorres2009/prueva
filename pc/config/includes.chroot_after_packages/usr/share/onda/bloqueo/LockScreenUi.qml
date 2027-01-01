// Pantalla de bloqueo de Onda. La comprobacion de la clave es la de KDE: aca solo se dibuja
// y se le pasa el texto a «authenticator», igual que en el archivo original.
import QtQuick
import QtQuick.Effects
import QtQuick.Shapes
import QtCore
import QtQuick.Controls as QQC2
import org.kde.plasma.private.keyboardindicator as KeyboardIndicator
import org.kde.plasma.private.battery as Bateria
import org.kde.plasma.private.mpris as Mpris
import org.kde.plasma.private.sessions

Item {
    id: ui
    property bool activa: false          // se esta escribiendo la clave
    property bool libre: false           // ya se puede entrar sin escribir nada
    property date ahora: new Date()
    // Al encender, la sesion se arma bloqueada, detras de esta pantalla. Si la clave llega antes que el escritorio, se espera aca con la foto: despues ya no se ve nada a medias.
    property bool entrando: false; readonly property bool listo: !sabe.item || sabe.item.listo
    // La primera vez desde que se encendio se saluda siempre, aunque el escritorio ya este; las demas se entra al instante
    property bool saludado: false; function sale() { if (entrando && listo && saludado) Qt.quit() }
    function pasa() { if (entrando) return; var nueva = sabe.item && sabe.item.recien; if (listo && !nueva) { Qt.quit(); return } saludado = !nueva; activa = true; entrando = true; tope.start(); if (nueva) saludo.start() }
    onListoChanged: sale()
    Timer { id: saludo; interval: 1500; onTriggered: { ui.saludado = true; ui.sale() } }
    Timer { id: tope; interval: 15000; onTriggered: Qt.quit() }
    Loader { id: sabe; source: "EnlaceSesion.qml" }
    readonly property real e: Math.min(1, height / 860)
    Settings { id: gustos; location: StandardPaths.writableLocation(StandardPaths.GenericConfigLocation) + "/ondarc"; category: "Bloqueo"; property bool tarjetas: true; property bool apps: true; property var mensaje: ""; property string modo: ""; property int largo: 0 }
    // Un texto con comas llega partido en lista.
    readonly property string mensaje: Array.isArray(gustos.mensaje) || typeof gustos.mensaje === "object" ? Array.from(gustos.mensaje).join(", ") : String(gustos.mensaje || "")
    Settings { id: gustoHora; location: gustos.location; category: "Hora"; property bool h24: false }
    function mayus(t) { return t.charAt(0).toUpperCase() + t.slice(1) }
    function avisa(m) { if (m) { root.notification = m; quita.restart() } }
    function despierta() { if (entrando) return; if (libre) { pasa(); return } activa = true; reposo.restart(); clave.forceActiveFocus(); authenticator.startAuthenticating() }
    function entra() { if (!espera.running && !authenticator.graceLocked && clave.text !== "") { corto = esCorto(clave.text); authenticator.respond(clave.text) } }
    // PIN o patron: se comprueban en el sistema (pin.py), que tambien cuenta los errores. Aca solo se dibujan. La contraseña sirve siempre.
    readonly property bool pin: gustos.modo === "pin"; readonly property bool patron: gustos.modo === "patron"
    property bool corto: false; property int errores: 0; property bool solo: true; property bool conClave: false      // solo: entra al completar el PIN, sin tocar Enter
    function esCorto(t) { return pin && /^[0-9]{4,12}$/.test(t) || patron && /^p[0-8]{4,9}$/.test(t) }
    function fallo() { if (!corto) return "Esa no es la clave"; errores++; solo = false; const n = errores - 5, s = n < 0 ? 0 : Math.min(3600, 30 * Math.pow(2, n)); return (pin ? "Ese no es el PIN" : "Ese no es el patrón") + (s ? ". Espera " + (s < 60 ? s + " segundos" : Math.round(s / 60) + (s < 120 ? " minuto" : " minutos")) + " o usa tu contraseña" : "") }

    Timer { interval: 60000 - (Date.now() % 60000) + 40; running: true; repeat: true; triggeredOnStart: true; onTriggered: { ui.ahora = new Date(); interval = 60000 - (Date.now() % 60000) + 40 } }
    Timer { id: reposo; interval: 12000; onTriggered: if (clave.text === "" && !ui.entrando) { ui.activa = false; ui.conClave = false } }
    Timer { id: quita; interval: 3500; onTriggered: root.notification = "" }
    Timer { id: espera; interval: 3000; onTriggered: { if (dibujo.item && ui.patron) dibujo.item.limpia(); root.clearPassword(); authenticator.startAuthenticating() } }
    Component.onCompleted: { aparece.start(); clave.forceActiveFocus() }
    NumberAnimation { id: aparece; target: ui; property: "opacity"; from: 0; to: 1; duration: 420 }

    Connections {
        target: authenticator
        function onFailed(kind) { if (kind != 0) return; ui.avisa(ui.fallo()); if (dibujo.item && ui.patron) dibujo.item.mal = true; espera.restart(); tiembla.start() }
        // Sin clave de por medio (cuenta sin contraseña) no se abre sola: espera un toque, como hace KDE.
        function onSucceeded() { if (authenticator.hadPrompt) ui.pasa(); else ui.libre = true }
        function onInfoMessageChanged() { ui.avisa(authenticator.infoMessage) }
        function onErrorMessageChanged() { ui.avisa(authenticator.errorMessage) }
        function onPromptChanged() { ui.avisa(authenticator.prompt) }
        function onPromptForSecretChanged() { clave.forceActiveFocus() }
    }
    Connections { target: root; function onClearPassword() { clave.text = ""; clave.forceActiveFocus() } }
    SessionManagement { id: sesion; onAboutToSuspend: root.clearPassword() }
    Loader { source: "TecladoOculto.qml"; anchors.bottom: parent.bottom; width: 1 }
    KeyboardIndicator.KeyState { id: mayusculas; key: Qt.Key_CapsLock }
    Bateria.BatteryControlModel { id: bat }
    Mpris.Mpris2Model { id: medios }
    readonly property var pista: medios.currentPlayer

    readonly property var signos: ({ corazon: "M12 20S4 15 4 9.500a4.200 4.200 0 0 1 8-1.900 4.200 4.200 0 0 1 8 1.900C20 15 12 20 12 20z", mensaje: "M4 5h16v11H11l-5 4v-4H4z", llamada: "M6 3h3l2 5-2.500 1.500a11 11 0 0 0 6 6L16 13l5 2v3a3 3 0 0 1-3 3A15 15 0 0 1 3 6a3 3 0 0 1 3-3z", si: "M5 12.500l4.500 4.500L19 7.500", no: "M6 6l12 12M18 6L6 18", play: "M8 5l11 7-11 7z", pausa: "M8 5v14M16 5v14", mas: "M12 5v14M5 12h14", camara: "M4 8h4l2-3h4l2 3h4v11H4zM12 10a3.500 3.500 0 1 0 .1 0", sonrisa: "M12 3a9 9 0 1 0 .1 0M8 14c2 3 6 3 8 0M9 9.500v.5M15 9.500v.5" })
    component Letra: Text { color: "#ffffff"; font.family: "Onest"; font.pixelSize: 15; font.weight: Font.Medium; elide: Text.ElideRight; textFormat: Text.PlainText }
    // El fondo desenfocado se calcula una sola vez, a un cuarto de tamaño, y cada vidrio muestra su pedazo.
    ShaderEffectSource { id: copia; sourceItem: wallpaper; live: true; visible: false; width: ui.width / 4; height: ui.height / 4; textureSize: Qt.size(ui.width / 4, ui.height / 4) }
    MultiEffect { id: borroso; source: copia; width: copia.width; height: copia.height; blurEnabled: true; blur: 1; blurMax: 28; saturation: 0.25; autoPaddingEnabled: false; visible: false }
    ShaderEffectSource { id: vidrio; sourceItem: borroso; width: borroso.width; height: borroso.height; visible: false; live: true; hideSource: true }
    component Vidrio: Item {
        id: v; property real radio: 26; property color tinte: "#40100a20"
        default property alias dentro: hueco.data
        Item { id: recorte; anchors.fill: parent; layer.enabled: true; layer.effect: MultiEffect { maskEnabled: true; maskSource: molde; maskThresholdMin: 0.5; maskSpreadAtMin: 1 }
            ShaderEffectSource { anchors.fill: parent; sourceItem: vidrio.sourceItem; sourceRect: { v.x; v.y; v.width; v.height; ui.width; const o = v.mapToItem(ui, 0, 0); return Qt.rect(o.x / 4, o.y / 4, v.width / 4, v.height / 4) } }
            Rectangle { anchors.fill: parent; color: v.tinte } }
        Rectangle { id: molde; anchors.fill: parent; radius: v.radio; visible: false; layer.enabled: true }
        Rectangle { anchors.fill: parent; radius: v.radio; color: "transparent"; border.width: 1.2; border.color: "#70ffffff" }
        Item { id: hueco; anchors.fill: parent }
    }
    component Esquina: Item { id: es; property string dibujo; property string dice; property bool puesto: false; signal toque(); width: 46; height: 46
        Accessible.role: Accessible.Button; Accessible.name: dice; Accessible.onPressAction: toque()
        Rectangle { anchors.fill: parent; radius: 12; color: "#ffffff"; opacity: em.pressed ? 0.28 : em.containsMouse || es.puesto ? 0.17 : 0; Behavior on opacity { NumberAnimation { duration: 120 } } }
        Trazo { anchors.centerIn: parent; dibujo: es.dibujo; tam: 23 }
        MouseArea { id: em; anchors.fill: parent; hoverEnabled: true; onClicked: es.toque() } }
    component Trazo: Item { id: tz; property string dibujo; property real tam: 22; property bool lleno: false; width: tam; height: tam
        Shape { width: 24; height: 24; scale: tz.tam / 24; transformOrigin: Item.TopLeft; preferredRendererType: Shape.CurveRenderer
            ShapePath { strokeColor: "#ffffff"; strokeWidth: 1.9; fillColor: tz.lleno ? "#ffffff" : "transparent"; capStyle: ShapePath.RoundCap; joinStyle: ShapePath.RoundJoin; PathSvg { path: tz.dibujo } } } }

    MouseArea {
        anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.ArrowCursor
        onClicked: ui.despierta()

        // Al pedir la clave el fondo se pone borroso, como en Windows: la misma copia de los vidrios, estirada
        ShaderEffectSource { anchors.fill: parent; sourceItem: vidrio.sourceItem; smooth: true; visible: opacity > 0.01; opacity: ui.activa ? 1 : 0; Behavior on opacity { NumberAnimation { duration: 320; easing.type: Easing.OutCubic } } }
        Rectangle { anchors.fill: parent; color: "#0a0512"; opacity: ui.activa ? 0.34 : 0; Behavior on opacity { NumberAnimation { duration: 260 } } }
        Letra { id: fecha; opacity: ui.activa ? 0 : 1; Behavior on opacity { NumberAnimation { duration: 200 } } x: 64; y: ui.height * 0.105; font.pixelSize: 25; text: ui.mayus(ui.ahora.toLocaleDateString(Qt.locale(), "dddd, d 'de' MMMM")) }
        Item { id: reloj; x: 58; opacity: ui.activa ? 0 : 1; Behavior on opacity { NumberAnimation { duration: 200 } } anchors.top: fecha.bottom; anchors.topMargin: 6; width: hora.implicitWidth; height: hora.implicitHeight
            Text { id: hora; text: ui.ahora.toLocaleTimeString(Qt.locale(), gustoHora.h24 ? "HH:mm" : "h:mm ap").replace(/\s?[ap]\.?\s?m\.?/i, ""); font.family: "Onest"; font.weight: Font.DemiBold; font.pixelSize: Math.min(236, ui.height * 0.27); lineHeight: 0.92; color: "#fff"; visible: false; layer.enabled: true }
            Rectangle { id: baño; anchors.fill: hora; visible: false; layer.enabled: true; gradient: Gradient { GradientStop { position: 0.1; color: "#ffffff" } GradientStop { position: 0.9; color: "#b0c4c8dc" } } }
            MultiEffect { anchors.fill: hora; source: baño; maskEnabled: true; maskSource: hora; maskThresholdMin: 0.5; maskSpreadAtMin: 1.0 } }

        Row { visible: gustos.tarjetas; enabled: !ui.activa; opacity: ui.activa ? 0 : 1; Behavior on opacity { NumberAnimation { duration: 200 } } x: 64; anchors.top: reloj.bottom; anchors.topMargin: ui.height * 0.05; spacing: 17
            Vidrio { visible: bat.hasBatteries; width: 190; height: 127; tinte: "#38140c22"
                Letra { x: 22; y: 18; text: bat.pluggedIn ? "Cargando" : "Batería" }
                Letra { x: 22; y: 42; text: bat.percent + " %"; font.pixelSize: 36; font.weight: Font.DemiBold }
                Rectangle { x: 20; y: 99; width: 150; height: 5; radius: 2.5; color: "#50ffffff"; Rectangle { height: 5; radius: 2.5; width: 150 * bat.percent / 100; color: bat.pluggedIn ? "#7ff0a2" : "#ffffff" } } }
            Vidrio { visible: !!ui.pista && String(ui.pista.track || "") !== ""; width: 310; height: 127; tinte: "#38140c22"
                Rectangle { id: tapa; x: 20; y: 18; width: 46; height: 46; radius: 13; color: "#c23a58"; Trazo { anchors.centerIn: parent; dibujo: "M9 18V5l11-2v13M6.5 15.5a2.500 2.500 0 1 0 .1 0M17.500 13.500a2.500 2.500 0 1 0 .1 0" }
                    Image { anchors.fill: parent; source: ui.pista ? ui.pista.artUrl : ""; fillMode: Image.PreserveAspectCrop; layer.enabled: true; layer.effect: MultiEffect { maskEnabled: true; maskSource: tm; maskThresholdMin: 0.5; maskSpreadAtMin: 1 } }
                    Rectangle { id: tm; anchors.fill: parent; radius: 13; visible: false; layer.enabled: true } }
                Letra { x: 78; y: 20; width: 212; text: ui.pista ? ui.pista.track : ""; font.weight: Font.DemiBold }
                Letra { x: 78; y: 42; width: 212; text: ui.pista ? ui.pista.artist : ""; font.pixelSize: 13 }
                Row { y: 80; anchors.horizontalCenter: parent.horizontalCenter; spacing: 38
                    Trazo { lleno: true; dibujo: "M19 6l-9 6 9 6zM6 6v12"; MouseArea { anchors.fill: parent; anchors.margins: -9; onClicked: ui.pista.Previous() } }
                    Trazo { lleno: true; dibujo: ui.pista && ui.pista.playbackStatus === Mpris.PlaybackStatus.Playing ? "M8 5h1v14H8zM15 5h1v14h-1z" : "M8 5l11 7-11 7z"; MouseArea { anchors.fill: parent; anchors.margins: -9; onClicked: ui.pista.PlayPause() } }
                    Trazo { lleno: true; dibujo: "M5 6l9 6-9 6zM18 6v12"; MouseArea { anchors.fill: parent; anchors.margins: -9; onClicked: ui.pista.Next() } } } } }

        // Widgets de las apps: a la derecha, y solo los que caben. Se dibujan aca con los datos que mando la app.
        Loader { id: enlace; active: gustos.apps && ui.width >= 1000; source: "EnlaceTarjetas.qml" }
        Flow {
            id: apps; enabled: !ui.activa; opacity: ui.activa ? 0 : 1; Behavior on opacity { NumberAnimation { duration: 200 } } readonly property real alto: ui.height - y - 130; width: 397; x: ui.width - 64 - width; y: ui.height * 0.105; spacing: 17
            readonly property var caben: { let h = 0, mitad = false; return (enlace.item ? enlace.item.widgets : []).filter(w => {
                if (w.tam === "chica" && mitad) { mitad = false; return true }
                const a = (w.tam === "grande" ? 397 : 190) + (h ? 17 : 0); if (h + a > alto) return false; h += a; mitad = w.tam === "chica"; return true }) }
            Repeater { model: apps.caben
                Vidrio { id: t; required property var modelData; readonly property var w: modelData; readonly property bool chica: w.tam === "chica"; readonly property bool conFoto: !!w.foto
                    width: chica ? 190 : 397; height: w.tam === "grande" ? 397 : 190; radio: 30; tinte: w.color ? Qt.alpha(w.color, 0.42) : "#38140c22"
                    function va(a, listo) { if (enlace.item) enlace.item.toca(w.app, w.id, a ? a.id : "", llego => { if (llego) listo(); else ui.despierta() }) }
                    Accessible.role: Accessible.Button; Accessible.name: [w.de, w.titulo, w.texto].filter(x => x).join(". ")
                    opacity: 0; Component.onCompleted: opacity = 1; Behavior on opacity { NumberAnimation { duration: 260 } }
                    Item { anchors.fill: parent; anchors.margins: 1; visible: t.conFoto; layer.enabled: visible; layer.effect: MultiEffect { maskEnabled: true; maskSource: mt; maskThresholdMin: 0.5; maskSpreadAtMin: 1 }
                        Image { anchors.fill: parent; source: t.conFoto ? "file://" + t.w.foto : ""; asynchronous: true; fillMode: Image.PreserveAspectCrop; sourceSize: Qt.size(800, 800) }
                        Rectangle { anchors { left: parent.left; right: parent.right; bottom: parent.bottom } height: Math.min(parent.height, 190); gradient: Gradient { GradientStop { position: 0; color: "#00000000" } GradientStop { position: 0.55; color: "#70000000" } GradientStop { position: 1; color: "#c4000000" } } } }
                    Rectangle { id: mt; anchors.fill: parent; anchors.margins: 1; radius: 29; visible: false; layer.enabled: true }
                    MouseArea { anchors.fill: parent; onClicked: t.va(null) }
                    Row { visible: t.w.personas.length > 0; x: 20; y: 20; spacing: -12
                        Repeater { model: t.chica ? t.w.personas.slice(0, 2) : t.w.personas
                            Rectangle { id: pe; required property var modelData; required property int index; width: 52; height: 52; radius: 26; color: ["#c23a58", "#5b4bb5", "#1787a8", "#b8772a"][index]; border.width: 2; border.color: "#e0ffffff"
                                Letra { anchors.centerIn: parent; text: pe.modelData.nombre.charAt(0).toUpperCase(); font.pixelSize: 20; font.weight: Font.DemiBold }
                                Image { anchors.fill: parent; anchors.margins: 2; visible: !!pe.modelData.foto; source: pe.modelData.foto ? "file://" + pe.modelData.foto : ""; fillMode: Image.PreserveAspectCrop; sourceSize: Qt.size(120, 120); layer.enabled: true; layer.effect: MultiEffect { maskEnabled: true; maskSource: mp; maskThresholdMin: 0.5; maskSpreadAtMin: 1 } }
                                Rectangle { id: mp; anchors.fill: parent; anchors.margins: 2; radius: 24; visible: false; layer.enabled: true } } } }
                    Column { anchors { left: parent.left; right: bot.visible ? bot.left : parent.right; bottom: parent.bottom; leftMargin: 20; rightMargin: bot.visible ? 10 : 20; bottomMargin: 18 } spacing: 3
                        Letra { visible: !!t.w.cuenta; width: parent.width; font.pixelSize: 38; font.weight: Font.DemiBold; text: { if (!t.w.cuenta) return ""; const p = t.w.cuenta.dia.split("-").map(Number), h = ui.ahora; return Math.abs(Math.round((Date.UTC(h.getFullYear(), h.getMonth(), h.getDate()) - Date.UTC(p[0], p[1] - 1, p[2])) / 864e5)).toLocaleString(Qt.locale(), "f", 0) } }
                        Letra { visible: text !== ""; width: parent.width; text: t.w.cuenta ? t.w.cuenta.dice : "" }
                        Letra { visible: text !== ""; width: parent.width; text: t.w.titulo; font.pixelSize: 18; font.weight: Font.DemiBold }
                        Letra { visible: text !== ""; width: parent.width; text: t.w.texto; font.pixelSize: 14; wrapMode: Text.Wrap; maximumLineCount: t.w.tam === "grande" ? 3 : 2 }
                        Rectangle { visible: t.w.progreso !== undefined; width: parent.width; height: 5; radius: 2.5; color: "#50ffffff"; Rectangle { height: 5; radius: 2.5; width: parent.width * (t.w.progreso || 0) / 100 } }
                        Letra { width: parent.width; text: [t.w.de, t.w.pie].filter(x => x).join(" · "); font.pixelSize: 12; opacity: 0.85 } }
                    Row { id: bot; visible: !t.chica && t.w.acciones.length > 0; anchors { right: parent.right; bottom: parent.bottom; margins: 18 } spacing: 9
                        Repeater { model: t.w.acciones
                            Rectangle { id: ac; required property var modelData; property bool hecho: false; width: 46; height: 46; radius: 23; color: hecho ? "#e2503a" : am.pressed ? "#80ffffff" : "#40ffffff"; border.width: 1; border.color: "#80ffffff"; scale: am.pressed ? 0.9 : 1
                                Behavior on color { ColorAnimation { duration: 180 } } Behavior on scale { SpringAnimation { spring: 5; damping: 0.3 } }
                                Accessible.role: Accessible.Button; Accessible.name: modelData.dice
                                Trazo { anchors.centerIn: parent; tam: 21; dibujo: ui.signos[ac.modelData.glifo] || ui.signos.mas }
                                Timer { id: baja; interval: 1400; onTriggered: ac.hecho = false }
                                MouseArea { id: am; anchors.fill: parent; onClicked: t.va(ac.modelData, () => { ac.hecho = true; baja.restart() }) } } } }
                } }
        }

        // La portada no pide nada: con cualquier tecla o toque sale la foto. Aca solo va el mensaje de la persona y los avisos.
        Letra { opacity: ui.activa ? 0 : 1; Behavior on opacity { NumberAnimation { duration: 160 } } anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: 46 } width: Math.min(implicitWidth, ui.width * 0.5); font.pixelSize: 16; text: root.notification || ui.mensaje }

        // Entrar: la foto en el centro y la clave debajo. Nunca se esconde del todo (solo se vuelve transparente) porque el teclado escribe directo en el campo.
        Item { id: entrar; width: 340; height: co.height; anchors.horizontalCenter: parent.horizontalCenter; y: Math.round((ui.height - height) / 2 - (ui.patron ? 0 : ui.height * 0.03)) + (ui.activa ? 0 : 26); opacity: ui.activa ? 1 : 0
            Behavior on opacity { NumberAnimation { duration: 220 } } Behavior on y { NumberAnimation { duration: 300; easing.type: Easing.OutCubic } }
            Column { id: co; width: parent.width; spacing: Math.round(14 * ui.e)
                Rectangle { id: cara; readonly property real lado: Math.round((ui.patron ? 112 : 190) * ui.e); width: lado; height: lado; radius: lado / 2; anchors.horizontalCenter: parent.horizontalCenter; color: "#f0432c"
                    Letra { anchors.centerIn: parent; text: kscreenlocker_userName.charAt(0).toUpperCase(); font.pixelSize: cara.lado * 0.42; font.weight: Font.DemiBold }
                    Image { anchors.fill: parent; sourceSize: Qt.size(340, 340); source: kscreenlocker_userImage !== "" ? "file://" + kscreenlocker_userImage.split("/").map(encodeURIComponent).join("/") : ""; fillMode: Image.PreserveAspectCrop; layer.enabled: true; layer.effect: MultiEffect { maskEnabled: true; maskSource: cm; maskThresholdMin: 0.5; maskSpreadAtMin: 1 } }
                    Rectangle { id: cm; anchors.fill: parent; radius: width / 2; visible: false; layer.enabled: true }
                    Rectangle { anchors.fill: parent; radius: width / 2; color: "transparent"; border.width: 2; border.color: "#b0ffffff" } }
                Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; text: ui.mayus(kscreenlocker_userName); font.pixelSize: Math.round(32 * ui.e); font.weight: Font.DemiBold }
                Letra { width: parent.width; height: ui.entrando || ui.libre ? 0 : implicitHeight; opacity: ui.entrando || ui.libre ? 0 : 1; horizontalAlignment: Text.AlignHCenter; font.pixelSize: Math.round(18 * ui.e); text: ui.pin && !ui.conClave ? "Escribe tu PIN" : ui.patron && !ui.conClave ? "Dibuja tu patrón" : "Escribe tu contraseña" }
                Item { width: parent.width; height: 50
                    // Mientras el escritorio termina de armarse
                    Row { anchors.centerIn: parent; spacing: 14; visible: ui.entrando
                        Shape { width: 24; height: 24; anchors.verticalCenter: parent.verticalCenter; preferredRendererType: Shape.CurveRenderer; ShapePath { strokeColor: "#ffffff"; strokeWidth: 2.6; fillColor: "transparent"; capStyle: ShapePath.RoundCap; PathAngleArc { centerX: 12; centerY: 12; radiusX: 10; radiusY: 10; startAngle: 0; sweepAngle: 250 } } RotationAnimation on rotation { running: ui.entrando; from: 0; to: 360; duration: 900; loops: Animation.Infinite } }
                        Letra { text: sabe.item && sabe.item.recien ? "Bienvenido, " + ui.mayus(kscreenlocker_userName.split(" ")[0]) : "Bienvenido"; font.pixelSize: 21; anchors.verticalCenter: parent.verticalCenter } }
                    Vidrio { id: capsula; property real corre: 0; anchors.horizontalCenter: parent.horizontalCenter; anchors.horizontalCenterOffset: corre; width: parent.width; height: 50; radio: 25; opacity: ui.entrando ? 0 : 1; enabled: !ui.entrando
                        SequentialAnimation { id: tiembla; loops: 2; NumberAnimation { target: capsula; property: "corre"; to: 12; duration: 55 } NumberAnimation { target: capsula; property: "corre"; to: -12; duration: 90 } NumberAnimation { target: capsula; property: "corre"; to: 0; duration: 55 } }
                        Letra { visible: ui.libre; anchors.centerIn: parent; text: "Entrar" }
                        TextInput {
                            id: clave; focus: true
                            anchors { left: parent.left; leftMargin: 20; right: boton.left; rightMargin: 10; verticalCenter: parent.verticalCenter }
                            echoMode: TextInput.Password; passwordCharacter: "●"; passwordMaskDelay: 0; inputMethodHints: Qt.ImhHiddenText | Qt.ImhSensitiveData | Qt.ImhNoAutoUppercase | Qt.ImhNoPredictiveText
                            color: "#ffffff"; font.family: "Onest"; font.pixelSize: 17; clip: true; enabled: !authenticator.graceLocked && !espera.running; cursorVisible: ui.activa && activeFocus
                            Accessible.role: Accessible.EditableText; Accessible.name: "Clave"; Accessible.passwordEdit: true
                            text: PasswordSync.password
                            onTextChanged: if (text !== "") { if (!ui.activa) ui.despierta(); reposo.restart(); if (ui.pin && ui.solo && !ui.conClave && text.length === gustos.largo && /^[0-9]+$/.test(text)) Qt.callLater(ui.entra) }
                            onAccepted: ui.activa ? ui.entra() : ui.despierta()
                            Keys.onEscapePressed: { text = ""; ui.activa = false }
                            Keys.onPressed: e => { if (!ui.activa) ui.despierta(); e.accepted = false }
                            Letra { visible: clave.text === ""; text: espera.running ? "Espera un momento…" : ui.pin && !ui.conClave ? "PIN" : ui.patron && !ui.conClave ? "O tu contraseña" : "Contraseña"; color: "#d0ffffff"; font.pixelSize: 16 }
                        }
                        Binding { target: PasswordSync; property: "password"; value: clave.text }
                        Rectangle { id: boton; visible: !ui.libre; width: 36; height: 36; radius: 18; anchors { right: parent.right; rightMargin: 7; verticalCenter: parent.verticalCenter } color: bm.pressed ? "#70ffffff" : bm.containsMouse ? "#45ffffff" : "#26ffffff"
                            Accessible.role: Accessible.Button; Accessible.name: "Entrar"
                            Trazo { anchors.centerIn: parent; tam: 19; dibujo: "M5 12h13M12 6l6 6-6 6" }
                            MouseArea { id: bm; anchors.fill: parent; hoverEnabled: true; enabled: ui.activa; onClicked: ui.entra() } } } }
                Letra { width: 560; anchors.horizontalCenter: parent.horizontalCenter; height: 20; horizontalAlignment: Text.AlignHCenter; font.pixelSize: 14; text: [mayusculas.locked ? "Bloq Mayús está puesto" : "", root.notification].filter(t => t).join(" · ") }
                Item { visible: (ui.pin || ui.patron) && !ui.libre; width: parent.width; height: 34; opacity: ui.entrando ? 0 : 1; enabled: ui.activa && !ui.entrando
                    Rectangle { anchors.centerIn: parent; width: ol.implicitWidth + 30; height: 34; radius: 17; color: "#ffffff"; opacity: oh.pressed ? 0.26 : oh.containsMouse ? 0.15 : 0; Behavior on opacity { NumberAnimation { duration: 120 } } }
                    Letra { id: ol; anchors.centerIn: parent; font.pixelSize: 15; text: ui.conClave ? (ui.pin ? "Usar el PIN" : "Usar el patrón") : ui.pin ? "Olvidé mi PIN" : "Olvidé mi patrón" }
                    MouseArea { id: oh; anchors.fill: parent; hoverEnabled: true; Accessible.role: Accessible.Button; Accessible.name: ol.text; Accessible.onPressAction: clicked(null); onClicked: { ui.conClave = !ui.conClave; clave.text = ""; reposo.restart(); clave.forceActiveFocus(); if (ui.conClave) ui.avisa("Entra con tu contraseña y cámbialo en Ajustes, Bloqueo y entrada") } } }
                // Los puntos del patron. El PIN se escribe con el teclado del equipo
                Vidrio { id: panel; visible: ui.patron && !ui.conClave; width: 300 * ui.e; height: 300 * ui.e; radio: 34 * ui.e; tinte: "#59140c22"; anchors.horizontalCenter: parent.horizontalCenter; opacity: ui.entrando ? 0 : 1; enabled: ui.activa && !ui.entrando && !espera.running
                    Item { width: 300; height: 300; scale: ui.e; transformOrigin: Item.TopLeft; Loader { id: dibujo; anchors.fill: parent; active: ui.patron; sourceComponent: puntos } }
                    Component { id: puntos; Item { property alias mal: pt.mal; function limpia() { pt.limpia() } Patron { id: pt; anchors.centerIn: parent; width: 264; height: 264; onEmpieza: reposo.restart(); onListo: c => { reposo.restart(); if (c.length < 5) { limpia(); ui.avisa("Une al menos 4 puntos") } else if (!espera.running && !authenticator.graceLocked) { ui.corto = true; authenticator.respond(c) } } } } } } } }

        // La esquina, como en Windows: sin colores, y apagar es un menu.
        Row { id: esquina; spacing: 6; anchors { right: parent.right; rightMargin: 28; bottom: parent.bottom; bottomMargin: 24 } opacity: ui.entrando ? 0 : ui.activa ? 1 : 0.85; enabled: !ui.entrando
            Letra { visible: bat.hasBatteries; text: bat.percent + " %"; font.pixelSize: 14; anchors.verticalCenter: parent.verticalCenter; rightPadding: 6 }
            Esquina { visible: sesion.canSwitchUser; dice: "Cambiar de persona"; dibujo: "M9 5a4 4 0 1 0 .1 0M2 20c0-8 14-8 14 0M15 5a4 4 0 0 1 0 8M18 15c3 1 4 3 4 5"; onToque: sesion.switchUser() }
            Esquina { dice: "Apagar o reiniciar"; puesto: menu.va; dibujo: "M12 3v9M7 6.500a8 8 0 1 0 10 0"; onToque: { menu.seguro = ""; menu.va = !menu.va } } }
        MouseArea { anchors.fill: parent; visible: menu.va; onClicked: menu.va = false }
        Vidrio { id: menu; property bool va: false; property string seguro: ""; width: 268; height: mc.height + 14; radio: 18; tinte: "#80140c22"; anchors { right: parent.right; rightMargin: 28; bottom: esquina.top; bottomMargin: va ? 10 : 2 }
            opacity: va ? 1 : 0; visible: opacity > 0.01; enabled: va; Behavior on opacity { NumberAnimation { duration: 120 } } Behavior on anchors.bottomMargin { NumberAnimation { duration: 160; easing.type: Easing.OutCubic } }
            // Con cosas abiertas detras, apagar pide confirmarlo: lo que no se guardo se pierde.
            function haz(q) { if (q !== "duerme" && sabe.item && !sabe.item.recien && seguro !== q) { seguro = q; return } va = false; if (q === "duerme") root.suspendToRam(); else if (sabe.item) sabe.item.energia(q) }
            Column { id: mc; x: 7; y: 7; width: parent.width - 14
                Repeater { model: [{ q: "duerme", d: "Suspender", g: "M20 14A8 8 0 1 1 10 4a7 7 0 0 0 10 10z", si: root.suspendToRamSupported }, { q: "PowerOff", d: "Apagar", g: "M12 3v9M7 6.500a8 8 0 1 0 10 0", si: true }, { q: "Reboot", d: "Reiniciar", g: "M19 8a8 8 0 1 0 1 6M20 3v5h-5", si: true }, { q: "windows", d: "Reiniciar en Windows", g: "M4 5h7v7H4zM13 5h7v7h-7zM4 14h7v6H4zM13 14h7v6h-7z", si: !!sabe.item && sabe.item.hayWindows }].filter(x => x.si)
                    Rectangle { id: om; required property var modelData; width: mc.width; height: menu.seguro === modelData.q ? 60 : 42; radius: 12; color: oz.pressed ? "#40ffffff" : oz.containsMouse ? "#28ffffff" : "transparent"; Accessible.role: Accessible.MenuItem; Accessible.name: modelData.d; Accessible.onPressAction: menu.haz(modelData.q)
                        Trazo { x: 13; tam: 19; dibujo: om.modelData.g; anchors.verticalCenter: parent.verticalCenter }
                        Column { x: 44; width: parent.width - 52; anchors.verticalCenter: parent.verticalCenter; Letra { width: parent.width; text: menu.seguro === om.modelData.q ? "Toca otra vez" : om.modelData.d; font.pixelSize: 14 } Letra { visible: menu.seguro === om.modelData.q; width: parent.width; text: "Lo que no guardaste se pierde"; font.pixelSize: 12 } }
                        MouseArea { id: oz; anchors.fill: parent; hoverEnabled: true; onClicked: menu.haz(om.modelData.q) } } } } }
    }
}
