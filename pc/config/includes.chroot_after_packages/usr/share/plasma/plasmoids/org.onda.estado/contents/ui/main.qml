import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.plasma.networkmanagement as Red
import org.kde.bluezqt as BluezQt
import org.kde.plasma.private.volume as Sonido
import org.kde.plasma.private.battery as Bateria
import org.kde.plasma.private.batterymonitor as Energia
import org.kde.plasma.private.brightnesscontrolplugin as Brillo
import org.kde.notificationmanager as Avisos
import org.kde.plasma.plasma5support as P5
import org.kde.plasma.workspace.keyboardlayout as Teclas

PlasmoidItem {
    id: raiz
    toolTipMainText: "Internet, sonido y batería"
    toolTipSubText: red.nombre + (bat.hasBatteries ? "\nBatería " + bat.percent + " %" : "")

    // --- datos ---
    Red.NetworkStatus {
        id: red
        readonly property bool wifi: icono.connectionIcon.indexOf("wireless") >= 0 || icono.connectionIcon.indexOf("wifi") >= 0
        // Manda el icono de Plasma, no la lista: la red interna de la PC (lo, docker) siempre sale «conectada», y con el wifi prendido
        // sin elegir red dice «available». Por eso se veia el wifi lleno estando desconectado.
        readonly property bool hay: icono.connectionIcon !== "" && !/available|disconnected|flightmode|-on$/.test(icono.connectionIcon)
        // Conectada, pero nadie contesta del otro lado: 1 nada, 2 pide entrar con una pagina, 3 a medias
        readonly property bool coja: hay && [1, 2, 3].indexOf(Number(connectivity)) >= 0
        readonly property int fuerza: { const m = icono.connectionIcon.match(/wireless-(?:connected-)?(\d+)/); return m ? Number(m[1]) : 100 }
        readonly property string glifo: !hay ? "sinred" : coja ? (wifi ? "wifino" : "cableno") : !wifi ? "cable" : fuerza > 70 ? "wifi" : fuerza > 45 ? "wifi3" : fuerza > 20 ? "wifi2" : "wifi1"
        readonly property string nombre: !hay ? (radios.wirelessEnabled ? "Sin conectar" : "Sin internet") : limpio(activeConnections) + (coja ? ", sin internet" : "")
        // Plasma arma «Wi-Fi: Connected to Casa»; aca solo interesa el nombre de la red.
        function limpio(t) { const v = String(t).replace(/<[^>]*>/g, "").split("\n").filter(x => x && !/\b(?:lo|docker\d*|br-\w+|virbr\d*|waydroid\d*|lxcbr\d*)$/.test(x.trim())); const l = v[0] || ""; const m = l.match(/(?:to|a|en)\s+(.+)$/i); return m ? m[1] : l }
    }
    Red.ConnectionIcon { id: icono; connectivity: red.connectivity }
    Red.EnabledConnections { id: radios }
    Red.Handler { id: manejo }
    readonly property var mando: manejo
    readonly property var salida: Sonido.PreferredDevice.sink
    readonly property real volumen: salida ? salida.volume / Sonido.PulseAudio.NormalVolume : 0
    readonly property bool mudo: !salida || salida.muted || volumen <= 0
    Bateria.BatteryControlModel { id: bat }
    Energia.PowerProfilesControl { id: perfil; isSilent: raiz.expanded }
    Brillo.ScreenBrightnessControl { id: brillo; isSilent: raiz.expanded }
    Brillo.NightLightControl { id: noche }
    Avisos.Settings { id: avisos }
    readonly property bool callado: !isNaN(avisos.notificationsInhibitedUntil.getTime()) && avisos.notificationsInhibitedUntil > new Date()
    // Que apps ya salen en la isla: se guarda para devolverles su aviso de esquina si la isla se apaga.
    Mensajes { ajustes: avisos; callado: raiz.callado || avisos.notificationsInhibitedByApplication; suyas: JSON.parse(String(plasmoid.configuration.enIsla || "[]")); onGuarda: l => plasmoid.configuration.enIsla = JSON.stringify(l) }
    readonly property bool bt: BluezQt.Manager.bluetoothOperational
    P5.DataSource { id: orden; engine: "executable"; onNewData: s => disconnectSource(s); function corre(c) { connectSource(c) } }

    function cambiaBt() {
        const si = !bt
        BluezQt.Manager.bluetoothBlocked = !si
        BluezQt.Manager.adapters.forEach(a => a.powered = si)
    }
    function cambiaNoche() { orden.corre("/usr/bin/python3 -I /usr/lib/onda/noche.py " + (noche.running ? "no" : "si")) }
    function cambiaAvisos() {
        const d = new Date(); if (callado) d.setFullYear(d.getFullYear() - 1); else d.setFullYear(d.getFullYear() + 1)
        avisos.notificationsInhibitedUntil = d; avisos.save()
    }
    // La lista de redes se cierra sola cada vez que se guarda el panel.
    property bool verRedes: false; property bool verIdioma: false
    // --- con que teclado se escribe
    Teclas.KeyboardLayout { id: tec }
    property string fijo: "latam"; P5.DataSource { engine: "executable"; connectedSources: ["sed -n 's/^XKBLAYOUT=\"\\?\\([a-z]*\\).*/\\1/p' /etc/default/keyboard"]; onNewData: (s, d) => { const t = String(d.stdout || "").trim(); if (t) raiz.fijo = t; disconnectSource(s) } }
    readonly property var nombres: ({ latam: ["ESP", "LAA", "Español", "Latinoamérica"], es: ["ESP", "ES", "Español", "España"], us: ["ING", "US", "Inglés", "Estados Unidos"], gb: ["ING", "RU", "Inglés", "Reino Unido"], br: ["POR", "BR", "Portugués", "Brasil"], pt: ["POR", "PT", "Portugués", "Portugal"], fr: ["FRA", "FR", "Francés", "Francia"], de: ["ALE", "DE", "Alemán", "Alemania"], it: ["ITA", "IT", "Italiano", "Italia"] })
    readonly property var idiomas: { const l = tec.layoutsList.length ? tec.layoutsList.map(x => x.shortName) : [fijo]; return l.map((s, i) => { const n = nombres[s]; return n ? { a: n[0], b: n[1], idioma: n[2], lugar: n[3] } : { a: s.toUpperCase().slice(0, 3), b: "", idioma: tec.layoutsList[i] ? tec.layoutsList[i].longName : s, lugar: "" } }) }
    readonly property int idioma: tec.layoutsList.length ? Math.min(tec.layout, idiomas.length - 1) : 0
    function ponIdioma(i) { orden.corre("qdbus6 org.kde.keyboard /Layouts org.kde.KeyboardLayouts.setLayout " + i); cierra() }
    onExpandedChanged: abierto => { if (!abierto) { verRedes = false; verIdioma = false } }
    function ajustes(p) { orden.corre("onda-ajustes " + p); cierra() }
    function cierra() { raiz.expanded = false }
    function dura(ms) { const m = Math.round(ms / 60000), h = Math.floor(m / 60); return h > 0 ? h + " h " + (m % 60) + " min" : m + " min" }

    // --- en la barra ---
    compactRepresentation: MouseArea {
        id: compacto
        Layout.minimumWidth: fila.implicitWidth + 22; Layout.preferredWidth: Layout.minimumWidth
        hoverEnabled: true
        // Tocar justo el globito de «sin red» abre de una vez la lista para conectarse
        onClicked: e => {
            if (cara.visible && e.x < fila.x + cara.width + 6) { raiz.cierra(); orden.corre("onda-portapapeles emojis"); return }
            if (sigla.visible && e.x > fila.x + sigla.x - 6 && e.x < fila.x + sigla.x + sigla.width + 6) { const ya = raiz.expanded && raiz.verIdioma; raiz.verRedes = false; raiz.verIdioma = !ya; raiz.expanded = !ya; return }
            if (raiz.expanded && raiz.verIdioma) { raiz.verIdioma = false; return }
            if (!raiz.expanded) raiz.verRedes = !red.hay && radios.wirelessHwEnabled && e.x < fila.x + dibujoRed.x + dibujoRed.width + 6; raiz.expanded = !raiz.expanded }
        onWheel: w => { if (raiz.salida) { raiz.salida.volume = Math.max(0, Math.min(Sonido.PulseAudio.NormalVolume, raiz.salida.volume + (w.angleDelta.y > 0 ? 1 : -1) * Sonido.PulseAudio.NormalVolume * 0.05)); raiz.salida.muted = false } }
        Accessible.role: Accessible.Button; Accessible.name: raiz.toolTipMainText
        Rectangle { anchors.fill: parent; anchors.margins: 5; radius: 13; color: "#ffffff"; opacity: raiz.expanded ? 0.2 : compacto.containsMouse ? 0.12 : 0; Behavior on opacity { NumberAnimation { duration: 140 } } }
        Row {
            id: fila; anchors.centerIn: parent; spacing: 12
            Glifo { id: cara; visible: plasmoid.configuration.emojis; nombre: "cara"; tam: 21; anchors.verticalCenter: parent.verticalCenter; Accessible.role: Accessible.Button; Accessible.name: "Emojis" }
            Column { id: sigla; visible: plasmoid.configuration.idioma; anchors.verticalCenter: parent.verticalCenter; Accessible.role: Accessible.Button; Accessible.name: "Idioma del teclado"; spacing: -2
                Letra { anchors.horizontalCenter: parent.horizontalCenter; text: raiz.idiomas[raiz.idioma].a; font.pixelSize: 12; font.weight: Font.DemiBold } Letra { visible: text !== ""; anchors.horizontalCenter: parent.horizontalCenter; text: raiz.idiomas[raiz.idioma].b; font.pixelSize: 12; font.weight: Font.DemiBold } }
            Glifo { id: dibujoRed; nombre: red.glifo; anchors.verticalCenter: parent.verticalCenter }
            Glifo { nombre: raiz.mudo ? "mudo" : "sonido"; anchors.verticalCenter: parent.verticalCenter }
            Pila { visible: bat.hasBatteries; carga: bat.percent; enchufada: bat.pluggedIn; anchors.verticalCenter: parent.verticalCenter }
            Letra { visible: bat.hasBatteries; text: bat.percent + " %"; font.weight: Font.DemiBold; anchors.verticalCenter: parent.verticalCenter }
        }
    }

    // --- panel ---
    fullRepresentation: Item {
        Layout.preferredWidth: 404; Layout.minimumWidth: 404; Layout.maximumWidth: 404
        Layout.preferredHeight: (raiz.verIdioma ? idio.implicitHeight : raiz.verRedes ? redes.implicitHeight : col.implicitHeight) + 16; Layout.minimumHeight: Layout.preferredHeight; Layout.maximumHeight: Layout.preferredHeight
        Idioma { id: idio; visible: raiz.verIdioma; anchors { left: parent.left; right: parent.right; top: parent.top; margins: 8 } lista: raiz.idiomas; cual: raiz.idioma; onElige: i => raiz.ponIdioma(i); onMas: raiz.ajustes("teclado") }
        Redes { id: redes; visible: raiz.verRedes && !raiz.verIdioma; anchors { left: parent.left; right: parent.right; top: parent.top; margins: 8 }
            manejo: raiz.mando; prendido: radios.wirelessEnabled
            onVolver: raiz.verRedes = false; onEnciende: si => manejo.enableWireless(si); onAjustes: { raiz.ajustes("red") } }
        ColumnLayout {
            visible: !raiz.verRedes && !raiz.verIdioma
            id: col; anchors { left: parent.left; right: parent.right; top: parent.top; margins: 8 } spacing: 10
            readonly property bool ver: raiz.expanded && !raiz.verRedes && !raiz.verIdioma
            RowLayout {
                Layout.fillWidth: true; spacing: 10; uniformCellSizes: true
                Tarjeta { turno: 0; ver: col.ver; Layout.fillWidth: true; Layout.preferredWidth: 10; Layout.preferredHeight: 160
                    Column { anchors { fill: parent; margins: 6 } spacing: 5
                        Renglon { width: parent.width; glifo: red.hay ? red.glifo : "wifi"; tono: "#2f8bff"; puesto: red.hay; abre: true
                            dice: red.hay && !red.wifi ? "Internet" : "Wifi"; estado: red.hay ? red.nombre : radios.wirelessEnabled ? "Elige una red" : "Apagado"
                            onToque: { if (radios.wirelessEnabled && !red.hay) raiz.verRedes = true; else manejo.enableWireless(!radios.wirelessEnabled) }
                            onMas: raiz.verRedes = true }
                        Renglon { width: parent.width; glifo: "bt"; tono: "#2f8bff"; dice: "Bluetooth"; puesto: raiz.bt; abre: true; onToque: raiz.cambiaBt(); onMas: raiz.ajustes("red")
                            estado: { if (!raiz.bt) return "Apagado"; const c = BluezQt.Manager.devices.filter(d => d.connected); return c.length === 1 ? c[0].name : c.length > 1 ? c.length + " conectados" : "Encendido" } }
                        Renglon { width: parent.width; glifo: "avion"; tono: "#ff9f1c"; dice: "Modo avión"; puesto: !radios.wirelessEnabled && !raiz.bt; estado: puesto ? "Encendido" : "Apagado"; onToque: manejo.enableAirplaneMode(!puesto); onMas: raiz.ajustes("red") } } }
                ColumnLayout { Layout.fillWidth: true; Layout.preferredWidth: 10; spacing: 10
                    Tarjeta { turno: 1; ver: col.ver; Layout.fillWidth: true; Layout.preferredHeight: 75
                        Renglon { anchors { left: parent.left; right: parent.right; margins: 6; verticalCenter: parent.verticalCenter } implicitHeight: 58; glifo: "luna"; tono: "#7a5cff"; dice: "No molestar"; puesto: raiz.callado; estado: puesto ? "Avisos en silencio" : "Apagado"; onToque: raiz.cambiaAvisos(); onMas: raiz.ajustes("avisos") } }
                    RowLayout { Layout.fillWidth: true; spacing: 10; uniformCellSizes: true
                        Loseta { turno: 2; ver: col.ver; glifo: "luz"; tono: "#ffb020"; dice: "Luz cálida"; puesta: noche.running; onToque: raiz.cambiaNoche(); onMas: raiz.ajustes("pantalla") }
                        Loseta { turno: 3; ver: col.ver; glifo: "camara"; dice: "Capturar"; onToque: { raiz.cierra(); orden.corre("sleep 0.5; spectacle") } onMas: toque() } } }
            }
            Tarjeta { turno: 4; ver: col.ver; visible: !!perfil.profiles && perfil.profiles.length > 1; Layout.fillWidth: true; Layout.preferredHeight: 52
                Modos { anchors { fill: parent; margins: 6 } modos: perfil.profiles || []; activo: perfil.activeProfile || ""; onToque: m => { if (/^[a-z-]+$/.test(m)) orden.corre("/usr/bin/python3 -I /usr/lib/onda/potencia.py pon " + m) } } }
            Tarjeta { turno: 5; ver: col.ver; Layout.fillWidth: true; Layout.preferredHeight: 84
                Letra { x: 15; y: 11; text: "Sonido"; font.weight: Font.DemiBold; font.pixelSize: 14 }
                Letra { anchors { right: parent.right; rightMargin: 15; left: parent.left; leftMargin: 90 } y: 12; horizontalAlignment: Text.AlignRight; opacity: 0.94; text: raiz.salida ? raiz.salida.description : "Sin parlantes" }
                Barra { anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 12 } glifo: raiz.mudo ? "mudo" : "sonido"; dice: "Volumen"; valor: raiz.mudo ? 0 : Math.min(1, raiz.volumen); enabled: !!raiz.salida
                    onMueve: v => { raiz.salida.volume = Math.round(v * Sonido.PulseAudio.NormalVolume); raiz.salida.muted = false }
                    onIcono: raiz.salida.muted = !raiz.salida.muted } }
            Repeater {
                model: brillo.isBrightnessAvailable ? brillo.displays : null
                Tarjeta { id: tb; required property string displayName; required property int brightness; required property int maxBrightness
                    turno: 6; ver: col.ver; Layout.fillWidth: true; Layout.preferredHeight: 84
                    Letra { x: 15; y: 11; text: "Brillo"; font.weight: Font.DemiBold; font.pixelSize: 14 }
                    Letra { anchors { right: parent.right; rightMargin: 15 } y: 12; opacity: 0.94; text: Math.round(tb.brightness * 100 / Math.max(1, tb.maxBrightness)) + " %" }
                    Barra { anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 12 } glifo: "sol"; dice: "Brillo"; valor: tb.maxBrightness > 0 ? tb.brightness / tb.maxBrightness : 0
                        onMueve: v => brillo.setBrightness(tb.displayName, Math.max(1, Math.round(v * tb.maxBrightness))) } }
            }
            RowLayout {
                Layout.fillWidth: true; Layout.leftMargin: 6; Layout.rightMargin: 2; spacing: 10
                Pila { visible: bat.hasBatteries; carga: bat.percent; enchufada: bat.pluggedIn }
                Letra { Layout.fillWidth: true; font.pixelSize: 14
                    text: !bat.hasBatteries ? "Conectada a la corriente" : bat.percent + " %" + (bat.pluggedIn ? (bat.percent >= 99 ? ", completa" : ", cargando") : bat.smoothedRemainingMsec > 0 ? ", quedan " + raiz.dura(bat.smoothedRemainingMsec) : "") }
                Redondo { glifo: "ajustes"; dice: "Ajustes"; onToque: raiz.ajustes("") }
                Redondo { glifo: "candado"; dice: "Bloquear"; onToque: { raiz.cierra(); orden.corre("loginctl lock-session") } }
            }
        }
    }
}
