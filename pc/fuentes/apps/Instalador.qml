import QtQuick
import QtQuick.Window
import QtQuick.Layouts
import QtQuick.Effects
// Instalar Onda en la PC, desde la USB. Cuatro pasos: donde, tu cuenta, revisar e instalar. El disco lo toca solo /usr/lib/onda/instalador.py (o reinstala.sh, si ya habia una Onda).
// Arriba de cada decision va el disco dibujado: lo que hay, y en coral el lugar que va a ocupar Onda.
Window { id: v
    readonly property var ventana: v; readonly property bool quieto: Number(sis.lee("kdeglobals", "KDE", "AnimationDurationFactor", 1)) === 0; readonly property color acento: "#e2503a"
    function despliega(quien, opciones, elegida, listo) { menu.abre(quien, opciones, elegida, listo) }
    title: "Instalar Onda"; visible: true; color: "transparent"; flags: Qt.Window | Qt.FramelessWindowHint; width: 1020; height: 676; minimumWidth: width; maximumWidth: width; minimumHeight: height; maximumHeight: height
    onClosing: e => { if (estado === "anda") { e.accepted = false; v.showMinimized() } }
    readonly property var motor: ["sudo", "-n", "/usr/bin/python3", "-I", "/usr/lib/onda/instalador.py"]; readonly property string otra: "/usr/lib/onda/reinstala.sh"
    property string estado: "mira"      // mira, elige, anda, fin, mal
    property int paso: 0; property var d: ({ discos: [] }); property var ondas: []; property int cualDisco: 0
    property string modo: ""; property string parte: ""; property string deNuevo: ""; property bool entiendo: false; property bool cifra: false
    property string teclado: "latam"; property string zona: "America/Bogota"; property int por: 0; property string frase: ""; property string error: ""; property bool igual: true; property string detalle: ""; property bool verDetalle: false; property string apps: ""; property double empezo: 0; property string falta: ""
    readonly property var disco: d.discos[cualDisco] || null; readonly property bool borraAlgo: modo === "todo" && !!disco && disco.usado || modo === "parte"
    readonly property var teclados: [{ id: "latam", dice: "Latinoamérica" }, { id: "es", dice: "España" }, { id: "us", dice: "Estados Unidos" }, { id: "us|intl", dice: "Estados Unidos, con tildes" }, { id: "br", dice: "Brasil" }, { id: "fr", dice: "Francia" }, { id: "de", dice: "Alemania" }, { id: "it", dice: "Italia" }]
    readonly property var zonas: [["America/Bogota", "Colombia"], ["America/Mexico_City", "México"], ["America/Lima", "Perú"], ["America/Caracas", "Venezuela"], ["America/Guayaquil", "Ecuador"], ["America/Santiago", "Chile"], ["America/Argentina/Buenos_Aires", "Argentina"], ["America/Montevideo", "Uruguay"], ["America/La_Paz", "Bolivia"], ["America/Asuncion", "Paraguay"], ["America/Panama", "Panamá"], ["America/Costa_Rica", "Costa Rica"], ["America/Guatemala", "Guatemala"], ["America/Tegucigalpa", "Honduras"], ["America/El_Salvador", "El Salvador"], ["America/Managua", "Nicaragua"], ["America/Santo_Domingo", "República Dominicana"], ["America/Puerto_Rico", "Puerto Rico"], ["America/New_York", "Estados Unidos, Este"], ["America/Chicago", "Estados Unidos, Centro"], ["America/Los_Angeles", "Estados Unidos, Pacífico"], ["Europe/Madrid", "España"]].map(z => ({ id: z[0], dice: z[1] }))
    function gb(b) { return b >= 1e12 ? (b / 1e12).toFixed(1).replace(".0", "").replace(".", ",") + " TB" : b >= 1e9 ? Math.round(b / 1e9) + " GB" : Math.max(1, Math.round(b / 1e6)) + " MB" }
    function json(t) { const l = t.trim().split("\n"); for (let i = l.length - 1; i >= 0; i--) { try { const r = JSON.parse(l[i]); if (r && typeof r === "object") return r } catch (e) { } } return null }

    function mira() { estado = "mira"; modo = ""; parte = ""; deNuevo = ""; entiendo = false
        sis.ejecuta(motor.concat(["mira"]), t => { const r = json(t); if (!r || !r.discos) { error = "No pude mirar los discos de esta PC"; igual = true; detalle = t.slice(-600); estado = "mal"; return }
            d = r; cualDisco = 0; if (teclados.some(x => x.id === r.teclado.disp)) teclado = r.teclado.disp; if (zonas.some(z => z.id === r.zona)) zona = r.zona
            sis.ejecuta(["sudo", "-n", otra, "busca"], o => { ondas = o.split("\n").map(l => l.split("\t")).filter(l => l.length >= 5 && l[0].startsWith("/dev/")).map(l => ({ nodo: l[0], version: l[1], quien: l[2].replace(/,/g, ", "), pesa: l[3] })); estado = "elige" }) }) }
    Component.onCompleted: mira()
    onCualDiscoChanged: { modo = ""; parte = ""; deNuevo = ""; entiendo = false }
    function toma(m, q) { modo = m; parte = m === "parte" ? q || "" : ""; deNuevo = m === "denuevo" ? q : ""; entiendo = false }

    // --- el disco, antes y despues
    readonly property var colores: ({ windows: "#3a8fd0", efi: "#8b86a3", sistema: "#8b86a3", datos: "#c98a2b", linux: "#4c9a5a", onda: "#9a5ac0", cifrada: "#8a7a3a", vivo: "#9a5ac0", nueva: "#ff6a4d" })
    function despues() { if (!disco) return []; const l = disco.partes; if (modo === "todo") return [{ que: "nueva", dice: "Onda", bytes: disco.bytes }]
        if (modo === "lado") { let h = null; l.forEach(p => { if (p.que === "hueco" && (!h || p.bytes > h.bytes)) h = p }); return l.map(p => p === h ? { que: "nueva", dice: "Onda", bytes: p.bytes } : p) }
        if (modo === "parte") return l.map(p => p.ruta === parte ? { que: "nueva", dice: "Onda", bytes: p.bytes } : p); if (modo === "denuevo") return l.map(p => p.ruta === deNuevo ? { que: "nueva", dice: "Onda", bytes: p.bytes } : p)
        return l.length ? l : [{ que: "hueco", dice: disco.usado ? "Sin partes" : "Vacío", bytes: disco.bytes }] }
    component Reparto: Item { id: r; property var partes: []; implicitHeight: 84; Layout.fillWidth: true
        readonly property real suma: partes.reduce((a, p) => a + p.bytes, 0) || 1; readonly property var anchos: { const n = partes.length, util = width - 4 * Math.max(0, n - 1); let w = partes.map(p => Math.max(12, util * p.bytes / suma)); const sobra = w.reduce((a, b) => a + b, 0) - util, g = w.reduce((a, b) => a + (b > 60 ? b : 0), 0); return sobra > 0 && g > 0 ? w.map(x => x > 60 ? x - sobra * x / g : x) : w }
        Accessible.role: Accessible.StaticText; Accessible.name: "El disco: " + partes.map(p => p.dice + " " + v.gb(p.bytes)).join(", ")
        Row { spacing: 4
            Repeater { model: r.partes
                Rectangle { id: s; required property var modelData; required property int index; readonly property bool nueva: modelData.que === "nueva"; readonly property bool hueco: modelData.que === "hueco"
                    width: r.anchos[index] || 0; height: 46; radius: 9; color: hueco ? "#14ffffff" : v.colores[modelData.que] || "#8b86a3"; border.width: nueva ? 2 : 1; border.color: nueva ? "#ffd2c6" : hueco ? "#59ffffff" : "#40ffffff"
                    gradient: nueva ? coral : null; Gradient { id: coral; orientation: Gradient.Horizontal; GradientStop { position: 0; color: "#ff8a5e" } GradientStop { position: 1; color: "#e2403a" } }
                    NumberAnimation on opacity { running: s.nueva && !v.quieto; from: 0.25; to: 1; duration: 420; easing.type: Easing.OutCubic }
                    Letra { visible: s.width > 74; anchors.centerIn: parent; width: Math.min(implicitWidth, parent.width - 14); text: s.modelData.dice; font.pixelSize: 14; font.weight: Font.DemiBold; opacity: s.hueco ? 0.85 : 1 } } } }
        Row { y: 56; spacing: 18
            Repeater { model: { const g = []; r.partes.forEach(p => { const k = p.que === "efi" ? "sistema" : p.que, h = g.find(x => x.k === k && (k === "sistema" || x.dice === p.dice)); if (h) h.bytes += p.bytes; else g.push({ k: k, que: p.que, dice: k === "sistema" ? "Arranque y recuperación" : p.dice, bytes: p.bytes }) }); return g.sort((a, b) => b.bytes - a.bytes).slice(0, 5) }
                Row { required property var modelData; spacing: 7
                    Rectangle { width: 11; height: 11; radius: 4; anchors.verticalCenter: parent.verticalCenter; color: modelData.que === "hueco" ? "transparent" : v.colores[modelData.que]; border.width: modelData.que === "hueco" ? 1 : 0; border.color: "#a0ffffff" }
                    Letra { text: modelData.dice; font.pixelSize: 13 } Letra { text: v.gb(modelData.bytes); font.pixelSize: 13; opacity: 0.75 } } } } }
    component Opcion: Rectangle { id: o; property string dice; property string sub; property string g; property bool puesta: false; property bool sirve: true; property string boton: ""; signal toque(); signal alBoton()
        Layout.fillWidth: true; implicitHeight: oc.implicitHeight + 26; radius: 16; color: puesta ? "#40ffffff" : om.containsMouse && sirve ? "#26ffffff" : "#15ffffff"; border.width: puesta ? 2 : 1; border.color: puesta ? "#ff9a80" : "#33ffffff"; Behavior on color { ColorAnimation { duration: 130 } }
        Accessible.role: Accessible.RadioButton; Accessible.name: dice; Accessible.description: sub; Accessible.checked: puesta; Accessible.onPressAction: if (sirve) toque(); activeFocusOnTab: sirve; Keys.onSpacePressed: toque(); Keys.onReturnPressed: toque()
        Rectangle { anchors.fill: parent; anchors.margins: -3; radius: 19; color: "transparent"; border.width: 2; border.color: "#c0ffffff"; visible: o.activeFocus && !o.puesta }
        MouseArea { id: om; anchors.fill: parent; hoverEnabled: true; enabled: o.sirve; onClicked: o.toque() }
        Glifo { x: 18; anchors.verticalCenter: parent.verticalCenter; nombre: o.g; tam: 24; opacity: o.sirve ? 1 : 0.45 }
        Column { id: oc; x: 58; width: parent.width - x - (ob.visible ? ob.width + 30 : 46); anchors.verticalCenter: parent.verticalCenter; spacing: 3
            Letra { width: parent.width; text: o.dice; font.pixelSize: 16; font.weight: Font.DemiBold; opacity: o.sirve ? 1 : 0.6 } Letra { width: parent.width; visible: text !== ""; text: o.sub; wrapMode: Text.Wrap; font.pixelSize: 14; opacity: 0.88 } }
        Glifo { visible: o.puesta; nombre: "si"; grosor: 2.8; tam: 20; tinta: "#ffb39d"; anchors { right: parent.right; rightMargin: 16; verticalCenter: parent.verticalCenter } }
        Boton { id: ob; visible: o.boton !== "" && !o.puesta; dice: o.boton; anchors { right: parent.right; rightMargin: 14; verticalCenter: parent.verticalCenter } onToque: o.alBoton() } }

    Rectangle { id: marco; anchors.fill: parent; radius: 24; color: "#fb241230"; border.width: 1; border.color: "#73ffffff"
        ParallelAnimation { running: !v.quieto; NumberAnimation { target: marco; property: "opacity"; from: 0; to: 1; duration: 180 } NumberAnimation { target: marco; property: "scale"; from: 0.96; to: 1; duration: 320; easing.type: Easing.OutCubic } }
        DragHandler { target: null; onActiveChanged: if (active) v.startSystemMove() }

        // --- a la izquierda, el atardecer de Onda y por donde vamos
        Item { id: lado; x: 10; y: 10; width: 284; height: parent.height - 20
            Rectangle { id: molde; anchors.fill: parent; radius: 16; visible: false; layer.enabled: true }
            Image { anchors.fill: parent; source: "file:///usr/share/wallpapers/Onda-Atardecer/contents/images/2560x1440.jpg"; sourceSize.height: 1100; fillMode: Image.PreserveAspectCrop; horizontalAlignment: Image.AlignHCenter; layer.enabled: true; layer.effect: MultiEffect { maskEnabled: true; maskSource: molde; maskThresholdMin: 0.5; maskSpreadAtMin: 1 } }
            Rectangle { anchors.fill: parent; radius: 16; gradient: Gradient { GradientStop { position: 0; color: "#8c1a0d28" } GradientStop { position: 0.5; color: "#591a0d28" } GradientStop { position: 1; color: "#a61a0d28" } } border.width: 1; border.color: "#33ffffff" }
            Image { x: 26; y: 30; width: 54; height: 54; sourceSize: Qt.size(108, 108); source: "image://icono/onda" }
            Letra { x: 26; y: 98; text: "Onda"; font.pixelSize: 34; font.weight: Font.Bold; font.letterSpacing: -0.6 }
            Letra { x: 27; y: 142; text: sis.archivo("/usr/share/onda/version").trim(); font.pixelSize: 15; opacity: 0.85 }
            Column { x: 26; y: 226; spacing: 20
                Repeater { model: v.deNuevo && v.paso > 1 ? ["Dónde", "Revisar", "Instalar"] : ["Dónde", "Tu cuenta", "Revisar", "Instalar"]
                    Row { id: pp; required property string modelData; required property int index; spacing: 13; readonly property int n: v.deNuevo && v.paso > 1 && index > 0 ? index + 1 : index; readonly property bool ya: v.paso > n || v.estado === "fin"; readonly property bool es: v.paso === n && v.estado !== "fin"
                        opacity: es || ya ? 1 : 0.72
                        Rectangle { width: 28; height: 28; radius: 14; color: pp.ya ? "#2fae7d" : pp.es ? "#ffffff" : "#33ffffff"; border.width: 1; border.color: "#73ffffff"; Behavior on color { ColorAnimation { duration: 240 } }
                            Letra { visible: !pp.ya; anchors.centerIn: parent; text: pp.index + 1; color: pp.es ? "#3a1430" : "#ffffff"; font.pixelSize: 14; font.weight: Font.Bold } Glifo { visible: pp.ya; anchors.centerIn: parent; nombre: "si"; grosor: 3; tam: 16 } }
                        Letra { anchors.verticalCenter: parent.verticalCenter; text: pp.modelData; font.pixelSize: 17; font.weight: pp.es ? Font.Bold : Font.Medium } } } }
            Letra { x: 26; width: parent.width - 52; anchors { bottom: parent.bottom; bottomMargin: 26 } wrapMode: Text.Wrap; font.pixelSize: 14; lineHeight: 1.15; opacity: 0.94
                text: v.estado === "anda" ? "Deja la PC enchufada y no la apagues" : v.estado === "fin" ? "" : "Nada cambia en el disco hasta que toques Instalar" } }
        Mandos { anchors { top: parent.top; right: parent.right; topMargin: 1; rightMargin: 1 } de: v; esquina: 23; fija: true; z: 5 }

        // --- mirando
        Column { visible: v.estado === "mira"; anchors.centerIn: cuerpo; spacing: 16
            Sello { anchors.horizontalCenter: parent.horizontalCenter; visible: false } Letra { anchors.horizontalCenter: parent.horizontalCenter; text: "Mirando los discos"; font.pixelSize: 22; font.weight: Font.DemiBold }
            Rectangle { anchors.horizontalCenter: parent.horizontalCenter; width: 220; height: 6; radius: 3; color: "#33ffffff"; clip: true; Rectangle { width: 70; height: 6; radius: 3; color: v.acento; SequentialAnimation on x { running: v.estado === "mira"; loops: Animation.Infinite; NumberAnimation { from: -70; to: 220; duration: 1100; easing.type: Easing.InOutQuad } } } } }

        Item { id: cuerpo; x: 330; y: 56; width: parent.width - x - 36; height: parent.height - y - 24
            // ---------- 1. donde
            ColumnLayout { visible: v.estado === "elige" && v.paso === 0; anchors { left: parent.left; right: parent.right; top: parent.top } spacing: 12
                Letra { text: "¿Dónde va Onda?"; font.pixelSize: 28; Accessible.role: Accessible.StaticText; Accessible.name: text; font.weight: Font.Bold; font.letterSpacing: -0.4 }
                Letra { visible: !v.disco; Layout.fillWidth: true; wrapMode: Text.Wrap; text: "No encontré ningún disco en esta PC, aparte de la USB. Si tiene uno, puede que la placa lo esconda: en la BIOS, busca «VMD» o «RST» y apágalo." }
                Flow { visible: v.d.discos.length > 1; Layout.fillWidth: true; spacing: 8
                    Repeater { model: v.d.discos; Rectangle { id: ch; required property var modelData; required property int index; width: ct.implicitWidth + 30; height: 36; radius: 12; color: v.cualDisco === index ? "#59ffffff" : "#1fffffff"; border.width: 1; border.color: v.cualDisco === index ? "#b0ffffff" : "#33ffffff"
                        Accessible.role: Accessible.RadioButton; Accessible.name: ct.text; Accessible.onPressAction: v.cualDisco = index; activeFocusOnTab: true; Keys.onSpacePressed: v.cualDisco = index
                        Letra { id: ct; anchors.centerIn: parent; text: ch.modelData.nombre + ", " + v.gb(ch.modelData.bytes) + (ch.modelData.usb ? " (USB)" : ""); font.pixelSize: 14 } MouseArea { anchors.fill: parent; onClicked: v.cualDisco = ch.index } } } }
                Letra { visible: v.d.discos.length === 1; text: v.disco ? v.disco.nombre + ", " + v.gb(v.disco.bytes) : ""; font.pixelSize: 14; opacity: 0.88 }
                Reparto { visible: !!v.disco; partes: v.despues() }
                Flickable { id: fl; Layout.fillWidth: true; Layout.preferredHeight: Math.min(ops.implicitHeight, 330); contentHeight: ops.implicitHeight; clip: true; boundsBehavior: Flickable.StopAtBounds
                    ColumnLayout { id: ops; width: fl.width - (fl.contentHeight > fl.height ? 12 : 0); spacing: 9
                        Repeater { model: v.ondas.filter(o => !v.disco || v.disco.partes.some(p => p.ruta === o.nodo) || o.nodo.startsWith("/dev/mapper/")); Opcion { required property var modelData; g: "vuelta"; dice: "Poner Onda de nuevo"; sub: "Conserva los archivos y las cuentas de " + modelData.quien + ". Ahí está la Onda " + modelData.version; puesta: v.modo === "denuevo" && v.deNuevo === modelData.nodo; onToque: v.toma("denuevo", modelData.nodo) } }
                        Opcion { visible: !!v.disco && v.disco.lado !== "nada"; g: "doble"; dice: v.disco && v.disco.windows ? "Al lado de Windows" : "En el espacio vacío"; sirve: !!v.disco && v.disco.lado === ""; puesta: v.modo === "lado"
                            sub: !v.disco ? "" : v.disco.lado === "" ? "Usa los " + v.gb(v.disco.hueco) + " vacíos. " + (v.disco.windows ? "Windows y tus archivos no se tocan, y al encender eliges con cuál entrar" : "Lo demás no se toca") : v.disco.lado === "lleno" ? (v.disco.windows ? "No hay espacio vacío. En Windows, abre Preparar Onda, sube la barra a 60 GB o más y vuelve" : "Hacen falta 25 GB vacíos" + (v.disco.hueco > 1e9 ? " y hay " + v.gb(v.disco.hueco) : " y no hay")) : v.disco.lado
                            boton: v.disco && v.disco.lado === "lleno" && v.disco.windows ? "Volver a Windows" : ""; onToque: v.toma("lado"); onAlBoton: sis.abre(["systemctl", "reboot"]) }
                        Opcion { visible: !!v.disco; g: "disco"; dice: v.disco && v.disco.usado ? "Borrar todo el disco" : "Usar todo el disco"; sirve: !!v.disco && v.disco.todo === ""; puesta: v.modo === "todo"; onToque: v.toma("todo")
                            sub: !v.disco ? "" : v.disco.todo ? v.disco.todo : v.disco.usado ? "Se borra todo lo que hay en él" + (v.disco.windows ? ", también Windows y sus archivos" : "") : "Está vacío. Onda queda con los " + v.gb(v.disco.bytes) }
                        Repeater { model: v.disco ? v.disco.partes.filter(p => p.sirve && p.que !== "onda" || p.sirve && !v.ondas.some(o => o.nodo === p.ruta)) : []
                            Opcion { required property var modelData; g: "piezas"; visible: otras.abierto; dice: "Reemplazar " + (modelData.que === "windows" ? "Windows" : "«" + modelData.dice + "»"); sub: v.gb(modelData.bytes) + ". Se borra esa parte; las demás quedan igual"; puesta: v.modo === "parte" && v.parte === modelData.ruta; onToque: v.toma("parte", modelData.ruta) } }
                        Item { id: otras; property bool abierto: false; visible: !abierto && !!v.disco && v.disco.partes.some(p => p.sirve); Layout.preferredWidth: tt.implicitWidth; Layout.preferredHeight: 26; Accessible.role: Accessible.Button; Accessible.name: tt.text; Accessible.onPressAction: abierto = true; activeFocusOnTab: true; Keys.onSpacePressed: abierto = true
                            Letra { id: tt; anchors.verticalCenter: parent.verticalCenter; text: "Reemplazar solo una parte"; font.pixelSize: 14; font.underline: otm.containsMouse || otras.activeFocus; opacity: 0.94 } MouseArea { id: otm; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: otras.abierto = true } } } } }

            // ---------- 2. tu cuenta
            ColumnLayout { id: cu; visible: v.estado === "elige" && v.paso === 1; anchors { left: parent.left; right: parent.right; top: parent.top } spacing: 11; property bool aMano: false
                function limpio(t) { return t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9]/g, "").replace(/^[0-9]+/, "").slice(0, 24) }
                readonly property string falla: !nom.text.trim() ? "nombre" : !/^[a-z][a-z0-9_-]{0,30}$/.test(usu.text) ? "El usuario va en minúsculas, sin espacios ni tildes" : !/^[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?$/.test(pc.text) ? "El nombre de la PC lleva letras, números y guiones" : !c1.text ? "clave" : v.cifra && c1.text.length < 8 ? "Para cifrar el disco, la clave lleva al menos 8 letras o números" : c2.text && c1.text !== c2.text ? "Las dos claves no son iguales" : !c2.text ? "clave" : ""
                component Dato: ColumnLayout { property string dice; spacing: 5; Layout.fillWidth: true; Layout.preferredWidth: 10; Letra { text: parent.dice; font.pixelSize: 14; opacity: 0.92 } }
                component Lista: Rectangle { id: li; property var l: []; property string es; signal elige(string id); Layout.fillWidth: true; implicitHeight: 44; radius: 22; color: lm.containsMouse ? "#33ffffff" : "#24ffffff"; border.width: 1; border.color: activeFocus ? "#b0ffffff" : "#40ffffff"; activeFocusOnTab: true; Keys.onSpacePressed: ab(); Accessible.role: Accessible.ComboBox; Accessible.name: lt.text; Accessible.onPressAction: ab()
                    function ab() { v.despliega(li, li.l, li.es, id => li.elige(id)) } Letra { id: lt; x: 18; width: parent.width - 54; anchors.verticalCenter: parent.verticalCenter; text: (li.l.find(x => x.id === li.es) || { dice: "" }).dice } Glifo { nombre: "atras"; rotation: -90; tam: 15; anchors { right: parent.right; rightMargin: 16; verticalCenter: parent.verticalCenter } } MouseArea { id: lm; anchors.fill: parent; hoverEnabled: true; onClicked: li.ab() } }
                Letra { text: "Tu cuenta"; font.pixelSize: 28; Accessible.role: Accessible.StaticText; Accessible.name: text; font.weight: Font.Bold; font.letterSpacing: -0.4 }
                RowLayout { spacing: 16
                    Dato { dice: "Tu nombre"; Campo { id: nom; Layout.fillWidth: true; pista: "Como quieres que te salude"; onTextChanged: if (!cu.aMano) { usu.text = cu.limpio(text.trim().split(/\s+/)[0] || ""); pc.text = usu.text ? "pc-de-" + usu.text : "" } } }
                    Dato { dice: "Usuario"; Campo { id: usu; Layout.fillWidth: true; pista: "tomas"; onActivoChanged: if (activo) cu.aMano = true } } }
                RowLayout { spacing: 16
                    Dato { dice: "Clave"; Campo { id: c1; Layout.fillWidth: true; tapado: !ver.puesto; pista: "Con esta entras siempre" } }
                    Dato { dice: "Otra vez"; Campo { id: c2; Layout.fillWidth: true; tapado: !ver.puesto; pista: "La misma"; onAcepta: if (!cu.falla) v.paso = 2 } } }
                RowLayout { spacing: 10; Interruptor { id: ver; dice: "Ver la clave"; onToque: si => puesto = si } Letra { text: "Ver la clave"; font.pixelSize: 14 } Item { Layout.fillWidth: true } Letra { text: "Después puedes cambiarla por un PIN o un patrón"; font.pixelSize: 13; opacity: 0.85 } }
                RowLayout { spacing: 16
                    Dato { dice: "Nombre de la PC"; Campo { id: pc; Layout.fillWidth: true; pista: "pc-de-tomas"; onActivoChanged: if (activo) cu.aMano = true } }
                    Dato { dice: "Teclado"; Lista { l: v.teclados; es: v.teclado; onElige: id => { v.teclado = id; sis.ejecuta(["kwriteconfig6", "--file", "kxkbrc", "--group", "Layout", "--key", "LayoutList", id.split("|")[0]], () => sis.ejecuta(["kwriteconfig6", "--file", "kxkbrc", "--group", "Layout", "--key", "VariantList", id.split("|")[1] || ""], () => sis.senal("/Layouts", "org.kde.keyboard", "reloadConfig"))) } } }
                    Dato { dice: "País"; Lista { l: v.zonas; es: v.zona; onElige: id => v.zona = id } } }
                Rectangle { Layout.fillWidth: true; Layout.topMargin: 4; implicitHeight: 62; radius: 16; color: "#15ffffff"; border.width: 1; border.color: "#33ffffff"
                    Glifo { x: 18; nombre: "candado"; tam: 22; anchors.verticalCenter: parent.verticalCenter }
                    Column { x: 56; anchors.verticalCenter: parent.verticalCenter; width: parent.width - 130; spacing: 2; Letra { text: "Cifrar el disco"; font.weight: Font.DemiBold } Letra { width: parent.width; text: "Si te roban la PC, nadie lee tus archivos. Pide la clave antes de encender"; font.pixelSize: 13; opacity: 0.88 } }
                    Interruptor { dice: "Cifrar el disco"; puesto: v.cifra; onToque: si => v.cifra = si; anchors { right: parent.right; rightMargin: 16; verticalCenter: parent.verticalCenter } } }
                Letra { Layout.fillWidth: true; visible: text !== ""; Accessible.role: Accessible.StaticText; Accessible.name: text; text: ["", "nombre", "clave"].indexOf(cu.falla) >= 0 ? (v.cifra ? "Sin esa clave no hay forma de recuperar los archivos. Anótala en un lugar seguro" : "") : cu.falla; wrapMode: Text.Wrap; font.pixelSize: 14; color: ["", "nombre", "clave"].indexOf(cu.falla) >= 0 ? "#ffdf9a" : "#ffb4a8" } }

            // ---------- 3. revisar
            ColumnLayout { visible: v.estado === "elige" && v.paso === 2; anchors { left: parent.left; right: parent.right; top: parent.top } spacing: 13
                Letra { text: v.deNuevo ? "Poner Onda de nuevo" : "Así va a quedar"; font.pixelSize: 28; Accessible.role: Accessible.StaticText; Accessible.name: text; font.weight: Font.Bold; font.letterSpacing: -0.4 }
                Reparto { visible: !!v.disco; partes: v.despues() }
                Tarjeta { Layout.fillWidth: true
                    Fila { linea: false; dice: "Disco"; valor: v.disco ? v.disco.nombre + ", " + v.gb(v.disco.bytes) : "" }
                    Fila { visible: !v.deNuevo; dice: "Se borra"; valor: !v.disco ? "" : v.modo === "lado" ? "Nada" : v.modo === "todo" ? (v.disco.usado ? "Todo lo del disco" : "Nada, está vacío") : "Solo " + ((v.disco.partes.find(p => p.ruta === v.parte) || {}).dice || "") }
                    Fila { visible: !!v.deNuevo; dice: "Se queda"; valor: "Archivos, cuentas, wifi y apps de la Tienda" }
                    Fila { visible: !!v.deNuevo; dice: "Se va"; valor: "Lo demás que instalaste. Al final te digo qué" }
                    Fila { visible: !v.deNuevo; dice: "Tu cuenta"; valor: nom.text.trim() + " (" + usu.text + ")" }
                    Fila { visible: !v.deNuevo; dice: "Nombre de la PC"; valor: pc.text }
                    Fila { visible: v.cifra && !v.deNuevo; dice: "Disco cifrado"; valor: "Sí" } }
                Letra { Layout.fillWidth: true; visible: v.d.portatil === true && v.d.enchufada === false; wrapMode: Text.Wrap; font.pixelSize: 14; color: "#ffdf9a"; text: "La PC está con batería. Enchúfala antes de seguir: si se apaga a la mitad, hay que empezar otra vez." }
                Letra { Layout.fillWidth: true; visible: !!v.disco && v.disco.bitlocker && v.modo === "lado"; wrapMode: Text.Wrap; font.pixelSize: 14; color: "#ffdf9a"; text: "Tu Windows tiene el disco protegido con BitLocker. La primera vez que entres puede pedirte la clave de recuperación: está en account.microsoft.com/devices/recoverykey. Tenla a mano." }
                RowLayout { visible: v.borraAlgo; spacing: 12; Layout.fillWidth: true
                    Interruptor { dice: "Entiendo que se borra"; puesto: v.entiendo; onToque: si => v.entiendo = si }
                    Letra { Layout.fillWidth: true; wrapMode: Text.Wrap; font.weight: Font.DemiBold; text: v.modo === "todo" ? "Entiendo que se borra todo lo de este disco" + (v.disco && v.disco.windows ? ", también Windows," : "") + " y que no se puede recuperar" : "Entiendo que esa parte se borra y que no se puede recuperar" } } }

            // ---------- 4. instalando
            ColumnLayout { visible: v.estado === "anda"; anchors { left: parent.left; right: parent.right; top: parent.top } spacing: 18
                Letra { text: "Instalando Onda"; font.pixelSize: 28; Accessible.role: Accessible.StaticText; Accessible.name: text; font.weight: Font.Bold; font.letterSpacing: -0.4 }
                Avance { paso: v.frase; va: v.por / 100 }
                Letra { text: v.falta; font.pixelSize: 14; opacity: 0.9; Layout.topMargin: -8 }
                Rectangle { id: lam; Layout.fillWidth: true; Layout.preferredHeight: 330; radius: 20; color: "#17ffffff"; border.width: 1; border.color: "#33ffffff"; property int n: 0
                    readonly property var l: [[["onda-bienvenida", "onda-archivos", "onda-gaming"], "Al entrar te espera Bienvenida", "Revisa que todo ande, trae tus archivos de Windows y prepara tus juegos"], [["onda-esparki"], "Di «Oye Esparki»", "Abre apps, cambia ajustes, busca y te avisa. Tu voz se entiende dentro de la PC"], [["onda-portapapeles", "onda-calculadora", "onda-tareas"], "Todo con el teclado", "Windows abre el menú. Windows + V, lo que copiaste. Windows + Espacio, Esparki"], [["onda-compartir", "onda-celular", "onda-galeria"], "Tu celular, al lado", "Pasa fotos y archivos, contesta mensajes y úsalo desde la PC"], [["onda-defensa"], "Si algo se daña, vuelve atrás", "Onda guarda puntos del sistema sola y regresas al día en que todo servía"]]
                    Timer { interval: 9000; repeat: true; running: v.estado === "anda"; onTriggered: lam.n = (lam.n + 1) % lam.l.length }
                    Repeater { model: lam.l; Column { id: la; required property var modelData; required property int index; anchors.centerIn: parent; width: parent.width - 90; spacing: 18; opacity: lam.n === index ? 1 : 0; visible: opacity > 0.01; transform: Translate { x: lam.n === la.index || v.quieto ? 0 : 26; Behavior on x { NumberAnimation { duration: 420; easing.type: Easing.OutCubic } } } Behavior on opacity { NumberAnimation { duration: 380 } }
                        Row { anchors.horizontalCenter: parent.horizontalCenter; spacing: 18; Repeater { model: la.modelData[0]; Image { required property string modelData; width: 80; height: 80; sourceSize: Qt.size(160, 160); source: "image://icono/" + modelData } } }
                        Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; text: la.modelData[1]; font.pixelSize: 23; font.weight: Font.DemiBold } Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap; text: la.modelData[2]; font.pixelSize: 15; lineHeight: 1.2; opacity: 0.94 } } }
                    Row { anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: 20 } spacing: 7; Repeater { model: lam.l.length; Rectangle { required property int index; width: lam.n === index ? 20 : 7; height: 7; radius: 4; color: lam.n === index ? "#ffffff" : "#59ffffff"; Behavior on width { NumberAnimation { duration: 260 } } } } } } }

            // ---------- listo, o no se pudo
            Column { visible: v.estado === "fin"; anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; verticalCenterOffset: -20 } spacing: 18
                Tilde { anchors.horizontalCenter: parent.horizontalCenter; lado: 84; puesto: v.estado === "fin" }
                Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; text: "Onda está lista"; font.pixelSize: 32; Accessible.role: Accessible.StaticText; Accessible.name: text; font.weight: Font.Bold; font.letterSpacing: -0.5 }
                Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap; lineHeight: 1.2; text: (v.deNuevo ? "Tus archivos siguen en su lugar." + (v.apps ? " Estas apps no volvieron, las encuentras en la Tienda: " + v.apps : "") : "Reinicia y saca la USB cuando se apague la pantalla." + (v.disco && v.disco.windows && v.modo === "lado" ? " Al encender eliges entre Onda y Windows." : "")) } }
            ColumnLayout { visible: v.estado === "mal"; anchors { left: parent.left; right: parent.right; top: parent.top } spacing: 14
                Tilde { lado: 60; mal: true; puesto: v.estado === "mal" } Letra { text: "No se pudo instalar"; font.pixelSize: 28; Accessible.role: Accessible.StaticText; Accessible.name: text; font.weight: Font.Bold; font.letterSpacing: -0.4 }
                Letra { Layout.fillWidth: true; wrapMode: Text.Wrap; text: v.error; font.pixelSize: 16; color: "#ffb4a8" } Letra { Layout.fillWidth: true; wrapMode: Text.Wrap; lineHeight: 1.15; text: v.igual ? "El disco quedó como estaba. Puedes intentar otra vez." : v.deNuevo ? "Tus archivos están bien." : "Lo que elegiste borrar ya se borró, pero puedes intentar otra vez." }
                Boton { dice: v.verDetalle ? "Ocultar los detalles" : "Ver los detalles"; visible: v.detalle !== ""; onToque: v.verDetalle = !v.verDetalle }
                Rectangle { visible: v.verDetalle; Layout.fillWidth: true; Layout.preferredHeight: 210; radius: 14; color: "#40000000"; clip: true; Flickable { anchors.fill: parent; anchors.margins: 14; contentHeight: det.implicitHeight; contentY: Math.max(0, det.implicitHeight - height); Text { id: det; width: parent.width; wrapMode: Text.WrapAnywhere; color: "#f0e6ea"; font.family: "monospace"; font.pixelSize: 12; text: v.detalle } } } }

            // ---------- botones
            RowLayout { anchors { left: parent.left; right: parent.right; bottom: parent.bottom } spacing: 10; visible: v.estado !== "mira" && v.estado !== "anda"
                Boton { visible: v.estado === "elige" && v.paso > 0; implicitHeight: 42; dice: "Atrás"; onToque: v.paso = v.deNuevo ? 0 : v.paso - 1 } Item { Layout.fillWidth: true }
                Boton { visible: v.estado === "elige" && v.paso === 0; implicitHeight: 42; dice: "Mirar otra vez"; onToque: v.mira() }
                Boton { visible: v.estado === "fin" || v.estado === "mal"; implicitHeight: 42; dice: v.estado === "fin" ? "Seguir probando" : "Cerrar"; onToque: v.close() }
                Boton { visible: v.estado === "elige" && v.paso < 2; implicitHeight: 42; fuerte: true; dice: "Siguiente"; enabled: v.paso === 0 ? v.modo !== "" : !cu.falla; onToque: { if (v.paso === 0 && v.deNuevo) v.paso = 2; else v.paso++; if (v.paso === 1) nom.enfoca() } }
                Boton { visible: v.estado === "elige" && v.paso === 2; implicitHeight: 42; fuerte: true; enabled: !v.borraAlgo || v.entiendo; dice: v.borraAlgo ? "Borrar e instalar" : v.deNuevo ? "Poner de nuevo" : "Instalar"; onToque: v.instala() }
                Boton { visible: v.estado === "mal"; implicitHeight: 42; fuerte: true; dice: "Intentar otra vez"; onToque: { v.paso = 0; v.mira() } }
                Boton { visible: v.estado === "fin"; implicitHeight: 42; fuerte: true; dice: "Reiniciar"; onToque: sis.abre(["systemctl", "reboot"]) } } } }

    function instala() { paso = 3; por = 0; frase = "Empezando"; falta = ""; error = ""; detalle = ""; apps = ""; empezo = Date.now(); estado = "anda"; sis.despierto("Instalando Onda")
        if (deNuevo) { sis.sigue("pone", ["sudo", "-n", otra, "va", deNuevo]); return }
        const t = teclado.split("|"); sis.entrega("pone", motor.concat(["va"]), JSON.stringify({ modo: modo, disco: disco.ruta, parte: parte, huella: disco.huella, nombre: nom.text.trim(), usuario: usu.text, clave: c1.text, pc: pc.text, cifra: cifra, teclado: { disp: t[0], var: t[1] || "" }, zona: zona })) }
    function avanza(n, f) { if (n > por) por = n; if (f) frase = f; const s = (Date.now() - empezo) / 1000, q = por > 12 ? s * (100 - por) / por : 0; falta = por < 12 ? "Tarda entre 10 y 20 minutos" : q > 90 ? "Faltan unos " + Math.round(q / 60) + " minutos" : "Falta poco" }
    // En Wayland una ventana no sabe que esta minimizada: si no es la que se usa, se esconde y vuelve a salir
    function acaba(bien) { sis.despierto(""); estado = bien ? "fin" : "mal"; if (!v.active) { v.hide(); v.show() } v.raise(); sis.llama("org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Alerta", [JSON.stringify(bien ? { tipo: "bien", titulo: "Onda está lista", texto: "Ya puedes reiniciar" } : { tipo: "peligro", titulo: "No se pudo instalar", texto: error })]) }
    Connections { target: sis
        function onLinea(id, t) { if (id !== "pone" || v.estado !== "anda") return
            if (v.deNuevo) { const m = t.match(/^(\S+)\s*(.*)$/); if (!m) return; if (m[1] === "MAL") { v.error = m[2]; v.igual = false; v.acaba(false) } else if (/^\d+$/.test(m[1])) { v.avanza(Number(m[1]), m[2]); if (m[1] === "100") v.acaba(true) } else if (m[1] === "APPS") v.apps = m[2].split(/\s+/).join(", "); return }
            let r; try { r = JSON.parse(t) } catch (e) { return }
            if (r.mal) { v.error = r.mal; v.igual = r.igual !== false; v.detalle = r.detalle || ""; v.acaba(false) } else if (r.va !== undefined) { v.avanza(r.va, r.dice); if (r.listo) v.acaba(true) } }
        function onTermino(id, c) { if (id === "pone" && v.estado === "anda") { v.error = "Se interrumpió"; v.igual = false; v.acaba(false) } } }
    Menu { id: menu; detras: marco }
    Shortcut { sequence: "Escape"; enabled: v.estado === "elige" && v.paso > 0 && !menu.abierto; onActivated: v.paso = v.deNuevo ? 0 : v.paso - 1 }
}
