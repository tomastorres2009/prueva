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
    property bool detras: true   // hay una ventana detras; hasta que KWin avise, se supone que si
    readonly property bool mostrada: gustos.visible && (!jugando || hablando || subs.vive || clau.usa || (alerta !== null && alerta.tipo === "peligro"))
    onMostradaChanged: ventana.mostrar(mostrada)
    readonly property real k: abierta ? 1 : gustos.escala      // tamaño elegido en Ajustes; abierta mide siempre igual
    readonly property bool conRepisa: repisa.llega || repisa.sale || repisaAbierta
    property bool repisaAbierta: false
    readonly property string estado: hablando ? (esparki.fase === "piensa" || esparki.fase === "dicta" ? "piensa" : "esparki") : conRepisa ? "repisa" : abierta ? "abierta" : alerta ? "alerta" : mensaje ? "mensaje" : tomada ? "captura" : une ? "enlace" : larguea ? "larga" : clau.usa ? "claude" : aviso !== "" ? "aviso" : subs.t !== "" ? "subtitulos" : graba ? "graba" : resta > 0 ? "tiempo" : repisa.n > 0 ? "guarda" : conMusica ? "musica" : "quieta"

    // Con una ventana debajo, lo que no urge se recoge en una raya contra el borde: asi no tapa pestañas ni botones. Al acercar el raton baja.
    property bool asoma: false
    readonly property bool recogida: gustos.recoge && detras && !jugando && !asoma && ["quieta", "musica", "tiempo", "guarda"].indexOf(estado) >= 0
    Item { x: pil.x; y: 0; width: pil.width; height: pil.y + pil.height; HoverHandler { id: cerca } }      // hasta el borde de la pantalla: al bajar, la isla deja al raton por encima
    Timer { interval: 160; running: raiz.recogida && (encima.hovered || cerca.hovered); onTriggered: raiz.asoma = true }
    Timer { interval: 900; running: raiz.asoma && !encima.hovered && !cerca.hovered && !raiz.abierta && !raiz.conRepisa; onTriggered: raiz.asoma = false }

    readonly property bool hablando: esparki.fase !== "nada"
    onHablandoChanged: if (hablando) abierta = false
    // Subtitulos en vivo: la isla se estira con lo que suena y se recoge cuando hay silencio.
    QtObject { id: subs; property bool vive: false; property string t: ""; property bool nota: false; property bool ancha: false; onViveChanged: ventana.encima(vive)
        function pon(json) { let d; try { d = JSON.parse(json) } catch (e) { return }
            if (d.vive !== undefined) vive = d.vive
            if (!d.t) { t = ""; callaS.stop(); return }
            let x = d.t; if (x.length > 128) x = "… " + x.slice(-124).replace(/^\S*\s/, "")       // de lo largo se ve el final, que es lo que se esta diciendo
            nota = !!d.nota; ancha = x.length > 44 || ancha && !nuevo; nuevo = !!d.ya; t = x; callaS.interval = d.nota ? 2500 : 5000; callaS.restart() }
        property bool nuevo: true }
    Timer { id: callaS; onTriggered: { subs.t = ""; subs.ancha = false; subs.nuevo = true } }
    // Claude manejando la PC: mientras usa algo se ve que hace, con su boton de parar. Prendido y quieto queda un punto.
    QtObject { id: clau; property bool si: false; property bool usa: false; property string t: "" }
    Timer { id: callaK; interval: 6000; onTriggered: clau.usa = false }
    Timer { id: faltaK; interval: 16000; onTriggered: { clau.si = false; clau.usa = false } }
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
        function onClaude(si, usa, t) { clau.si = si; if (!si) { clau.usa = false; faltaK.stop(); return } faltaK.restart(); if (usa) { clau.t = t; clau.usa = true; callaK.restart() } }
        function onSubtitulo(json) { subs.pon(json) }
        function onRepisa(l) { if (!l.length) { repisa.cosas = []; raiz.repisaAbierta = false } else { repisa.suma(l, ""); cierraR.entro = false; raiz.repisaAbierta = true; muestraR.restart() } }
        function onJuego(si) { raiz.jugando = si }
        function onDetras(si) { raiz.detras = si } }

    // La captura o el video que acaba de quedar: { ruta, mini, titulo, texto, video }. Se puede arrastrar a otra app desde aca.
    property var tomada: null
    property bool larguea: false      // hay una pagina larga en marcha
    readonly property bool graba: grabacion.fase !== "nada"
    function quedo(d) { tomada = d; miniQ.salto = 0.6; miniQ.entra(); quitaT.restart() }
    Timer { id: quitaT; interval: 7000; onTriggered: if (encima.hovered || miniQ.sale) restart(); else raiz.tomada = null }
    Connections { target: captura
        function onQuedo(ruta, w, h, que) { if (["guarda", "copia", "callada", "comparte"].indexOf(que) >= 0) raiz.quedo({ ruta: ruta, mini: "file://" + ruta, video: false, titulo: que === "copia" ? "Copiada" : "Captura guardada", texto: que === "copia" ? "Lista para pegar" : w + " × " + h + ", ya copiada" }) }
        function onLarguea(si) { raiz.larguea = si }
        function onFallo(t) { raiz.sumaAlerta("cuidado", t, "", "", "") } }
    Connections { target: grabacion
        function onLista(ruta, mini) { raiz.quedo({ ruta: ruta, mini: mini ? "file://" + mini : "", video: true, titulo: "Video guardado", texto: "Videos, Capturas" }) }
        function onMal(t) { raiz.sumaAlerta("cuidado", t, "", "", "") } }

    // Un mensaje que se puede contestar: se ve unos segundos, y con «Contestar» se queda hasta enviarlo.
    property var mensaje: null
    property var esperan: []
    property bool escribiendo: false
    onEscribiendoChanged: { ventana.teclea(escribiendo); if (escribiendo) { quitaM.stop(); escribe.text = ""; escribe.forceActiveFocus() } else quitaM.restart() }
    onEstadoChanged: if (estado !== "mensaje" && escribiendo) escribiendo = false
    Binding { target: alertas; property: "acepta"; value: gustos.mensajes && raiz.mostrada && !raiz.jugando }
    function llegaMensaje(d) {
        if (mensaje && mensaje.id === d.id) { mensaje = d; if (!escribiendo) quitaM.restart(); return }   // sigue la misma conversacion
        if (mensaje && escribiendo || esperan.length) { esperan = esperan.filter(x => x.id !== d.id).concat([d]).slice(-6); return }
        mensaje = d; quitaM.restart()
    }
    function otroMensaje() { escribiendo = false; mensaje = esperan.length ? esperan[0] : null; esperan = esperan.slice(1); if (mensaje) quitaM.restart() }
    function envia() { const t = escribe.text.trim(); if (!t || !mensaje) return; alertas.responde(mensaje.id, t); otroMensaje() }
    Timer { id: quitaM; interval: 9000; onTriggered: if (encima.hovered) restart(); else if (!raiz.escribiendo) raiz.otroMensaje() }
    Connections { target: alertas
        function onMensaje(d) { raiz.llegaMensaje(d) }
        function onQuitalo(id) { raiz.esperan = raiz.esperan.filter(x => x.id != id); if (raiz.mensaje && raiz.mensaje.id == id) raiz.otroMensaje() }
        function onContestado(si) { raiz.avisar(si ? "Enviado" : "Ya no se puede contestar", si ? "#8be0a4" : "#ffb3a6") } }

    // Algo se conecto: { tipo: bt | red | carga, ... }. Se muestra unos segundos y se guarda solo.
    property var une: null
    function muestra(d, ms) { une = d; quitaUne.interval = ms; quitaUne.restart(); capaU.entra() }
    Timer { id: quitaUne; onTriggered: if (encima.hovered && raiz.estado === "enlace") restart(); else raiz.une = null }
    Connections { target: enlaces; function onEnlace(d) {
        if (d.tipo === "red" && d.fase === "fuera" && raiz.une && raiz.une.nombre !== d.nombre) return   // ya se esta uniendo a otra
        // Los aparatos con modelo propio salen en su tarjeta; jugando, solo la isla.
        if (d.tipo === "bt" && !d.si) aparato.suelta(d.nombre)
        if (d.tipo === "bt" && d.si && gustos.tarjeta && !raiz.jugando && aparato.muestra(d)) return
        raiz.muestra(d, d.tipo === "red" && d.fase === "va" ? 25000 : d.tipo === "bt" && d.si ? 4600 : 3200) } }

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
            raiz.muestra({ tipo: "carga", si: si, carga: energia.carga }, si ? 3600 : 2600)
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
        Accessible.role: Accessible.Button; Accessible.name: dice; Accessible.onPressAction: if (enabled) toque()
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

    DropArea { x: pil.x - 26; y: 0; width: pil.width + 52; height: pil.y + pil.height + 8; enabled: !raiz.hablando
        onEntered: d => { if (repisa.sale) return; if (!d.hasUrls && !d.hasText) { d.accepted = false; return } raiz.abierta = false; repisa.llega = true }
        onExited: repisa.llega = false
        onDropped: d => { repisa.llega = false; if (repisa.sale) return; d.accept(Qt.CopyAction); repisa.suma(d.urls, d.hasText ? d.text : ""); cierraR.entro = false; raiz.repisaAbierta = true; muestraR.restart() } }
    Rectangle {
        id: pil
        readonly property var medidas: ({ quieta: [gustos.reposo === "fecha" ? 156 : gustos.reposo === "hora" ? 124 : 62, 38], musica: [288, 40], tiempo: [128, 38], enlace: [Math.min(430, 158 + Math.max(unT.implicitWidth, unX.implicitWidth)), 68], aviso: [Math.min(320, avisoT.implicitWidth + 60), 40], abierta: [440, panel.implicitHeight + 32],
            captura: [430, 84], larga: [340, 52], claude: [Math.min(430, 108 + Math.max(kT.implicitWidth, kX.implicitWidth)), 56], graba: [grabacion.fase === "graba" || grabacion.fase === "pausa" ? 138 : 196, 38],
            mensaje: [430, raiz.escribiendo ? Math.min(meX.implicitHeight, 72) + 104 : 64],
            alerta: [Math.min(430, Math.max(250, 78 + Math.max(alT.implicitWidth, alX.implicitWidth) + (raiz.alerta && raiz.alerta.boton ? 82 : 0))), 60], piensa: [esparki.fase === "dicta" ? 400 : Math.min(400, 74 + piT.implicitWidth + 50), 44], esparki: [500, hablaCol.implicitHeight + 36], repisa: [460, 160], subtitulos: [subs.nota ? suT.implicitWidth + 60 : subs.ancha ? 700 : 400, Math.max(42, suT.height + 22)], guarda: [118 + Math.min(3, repisa.n) * 11 + (repisa.n > 9 ? 8 : 0), 42] })[raiz.estado]
        anchors.horizontalCenter: parent.horizontalCenter
        y: raiz.recogida ? 2 : raiz.abierta ? 8 : 12
        readonly property bool grande: ["abierta", "esparki", "alerta", "mensaje", "enlace", "repisa", "subtitulos", "captura", "larga", "claude"].indexOf(raiz.estado) >= 0
        width: raiz.recogida ? 84 : medidas[0] * (grande ? 1 : raiz.k); height: raiz.recogida ? 5 : medidas[1] * (grande ? 1 : raiz.k); radius: Math.min(height / 2, 34)
        color: raiz.recogida ? (raiz.estado === "tiempo" ? "#ffd166" : raiz.estado === "musica" ? "#ff8a66" : "#d98a7c") : raiz.estado === "alerta" && raiz.alerta && raiz.alerta.tipo === "peligro" ? (cristal ? "#99901a20" : "#ff7a1a20") : cristal ? (raiz.detras || gustos.claro ? "#80341240" : "#1fffffff") : raiz.jugando && gustos.vidrio ? "#c02a1634" : "#ff2a1634"
        // Sobre el fondo, el vidrio claro de los widgets; sobre una ventana (o con fondos claros), el de las ventanas. Jugando se apaga el desenfoque y sin vidrio va solida: transparente sin desenfoque no se lee.
        readonly property bool cristal: gustos.vidrio && !raiz.jugando
        border.width: raiz.graba || clau.usa ? 1.5 : 1; border.color: grabacion.fase === "graba" ? "#ff5a48" : clau.usa ? "#ffb074" : "#59ffffff"      // con el borde rojo siempre se sabe que se esta grabando
        clip: true
        Behavior on width { SpringAnimation { spring: 4.2; damping: 0.34; epsilon: 0.4 } }
        Behavior on height { SpringAnimation { spring: 4.2; damping: 0.36; epsilon: 0.4 } }
        Behavior on y { NumberAnimation { duration: 220; easing.type: Easing.OutCubic } }
        Behavior on color { ColorAnimation { duration: 220 } }
        onWidthChanged: avisaForma(); onHeightChanged: avisaForma(); onXChanged: avisaForma(); onYChanged: avisaForma()
        Component.onCompleted: avisaForma()
        function avisaForma() { ventana.forma(x, y, width, height, radius, raiz.recogida) }
        Connections { target: raiz; function onRecogidaChanged() { pil.avisaForma() } }

        HoverHandler { id: encima; onHoveredChanged: if (hovered) { cierra.entro = true; cierraR.entro = true } }
        MouseArea { anchors.fill: parent; onClicked: { if (raiz.hablando) { if (esparki.fase !== "pregunta" && esparki.fase !== "piensa") esparki.escucha(); return }
            if (raiz.estado === "alerta") { raiz.sigue(); return }
            if (raiz.estado === "mensaje") { if (raiz.escribiendo) escribe.forceActiveFocus(); else if (raiz.mensaje.contesta) raiz.escribiendo = true; else raiz.otroMensaje(); return }
            if (raiz.estado === "enlace") { raiz.une = null; return }
            if (raiz.estado === "captura") { captura.mira(raiz.tomada.ruta); raiz.tomada = null; return }
            if (raiz.estado === "larga" || raiz.estado === "claude") return
            if (raiz.estado === "guarda") { cierraR.entro = encima.hovered; raiz.repisaAbierta = true; return }
            if (raiz.estado === "repisa") return
            cierra.entro = encima.hovered; raiz.abierta = !raiz.abierta } }

        // --- la repisa: lo que se suelta sobre la isla se queda ahi hasta llevarlo a otra ventana ---
        Repisa { id: repisa; anchors.fill: parent; ve: raiz.estado === "repisa"; visible: opacity > 0.01; opacity: !raiz.recogida && (raiz.estado === "repisa" || raiz.estado === "guarda") ? 1 : 0; Behavior on opacity { NumberAnimation { duration: 180 } } onListo: if (!n) raiz.repisaAbierta = false }
        Timer { id: muestraR; interval: 2200; onTriggered: if (!encima.hovered) raiz.repisaAbierta = false; else cierraR.entro = true }
        Timer { id: cierraR; property bool entro: false; interval: 900; running: raiz.repisaAbierta && !encima.hovered && entro && !repisa.sale && !repisa.llega; onTriggered: raiz.repisaAbierta = false }

        // --- pildora cerrada ---
        component Capa: Item {
            property string de
            anchors.fill: parent; opacity: raiz.estado === de && !raiz.recogida ? 1 : 0; visible: opacity > 0.01
            scale: raiz.estado === de ? 1 : 0.86
            Behavior on opacity { NumberAnimation { duration: 170 } }
            Behavior on scale { NumberAnimation { duration: 220; easing.type: Easing.OutBack } }
        }
        Capa {
            de: "quieta"
            Row { anchors.centerIn: parent; spacing: 9
                Rectangle { visible: clau.si; width: 9; height: 9; radius: 4.5; color: "#ffb074"; anchors.verticalCenter: parent.verticalCenter; Accessible.role: Accessible.Indicator; Accessible.name: "Claude puede manejar esta PC" }
                Onda { visible: !esparki.espera; anchors.verticalCenter: parent.verticalCenter; alto: 12 }
                // Apagada y esperando: la esfera chiquita y tenue.
                Image { visible: esparki.espera; readonly property bool sola: gustos.reposo === "nada"; width: sola ? 22 : 18; height: width; anchors.verticalCenter: parent.verticalCenter; source: "file:///usr/share/icons/Onda/scalable/apps/onda-esparki.svg"; sourceSize: Qt.size(66, 66); opacity: sola ? 0.95 : 0.8; Accessible.name: "Esparki espera que la llames" }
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
        // --- grabando: el punto late, corre el tiempo y al lado se para ---
        component Punto: Rectangle { id: pu; property bool vivo: grabacion.fase === "graba"; width: 11; height: 11; radius: 5.5; color: grabacion.fase === "pausa" ? "#ffd166" : "#ff4b3a"
            SequentialAnimation on opacity { running: pu.vivo && pu.visible; loops: Animation.Infinite; alwaysRunToEnd: true; NumberAnimation { to: 0.35; duration: 620; easing.type: Easing.InOutSine } NumberAnimation { to: 1; duration: 620; easing.type: Easing.InOutSine } } }
        Capa { de: "graba"; readonly property bool corre: grabacion.fase === "graba" || grabacion.fase === "pausa"
            Punto { x: 14; anchors.verticalCenter: parent.verticalCenter }
            Letra { x: 34; anchors.verticalCenter: parent.verticalCenter; font.features: ({ "tnum": 1 }); font.weight: Font.DemiBold; text: grabacion.fase === "empieza" ? "Preparando…" : grabacion.fase === "arma" ? "Guardando el video…" : raiz.reloj(grabacion.seg) }
            Rectangle { visible: parent.corre; anchors { right: parent.right; rightMargin: 5; verticalCenter: parent.verticalCenter } width: 28; height: 28; radius: 14; color: pz.containsMouse ? "#ff4b3a" : "#40ffffff"; scale: pz.pressed ? 0.86 : 1; Behavior on scale { NumberAnimation { duration: 140 } } Behavior on color { ColorAnimation { duration: 120 } }
                Rectangle { anchors.centerIn: parent; width: 10; height: 10; radius: 2.5; color: "#ffffff" } MouseArea { id: pz; anchors { fill: parent; margins: -4 } hoverEnabled: true; onClicked: grabacion.para() } Accessible.role: Accessible.Button; Accessible.name: "Parar la grabación"; Accessible.onPressAction: grabacion.para() } }
        Capa { de: "claude"
            Rectangle { x: 15; width: 12; height: 12; radius: 6; color: "#ffb074"; anchors.verticalCenter: parent.verticalCenter
                SequentialAnimation on opacity { running: raiz.estado === "claude"; loops: Animation.Infinite; alwaysRunToEnd: true; NumberAnimation { to: 0.35; duration: 620; easing.type: Easing.InOutSine } NumberAnimation { to: 1; duration: 620; easing.type: Easing.InOutSine } } }
            Column { x: 40; width: parent.width - 98; anchors.verticalCenter: parent.verticalCenter; Letra { id: kT; text: "Claude maneja tu PC"; font.weight: Font.DemiBold } Letra { id: kX; width: Math.min(implicitWidth, parent.width); elide: Text.ElideRight; text: clau.t; font.pixelSize: 13; color: "#ecdce4" } }
            Rectangle { anchors { right: parent.right; rightMargin: 9; verticalCenter: parent.verticalCenter } width: 38; height: 38; radius: 19; color: kz.containsMouse ? "#ff4b3a" : "#40ffffff"; scale: kz.pressed ? 0.86 : 1; Behavior on scale { NumberAnimation { duration: 140 } } Behavior on color { ColorAnimation { duration: 120 } }
                Rectangle { anchors.centerIn: parent; width: 12; height: 12; radius: 3; color: "#ffffff" } MouseArea { id: kz; anchors { fill: parent; margins: -4 } hoverEnabled: true; onClicked: { clau.usa = false; alertas.paraClaude() } } Accessible.role: Accessible.Button; Accessible.name: "Parar a Claude"; Accessible.onPressAction: alertas.paraClaude() } }
        Capa { de: "larga"
            Dibujo { x: 14; anchors.verticalCenter: parent.verticalCenter; traza: "M12 4v15M6 13l6 6 6-6"; SequentialAnimation on anchors.verticalCenterOffset { running: raiz.estado === "larga"; loops: Animation.Infinite; NumberAnimation { from: -3; to: 4; duration: 700; easing.type: Easing.InOutSine } NumberAnimation { to: -3; duration: 500; easing.type: Easing.InOutSine } } }
            Column { x: 50; anchors.verticalCenter: parent.verticalCenter; Letra { text: "Baja despacio por la página"; font.weight: Font.DemiBold } Letra { text: captura.filas > 1 ? captura.filas + " puntos de alto" : "Va guardando lo que aparece"; font.pixelSize: 13; color: "#ecdce4" } }
            Boton { anchors { right: parent.right; rightMargin: 8; verticalCenter: parent.verticalCenter } dice: "Listo"; fuerte: true; onToque: captura.acabaLarga() } }
        Capa { de: "captura"
            Item { id: miniQ; property real salto: 1; property bool sale: false; property var ult: ({}); readonly property var t: raiz.tomada || ult; Connections { target: raiz; function onTomadaChanged() { if (raiz.tomada) miniQ.ult = raiz.tomada } }
                function entra() { brincaT.restart() } NumberAnimation { id: brincaT; target: miniQ; property: "salto"; to: 1; duration: 460; easing.type: Easing.OutBack; easing.overshoot: 1.8 }
                x: 13; width: 96; height: 58; anchors.verticalCenter: parent.verticalCenter; scale: salto
                Rectangle { id: moldeQ; anchors.fill: parent; radius: 11; visible: false; layer.enabled: true }
                Image { id: imQ; anchors.fill: parent; source: miniQ.t.mini || ""; asynchronous: true; cache: false; fillMode: Image.PreserveAspectCrop; sourceSize: Qt.size(288, 0); layer.enabled: true; layer.effect: MultiEffect { maskEnabled: true; maskSource: moldeQ; maskThresholdMin: 0.5; maskSpreadAtMin: 1 } }
                Rectangle { anchors.fill: parent; radius: 11; color: imQ.status === Image.Ready ? "transparent" : "#33ffffff"; border.width: 1; border.color: "#8cffffff" }
                Rectangle { visible: !!miniQ.t.video; anchors.centerIn: parent; width: 28; height: 28; radius: 14; color: "#99000000"; Flecha { anchors.centerIn: parent; anchors.horizontalCenterOffset: 1; scale: 0.72; tipo: 1 } }
                Drag.dragType: Drag.Automatic; Drag.supportedActions: Qt.CopyAction; Drag.proposedAction: Qt.CopyAction; Drag.mimeData: ({ "text/uri-list": miniQ.t.ruta ? "file://" + encodeURI(miniQ.t.ruta) + "\r\n" : "" }); Drag.hotSpot: Qt.point(width / 2, height / 2); Drag.onDragStarted: sale = true; Drag.onDragFinished: { sale = false; Drag.active = false; raiz.tomada = null }
                MouseArea { anchors.fill: parent; property point p0; property bool fue: false; onPressed: m => { p0 = Qt.point(m.x, m.y); fue = false; miniQ.grabToImage(g => miniQ.Drag.imageSource = g.url) } onPositionChanged: m => { if (pressed && !fue && Math.abs(m.x - p0.x) + Math.abs(m.y - p0.y) > 9) { fue = true; miniQ.Drag.active = true } } onClicked: { captura.mira(miniQ.t.ruta); raiz.tomada = null } } Accessible.role: Accessible.Button; Accessible.name: "Ver la captura"; Accessible.onPressAction: captura.mira(t.ruta) }
            Column { x: 122; width: parent.width - 122 - boQ.width - 22; anchors.verticalCenter: parent.verticalCenter; spacing: 1; Letra { width: parent.width; text: miniQ.t.titulo || ""; font.weight: Font.DemiBold; font.pixelSize: 15 } Letra { width: parent.width; text: miniQ.t.texto || ""; font.pixelSize: 13; color: "#ecdce4" } }
            Row { id: boQ; anchors { right: parent.right; rightMargin: 13; verticalCenter: parent.verticalCenter } spacing: 6
                component Chico: Rectangle { id: ch; property string glifo; property string dice; signal toque(); width: 38; height: 38; radius: 19; color: cz.containsMouse ? "#4dffffff" : "#26ffffff"; scale: cz.pressed ? 0.88 : 1; Behavior on scale { NumberAnimation { duration: 140; easing.type: Easing.OutBack } } Glifo { anchors.centerIn: parent; nombre: ch.glifo; tam: 19 } MouseArea { id: cz; anchors.fill: parent; hoverEnabled: true; onClicked: ch.toque() } Accessible.role: Accessible.Button; Accessible.name: dice; Accessible.onPressAction: if (enabled) toque() }
                Chico { glifo: "compartir"; dice: "Compartir"; onToque: { estante.comparte(["file://" + encodeURI(miniQ.t.ruta)]); raiz.tomada = null } }
                Chico { glifo: "carpeta"; dice: "Ver en la carpeta"; onToque: { captura.carpeta(miniQ.t.ruta); raiz.tomada = null } }
                Chico { glifo: "papelera"; dice: "Borrar"; onToque: { captura.tira(miniQ.t.ruta); raiz.tomada = null; raiz.avisar("A la papelera", "#ffd166") } } } }
        Capa {
            de: "aviso"
            Row { anchors.centerIn: parent; spacing: 9
                Rectangle { width: 9; height: 9; radius: 4.5; color: raiz.avisoColor; anchors.verticalCenter: parent.verticalCenter }
                Letra { id: avisoT; text: raiz.aviso } }
        }

        Capa {
            de: "subtitulos"
            Letra { id: suT; property string ult: ""; Binding on ult { when: subs.t !== ""; value: subs.t; restoreMode: Binding.RestoreNone }
                anchors.centerIn: parent; width: subs.nota ? implicitWidth : (subs.ancha ? 700 : 400) - 44; horizontalAlignment: Text.AlignHCenter; wrapMode: subs.nota ? Text.NoWrap : Text.Wrap; maximumLineCount: 2; text: ult; font.pixelSize: subs.nota ? 14 : 18; font.weight: Font.DemiBold; Accessible.role: Accessible.StaticText; Accessible.name: text }
        }
        Capa { id: capaU
            de: "enlace"
            property real va: 0; property real t: 0; property real salto: 1
            readonly property var u: raiz.une || ({}); property var ult: ({}); onUChanged: if (raiz.une) ult = u
            readonly property bool espera: ult.tipo === "red" && ult.fase === "va"; readonly property bool sale: ult.tipo === "bt" && !ult.si || ult.fase === "fuera" || ult.tipo === "carga" && !ult.si
            readonly property int carga: ult.carga === undefined ? -1 : ult.carga
            function entra() { llena.restart(); if (!espera) brinca.restart() }
            NumberAnimation { id: llena; target: capaU; property: "va"; from: 0; to: 1; duration: 1100; easing.type: Easing.OutCubic }
            NumberAnimation { id: brinca; target: capaU; property: "salto"; from: 0.55; to: 1; duration: 520; easing.type: Easing.OutBack; easing.overshoot: 2.2 }
            NumberAnimation on t { running: raiz.estado === "enlace"; from: 0; to: 1; duration: 1300; loops: Animation.Infinite }
            Item { id: unL; x: 14; width: 44; height: 44; anchors.verticalCenter: parent.verticalCenter
                Repeater { model: 2; Rectangle { required property int index; readonly property real k: (capaU.t + index / 2) % 1; anchors.centerIn: parent; width: 44; height: 44; radius: 22; color: "transparent"; border.width: 1.6; border.color: "#ffffff"; scale: 1 + k * 0.5; opacity: capaU.espera || !capaU.sale && capaU.va < 1 ? (1 - k) * 0.6 : 0 } }
                Rectangle { anchors.fill: parent; radius: 22; scale: capaU.salto; border.width: 1; border.color: "#73ffffff"; color: capaU.sale ? "#50506a" : capaU.ult.tipo === "carga" ? "#1f9d63" : capaU.ult.tipo === "red" ? "#2f73c4" : "#6b45a8"
                    // El wifi se prende arco por arco mientras conecta.
                    Repeater { model: capaU.ult.tipo === "red" && capaU.ult.clase === "802-11-wireless" ? ["M12 17.600v.1", "M8.700 14.200a4.700 4.700 0 0 1 6.600 0", "M5.700 11a9 9 0 0 1 12.600 0"] : []
                        Dibujo { required property string modelData; required property int index; anchors.centerIn: parent; anchors.verticalCenterOffset: -2; scale: 1.15; traza: modelData; opacity: capaU.espera ? (Math.floor(capaU.t * 4) % 4 > index ? 1 : 0.28) : 1; Behavior on opacity { NumberAnimation { duration: 150 } } } }
                    Dibujo { visible: !(capaU.ult.tipo === "red" && capaU.ult.clase === "802-11-wireless"); anchors.centerIn: parent; scale: 1.08
                        traza: capaU.ult.tipo === "carga" ? "M13 3L6 13.500h5L10.500 21 18 10h-5.500z" : capaU.ult.tipo === "red" ? "M4 6h16v9H4zM9 20h6M12 15v5" : /phone$/.test(capaU.ult.icono || "") && !/head/.test(capaU.ult.icono) ? "M8 3h8v18H8zM11 18h2" : /audio/.test(capaU.ult.icono || "") ? "M4.500 15v-3a7.500 7.500 0 0 1 15 0v3M4.500 14h3v6h-3zM16.500 14h3v6h-3z" : /gaming/.test(capaU.ult.icono || "") ? "M7 8h10a4 4 0 0 1 3.900 5l-1 4a2 2 0 0 1-3.500.800L14.500 15h-5l-1.900 2.800a2 2 0 0 1-3.500-.800l-1-4A4 4 0 0 1 7 8zM8 10.500v2.500M6.700 11.800h2.600" : /keyboard/.test(capaU.ult.icono || "") ? "M3 7h18v10H3zM7 11v.1M12 11v.1M17 11v.1M8 14h8" : /mouse|tablet/.test(capaU.ult.icono || "") ? "M12 3a5 5 0 0 1 5 5v8a5 5 0 0 1-10 0V8a5 5 0 0 1 5-5zM12 7v3" : "M7 8l10 8-5 4V4l5 4-10 8" } } }
            Column { anchors { left: unL.right; leftMargin: 13; right: unR.visible ? unR.left : parent.right; rightMargin: 14; verticalCenter: parent.verticalCenter } spacing: 1
                Letra { id: unT; width: Math.min(implicitWidth, parent.width); font.pixelSize: 16; font.weight: Font.DemiBold; text: capaU.ult.tipo === "carga" ? (capaU.ult.si ? "Cargando" : "Con batería") : capaU.ult.nombre || "" }
                Letra { id: unX; width: Math.min(implicitWidth, parent.width); font.pixelSize: 13; color: "#ecdce4"; text: capaU.ult.tipo === "carga" ? "Batería " + capaU.carga + " %" : capaU.espera ? "Conectando…" : capaU.sale ? "Desconectado" : capaU.ult.tipo === "red" ? "Ya tienes internet" : "Conectado" } }
            // Anillo de bateria que se llena, o el visto bueno.
            Item { id: unR; visible: capaU.carga >= 0 || !capaU.sale && !capaU.espera; width: 42; height: 42; anchors { right: parent.right; rightMargin: 14; verticalCenter: parent.verticalCenter }
                Shape { anchors.fill: parent; visible: capaU.carga >= 0; preferredRendererType: Shape.CurveRenderer
                    ShapePath { strokeColor: "#33ffffff"; strokeWidth: 4; fillColor: "transparent"; PathAngleArc { centerX: 21; centerY: 21; radiusX: 18; radiusY: 18; startAngle: 0; sweepAngle: 360 } }
                    ShapePath { strokeColor: capaU.carga <= 20 ? "#ff7b6b" : "#6fe39a"; strokeWidth: 4; fillColor: "transparent"; capStyle: ShapePath.RoundCap; PathAngleArc { centerX: 21; centerY: 21; radiusX: 18; radiusY: 18; startAngle: -90; sweepAngle: 3.6 * Math.max(1, capaU.carga) * capaU.va } } }
                Letra { visible: capaU.carga >= 0; anchors.centerIn: parent; text: Math.round(capaU.carga * capaU.va); font.pixelSize: 13; font.weight: Font.DemiBold; font.features: ({ "tnum": 1 }) }
                Rectangle { visible: capaU.carga < 0; anchors.centerIn: parent; width: 32; height: 32; radius: 16; color: "#2fae7d"; scale: capaU.salto; Dibujo { anchors.centerIn: parent; scale: 0.82; traza: "M5 12.500l4.500 4.500L19 7" } } }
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
            id: capaM; de: "mensaje"
            Image { id: meI; x: 12; y: 13; width: 38; height: 38; sourceSize: Qt.size(76, 76); source: !raiz.mensaje ? "" : /^\//.test(raiz.mensaje.icono) ? "file://" + raiz.mensaje.icono : "image://icono/" + (raiz.mensaje.icono || "dialog-messages") }
            Column { id: meC; y: raiz.escribiendo ? 12 : (64 - height) / 2; spacing: 1; anchors { left: parent.left; leftMargin: 62; right: parent.right; rightMargin: meB.visible ? meB.width + 24 : 18 }
                Letra { width: parent.width; text: raiz.mensaje ? raiz.mensaje.titulo || raiz.mensaje.app : ""; font.weight: Font.DemiBold; font.pixelSize: 15 }
                Letra { id: meX; width: parent.width; height: raiz.escribiendo ? Math.min(implicitHeight, 72) : implicitHeight; text: raiz.mensaje ? raiz.mensaje.texto : ""; textFormat: Text.PlainText; font.pixelSize: 13; color: "#ecdce4"; wrapMode: Text.Wrap; maximumLineCount: raiz.escribiendo ? 4 : 1; clip: true } }
            Boton { id: meB; visible: !raiz.escribiendo && raiz.mensaje !== null && !!raiz.mensaje.contesta; y: 14; anchors { right: parent.right; rightMargin: 12 } dice: "Contestar"; onToque: raiz.escribiendo = true }
            Rectangle { visible: raiz.escribiendo; anchors { left: parent.left; leftMargin: 14; right: meE.left; rightMargin: 8; bottom: parent.bottom; bottomMargin: 14 } height: 38; radius: 19; color: "#2affffff"; border.width: 1; border.color: escribe.activeFocus ? "#80ffffff" : "#40ffffff"; clip: true
                TextInput { id: escribe; anchors { fill: parent; leftMargin: 16; rightMargin: 16 } verticalAlignment: TextInput.AlignVCenter; color: "#fdf0ea"; selectionColor: "#e2503a"; font.family: "Onest"; font.pixelSize: 14; maximumLength: 2000; selectByMouse: true; Accessible.name: "Tu respuesta"
                    onAccepted: raiz.envia(); Keys.onEscapePressed: raiz.otroMensaje() }
                Letra { visible: escribe.text === ""; x: 16; anchors.verticalCenter: parent.verticalCenter; text: raiz.mensaje && raiz.mensaje.pista || "Escribe tu respuesta"; opacity: 0.8 } }
            Boton { id: meE; visible: raiz.escribiendo; fuerte: true; height: 38; anchors { right: parent.right; rightMargin: 14; bottom: parent.bottom; bottomMargin: 14 } dice: "Enviar"; enabled: escribe.text.trim() !== ""; opacity: enabled ? 1 : 0.55; onToque: raiz.envia() }
        }
        Capa {
            de: "piensa"
            Esfera { id: piE; x: 9; lado: 28; ligera: true; ola: raiz.estado !== "piensa" ? "" : esparki.fase === "dicta" ? "oye" : "piensa"; voz: piO.voz; anchors.verticalCenter: parent.verticalCenter }
            Letra { id: piT; anchors { left: piE.right; leftMargin: 11; right: parent.right; rightMargin: 46; verticalCenter: parent.verticalCenter } elide: esparki.fase === "dicta" ? Text.ElideLeft : Text.ElideRight; text: esparki.texto || "Pensando" }
            Onda { id: piO; property real voz: 0; anchors { right: parent.right; rightMargin: 17; verticalCenter: parent.verticalCenter } alto: 16; viva: raiz.estado === "piensa" && (esparki.fase !== "dicta" || voz > 0.12); Connections { target: esparki; function onNivel(n) { piO.voz = n } } }
        }
        // --- Esparki: oye, contesta o pide permiso ---
        Item {
            id: capaE; anchors.fill: parent; opacity: raiz.estado === "esparki" ? 1 : 0; visible: opacity > 0.01
            Behavior on opacity { NumberAnimation { duration: 200 } }
            property var barras: Array(33).fill(0)
            Connections { target: esparki; function onNivel(n) { const b = capaE.barras.slice(0, 16); b.unshift(n); const m = b.slice(0, 17); capaE.barras = m.slice(1).reverse().concat(m) } }
            Column {
                id: hablaCol; anchors.horizontalCenter: parent.horizontalCenter; y: 18; width: 452; spacing: 12
                Esfera { lado: esparki.fase === "oye" ? 104 : esparki.fase === "habla" ? 84 : 64; anchors.horizontalCenter: parent.horizontalCenter; ligera: gustos.quieto; ola: raiz.estado !== "esparki" ? "" : esparki.fase === "oye" || esparki.fase === "habla" ? esparki.fase : esparki.fase === "pregunta" && !gustos.quieto ? "mece" : ""; voz: capaE.barras[16] || 0; Behavior on lado { NumberAnimation { duration: 240; easing.type: Easing.OutCubic } } }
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
                Boton { dice: "Hablar con Esparki"; letrero: " "; width: 408 - 16 - bCap.width - bGra.width; Esfera { x: 6; lado: 24; anchors.verticalCenter: parent.verticalCenter } Letra { x: 40; text: "Hablar con Esparki"; anchors.verticalCenter: parent.verticalCenter } onToque: { raiz.abierta = false; esparki.escucha() } }
                Boton { id: bCap; dice: "Captura"; onToque: { raiz.abierta = false; pideC.que = "elige"; pideC.restart() } }
                Boton { id: bGra; enabled: !raiz.graba; opacity: enabled ? 1 : 0.55; dice: "Grabar"; onToque: { raiz.abierta = false; pideC.que = "graba"; pideC.restart() } } Timer { id: pideC; property string que; interval: 320; onTriggered: captura.pide(que) } }
            // Lo que se esta grabando, con sus controles
            Rectangle { visible: raiz.graba; width: 408; height: 52; radius: 26; color: "#2effffff"; border.width: 1; border.color: "#80ff5a48"
                Punto { x: 18; anchors.verticalCenter: parent.verticalCenter }
                Letra { x: 40; anchors.verticalCenter: parent.verticalCenter; font.pixelSize: 15; font.weight: Font.DemiBold; font.features: ({ "tnum": 1 }); text: grabacion.fase === "arma" ? "Guardando el video…" : grabacion.fase === "empieza" ? "Preparando…" : (grabacion.fase === "pausa" ? "En pausa, " : "Grabando, ") + raiz.reloj(grabacion.seg) }
                Row { visible: grabacion.fase === "graba" || grabacion.fase === "pausa"; anchors { right: parent.right; rightMargin: 8; verticalCenter: parent.verticalCenter } spacing: 6
                    Boton { dice: grabacion.fase === "pausa" ? "Seguir" : "Pausar"; onToque: grabacion.pausa() } Boton { dice: "Parar"; fuerte: true; onToque: { grabacion.para(); raiz.abierta = false } } } }
            Boton { visible: subs.vive; width: 408; dice: "Quitar los subtítulos"; onToque: { raiz.abierta = false; alertas.abre("subtitulos") } }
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
