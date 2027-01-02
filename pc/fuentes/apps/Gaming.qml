import QtQuick
import QtQuick.Window
import QtQuick.Effects

// Gaming en grande: tus juegos a pantalla completa, con control, teclado o raton.
// Todo entra por orden(): el control y el teclado mandan exactamente lo mismo.
Window {
    id: v
    visible: true; visibility: Window.FullScreen; color: "#0a0520"; title: "Gaming"
    readonly property real u: Math.min(height / 1080, width / 1500)
    readonly property bool quieto: Number(sis.lee("kdeglobals", "KDE", "AnimationDurationFactor", 1)) === 0
    function ms(n) { return quieto ? 0 : n }
    readonly property string py: "/usr/bin/python3 -I /usr/lib/onda/"
    readonly property color rosa: "#f0288a"

    property var juegos: null; property var fotos: null; property var puestas: []; property var andan: ({})
    property string control: ""; property int carga: -1; property bool conControl: false; property bool turbo: false
    property int pest: 0; property string zona: "tira"; property int boton: 0
    property string capa: ""            // "", opciones, buscar, foto, abriendo
    property int opcion: 0; property int tecla: 0; property bool enLista: false; property int hallado: 0; property string escrito: ""; property int cual: 0; property string nota: ""
    readonly property var pestanas: ["Inicio", "Biblioteca", "Tiendas", "Emuladores", "Capturas"]
    readonly property var recientes: (juegos || []).slice(0, 20)
    readonly property var j: recientes[tira.currentIndex] || null

    readonly property var tiendas: [
        { nombre: "Steam", sub: "En grande, con control", glifo: "juego", tono: "#1c5a9c", abre: ["steam", "steam://open/bigpicture"] },
        { nombre: "Heroic", sub: "Epic, GOG y Amazon", glifo: "estrella", tono: "#8a2850", flat: "com.heroicgameslauncher.hgl" },
        { nombre: "Lutris", sub: "Rockstar, EA y Ubisoft", glifo: "juego", tono: "#b0602a", abre: ["lutris"] },
        { nombre: "Minecraft", sub: "Con Prism Launcher", glifo: "caja", tono: "#3f8a3a", flat: "org.prismlauncher.PrismLauncher" } ]
    readonly property var emuladores: [
        { nombre: "RetroArch", sub: "Muchas consolas en una", glifo: "juego", tono: "#5a4bc0", flat: "org.libretro.RetroArch" },
        { nombre: "Dolphin", sub: "GameCube y Wii", glifo: "gota", tono: "#1f7fae", flat: "org.DolphinEmu.dolphin-emu" },
        { nombre: "PCSX2", sub: "PlayStation 2", glifo: "circulo", tono: "#2f4fa8", flat: "net.pcsx2.PCSX2" },
        { nombre: "PPSSPP", sub: "PSP", glifo: "celular", tono: "#33708a", flat: "org.ppsspp.PPSSPP" },
        { nombre: "mGBA", sub: "Game Boy y Advance", glifo: "pila", tono: "#7a3f9c", flat: "io.mgba.mGBA" },
        { nombre: "melonDS", sub: "Nintendo DS", glifo: "hoja", tono: "#3f8a3a", flat: "net.kuribo64.melonDS" } ]
    readonly property var opciones: [
        { dice: turbo ? "Apagar el turbo" : "Encender el turbo", sub: "Todo el rendimiento para el juego, sin avisos", glifo: "rayo", hace: () => ponTurbo() },
        { dice: "Barra de juego", sub: "Grabar, fotos y medidores", glifo: "camara", hace: () => { capa = ""; sis.llama("org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Barra") } },
        { dice: "Ajustes de juego", sub: "FPS, controles y gráfica", glifo: "ajustes", hace: () => { capa = ""; sis.abre(["onda-ajustes", "rendimiento"]) } },
        { dice: "Suspender la PC", sub: "Vuelves justo donde estabas", glifo: "luna", hace: () => { capa = ""; sis.abre(["/usr/bin/python3", "-I", "/usr/lib/onda/duerme.py", "ya"]) } },
        { dice: "Volver al escritorio", sub: "", glifo: "casa", hace: () => v.close() } ]
    readonly property var letras: "ABCDEFGHIJKLMNÑOPQRSTUVWXYZ0123456789".split("").concat(["espacio", "borrar"])
    readonly property int porFila: 13
    readonly property var hallados: { const p = plano(escrito).split(" ").filter(x => x); return p.length ? (juegos || []).filter(x => p.every(q => plano(x.nombre).indexOf(q) >= 0)).slice(0, 12) : recientes.slice(0, 12) }
    readonly property var enRejilla: pest === 1 ? (juegos || []) : pest === 2 ? tiendas : pest === 3 ? emuladores : pest === 4 ? (fotos || []) : []

    function plano(t) { return t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "") }
    function tono(n) { let h = 0; for (let i = 0; i < n.length; i++) h = (h * 31 + n.charCodeAt(i)) % 360; return Qt.hsla(h / 360, 0.6, 0.42, 1) }
    function url(r) { return r ? "file://" + r.split("/").map(encodeURIComponent).join("/") : "" }
    function lista(t) { try { return JSON.parse(t) } catch (e) { return [] } }
    function mira() {
        sis.corre(py + "juegos.py lista", t => { const id = j ? j.id : ""; juegos = lista(t); const n = recientes.findIndex(x => x.id === id); tira.currentIndex = Math.max(0, n) })
        sis.corre("flatpak list --app --columns=application", t => puestas = t.split("\n"))
        sis.corre("test -e \"$XDG_RUNTIME_DIR/onda-acelera.json\"", (t, c) => turbo = c === 0) }
    function miraFotos() { sis.corre(py + "juegos.py capturas", t => fotos = lista(t)) }
    function ponTurbo() { turbo = !turbo; sis.corre(py + "juego.py acelera " + (turbo ? "si" : "no")) }
    function ve(n) { if (n === pest) return; pest = n; rejilla.currentIndex = 0; zona = "tira"; if (n === 4) miraFotos() }
    function juega(x, desde) { if (!x || capa === "abriendo") return
        const p = desde ? desde.mapToItem(v.contentItem, 0, 0) : Qt.point(v.width / 2, v.height / 2)
        vuelo.juego = x; vuelo.sale(p.x, p.y, desde ? desde.width : 10, desde ? desde.height : 10); capa = "abriendo"; sis.abre(["/usr/bin/python3", "-I", "/usr/lib/onda/juegos.py", "abre", x.id]) }
    function toca(x, quien) {
        if (!x) return
        if (pest === 1) return juega(x, quien)
        if (pest === 4) { if (x.que === "video") sis.abre(["xdg-open", x.ruta]); else { cual = rejilla.currentIndex; capa = "foto" } return }
        if (!x.flat || puestas.indexOf(x.flat) >= 0) return sis.abre(x.abre || ["flatpak", "run", x.flat])
        if (!andan[x.flat]) { nota = ""; marca(x.flat, "Instalando…"); sis.sigue("fp:" + x.flat, ["flatpak", "install", "--noninteractive", "-y", "flathub", x.flat]) } }
    function marca(id, t) { const a = Object.assign({}, andan); if (t) a[id] = t; else delete a[id]; andan = a }
    function pulsaTecla(k) { hallado = 0; if (k === "borrar") escrito = escrito.slice(0, -1); else if (escrito.length < 30) escrito += k === "espacio" ? " " : k.toLowerCase() }
    function abreBuscar() { escrito = ""; tecla = 0; enLista = false; hallado = 0; capa = "buscar" }

    // --- la unica puerta de entrada ---
    function orden(o) {
        if (capa === "abriendo") { if (o === "b") capa = ""; return }
        if (capa === "opciones") {
            if (o === "arriba") opcion = Math.max(0, opcion - 1); else if (o === "abajo") opcion = Math.min(opciones.length - 1, opcion + 1)
            else if (o === "a") opciones[opcion].hace(); else if (o === "b" || o === "x" || o === "menu") capa = ""
            return }
        if (capa === "foto") {
            const f = fotos.map((x, i) => x.que === "foto" ? i : -1).filter(i => i >= 0), n = f.indexOf(cual)
            if (o === "derecha" && n < f.length - 1) cual = f[n + 1]; else if (o === "izquierda" && n > 0) cual = f[n - 1]
            else if (o === "a" || o === "b") { rejilla.currentIndex = cual; capa = "" }
            return }
        if (capa === "buscar") {
            if (o === "b") capa = ""; else if (o === "x") pulsaTecla("borrar"); else if (o === "y") pulsaTecla("espacio")
            else if (enLista) { if (o === "arriba") enLista = false; else if (o === "derecha") hallado = Math.min(hallados.length - 1, hallado + 1); else if (o === "izquierda") hallado = Math.max(0, hallado - 1)
                else if (o === "a") juega(hallados[hallado], halla.currentItem) }
            else if (o === "a") pulsaTecla(letras[tecla])
            else if (o === "derecha") tecla = Math.min(letras.length - 1, tecla + 1); else if (o === "izquierda") tecla = Math.max(0, tecla - 1)
            else if (o === "arriba") tecla = tecla >= porFila ? tecla - porFila : tecla
            else if (o === "abajo") { if (tecla + porFila < letras.length) tecla += porFila; else if (hallados.length) enLista = true }
            return }
        if (o === "lb") return ve(Math.max(0, pest - 1)); if (o === "rb") return ve(Math.min(pestanas.length - 1, pest + 1))
        if (o === "x" || o === "menu") { opcion = 0; capa = "opciones"; return } if (o === "y") return abreBuscar()
        if (o === "b") { if (pest) ve(0); else v.close(); return }
        if (zona === "pestanas") { if (o === "derecha") { ve(Math.min(pestanas.length - 1, pest + 1)); zona = "pestanas" } else if (o === "izquierda") { ve(Math.max(0, pest - 1)); zona = "pestanas" } else if (o === "abajo" || o === "a") zona = pest === 0 && j ? "botones" : "tira"; return }
        if (pest === 0) {
            if (!j) { if (o === "arriba") zona = "pestanas"; else if (o === "a") ve(2); return }
            if (zona === "botones") { if (o === "arriba") zona = "pestanas"; else if (o === "abajo") zona = "tira"; else if (o === "derecha") boton = 1; else if (o === "izquierda") boton = 0; else if (o === "a") boton ? ponTurbo() : juega(j, tira.currentItem); return }
            if (o === "derecha") tira.currentIndex = Math.min(recientes.length - 1, tira.currentIndex + 1); else if (o === "izquierda") tira.currentIndex = Math.max(0, tira.currentIndex - 1)
            else if (o === "arriba") { boton = 0; zona = "botones" } else if (o === "a") juega(j, tira.currentItem)
            return }
        const n = enRejilla.length, c = rejilla.cols, i = rejilla.currentIndex
        if (o === "arriba") { if (i < c) zona = "pestanas"; else rejilla.currentIndex = i - c } else if (o === "abajo") rejilla.currentIndex = i + c < n ? i + c : Math.floor(i / c) < Math.floor((n - 1) / c) ? n - 1 : i
        else if (o === "derecha") rejilla.currentIndex = Math.min(n - 1, i + 1); else if (o === "izquierda") rejilla.currentIndex = Math.max(0, i - 1)
        else if (o === "a") toca(enRejilla[i], rejilla.currentItem)
    }

    Component.onCompleted: { mira(); sis.sigue("mando", ["/usr/bin/python3", "-I", "/usr/lib/onda/mando.py"]); teclas.forceActiveFocus() }
    // Al volver de un juego, la lista ya cambio de orden y las capturas tambien.
    property bool sali: false
    onActiveChanged: if (!active) sali = true; else if (sali) { sali = false; if (capa === "abriendo") capa = ""; mira(); if (pest === 4) miraFotos(); teclas.forceActiveFocus() }
    Connections { target: puerta; function onPide() { v.raise(); v.requestActivate() } }
    Connections { target: sis
        function onLinea(id, t) { if (id !== "mando") return
            if (t.startsWith("hay ")) { v.control = t.slice(4); v.conControl = true } else if (t.startsWith("bateria ")) v.carga = Number(t.slice(8)); else if (t === "falta") { v.control = ""; v.carga = -1; v.conControl = false }
            else if (v.active) { v.conControl = true; v.orden(t) } }   // con un juego delante, el control es del juego
        function onTermino(id, c) { if (id.startsWith("fp:")) { v.marca(id.slice(3), ""); if (c) v.nota = "No se pudo instalar. Revisa el internet"; v.mira() } } }
    Item { id: teclas; focus: true
        readonly property var pares: ({ [Qt.Key_Up]: "arriba", [Qt.Key_Down]: "abajo", [Qt.Key_Left]: "izquierda", [Qt.Key_Right]: "derecha", [Qt.Key_Return]: "a", [Qt.Key_Enter]: "a", [Qt.Key_Escape]: "b", [Qt.Key_Tab]: "rb", [Qt.Key_Backtab]: "lb", [Qt.Key_Menu]: "x", [Qt.Key_F1]: "x" })
        Keys.onPressed: e => { const o = pares[e.key]; v.conControl = false
            if (o) v.orden(o)
            else if (e.key === Qt.Key_Backspace) { if (v.capa === "buscar") v.pulsaTecla("borrar") }
            else if (/^[\p{L}\p{N} ]$/u.test(e.text) && !(e.modifiers & (Qt.ControlModifier | Qt.MetaModifier | Qt.AltModifier)) && (v.capa === "" || v.capa === "buscar")) { if (v.capa === "") { if (e.text === " ") return; v.abreBuscar() } v.pulsaTecla(e.text === " " ? "espacio" : e.text) }
            else return
            e.accepted = true } }

    // --- fondo: la ciudad de neon, o la imagen del juego elegido ---
    Image { id: ciudad; anchors.fill: parent; source: "file:///usr/share/wallpapers/Onda-Neon/contents/images/1920x1080.jpg"; fillMode: Image.PreserveAspectCrop; asynchronous: true }
    Image { id: heroe; anchors.fill: parent; fillMode: Image.PreserveAspectCrop; asynchronous: true; sourceSize.width: 1920
        source: v.pest === 0 && v.j ? v.url(v.j.fondo) : ""; opacity: status === Image.Ready ? 1 : 0; Behavior on opacity { NumberAnimation { duration: v.ms(420) } } }
    Rectangle { anchors.fill: parent; gradient: Gradient { orientation: Gradient.Horizontal; GradientStop { position: 0; color: "#e60a0520" } GradientStop { position: 0.45; color: "#8c0a0520" } GradientStop { position: 1; color: "#1a0a0520" } } }
    Rectangle { anchors.fill: parent; opacity: v.pest ? 1 : 0.6; Behavior on opacity { NumberAnimation { duration: v.ms(260) } } gradient: Gradient { GradientStop { position: 0; color: "#a60a0520" } GradientStop { position: 0.5; color: "#400a0520" } GradientStop { position: 1; color: "#e60a0520" } } }

    component Texto: Letra { font.pixelSize: 24 * v.u }
    component Caratula: Item { id: c
        property var j: ({}); property bool esta: false; property bool conNombre: true; signal toque()
        Accessible.role: Accessible.Button; Accessible.name: j.nombre || ""; Accessible.onPressAction: if (enabled) toque()
        scale: esta ? 1.07 : 1; z: esta ? 2 : 0; Behavior on scale { enabled: !v.quieto; SpringAnimation { spring: 4.2; damping: 0.32 } }
        Rectangle { anchors.centerIn: parent; width: parent.width * 1.12; height: parent.height * 1.1; radius: 40 * v.u; color: v.rosa; opacity: c.esta ? 0.32 : 0; layer.enabled: c.esta && !v.quieto; layer.effect: MultiEffect { blurEnabled: true; blur: 1; blurMax: 48 } Behavior on opacity { NumberAnimation { duration: v.ms(180) } } }
        Rectangle { anchors.fill: parent; radius: 24 * v.u; gradient: Gradient { GradientStop { position: 0; color: Qt.lighter(v.tono(c.j.nombre || ""), 1.5) } GradientStop { position: 1; color: Qt.darker(v.tono(c.j.nombre || ""), 1.7) } } }
        Image { id: f; anchors.fill: parent; source: v.url(c.j.foto); fillMode: Image.PreserveAspectCrop; asynchronous: true; sourceSize.width: 460; visible: false }
        Rectangle { id: m; anchors.fill: parent; radius: 24 * v.u; visible: false; layer.enabled: true }
        MultiEffect { anchors.fill: parent; source: f; maskEnabled: true; maskSource: m; visible: f.status === Image.Ready }
        Image { visible: f.status !== Image.Ready && !!c.j.icono; source: c.j.icono ? (c.j.icono[0] === "/" ? v.url(c.j.icono) : "image://icono/" + c.j.icono) : ""; width: parent.width * 0.44; height: width; sourceSize: Qt.size(192, 192); anchors.centerIn: parent; anchors.verticalCenterOffset: -14 * v.u }
        Rectangle { anchors { left: parent.left; right: parent.right; bottom: parent.bottom } height: 110 * v.u; radius: 24 * v.u; gradient: Gradient { GradientStop { position: 0; color: "#00000000" } GradientStop { position: 1; color: "#cc06031a" } } }
        Texto { visible: c.conNombre; anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 19 * v.u } text: c.j.nombre || ""; font.pixelSize: 21 * v.u; font.weight: Font.DemiBold }
        Rectangle { anchors.fill: parent; radius: 24 * v.u; color: "transparent"; border.width: 5 * v.u; border.color: "#fff"; opacity: c.esta ? 1 : 0; Behavior on opacity { NumberAnimation { duration: v.ms(120) } } }
        MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: c.toque() } }
    component Mando: Rectangle { id: b; property string dice; property bool esta: false; property bool fuerte: false; signal toque()
        width: t.implicitWidth + 74 * v.u; height: 70 * v.u; radius: 22 * v.u; color: fuerte ? v.rosa : "#40ffffff"; border.width: esta ? 4 * v.u : 1; border.color: esta ? "#fff" : "#70ffffff"
        scale: esta ? 1.05 : 1; Behavior on scale { enabled: !v.quieto; SpringAnimation { spring: 4.2; damping: 0.32 } }
        Accessible.role: Accessible.Button; Accessible.name: dice; Accessible.onPressAction: if (enabled) toque()
        Texto { id: t; anchors.centerIn: parent; text: b.dice; font.weight: Font.DemiBold } MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: b.toque() } }

    // --- arriba: secciones, control y hora ---
    Row { id: cabeza; x: 80 * v.u; y: 44 * v.u; spacing: 38 * v.u
        Repeater { model: v.pestanas
            Item { id: p; required property string modelData; required property int index; readonly property bool esta: v.pest === index; width: pt.implicitWidth; height: 46 * v.u
                Accessible.role: Accessible.PageTab; Accessible.name: modelData; Accessible.onPressAction: v.ve(index)
                Texto { id: pt; text: p.modelData; font.weight: Font.DemiBold; opacity: p.esta ? 1 : 0.78 }
                Rectangle { visible: p.esta && v.zona === "pestanas" && v.capa === ""; anchors.fill: parent; anchors.margins: -9 * v.u; anchors.leftMargin: -14 * v.u; anchors.rightMargin: -14 * v.u; radius: 16 * v.u; color: "transparent"; border.width: 3 * v.u; border.color: "#fff" }
                MouseArea { anchors.fill: parent; anchors.margins: -8; cursorShape: Qt.PointingHandCursor; onClicked: v.ve(p.index) } } } }
    Rectangle { readonly property Item a: cabeza.children[v.pest] || null; y: cabeza.y + 41 * v.u; height: 4 * v.u; radius: 2; color: v.rosa; x: a ? cabeza.x + a.x : 0; width: a ? a.width : 0
        Behavior on x { NumberAnimation { duration: v.ms(260); easing.type: Easing.OutCubic } } Behavior on width { NumberAnimation { duration: v.ms(260); easing.type: Easing.OutCubic } } }
    Row { anchors { right: parent.right; rightMargin: 80 * v.u } y: 42 * v.u; spacing: 22 * v.u
        Row { visible: v.turbo; spacing: 8 * v.u; Glifo { nombre: "rayo"; tam: 26 * v.u; tinta: "#ffc46b"; anchors.verticalCenter: parent.verticalCenter } Texto { text: "Turbo"; font.pixelSize: 21 * v.u } }
        Row { visible: v.control !== ""; spacing: 12 * v.u; Glifo { nombre: "juego"; tam: 29 * v.u; anchors.verticalCenter: parent.verticalCenter } Texto { text: v.carga >= 0 ? "Control " + v.carga + " %" : "Control listo"; font.pixelSize: 21 * v.u; color: v.carga >= 0 && v.carga <= 15 ? "#ffb08a" : "#fdf6f2" } }
        Texto { id: hora; font.pixelSize: 21 * v.u; font.weight: Font.DemiBold; Timer { interval: 5000; running: true; repeat: true; triggeredOnStart: true; onTriggered: { const d = new Date(), h = d.getHours(); hora.text = (h % 12 || 12) + ":" + String(d.getMinutes()).padStart(2, "0") + (h < 12 ? " a. m." : " p. m.") } } } }

    // --- Inicio ---
    Item { anchors.fill: parent; visible: opacity > 0; opacity: v.pest === 0 ? 1 : 0; Behavior on opacity { NumberAnimation { duration: v.ms(200) } }
        Column { visible: !!v.j; x: 80 * v.u; y: 164 * v.u; width: parent.width * 0.6; spacing: 0
            Texto { width: parent.width; text: v.j ? v.j.nombre : ""; font.pixelSize: 78 * v.u; font.weight: Font.Bold; fontSizeMode: Text.HorizontalFit; minimumPixelSize: 40 * v.u }
            Item { width: 1; height: 14 * v.u }
            Texto { text: !v.j ? "" : v.j.cuando ? "Jugaste " + v.hace(v.j.cuando) : "Todavía no lo has abierto"; opacity: 0.92 }
            Item { width: 1; height: 28 * v.u }
            Row { spacing: 16 * v.u
                Mando { dice: "Jugar"; fuerte: true; esta: v.zona === "botones" && v.boton === 0 && v.capa === ""; onToque: v.juega(v.j, tira.currentItem) }
                Mando { dice: v.turbo ? "Turbo encendido" : "Encender turbo"; esta: v.zona === "botones" && v.boton === 1 && v.capa === ""; onToque: v.ponTurbo() } }
            Item { width: 1; height: 36 * v.u }
            Row { spacing: 44 * v.u
                Repeater { model: !v.j ? [] : [[v.j.minutos ? (v.j.minutos < 60 ? v.j.minutos + " min" : Math.round(v.j.minutos / 60) + " h") : "", "Jugadas"], [v.j.peso > 1e8 ? (v.j.peso / 1e9).toLocaleString(Qt.locale("es_CO"), "f", v.j.peso < 9.5e9 ? 1 : 0).replace(",0", "") + " GB" : "", "En disco"], [v.j.de, "Viene de"]].filter(x => x[0])
                    Column { required property var modelData; Texto { text: modelData[0]; font.pixelSize: 29 * v.u; font.weight: Font.DemiBold } Texto { text: modelData[1]; font.pixelSize: 19 * v.u; opacity: 0.88 } } } } }
        ListView { id: tira; visible: !!v.j; x: 0; width: parent.width; y: parent.height - height - 96 * v.u; height: 390 * v.u; orientation: ListView.Horizontal; spacing: 24 * v.u; leftMargin: 80 * v.u; rightMargin: 80 * v.u
            model: v.recientes; highlightFollowsCurrentItem: true; highlightMoveDuration: v.ms(280); preferredHighlightBegin: 80 * v.u; preferredHighlightEnd: width - 420 * v.u; highlightRangeMode: ListView.ApplyRange; cacheBuffer: 900
            delegate: Caratula { required property var modelData; required property int index; j: modelData; width: 258 * v.u; height: 344 * v.u; y: 23 * v.u; esta: ListView.isCurrentItem; opacity: v.zona === "tira" || esta ? 1 : 0.85
                onToque: { v.zona = "tira"; if (tira.currentIndex === index) v.juega(modelData, this); else tira.currentIndex = index } } }
        Column { visible: v.juegos !== null && !v.recientes.length; anchors.centerIn: parent; spacing: 20 * v.u
            Glifo { nombre: "juego"; tam: 96 * v.u; anchors.horizontalCenter: parent.horizontalCenter }
            Texto { text: "Aquí van a salir tus juegos"; font.pixelSize: 44 * v.u; font.weight: Font.Bold; anchors.horizontalCenter: parent.horizontalCenter }
            Texto { text: "Entra a una tienda, instala uno y vuelve"; opacity: 0.92; anchors.horizontalCenter: parent.horizontalCenter }
            Mando { dice: "Ver las tiendas"; fuerte: true; esta: v.zona !== "pestanas"; anchors.horizontalCenter: parent.horizontalCenter; onToque: v.ve(2) } } }
    function hace(s) { const d = new Date(s * 1000), h = new Date(); h.setHours(0, 0, 0, 0); const n = Math.ceil((h - d) / 864e5); return n <= 0 ? "hoy" : n === 1 ? "ayer" : n < 30 ? "hace " + n + " días" : "el " + d.toLocaleDateString(Qt.locale("es_CO"), "d 'de' MMMM 'de' yyyy") }

    // --- Biblioteca, Tiendas, Emuladores y Capturas ---
    GridView { id: rejilla; readonly property int cols: Math.max(1, Math.floor(width / cellWidth)); readonly property bool alta: v.pest === 1
        anchors { fill: parent; leftMargin: 66 * v.u; rightMargin: 66 * v.u; topMargin: 128 * v.u; bottomMargin: 104 * v.u } topMargin: 26 * v.u; bottomMargin: 26 * v.u; clip: true
        cellWidth: Math.floor(width / (alta ? 7 : v.pest === 4 ? 4 : 3)); cellHeight: alta ? (cellWidth - 28 * v.u) * 4 / 3 + 28 * v.u : v.pest === 4 ? cellWidth * 0.6 : 170 * v.u
        opacity: v.pest ? 1 : 0; visible: opacity > 0; Behavior on opacity { NumberAnimation { duration: v.ms(200) } }
        model: v.enRejilla; highlightMoveDuration: v.ms(220); keyNavigationEnabled: false; cacheBuffer: 1200
        delegate: Item { id: ce; required property var modelData; required property int index; width: rejilla.cellWidth; height: rejilla.cellHeight; z: GridView.isCurrentItem ? 2 : 0
            readonly property bool esta: GridView.isCurrentItem && v.zona === "tira" && v.capa === ""
            function pulsa(q) { v.zona = "tira"; rejilla.currentIndex = index; v.toca(modelData, q) }
            Loader { anchors.fill: parent; anchors.margins: 14 * v.u; sourceComponent: rejilla.alta ? car : v.pest === 4 ? cap : tie }
            Component { id: car; Caratula { j: ce.modelData; esta: ce.esta; onToque: ce.pulsa(this) } }
            Component { id: cap; Rectangle { radius: 20 * v.u; color: "#1c1240"; clip: true; border.width: ce.esta ? 5 * v.u : 1; border.color: ce.esta ? "#fff" : "#50ffffff"; scale: ce.esta ? 1.05 : 1; Behavior on scale { enabled: !v.quieto; SpringAnimation { spring: 4.2; damping: 0.32 } }
                Accessible.role: Accessible.Button; Accessible.name: (ce.modelData.que === "foto" ? "Foto de " : "Video de ") + v.hace(ce.modelData.cuando || 0); Accessible.onPressAction: ce.pulsa(this)
                Image { anchors.fill: parent; anchors.margins: 6 * v.u; source: ce.modelData.que === "foto" ? v.url(ce.modelData.ruta) : ""; asynchronous: true; sourceSize.width: 480; fillMode: Image.PreserveAspectCrop }
                Column { visible: ce.modelData.que === "video"; anchors.centerIn: parent; spacing: 8 * v.u; Glifo { nombre: "camara"; tam: 52 * v.u; anchors.horizontalCenter: parent.horizontalCenter } Texto { text: "Video, " + v.hace(ce.modelData.cuando || 0); font.pixelSize: 20 * v.u } }
                MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: ce.pulsa(parent) } } }
            Component { id: tie; Rectangle { id: ti; readonly property var d: ce.modelData; readonly property bool puesta: !d.flat || v.puestas.indexOf(d.flat) >= 0
                radius: 26 * v.u; color: ce.esta ? "#52ffffff" : "#2affffff"; border.width: ce.esta ? 4 * v.u : 1; border.color: ce.esta ? "#fff" : "#50ffffff"; scale: ce.esta ? 1.03 : 1; Behavior on scale { enabled: !v.quieto; SpringAnimation { spring: 4.2; damping: 0.32 } }
                Accessible.role: Accessible.Button; Accessible.name: (puesta ? "Abrir " : "Instalar ") + d.nombre; Accessible.onPressAction: ce.pulsa(this)
                Rectangle { id: ic; x: 24 * v.u; width: 84 * v.u; height: width; radius: 24 * v.u; color: ti.d.tono || "#444"; anchors.verticalCenter: parent.verticalCenter; Glifo { anchors.centerIn: parent; nombre: ti.d.glifo || ""; tam: 44 * v.u } }
                Column { anchors { left: ic.right; leftMargin: 22 * v.u; right: parent.right; rightMargin: 20 * v.u; verticalCenter: parent.verticalCenter } spacing: 2 * v.u
                    Texto { width: parent.width; text: ti.d.nombre || ""; font.pixelSize: 26 * v.u; font.weight: Font.DemiBold } Texto { width: parent.width; text: ti.d.sub || ""; font.pixelSize: 19 * v.u; opacity: 0.9 }
                    Texto { width: parent.width; text: v.andan[ti.d.flat] || (ti.puesta ? "Abrir" : "Instalar"); font.pixelSize: 19 * v.u; font.weight: Font.DemiBold; color: ti.puesta ? "#9ff0c4" : "#ffd08a" } }
                MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: ce.pulsa(parent) } } } } }
    Texto { visible: v.pest === 3 || v.nota !== ""; anchors { left: parent.left; leftMargin: 80 * v.u; bottom: parent.bottom; bottomMargin: 112 * v.u } text: v.nota || "Los emuladores van sin juegos: usa copias de los que ya son tuyos"; font.pixelSize: 20 * v.u; opacity: 0.92 }
    Texto { visible: v.pest === 1 && v.juegos !== null && !v.juegos.length || v.pest === 4 && v.fotos !== null && !v.fotos.length; anchors.centerIn: parent; text: v.pest === 1 ? "Todavía no hay juegos instalados" : "Toma fotos y graba con Windows + G, y aparecen aquí"; font.pixelSize: 30 * v.u; font.weight: Font.DemiBold }

    // --- abajo: que hace cada boton ---
    Row { z: 5; x: 80 * v.u; anchors { bottom: parent.bottom; bottomMargin: 34 * v.u } spacing: 34 * v.u
        Repeater { model: v.capa === "buscar" ? [["A", "Elegir", "a", "#2f9e5a"], ["X", "Borrar", "x", "#2f73c4"], ["Y", "Espacio", "y", "#b98a14"], ["B", "Cerrar", "b", "#c2392b"]] : v.capa !== "" ? [["A", "Elegir", "a", "#2f9e5a"], ["B", "Cerrar", "b", "#c2392b"]]
                : [["A", v.pest === 4 ? "Ver" : "Abrir", "a", "#2f9e5a"], ["Y", "Buscar", "y", "#b98a14"], ["X", "Opciones", "x", "#2f73c4"], ["B", v.pest ? "Volver a Inicio" : "Volver al escritorio", "b", "#c2392b"]]
            Item { id: ay; required property var modelData; width: fi.width; height: fi.height; Accessible.role: Accessible.Button; Accessible.name: modelData[1]; Accessible.onPressAction: v.orden(modelData[2])
                Row { id: fi; spacing: 14 * v.u
                    Rectangle { width: v.conControl ? 36 * v.u : tk.implicitWidth + 20 * v.u; height: 36 * v.u; radius: v.conControl ? height / 2 : 9 * v.u; color: v.conControl ? ay.modelData[3] : "#3cffffff"; Texto { id: tk; anchors.centerIn: parent; font.pixelSize: 18 * v.u; font.weight: Font.Bold; text: v.conControl ? ay.modelData[0] : ({ a: "Enter", b: "Esc", x: v.capa === "buscar" ? "Retroceso" : "F1", y: v.capa === "buscar" ? "Barra" : "Escribe" })[ay.modelData[2]] } }
                    Texto { text: ay.modelData[1]; font.pixelSize: 21 * v.u; anchors.verticalCenter: parent.verticalCenter } }
                MouseArea { anchors.fill: parent; anchors.margins: -8; cursorShape: Qt.PointingHandCursor; onClicked: v.orden(ay.modelData[2]) } } } }

    // --- capas ---
    Rectangle { anchors.fill: parent; color: "#b30a0520"; opacity: v.capa === "opciones" || v.capa === "buscar" || v.capa === "foto" ? 1 : 0; visible: opacity > 0; Behavior on opacity { NumberAnimation { duration: v.ms(180) } } MouseArea { anchors.fill: parent; anchors.bottomMargin: 90 * v.u; hoverEnabled: true; onClicked: v.capa = "" } }
    component Hojita: Rectangle { id: hh; property bool sale: false; radius: 34 * v.u; color: "#f0221544"; border.width: 1; border.color: "#66ffffff"; opacity: sale ? 1 : 0; visible: opacity > 0; scale: sale ? 1 : 0.94
        Behavior on opacity { NumberAnimation { duration: v.ms(160) } } Behavior on scale { NumberAnimation { duration: v.ms(260); easing.type: Easing.OutBack; easing.overshoot: 1.1 } } MouseArea { anchors.fill: parent } }
    Hojita { sale: v.capa === "opciones"; anchors { right: parent.right; rightMargin: 80 * v.u; verticalCenter: parent.verticalCenter } width: 620 * v.u; height: ops.height + 48 * v.u
        Column { id: ops; x: 24 * v.u; y: 24 * v.u; width: parent.width - 48 * v.u; spacing: 8 * v.u
            Repeater { model: v.opciones
                Rectangle { id: op; required property var modelData; required property int index; readonly property bool esta: v.opcion === index; width: ops.width; height: 92 * v.u; radius: 22 * v.u; color: esta ? v.rosa : "transparent"; Behavior on color { ColorAnimation { duration: v.ms(120) } }
                    Accessible.role: Accessible.Button; Accessible.name: modelData.dice; Accessible.onPressAction: modelData.hace()
                    Glifo { x: 24 * v.u; nombre: op.modelData.glifo; tam: 34 * v.u; anchors.verticalCenter: parent.verticalCenter }
                    Column { x: 80 * v.u; width: parent.width - 100 * v.u; anchors.verticalCenter: parent.verticalCenter; Texto { width: parent.width; text: op.modelData.dice; font.weight: Font.DemiBold } Texto { visible: text !== ""; width: parent.width; text: op.modelData.sub; font.pixelSize: 19 * v.u; opacity: 0.94 } }
                    MouseArea { anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onPositionChanged: v.opcion = op.index; onClicked: op.modelData.hace() } } } } }
    Hojita { sale: v.capa === "buscar"; anchors.horizontalCenter: parent.horizontalCenter; y: 120 * v.u; width: Math.min(parent.width - 120 * v.u, 1300 * v.u); height: 830 * v.u
        Rectangle { id: cb; x: 40 * v.u; y: 34 * v.u; width: parent.width - 80 * v.u; height: 78 * v.u; radius: 24 * v.u; color: "#26ffffff"; border.width: 1; border.color: "#60ffffff"
            Glifo { x: 24 * v.u; nombre: "lupa"; tam: 34 * v.u; anchors.verticalCenter: parent.verticalCenter } Texto { x: 76 * v.u; anchors.verticalCenter: parent.verticalCenter; text: v.escrito || "Busca un juego"; opacity: v.escrito ? 1 : 0.8; font.pixelSize: 30 * v.u } }
        Grid { id: tec; x: 40 * v.u; y: 136 * v.u; columns: v.porFila; spacing: 9 * v.u; readonly property real an: (cb.width - spacing * (columns - 1)) / columns
            Repeater { model: v.letras
                Rectangle { id: te; required property string modelData; required property int index; readonly property bool esta: !v.enLista && v.tecla === index; width: tec.an; height: 76 * v.u; radius: 18 * v.u; color: esta ? v.rosa : "#26ffffff"; border.width: esta ? 3 * v.u : 0; border.color: "#fff"
                    Accessible.role: Accessible.Button; Accessible.name: modelData; Accessible.onPressAction: v.pulsaTecla(modelData)
                    Texto { anchors.centerIn: parent; visible: te.modelData.length === 1; text: te.modelData; font.weight: Font.DemiBold; font.pixelSize: 28 * v.u } Glifo { anchors.centerIn: parent; visible: te.modelData === "borrar"; nombre: "atras"; tam: 30 * v.u } Rectangle { anchors.centerIn: parent; visible: te.modelData === "espacio"; width: 40 * v.u; height: 4 * v.u; radius: 2; color: "#fff" }
                    MouseArea { anchors.fill: parent; onClicked: { v.enLista = false; v.tecla = te.index; v.pulsaTecla(te.modelData) } } } } }
        Texto { x: 40 * v.u; y: 412 * v.u; text: !v.escrito ? "Los últimos que jugaste" : v.hallados.length ? "Encontré " + v.hallados.length : "Ningún juego tuyo se llama así"; font.pixelSize: 21 * v.u; font.weight: Font.DemiBold; opacity: 0.94 }
        ListView { id: halla; y: 446 * v.u; width: parent.width; height: 366 * v.u; leftMargin: 40 * v.u; rightMargin: 40 * v.u; orientation: ListView.Horizontal; spacing: 20 * v.u; clip: true; model: v.hallados; currentIndex: v.hallado; highlightMoveDuration: v.ms(220)
            delegate: Caratula { required property var modelData; required property int index; j: modelData; width: 238 * v.u; height: 317 * v.u; y: 24 * v.u; esta: v.enLista && v.hallado === index; onToque: v.juega(modelData, this) } } }
    Image { id: grande; anchors.fill: parent; anchors.margins: 96 * v.u; fillMode: Image.PreserveAspectFit; asynchronous: true; sourceSize.width: 1920; readonly property var x0: (v.fotos || [])[v.cual]; source: v.capa === "foto" && x0 ? v.url(x0.ruta) : ""; opacity: v.capa === "foto" && status === Image.Ready ? 1 : 0; scale: v.capa === "foto" ? 1 : 0.94
        Behavior on opacity { NumberAnimation { duration: v.ms(180) } } Behavior on scale { NumberAnimation { duration: v.ms(280); easing.type: Easing.OutCubic } } }

    // La caratula crece hasta llenar la pantalla mientras el juego arranca.
    Item { id: vuelo; property var juego: ({}); property real t: 0; property rect de; visible: t > 0
        function sale(x, y, w, h) { de = Qt.rect(x, y, w, h); va.from = 0; va.to = 1; va.restart() }
        NumberAnimation { id: va; target: vuelo; property: "t"; duration: v.ms(520); easing.type: Easing.InOutCubic }
        readonly property bool puesto: v.capa === "abriendo"; onPuestoChanged: if (!puesto) { va.from = t; va.to = 0; va.restart() }
        Timer { interval: 25000; running: vuelo.puesto; onTriggered: v.capa = "" }
        x: de.x * (1 - t); y: de.y * (1 - t); width: de.width + (v.width - de.width) * t; height: de.height + (v.height - de.height) * t; opacity: Math.min(1, t * 6); z: 50
        Rectangle { anchors.fill: parent; radius: 24 * v.u * (1 - vuelo.t); gradient: Gradient { GradientStop { position: 0; color: Qt.darker(v.tono(vuelo.juego.nombre || ""), 1.3) } GradientStop { position: 1; color: "#0a0520" } } }
        Image { anchors.fill: parent; source: v.url(vuelo.juego.fondo || vuelo.juego.foto); fillMode: Image.PreserveAspectCrop; asynchronous: true; sourceSize.width: 1920; opacity: 0.55 }
        Column { anchors.centerIn: parent; opacity: Math.max(0, vuelo.t * 3 - 2); spacing: 22 * v.u
            Texto { anchors.horizontalCenter: parent.horizontalCenter; text: vuelo.juego.nombre || ""; font.pixelSize: 64 * v.u; font.weight: Font.Bold }
            Rectangle { anchors.horizontalCenter: parent.horizontalCenter; width: 320 * v.u; height: 6 * v.u; radius: 3; color: "#40ffffff"; clip: true
                Rectangle { height: parent.height; width: 110 * v.u; radius: 3; color: "#fff"; x: v.quieto ? 105 * v.u : 0; SequentialAnimation on x { running: vuelo.puesto && !v.quieto; loops: Animation.Infinite; NumberAnimation { from: -110 * v.u; to: 320 * v.u; duration: 1200; easing.type: Easing.InOutQuad } } } }
            Texto { anchors.horizontalCenter: parent.horizontalCenter; text: "Abriendo"; opacity: 0.92 } }
        MouseArea { anchors.fill: parent; enabled: vuelo.puesto } }

    // El puntero se esconde mientras se juega con control y vuelve al mover el raton.
    MouseArea { anchors.fill: parent; z: 100; acceptedButtons: Qt.NoButton; hoverEnabled: true; cursorShape: v.conControl ? Qt.BlankCursor : undefined; property point antes: Qt.point(-1, -1); onPositionChanged: m => { if (antes.x >= 0 && Math.abs(m.x - antes.x) + Math.abs(m.y - antes.y) > 6) v.conControl = false; antes = Qt.point(m.x, m.y) } }
}
