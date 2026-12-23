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
    Settings { id: gustos; location: StandardPaths.writableLocation(StandardPaths.GenericConfigLocation) + "/ondarc"; category: "Bloqueo"; property bool tarjetas: true }
    function mayus(t) { return t.charAt(0).toUpperCase() + t.slice(1) }
    function avisa(m) { if (m) { root.notification = m; quita.restart() } }
    function despierta() { if (libre) { Qt.quit(); return } activa = true; reposo.restart(); clave.forceActiveFocus(); authenticator.startAuthenticating() }
    function entra() { if (!espera.running && !authenticator.graceLocked) authenticator.respond(clave.text) }

    Timer { interval: 60000 - (Date.now() % 60000) + 40; running: true; repeat: true; triggeredOnStart: true; onTriggered: { ui.ahora = new Date(); interval = 60000 - (Date.now() % 60000) + 40 } }
    Timer { id: reposo; interval: 12000; onTriggered: if (clave.text === "") ui.activa = false }
    Timer { id: quita; interval: 3500; onTriggered: root.notification = "" }
    Timer { id: espera; interval: 3000; onTriggered: { root.clearPassword(); authenticator.startAuthenticating() } }
    Component.onCompleted: { aparece.start(); clave.forceActiveFocus() }
    NumberAnimation { id: aparece; target: ui; property: "opacity"; from: 0; to: 1; duration: 420 }

    Connections {
        target: authenticator
        function onFailed(kind) { if (kind != 0) return; ui.avisa("Esa no es la clave"); espera.restart(); tiembla.start() }
        // Sin clave de por medio (cuenta sin contraseña) no se abre sola: espera un toque, como hace KDE.
        function onSucceeded() { if (authenticator.hadPrompt) Qt.quit(); else ui.libre = true }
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
    component Redondo: Vidrio { id: rb; property string dibujo; property string dice; signal toque(); width: 70; height: 70; radio: 35; scale: rm.pressed ? 0.92 : 1
        Accessible.role: Accessible.Button; Accessible.name: dice
        Trazo { anchors.centerIn: parent; dibujo: rb.dibujo; tam: 25 }
        MouseArea { id: rm; anchors.fill: parent; onClicked: rb.toque() } }
    component Trazo: Item { id: tz; property string dibujo; property real tam: 22; property bool lleno: false; width: tam; height: tam
        Shape { width: 24; height: 24; scale: tz.tam / 24; transformOrigin: Item.TopLeft; preferredRendererType: Shape.CurveRenderer
            ShapePath { strokeColor: "#ffffff"; strokeWidth: 1.9; fillColor: tz.lleno ? "#ffffff" : "transparent"; capStyle: ShapePath.RoundCap; joinStyle: ShapePath.RoundJoin; PathSvg { path: tz.dibujo } } } }

    MouseArea {
        anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.ArrowCursor
        onClicked: ui.despierta()

        Letra { id: fecha; x: 64; y: ui.height * 0.105; font.pixelSize: 25; text: ui.mayus(ui.ahora.toLocaleDateString(Qt.locale(), "dddd, d 'de' MMMM")) }
        Item { id: reloj; x: 58; anchors.top: fecha.bottom; anchors.topMargin: 6; width: hora.implicitWidth; height: hora.implicitHeight
            Text { id: hora; text: ui.ahora.toLocaleTimeString(Qt.locale(), "h:mm ap").replace(/\s?[ap]\.?\s?m\.?/i, ""); font.family: "Onest"; font.weight: Font.DemiBold; font.pixelSize: Math.min(236, ui.height * 0.27); lineHeight: 0.92; color: "#fff"; visible: false; layer.enabled: true }
            Rectangle { id: baño; anchors.fill: hora; visible: false; layer.enabled: true; gradient: Gradient { GradientStop { position: 0.1; color: "#ffffff" } GradientStop { position: 0.9; color: "#b0c4c8dc" } } }
            MultiEffect { anchors.fill: hora; source: baño; maskEnabled: true; maskSource: hora; maskThresholdMin: 0.5; maskSpreadAtMin: 1.0 } }

        Row { visible: gustos.tarjetas; x: 64; anchors.top: reloj.bottom; anchors.topMargin: ui.height * 0.05; spacing: 17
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

        Letra { anchors { horizontalCenter: parent.horizontalCenter; bottom: capsula.top; bottomMargin: 16 } font.pixelSize: 15; text: [mayusculas.locked ? "Bloq Mayús está puesto" : "", root.notification].filter(t => t).join(" · ") }
        Vidrio {
            id: capsula; anchors.horizontalCenter: parent.horizontalCenter; anchors.horizontalCenterOffset: corre; property real corre: 0; anchors.bottom: parent.bottom; anchors.bottomMargin: 34
            width: 378; height: 72; radio: 36
            SequentialAnimation { id: tiembla; loops: 2; NumberAnimation { target: capsula; property: "corre"; to: 12; duration: 55 } NumberAnimation { target: capsula; property: "corre"; to: -12; duration: 90 } NumberAnimation { target: capsula; property: "corre"; to: 0; duration: 55 } }
            Rectangle { id: cara; x: 13; width: 46; height: 46; radius: 23; anchors.verticalCenter: parent.verticalCenter; color: "#f0432c"
                Letra { anchors.centerIn: parent; text: kscreenlocker_userName.charAt(0).toUpperCase(); font.pixelSize: 19; font.weight: Font.DemiBold }
                Image { anchors.fill: parent; source: kscreenlocker_userImage !== "" ? "file://" + kscreenlocker_userImage.split("/").map(encodeURIComponent).join("/") : ""; fillMode: Image.PreserveAspectCrop; layer.enabled: true; layer.effect: MultiEffect { maskEnabled: true; maskSource: cm; maskThresholdMin: 0.5; maskSpreadAtMin: 1 } }
                Rectangle { id: cm; anchors.fill: parent; radius: 23; visible: false; layer.enabled: true } }
            Column { anchors { left: cara.right; leftMargin: 13; verticalCenter: parent.verticalCenter } opacity: ui.activa ? 0 : 1; Behavior on opacity { NumberAnimation { duration: 160 } }
                Letra { text: ui.mayus(kscreenlocker_userName); font.weight: Font.DemiBold }
                Letra { text: ui.libre ? "Toca para entrar" : "Toca o escribe tu clave"; font.pixelSize: 13 } }
            TextInput {
                id: clave; focus: true; opacity: ui.activa ? 1 : 0; Behavior on opacity { NumberAnimation { duration: 160 } }
                anchors { left: cara.right; leftMargin: 14; right: boton.left; rightMargin: 12; verticalCenter: parent.verticalCenter }
                echoMode: TextInput.Password; passwordCharacter: "●"; passwordMaskDelay: 0; inputMethodHints: Qt.ImhHiddenText | Qt.ImhSensitiveData | Qt.ImhNoAutoUppercase | Qt.ImhNoPredictiveText
                color: "#ffffff"; font.family: "Onest"; font.pixelSize: 17; clip: true; enabled: !authenticator.graceLocked && !espera.running; cursorVisible: ui.activa && activeFocus
                Accessible.role: Accessible.EditableText; Accessible.name: "Clave"; Accessible.passwordEdit: true
                text: PasswordSync.password
                onTextChanged: if (text !== "") { if (!ui.activa) ui.despierta(); reposo.restart() }
                onAccepted: ui.activa ? ui.entra() : ui.despierta()
                Keys.onEscapePressed: { text = ""; ui.activa = false }
                Keys.onPressed: e => { if (!ui.activa) ui.despierta(); e.accepted = false }
                Letra { visible: clave.text === ""; text: espera.running ? "Espera un momento…" : "Tu clave"; color: "#d0ffffff"; font.pixelSize: 16 }
            }
            Binding { target: PasswordSync; property: "password"; value: clave.text }
            Rectangle { id: boton; width: 46; height: 46; radius: 23; anchors { right: parent.right; rightMargin: 13; verticalCenter: parent.verticalCenter } color: bm.pressed ? "#60ffffff" : ui.activa && clave.text !== "" ? "#e2503a" : "#30ffffff"; border.width: 1; border.color: "#60ffffff"
                Accessible.role: Accessible.Button; Accessible.name: "Desbloquear"
                Trazo { anchors.centerIn: parent; dibujo: ui.activa && clave.text !== "" ? "M5 12h13M12 6l6 6-6 6" : "M5 11h14v9H5zM8 11V8a4 4 0 0 1 8 0v3" }
                MouseArea { id: bm; anchors.fill: parent; onClicked: ui.activa && clave.text !== "" ? ui.entra() : ui.despierta() } }
        }
        Redondo { visible: root.suspendToRamSupported; dice: "Suspender"; dibujo: "M20 14A8 8 0 1 1 10 4a7 7 0 0 0 10 10z"; anchors { left: parent.left; leftMargin: 64; bottom: parent.bottom; bottomMargin: 35 } onToque: root.suspendToRam() }
        Redondo { visible: sesion.canSwitchUser; dice: "Cambiar de usuario"; dibujo: "M9 5a4 4 0 1 0 .1 0M2 20c0-8 14-8 14 0M15 5a4 4 0 0 1 0 8M18 15c3 1 4 3 4 5"; anchors { right: parent.right; rightMargin: 64; bottom: parent.bottom; bottomMargin: 35 } onToque: sesion.switchUser() }
    }
}
