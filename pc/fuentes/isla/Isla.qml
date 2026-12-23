import QtQuick
import QtQuick.Shapes
import QtQuick.Effects

Item {
    id: raiz
    property bool abierta: false
    property string aviso: ""          // texto breve que toma la isla unos segundos
    property color avisoColor: "#8be0a4"
    property int resta: 0              // segundos del temporizador
    property date ahora: new Date()

    readonly property bool conMusica: medios.suena && gustos.musica
    readonly property bool mostrada: gustos.visible
    onMostradaChanged: ventana.mostrar(mostrada)
    readonly property real k: abierta ? 1 : gustos.escala      // tamaño elegido en Ajustes; abierta mide siempre igual
    readonly property string estado: abierta ? "abierta" : aviso !== "" ? "aviso" : resta > 0 ? "tiempo" : conMusica ? "musica" : "quieta"

    function reloj(s) { return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0") }
    function avisar(t, c) { aviso = t; avisoColor = c; quitaAviso.restart() }

    Timer { id: quitaAviso; interval: 3600; onTriggered: raiz.aviso = "" }
    Timer { running: raiz.abierta || raiz.estado === "quieta"; interval: 1000; repeat: true; triggeredOnStart: true; onTriggered: raiz.ahora = new Date() }
    Timer {
        property double fin: 0
        id: cuenta; interval: 250; repeat: true
        onTriggered: {
            raiz.resta = Math.max(0, Math.ceil((fin - Date.now()) / 1000))
            if (raiz.resta === 0) { stop(); raiz.avisar("Se acabó el tiempo", "#ffd166") }
        }
        function pon(min) { fin = Date.now() + min * 60000; raiz.resta = min * 60; restart() }
    }
    Connections {
        target: energia
        function onConectada(si) {
            if (!gustos.bateria) return
            raiz.avisar(si ? "Cargando · " + energia.carga + " %" : "Con batería · " + energia.carga + " %", si ? "#8be0a4" : "#ffd166")
        }
    }

    component Letra: Text {
        color: "#fdf0ea"; font.family: "Onest"; font.pixelSize: 14; font.weight: Font.Medium
        elide: Text.ElideRight; renderType: Text.NativeRendering
    }
    component Onda: Item {
        id: o; property bool viva: false; property real alto: 14
        implicitWidth: 18; implicitHeight: alto
        Row {
            anchors.centerIn: parent; spacing: 2.5
            Repeater {
                model: [0.45, 1, 0.65, 0.85]
                Rectangle {
                    required property real modelData; required property int index
                    width: 2.6; radius: 1.3; color: "#ff7a5c"; anchors.verticalCenter: parent.verticalCenter
                    height: o.alto * (o.viva ? modelData : 0.28)
                    Behavior on height { enabled: !o.viva; NumberAnimation { duration: 260 } }
                    SequentialAnimation on height {
                        running: o.viva; loops: Animation.Infinite
                        NumberAnimation { to: o.alto * 0.25; duration: 280 + index * 70; easing.type: Easing.InOutSine }
                        NumberAnimation { to: o.alto * modelData; duration: 300 + index * 50; easing.type: Easing.InOutSine }
                    }
                }
            }
        }
    }
    component Caratula: Rectangle {
        property alias fuente: img.source; property real lado: 22
        width: lado; height: lado; radius: lado * 0.26; color: "#d9432f"
        Letra { anchors.centerIn: parent; text: "♪"; visible: img.status !== Image.Ready; font.pixelSize: parent.lado * 0.55 }
        Image {
            id: img; anchors.fill: parent; asynchronous: true; fillMode: Image.PreserveAspectCrop; sourceSize: Qt.size(160, 160)
            layer.enabled: true
            layer.effect: MultiEffect { maskEnabled: true; maskSource: molde; maskThresholdMin: 0.5; maskSpreadAtMin: 1 }
        }
        Rectangle { id: molde; anchors.fill: parent; radius: parent.radius; visible: false; layer.enabled: true }
    }
    component Boton: Rectangle {
        id: b; property string dice; property string letrero: ""; property bool fuerte: false; signal toque()
        implicitWidth: Math.max(height, t.implicitWidth + 24); height: 36; radius: height / 2
        color: fuerte ? "#e2503a" : raton.containsMouse ? "#3cffffff" : "#22ffffff"
        scale: raton.pressed ? 0.92 : 1
        Behavior on color { ColorAnimation { duration: 140 } }
        Behavior on scale { SpringAnimation { spring: 5; damping: 0.32 } }
        Accessible.role: Accessible.Button; Accessible.name: dice; Accessible.onPressAction: toque()
        Letra { id: t; anchors.centerIn: parent; text: b.letrero !== "" ? b.letrero : b.dice }
        MouseArea { id: raton; anchors.fill: parent; hoverEnabled: true; onClicked: b.toque() }
    }
    component Flecha: Shape {
        property int tipo: 0   // 0 atras, 1 seguir, 2 pausa, 3 adelante
        width: 18; height: 18; preferredRendererType: Shape.CurveRenderer
        ShapePath {
            strokeWidth: -1; fillColor: "#fdf0ea"
            PathSvg { path: ["M15 3v12L6.5 9zM3.5 3h2v12h-2z", "M5 2.6v12.8L15.5 9z", "M4 3h3.6v12H4zM10.4 3H14v12h-3.6z", "M3 3v12l8.5-6zM12.5 3h2v12h-2z"][tipo] }
        }
    }

    // Se cierra sola al sacar el raton: fuera de la pildora los toques son de las otras ventanas.
    Timer { interval: 700; running: raiz.abierta && !encima.hovered && entro; onTriggered: { raiz.abierta = false } property bool entro: false; id: cierra }

    Rectangle {
        id: pil
        readonly property var medidas: ({ quieta: [gustos.reposo === "fecha" ? 156 : gustos.reposo === "hora" ? 124 : 62, 38], musica: [288, 40], tiempo: [128, 38], aviso: [Math.min(320, avisoT.implicitWidth + 60), 40], abierta: [440, panel.implicitHeight + 32] })[raiz.estado]
        anchors.horizontalCenter: parent.horizontalCenter
        y: raiz.abierta ? 8 : 12
        width: medidas[0] * raiz.k; height: medidas[1] * raiz.k; radius: Math.min(height / 2, 30)
        color: raiz.abierta ? "#8c150b1d" : "#a6120819"
        border.width: 1; border.color: "#30ffffff"
        clip: true
        Behavior on width { SpringAnimation { spring: 4.2; damping: 0.34; epsilon: 0.4 } }
        Behavior on height { SpringAnimation { spring: 4.2; damping: 0.36; epsilon: 0.4 } }
        Behavior on y { NumberAnimation { duration: 220; easing.type: Easing.OutCubic } }
        Behavior on color { ColorAnimation { duration: 220 } }
        onWidthChanged: avisaForma(); onHeightChanged: avisaForma(); onXChanged: avisaForma(); onYChanged: avisaForma()
        Component.onCompleted: avisaForma()
        function avisaForma() { ventana.forma(x, y, width, height, radius) }

        HoverHandler { id: encima; onHoveredChanged: if (hovered) cierra.entro = true }
        MouseArea { anchors.fill: parent; onClicked: { cierra.entro = encima.hovered; raiz.abierta = !raiz.abierta } }

        // --- pildora cerrada ---
        component Capa: Item {
            property string de
            anchors.fill: parent; opacity: raiz.estado === de ? 1 : 0; visible: opacity > 0.01
            scale: raiz.estado === de ? 1 : 0.86
            Behavior on opacity { NumberAnimation { duration: 170 } }
            Behavior on scale { NumberAnimation { duration: 220; easing.type: Easing.OutBack } }
        }
        Capa {
            de: "quieta"
            Row { anchors.centerIn: parent; spacing: 9
                Onda { anchors.verticalCenter: parent.verticalCenter; alto: 12 }
                Letra { visible: gustos.reposo !== "nada"; text: gustos.reposo === "hora" ? raiz.ahora.toLocaleString(Qt.locale(), "h:mm ap").split(/\s/)[0] : raiz.ahora.toLocaleString(Qt.locale(), "ddd d MMM").replace(/\./g, "") } }
        }
        Capa {
            de: "musica"
            Caratula { x: 6; anchors.verticalCenter: parent.verticalCenter; lado: 28; fuente: medios.caratula }
            Letra { anchors { left: parent.left; leftMargin: 44; right: parent.right; rightMargin: 48; verticalCenter: parent.verticalCenter } text: medios.titulo }
            Onda { anchors { right: parent.right; rightMargin: 16; verticalCenter: parent.verticalCenter } alto: 19; viva: raiz.estado === "musica" }
        }
        Capa {
            de: "tiempo"
            Row { anchors.centerIn: parent; spacing: 8
                Rectangle { width: 8; height: 8; radius: 4; color: "#ffd166"; anchors.verticalCenter: parent.verticalCenter }
                Letra { text: raiz.reloj(raiz.resta); font.features: ({ "tnum": 1 }); font.pixelSize: 14 } }
        }
        Capa {
            de: "aviso"
            Row { anchors.centerIn: parent; spacing: 9
                Rectangle { width: 9; height: 9; radius: 4.5; color: raiz.avisoColor; anchors.verticalCenter: parent.verticalCenter }
                Letra { id: avisoT; text: raiz.aviso } }
        }

        // --- abierta ---
        Column {
            id: panel
            anchors.horizontalCenter: parent.horizontalCenter; y: 16; width: 408; spacing: 14
            opacity: raiz.abierta ? 1 : 0; visible: opacity > 0.01
            Behavior on opacity { NumberAnimation { duration: raiz.abierta ? 260 : 110 } }
            Item { width: parent.width; height: 40
                Letra { text: raiz.ahora.toLocaleString(Qt.locale(), "h:mm ap").split(/\s/)[0]; font.pixelSize: 34; font.weight: Font.DemiBold; anchors.verticalCenter: parent.verticalCenter }
                Letra { anchors { right: parent.right; verticalCenter: parent.verticalCenter } horizontalAlignment: Text.AlignRight; color: "#d8c4cf"
                    text: raiz.ahora.toLocaleString(Qt.locale(), "dddd d 'de' MMMM") + (energia.hay ? "\nBatería " + energia.carga + " %" + (energia.enchufada ? ", cargando" : "") : "") } }
            Item { width: parent.width; height: 60; visible: medios.hay
                Caratula { id: gr; lado: 60; fuente: medios.caratula }
                Column { anchors { left: gr.right; leftMargin: 12; right: ctl.left; rightMargin: 10; verticalCenter: parent.verticalCenter } spacing: 3
                    Letra { width: parent.width; text: medios.titulo; font.pixelSize: 15; font.weight: Font.DemiBold }
                    Letra { width: parent.width; text: medios.artista; color: "#d8c4cf" } }
                Row { id: ctl; anchors { right: parent.right; verticalCenter: parent.verticalCenter } spacing: 6
                    Boton { dice: "Anterior"; letrero: " "; width: 36; anchors.verticalCenter: parent.verticalCenter; onToque: medios.orden("Previous"); Flecha { anchors.centerIn: parent; tipo: 0 } }
                    Boton { dice: medios.suena ? "Pausar" : "Reproducir"; letrero: " "; width: 44; height: 44; anchors.verticalCenter: parent.verticalCenter; fuerte: true; onToque: medios.orden("PlayPause"); Flecha { anchors.centerIn: parent; tipo: medios.suena ? 2 : 1 } }
                    Boton { dice: "Siguiente"; letrero: " "; width: 36; anchors.verticalCenter: parent.verticalCenter; onToque: medios.orden("Next"); Flecha { anchors.centerIn: parent; tipo: 3 } } } }
            Row { spacing: 8; visible: energia.modos.length > 0
                Letra { text: "Modo"; color: "#d8c4cf"; width: 64; anchors.verticalCenter: parent.verticalCenter }
                Repeater { model: energia.modos
                    Boton { required property string modelData; fuerte: energia.modo === modelData; onToque: energia.ponerModo(modelData)
                        dice: ({ "power-saver": "Silencio", "balanced": "Equilibrado", "performance": "Turbo" })[modelData] || modelData } } }
            Row { spacing: 8
                Letra { text: "Tiempo"; color: "#d8c4cf"; width: 64; anchors.verticalCenter: parent.verticalCenter }
                Repeater { model: [5, 10, 25, 45]
                    Boton { required property int modelData; dice: modelData + " min"; onToque: { cuenta.pon(modelData); raiz.abierta = false } } }
                Boton { visible: raiz.resta > 0; dice: "Parar"; fuerte: true; onToque: { cuenta.stop(); raiz.resta = 0 } } }
        }
    }
}
