// La entrada cuando alguien cierra sesion o cambia de persona. Al encender se ve la pantalla de la clave (bloqueo/LockScreenUi.qml), y esta es su hermana:
// primero la hora; con cualquier tecla o toque, la foto y la clave; apagar, en la esquina, como menu.
import QtQuick
import QtQuick.Effects
import QtQuick.Shapes
Rectangle { id: ui; color: "#0b1230"; width: 1920; height: 1080; focus: true
    property bool activa: false; property bool va: false; property string nota: ""; property date ahora: new Date(); property int cual: Math.max(0, userModel.lastIndex); property var gente: []
    readonly property var yo: gente[cual] || ({ usuario: userModel.lastUser, nombre: userModel.lastUser, foto: "", sin: false }); readonly property real e: Math.min(1, height / 860)
    function mayus(t) { return t.charAt(0).toUpperCase() + t.slice(1) }
    function despierta() { activa = true; reposo.restart(); clave.forceActiveFocus() }
    function entra() { if (va || clave.text === "" && !yo.sin) return; va = true; nota = ""; sddm.login(yo.usuario, clave.text, sessionModel.lastIndex) }
    Connections { target: sddm; function onLoginFailed() { ui.va = false; ui.nota = "Esa no es la clave"; clave.text = ""; tiembla.start(); clave.forceActiveFocus() } }
    Timer { interval: 1000; running: true; repeat: true; triggeredOnStart: true; onTriggered: ui.ahora = new Date() }
    Timer { id: reposo; interval: 20000; onTriggered: if (clave.text === "" && !ui.va) ui.activa = false }
    Instantiator { id: lector; model: userModel; delegate: QtObject { required property string name; required property string realName; required property string icon; required property bool needsPassword } onObjectAdded: ui.junta(); onObjectRemoved: ui.junta() }
    function junta() { const l = []; for (let i = 0; i < lector.count; i++) { const o = lector.objectAt(i); if (o) l.push({ usuario: o.name, nombre: o.realName || o.name, foto: /\.face\.icon$/.test(o.icon) && /faces\/\.face\.icon$/.test(o.icon) ? "" : o.icon, sin: !o.needsPassword }) } gente = l }
    component Letra: Text { color: "#ffffff"; font.family: "Onest"; font.pixelSize: 15; font.weight: Font.Medium; elide: Text.ElideRight; textFormat: Text.PlainText }
    component Trazo: Item { id: tz; property string dibujo; property real tam: 22; width: tam; height: tam
        Shape { width: 24; height: 24; scale: tz.tam / 24; transformOrigin: Item.TopLeft; preferredRendererType: Shape.CurveRenderer; ShapePath { strokeColor: "#ffffff"; strokeWidth: 1.9; fillColor: "transparent"; capStyle: ShapePath.RoundCap; joinStyle: ShapePath.RoundJoin; PathSvg { path: tz.dibujo } } } }
    component Foto: Rectangle { id: ft; property var de; property real lado: 168; width: lado; height: lado; radius: lado / 2; color: "#f0432c"
        Letra { anchors.centerIn: parent; text: ft.de ? ft.de.nombre.charAt(0).toUpperCase() : ""; font.pixelSize: ft.lado * 0.42; font.weight: Font.DemiBold }
        Image { anchors.fill: parent; sourceSize: Qt.size(340, 340); source: ft.de ? ft.de.foto : ""; fillMode: Image.PreserveAspectCrop; layer.enabled: true; layer.effect: MultiEffect { maskEnabled: true; maskSource: fm; maskThresholdMin: 0.5; maskSpreadAtMin: 1 } }
        Rectangle { id: fm; anchors.fill: parent; radius: width / 2; visible: false; layer.enabled: true }
        Rectangle { anchors.fill: parent; radius: width / 2; color: "transparent"; border.width: 2; border.color: "#b0ffffff" } }
    Image { id: paisaje; anchors.fill: parent; source: config.background ? "file://" + config.background : ""; fillMode: Image.PreserveAspectCrop; asynchronous: false }
    MultiEffect { anchors.fill: parent; source: paisaje; blurEnabled: true; blur: 1; blurMax: 64; blurMultiplier: 1; saturation: 0.25; autoPaddingEnabled: false; visible: opacity > 0.01; opacity: ui.activa ? 1 : 0; Behavior on opacity { NumberAnimation { duration: 320; easing.type: Easing.OutCubic } } }
    Rectangle { anchors.fill: parent; color: "#0a0512"; opacity: ui.activa ? 0.34 : 0; Behavior on opacity { NumberAnimation { duration: 260 } } }
    MouseArea { anchors.fill: parent; hoverEnabled: true; onClicked: { if (menu.va) menu.va = false; else ui.despierta() } }

    Column { x: 62; y: ui.height * 0.105; opacity: ui.activa ? 0 : 1; Behavior on opacity { NumberAnimation { duration: 200 } }
        Letra { font.pixelSize: 25; text: ui.mayus(ui.ahora.toLocaleDateString(Qt.locale(), "dddd, d 'de' MMMM")) }
        Letra { font.weight: Font.DemiBold; font.pixelSize: Math.min(236, ui.height * 0.27); text: ui.ahora.toLocaleTimeString(Qt.locale(), "h:mm ap").replace(/\s?[ap]\.?\s?m\.?/i, "") } }

    Column { id: co; width: 340; spacing: Math.round(14 * ui.e); anchors.horizontalCenter: parent.horizontalCenter; y: Math.round((ui.height - height) / 2 - ui.height * 0.03) + (ui.activa ? 0 : 26); opacity: ui.activa ? 1 : 0
        Behavior on opacity { NumberAnimation { duration: 220 } } Behavior on y { NumberAnimation { duration: 300; easing.type: Easing.OutCubic } }
        Foto { de: ui.yo; lado: Math.round(190 * ui.e); anchors.horizontalCenter: parent.horizontalCenter }
        Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; text: ui.mayus(ui.yo.nombre); font.pixelSize: Math.round(32 * ui.e); font.weight: Font.DemiBold }
        Letra { visible: !ui.yo.sin; width: parent.width; opacity: ui.va ? 0 : 1; horizontalAlignment: Text.AlignHCenter; font.pixelSize: Math.round(18 * ui.e); text: "Escribe tu contraseña o tu PIN" }
        Item { width: parent.width; height: 50
            Row { anchors.centerIn: parent; spacing: 14; visible: ui.va
                Shape { width: 24; height: 24; anchors.verticalCenter: parent.verticalCenter; preferredRendererType: Shape.CurveRenderer; ShapePath { strokeColor: "#ffffff"; strokeWidth: 2.6; fillColor: "transparent"; capStyle: ShapePath.RoundCap; PathAngleArc { centerX: 12; centerY: 12; radiusX: 10; radiusY: 10; startAngle: 0; sweepAngle: 250 } } RotationAnimation on rotation { running: ui.va; from: 0; to: 360; duration: 900; loops: Animation.Infinite } }
                Letra { text: "Bienvenido, " + ui.mayus(ui.yo.nombre.split(" ")[0]); font.pixelSize: 21; anchors.verticalCenter: parent.verticalCenter } }
            Rectangle { id: capsula; property real corre: 0; anchors.horizontalCenter: parent.horizontalCenter; anchors.horizontalCenterOffset: corre; width: parent.width; height: 50; radius: 25; color: "#59201530"; border.width: 1.2; border.color: "#70ffffff"; opacity: ui.va ? 0 : 1
                SequentialAnimation { id: tiembla; loops: 2; NumberAnimation { target: capsula; property: "corre"; to: 12; duration: 55 } NumberAnimation { target: capsula; property: "corre"; to: -12; duration: 90 } NumberAnimation { target: capsula; property: "corre"; to: 0; duration: 55 } }
                TextInput { id: clave; focus: true; anchors { left: parent.left; leftMargin: 20; right: bt.left; rightMargin: 10; verticalCenter: parent.verticalCenter } echoMode: TextInput.Password; passwordCharacter: "●"; passwordMaskDelay: 0; color: "#ffffff"; font.family: "Onest"; font.pixelSize: 17; clip: true; cursorVisible: ui.activa && activeFocus; enabled: !ui.va
                    Accessible.role: Accessible.EditableText; Accessible.name: "Clave"; Accessible.passwordEdit: true
                    onTextChanged: if (text !== "") ui.despierta()
                    onAccepted: ui.activa ? ui.entra() : ui.despierta()
                    Keys.onEscapePressed: { text = ""; ui.activa = false }
                    Keys.onPressed: e => { if (!ui.activa) ui.despierta(); e.accepted = false }
                    Letra { visible: clave.text === ""; text: ui.yo.sin ? "Toca la flecha para entrar" : "Contraseña o PIN"; color: "#d0ffffff"; font.pixelSize: 16 } }
                Rectangle { id: bt; width: 36; height: 36; radius: 18; anchors { right: parent.right; rightMargin: 7; verticalCenter: parent.verticalCenter } color: bm.containsMouse ? "#45ffffff" : "#26ffffff"; Accessible.role: Accessible.Button; Accessible.name: "Entrar"; Trazo { anchors.centerIn: parent; tam: 19; dibujo: "M5 12h13M12 6l6 6-6 6" } MouseArea { id: bm; anchors.fill: parent; hoverEnabled: true; enabled: ui.activa; onClicked: ui.entra() } } } }
        Letra { width: parent.width; height: 20; horizontalAlignment: Text.AlignHCenter; font.pixelSize: 14; text: [keyboard.capsLock ? "Bloq Mayús está puesto" : "", ui.nota].filter(t => t).join(" · ") } }

    // Las demas personas, abajo a la izquierda
    Column { x: 28; anchors.bottom: parent.bottom; anchors.bottomMargin: 24; spacing: 6; visible: ui.gente.length > 1; opacity: ui.activa ? 1 : 0; Behavior on opacity { NumberAnimation { duration: 200 } }
        Repeater { model: ui.gente
            Rectangle { id: pr; required property int index; required property var modelData; width: 250; height: 54; radius: 14; color: ui.cual === index ? "#40ffffff" : pm.containsMouse ? "#22ffffff" : "transparent"; Accessible.role: Accessible.Button; Accessible.name: modelData.nombre
                Foto { x: 9; lado: 38; de: pr.modelData; anchors.verticalCenter: parent.verticalCenter }
                Letra { x: 60; width: 180; text: ui.mayus(pr.modelData.nombre); anchors.verticalCenter: parent.verticalCenter }
                MouseArea { id: pm; anchors.fill: parent; hoverEnabled: true; enabled: ui.activa && !ui.va; onClicked: { ui.cual = pr.index; ui.nota = ""; clave.text = ""; ui.despierta() } } } } }

    Rectangle { id: apaga; width: 46; height: 46; radius: 12; color: menu.va || am.containsMouse ? "#2cffffff" : "transparent"; anchors { right: parent.right; rightMargin: 28; bottom: parent.bottom; bottomMargin: 24 } Accessible.role: Accessible.Button; Accessible.name: "Apagar o reiniciar"
        Trazo { anchors.centerIn: parent; tam: 23; dibujo: "M12 3v9M7 6.500a8 8 0 1 0 10 0" } MouseArea { id: am; anchors.fill: parent; hoverEnabled: true; onClicked: menu.va = !menu.va } }
    Rectangle { id: menu; property bool va: false; width: 220; height: mc.height + 14; radius: 18; color: "#d9180f26"; border.width: 1.2; border.color: "#70ffffff"; anchors { right: parent.right; rightMargin: 28; bottom: apaga.top; bottomMargin: 10 } opacity: va ? 1 : 0; visible: opacity > 0.01; enabled: va; Behavior on opacity { NumberAnimation { duration: 120 } }
        Column { id: mc; x: 7; y: 7; width: parent.width - 14
            Repeater { model: [{ d: "Suspender", g: "M20 14A8 8 0 1 1 10 4a7 7 0 0 0 10 10z", si: sddm.canSuspend, f: () => sddm.suspend() }, { d: "Apagar", g: "M12 3v9M7 6.500a8 8 0 1 0 10 0", si: sddm.canPowerOff, f: () => sddm.powerOff() }, { d: "Reiniciar", g: "M19 8a8 8 0 1 0 1 6M20 3v5h-5", si: sddm.canReboot, f: () => sddm.reboot() }].filter(x => x.si)
                Rectangle { id: om; required property var modelData; width: mc.width; height: 42; radius: 12; color: oz.containsMouse ? "#28ffffff" : "transparent"; Accessible.role: Accessible.MenuItem; Accessible.name: modelData.d
                    Trazo { x: 13; tam: 19; dibujo: om.modelData.g; anchors.verticalCenter: parent.verticalCenter } Letra { x: 44; text: om.modelData.d; font.pixelSize: 14; anchors.verticalCenter: parent.verticalCenter }
                    MouseArea { id: oz; anchors.fill: parent; hoverEnabled: true; onClicked: { menu.va = false; om.modelData.f() } } } } } }
    Component.onCompleted: { junta(); clave.forceActiveFocus() }
}
