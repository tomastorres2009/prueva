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
    property bool jugando: false
    readonly property bool mostrada: gustos.visible && (!jugando || hablando || (alerta !== null && alerta.tipo === "peligro"))
    onMostradaChanged: ventana.mostrar(mostrada)
    readonly property real k: abierta ? 1 : gustos.escala      // tamaño elegido en Ajustes; abierta mide siempre igual
    readonly property string estado: hablando ? (esparki.fase === "piensa" ? "piensa" : "esparki") : abierta ? "abierta" : alerta ? "alerta" : aviso !== "" ? "aviso" : resta > 0 ? "tiempo" : conMusica ? "musica" : "quieta"

    readonly property bool hablando: esparki.fase !== "nada"
    onHablandoChanged: if (hablando) abierta = false
    // Alertas: de a una, y las de peligro pasan primero.
    property var alerta: null
    property var cola: []
    function sumaAlerta(tipo, titulo, texto, boton, orden) {
        const a = { tipo: tipo, titulo: titulo, texto: texto, boton: boton, orden: orden }
        if (alerta && alerta.titulo === titulo && alerta.texto === texto) return
        cola = tipo === "peligro" ? [a].concat(cola) : cola.concat([a]).slice(0, 6)
        if (!alerta) sigue(); else if (tipo === "peligro" && alerta.tipo !== "peligro") sigue()
    }
    function sigue() { alerta = cola.length ? cola[0] : null; cola = cola.slice(1); if (alerta) { quitaAlerta.interval = alerta.tipo === "peligro" ? 12000 : 5500; quitaAlerta.restart() } }
    Timer { id: quitaAlerta; onTriggered: if (encima.hovered) restart(); else raiz.sigue() }
    Connections { target: alertas
        function onLlega(t, a, b, c, d) { raiz.sumaAlerta(t, a, b, c, d) }
        function onTiempo(m) { cuenta.pon(m) }
        function onJuego(si) { raiz.jugando = si } }

    function reloj(s) { return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0") }
    function avisar(t, c) { aviso = t; avisoColor = c; quitaAviso.restart() }

    Timer { id: quitaAviso; interval: 3600; onTriggered: raiz.aviso = "" }
    Timer { running: raiz.abierta || raiz.estado === "quieta"; interval: 1000; repeat: true; triggeredOnStart: true; onTriggered: raiz.ahora = new Date() }
    Timer {
        property double fin: 0
        id: cuenta; interval: 250; repeat: true
        onTriggered: {
            raiz.resta = Math.max(0, Math.ceil((fin - Date.now()) / 1000))
            if (raiz.resta === 0) { stop(); raiz.sumaAlerta("reloj", "Se acabó el tiempo", "", "", "") }
        }
        function pon(min) { fin = Date.now() + min * 60000; raiz.resta = Math.ceil(min * 60); restart() }
    }
    Connections {
        target: energia
        function onConectada(si) {
            if (!gustos.bateria) return
            raiz.avisar(si ? "Cargando · " + energia.carga + " %" : "Con batería · " + energia.carga + " %", si ? "#8be0a4" : "#ffd166")
        }
    }

    Connections {
        target: energia
        function onPoca(critica) { raiz.sumaAlerta(critica ? "peligro" : "cuidado", critica ? "Conecta el cargador ya" : "Queda poca batería", energia.carga + " por ciento", "", "") }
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
    // La esfera de Esparki: respira cuando oye y gira despacio cuando piensa.
    component Esfera: Item {
        id: e; property real lado: 104; property real voz: 0; property bool gira: false
        width: lado; height: lado
        Rectangle { anchors.centerIn: parent; width: e.lado * (1.1 + e.voz * 0.3); height: width; radius: width / 2; color: "#ff6a4a"; opacity: 0.16 + e.voz * 0.2; Behavior on width { NumberAnimation { duration: 90 } } }
        Image { id: bola; anchors.fill: parent; source: "file:///usr/share/icons/Onda/scalable/apps/onda-esparki.svg"; sourceSize: Qt.size(260, 260); smooth: true
            RotationAnimation on rotation { running: e.gira; from: 0; to: 360; duration: 2600; loops: Animation.Infinite; onRunningChanged: if (!running) bola.rotation = 0 } }
    }
    component Dibujo: Shape { // simbolo de linea dentro de una loseta de color
        property string traza; width: 24; height: 24; preferredRendererType: Shape.CurveRenderer
        ShapePath { strokeColor: "#ffffff"; strokeWidth: 2; fillColor: "transparent"; capStyle: ShapePath.RoundCap; joinStyle: ShapePath.RoundJoin; PathSvg { path: traza } }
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
        readonly property var medidas: ({ quieta: [gustos.reposo === "fecha" ? 156 : gustos.reposo === "hora" ? 124 : 62, 38], musica: [288, 40], tiempo: [128, 38], aviso: [Math.min(320, avisoT.implicitWidth + 60), 40], abierta: [440, panel.implicitHeight + 32],
            alerta: [Math.min(430, Math.max(250, 78 + Math.max(alT.implicitWidth, alX.implicitWidth) + (raiz.alerta && raiz.alerta.boton ? 82 : 0))), 60], piensa: [Math.min(400, 74 + piT.implicitWidth + 50), 44], esparki: [500, hablaCol.implicitHeight + 36] })[raiz.estado]
        anchors.horizontalCenter: parent.horizontalCenter
        y: raiz.abierta ? 8 : 12
        readonly property bool grande: ["abierta", "esparki", "alerta"].indexOf(raiz.estado) >= 0
        width: medidas[0] * (grande ? 1 : raiz.k); height: medidas[1] * (grande ? 1 : raiz.k); radius: Math.min(height / 2, 34)
        color: raiz.estado === "alerta" && raiz.alerta && raiz.alerta.tipo === "peligro" ? "#c0801a1e" : grande ? "#8c150b1d" : "#a6120819"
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
        MouseArea { anchors.fill: parent; onClicked: { if (raiz.hablando) { if (esparki.fase !== "pregunta" && esparki.fase !== "piensa") esparki.escucha(); return }
            if (raiz.estado === "alerta") { raiz.sigue(); return }
            cierra.entro = encima.hovered; raiz.abierta = !raiz.abierta } }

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
                Onda { visible: !esparki.espera; anchors.verticalCenter: parent.verticalCenter; alto: 12 }
                // Apagada y esperando: la esfera chiquita y tenue.
                Image { visible: esparki.espera; width: 18; height: 18; anchors.verticalCenter: parent.verticalCenter; source: "file:///usr/share/icons/Onda/scalable/apps/onda-esparki.svg"; sourceSize: Qt.size(54, 54); opacity: 0.6; Accessible.name: "Esparki espera que la llames" }
                Letra { visible: gustos.reposo !== "nada"; text: gustos.reposo === "hora" ? raiz.ahora.toLocaleString(Qt.locale(), gustos.h24 ? "HH:mm" : "h:mm ap").split(/\s/)[0] : raiz.ahora.toLocaleString(Qt.locale(), "ddd d MMM").replace(/\./g, "") } }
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

        Capa {
            de: "alerta"
            Rectangle { id: alL; x: 12; width: 38; height: 38; radius: 12; anchors.verticalCenter: parent.verticalCenter
                color: ({ peligro: "#e2402c", cuidado: "#d08a16", bien: "#1f8a66", reloj: "#6b45a8" })[raiz.alerta ? raiz.alerta.tipo : ""] || "#2f73c4"
                Dibujo { anchors.centerIn: parent; scale: 0.9
                    traza: ({ peligro: "M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6zM12 8v5M12 16v.1", cuidado: "M12 4l9.500 16h-19zM12 10v4M12 17v.1", bien: "M5 12.500l4.500 4.500L19 7", reloj: "M12 7v5l3.500 2M12 3.500a8.500 8.500 0 1 0 .01 0" })[raiz.alerta ? raiz.alerta.tipo : ""] || "M12 11v6M12 7.500v.1M12 3.500a8.500 8.500 0 1 0 .01 0" }
                SequentialAnimation on scale { running: raiz.estado === "alerta" && raiz.alerta !== null && raiz.alerta.tipo === "peligro"; loops: 4; NumberAnimation { to: 1.12; duration: 220 } NumberAnimation { to: 1; duration: 260 } } }
            Column { anchors { left: alL.right; leftMargin: 12; right: alB.visible ? alB.left : parent.right; rightMargin: 14; verticalCenter: parent.verticalCenter } spacing: 1
                Letra { id: alT; width: Math.min(implicitWidth, parent.width); text: raiz.alerta ? raiz.alerta.titulo : ""; font.weight: Font.DemiBold; font.pixelSize: 15 }
                Letra { id: alX; width: Math.min(implicitWidth, parent.width); visible: text !== ""; text: raiz.alerta ? raiz.alerta.texto : ""; font.pixelSize: 13; color: "#ecdce4" } }
            Boton { id: alB; visible: raiz.alerta !== null && raiz.alerta.boton !== ""; anchors { right: parent.right; rightMargin: 12; verticalCenter: parent.verticalCenter } dice: raiz.alerta ? raiz.alerta.boton : ""; onToque: { alertas.abre(raiz.alerta.orden); raiz.sigue() } }
        }
        Capa {
            de: "piensa"
            Esfera { id: piE; x: 9; lado: 28; gira: raiz.estado === "piensa"; anchors.verticalCenter: parent.verticalCenter }
            Letra { id: piT; anchors { left: piE.right; leftMargin: 11; right: parent.right; rightMargin: 46; verticalCenter: parent.verticalCenter } text: esparki.texto || "Pensando" }
            Onda { anchors { right: parent.right; rightMargin: 17; verticalCenter: parent.verticalCenter } alto: 16; viva: raiz.estado === "piensa" }
        }
        // --- Esparki: oye, contesta o pide permiso ---
        Item {
            id: capaE; anchors.fill: parent; opacity: raiz.estado === "esparki" ? 1 : 0; visible: opacity > 0.01
            Behavior on opacity { NumberAnimation { duration: 200 } }
            property var barras: Array(33).fill(0)
            Connections { target: esparki; function onNivel(n) { const b = capaE.barras.slice(0, 16); b.unshift(n); const m = b.slice(0, 17); capaE.barras = m.slice(1).reverse().concat(m) } }
            Column {
                id: hablaCol; anchors.horizontalCenter: parent.horizontalCenter; y: 18; width: 452; spacing: 12
                Esfera { lado: esparki.fase === "oye" ? 104 : 64; anchors.horizontalCenter: parent.horizontalCenter; voz: esparki.fase === "oye" ? Math.min(1, capaE.barras[16] || 0) : 0; Behavior on lado { NumberAnimation { duration: 240; easing.type: Easing.OutCubic } } }
                Row { visible: esparki.fase === "oye"; anchors.horizontalCenter: parent.horizontalCenter; height: 38; spacing: 5
                    Repeater { model: 33
                        Rectangle { required property int index; width: 4; radius: 2; color: "#ffffff"; anchors.verticalCenter: parent.verticalCenter; opacity: 1 - Math.abs(index - 16) / 26
                            height: 4 + 34 * Math.min(1, (capaE.barras[index] || 0) * (0.7 + 0.5 * Math.abs(Math.sin(index * 1.7)))); Behavior on height { NumberAnimation { duration: 80 } } } } }
                Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap; maximumLineCount: 5; elide: Text.ElideRight; font.pixelSize: esparki.texto.length > 90 ? 16 : 19; font.weight: Font.DemiBold; visible: text !== ""; text: esparki.texto || (esparki.fase === "oye" ? "Te escucho" : "") }
                Letra { visible: esparki.fase === "oye"; anchors.horizontalCenter: parent.horizontalCenter; font.pixelSize: 13; color: "#ecdce4"; text: "Toca la isla para cancelar" }
                Row { visible: esparki.fase === "pregunta"; spacing: 10; anchors.horizontalCenter: parent.horizontalCenter
                    Boton { dice: "Cancelar"; onToque: esparki.confirma(false) }
                    Boton { dice: "Sí, hazlo"; fuerte: true; onToque: esparki.confirma(true) } }
            }
        }

        // --- abierta ---
        Column {
            id: panel
            anchors.horizontalCenter: parent.horizontalCenter; y: 16; width: 408; spacing: 14
            opacity: raiz.abierta ? 1 : 0; visible: opacity > 0.01
            Behavior on opacity { NumberAnimation { duration: raiz.abierta ? 260 : 110 } }
            Item { width: parent.width; height: 40
                Letra { text: raiz.ahora.toLocaleString(Qt.locale(), gustos.h24 ? "HH:mm" : "h:mm ap").split(/\s/)[0]; font.pixelSize: 34; font.weight: Font.DemiBold; anchors.verticalCenter: parent.verticalCenter }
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
            Row { spacing: 8
                Boton { dice: "Hablar con Esparki"; letrero: " "; width: 260; Esfera { x: 6; lado: 24; anchors.verticalCenter: parent.verticalCenter } Letra { x: 40; text: "Hablar con Esparki"; anchors.verticalCenter: parent.verticalCenter } onToque: { raiz.abierta = false; esparki.escucha() } }
                Boton { dice: "Captura"; onToque: { raiz.abierta = false; alertas.abre("spectacle -r") } } }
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
