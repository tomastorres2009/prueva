import QtQuick
import QtQuick.Layouts
Hoja {
    id: h
    readonly property string video: "luisbocanegra.smart.video.wallpaper.reborn"
    readonly property string grupoBloqueo: "Greeter>Wallpaper>" + video + ">General"
    readonly property var fondos: [
        { id: "file:///usr/share/wallpapers/Onda-Videos/atardecer.mp4", dice: "Atardecer en movimiento", foto: "file:///usr/share/wallpapers/Onda-Atardecer/contents/images/2560x1440.jpg" },
        { id: "file:///usr/share/wallpapers/Onda-Videos/aurora.mp4", dice: "Aurora en movimiento", foto: "file:///usr/share/wallpapers/Onda-Aurora/contents/images/2560x1440.jpg" },
        { id: "file:///usr/share/wallpapers/Onda-Videos/neon.mp4", dice: "Neón en movimiento", foto: "file:///usr/share/wallpapers/Onda-Neon/contents/images/1920x1080.jpg" },
        { id: "file:///usr/share/wallpapers/Onda-Lago/contents/images/2560x1440.jpg", dice: "Lago, foto fija", foto: "file:///usr/share/wallpapers/Onda-Lago/contents/images/2560x1440.jpg" }]
    property string inicio: ""; property string bloqueo: ""; property bool pausaJuego: true; property bool pausaBateria: true
    // La ventana cambia mientras se arrastra; la barra y los demas programas, al soltar. De a uno: si llega otro valor mientras tanto, va despues.
    property int borra: -1; property int radio: -1; property int guarda: -1; property bool guardando: false
    onGuardaChanged: guardaYa()
    function guardaYa() { if (guardando || guarda < 0) return; const n = guarda; guardando = true; sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/transparencia.py", "pon", String(n)], () => { guardando = false; if (guarda !== n) guardaYa() }) }
    property string para: "inicio"; property var pantallas: []; property int pantalla: 0
    function barra(a) { sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/barra.py"].concat(a), t => { try { const o = JSON.parse(t.trim().split("\n").pop()); if (o.pantallas) { pantallas = o.pantallas; if (pantalla) inicio = o.pantallas[pantalla - 1].fondo } } catch (e) { } }) }
    function esVideo(u) { return /\.(mp4|webm|mkv|mov)$/i.test(u) }
    function lista(u) { return JSON.stringify([{ filename: u, enabled: true, duration: 0, customDuration: 0, playbackRate: 0, alternativePlaybackRate: 0, loop: true }]) }
    function primero(t) { try { return JSON.parse(t)[0].filename } catch (e) { return "" } }
    function nombre(u) { const f = fondos.find(x => x.id === u); return f ? f.dice : u ? decodeURIComponent(u.split("/").pop()) : "Otro" }
    function foto(u) { const f = fondos.find(x => x.id === u); return f ? f.foto : esVideo(u) ? "" : u }
    function pon(donde, u) {
        if (u === "+video" || u === "+foto") { para = donde; elegir.nameFilters = u === "+video" ? ["Videos (*.mp4 *.webm *.mkv *.mov)"] : ["Fotos (*.jpg *.jpeg *.png *.webp *.avif)"]; elegir.open(); return }
        const v = esVideo(u)
        if (donde === "inicio" && pantalla) { inicio = u; barra(["fondo", String(pantalla), decodeURIComponent(u.replace("file://", ""))]) }
        else if (donde === "inicio") {
            inicio = u
            sis.plasma("desktops().forEach(function(d) { d.wallpaperPlugin = " + JSON.stringify(v ? video : "org.kde.image") + "; d.currentConfigGroup = ['Wallpaper', d.wallpaperPlugin, 'General']; d.writeConfig(" + JSON.stringify(v ? "VideoUrls" : "Image") + ", " + JSON.stringify(v ? lista(u) : u) + "); d.reloadConfig() })")
        } else {
            bloqueo = u
            sis.pon("kscreenlockerrc", "Greeter", "WallpaperPlugin", v ? video : "org.kde.image")
            if (v) sis.pon("kscreenlockerrc", grupoBloqueo, "VideoUrls", lista(u)); else sis.pon("kscreenlockerrc", "Greeter>Wallpaper>org.kde.image>General", "Image", u)
        }
    }
    function videoOpcion(clave, v) { sis.plasma("desktops().forEach(function(d) { d.currentConfigGroup = ['Wallpaper', '" + video + "', 'General']; d.writeConfig('" + clave + "', " + JSON.stringify(v) + "); d.reloadConfig() })") }
    Component.onCompleted: { aspecto(["estado"]); barra(["estado"]);
        const v = sis.lee("kscreenlockerrc", "Greeter", "WallpaperPlugin", "") === video
        bloqueo = v ? primero(sis.lee("kscreenlockerrc", grupoBloqueo, "VideoUrls", "[]")) : sis.lee("kscreenlockerrc", "Greeter>Wallpaper>org.kde.image>General", "Image", "")
        sis.plasma("var d = desktops()[0]; d.currentConfigGroup = ['Wallpaper', d.wallpaperPlugin, 'General']; print(JSON.stringify({ v: String(d.readConfig('VideoUrls', '[]')), i: String(d.readConfig('Image', '')), p: String(d.readConfig('PauseMode', 0)), b: String(d.readConfig('BatteryPausesVideo', true)), plug: d.wallpaperPlugin}))", t => {
            try { const o = JSON.parse(t); h.inicio = o.plug === h.video ? h.primero(o.v) : o.i; h.pausaJuego = o.p !== "3"; h.pausaBateria = o.b !== "false"; } catch (e) { console.warn("Plasma no respondió", t) } })
    }
    Selector { id: elegir; title: "Elegir fondo"; onAccepted: h.pon(h.para, selectedFile.toString()) }
    component Muestra: ColumnLayout { id: mu; property string donde; property string dice; property string cual; Layout.fillWidth: true; Layout.preferredWidth: 100; spacing: 6
        Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 98; radius: 14; color: "#40000000"; border.width: 1; border.color: "#59ffffff"; clip: true; scale: mm.pressed ? 0.97 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.4 } }
            Redonda { anchors.fill: parent; anchors.margins: 1; radio: 13; fuente: h.foto(mu.cual) }
            Letra { anchors.centerIn: parent; visible: !h.foto(mu.cual); text: "Tu video"; font.pixelSize: 14 }
            MouseArea { id: mm; anchors.fill: parent; onClicked: ventana.despliega(mu, h.fondos.concat([{ id: "+video", dice: "Elegir mi video…" }, { id: "+foto", dice: "Elegir una foto…" }]), mu.cual, u => h.pon(mu.donde, u)) } }
        Letra { Layout.fillWidth: true; text: mu.dice; font.pixelSize: 14 } }
    property var asp: JSON.parse(sis.sabido("PApariencia.asp") || "null") || ({ claro: false, solo: false, de: "06:30", a: "18:00", fondo: "no", color: false }); onAspChanged: sis.anota("PApariencia.asp", JSON.stringify(asp)); property bool cambia: false
    // Se ve al tocar; si al final no se pudo, vuelve solo.
    function aspecto(a) { const antes = asp, n = Object.assign({}, asp); if (a[0] === "color" || a[0] === "solo") n[a[0]] = a[1] === "si"; else if (a[0] === "fondo") n.fondo = a[1]; else if (a[0] === "horas") { n.de = a[1]; n.a = a[2] } asp = n
        cambia = true; sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/aspecto.py"].concat(a), t => { cambia = false; try { h.asp = JSON.parse(t) } catch (e) { h.asp = antes } ventana.leeColor() }) }
    readonly property var horas: Array.from({ length: 48 }, (x, i) => { const t = String(Math.floor(i / 2)).padStart(2, "0") + (i % 2 ? ":30" : ":00"); return { id: t, dice: t } })
    izquierda: [
        Tarjeta { titulo: "Claro u oscuro"
            Segmentos { Layout.fillWidth: true; Layout.bottomMargin: 10; enabled: !h.cambia; opciones: [{ id: "claro", dice: "Claro" }, { id: "oscuro", dice: "Oscuro" }, { id: "solo", dice: "Según la hora" }]; elegida: h.asp.solo ? "solo" : h.asp.claro ? "claro" : "oscuro"
                onToque: id => { if (id === "solo") h.aspecto(["solo", "si"]); else if (h.asp.solo) sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/aspecto.py", "solo", "no"], () => h.aspecto([id])); else h.aspecto([id]) } }
            FilaMenu { visible: h.asp.solo; dice: "Claro desde"; opciones: h.horas; elegida: h.asp.de; onElige: v => h.aspecto(["horas", v, h.asp.a]) }
            FilaMenu { visible: h.asp.solo; dice: "Oscuro desde"; opciones: h.horas; elegida: h.asp.a; onElige: v => h.aspecto(["horas", h.asp.de, v]) } },
        Tarjeta { titulo: "Fondos"
            FilaMenu { visible: h.pantallas.length > 1; dice: "Dónde va"; opciones: [{ id: 0, dice: "En todas las pantallas" }].concat(h.pantallas.map(p => ({ id: p.n, dice: "Solo en la pantalla " + p.n }))); elegida: h.pantalla; onElige: v => { h.pantalla = v; const p = h.pantallas[Math.max(0, v - 1)]; if (p) h.inicio = p.fondo } }
            RowLayout { Layout.fillWidth: true; Layout.bottomMargin: 10; spacing: 10; uniformCellSizes: true
                Muestra { donde: "inicio"; dice: "Inicio"; cual: h.inicio }
                Muestra { donde: "bloqueo"; dice: "Bloqueo"; cual: h.bloqueo } }
            Fila { dice: "Elegir mi video"; valor: "MP4 o WebM"; flecha: true; onToque: h.pon("inicio", "+video") }
            FilaMenu { dice: "Cambia solo"; opciones: [{ id: "no", dice: "No" }, { id: "hora", dice: "Con la hora" }, { id: "clima", dice: "Con el clima" }]; elegida: h.asp.fondo; onElige: v => h.aspecto(["fondo", v]) }
            FilaSi { dice: "Pausar al jugar"; abajo: "Y con ventanas a pantalla completa"; puesto: h.pausaJuego; onCambia: v => { h.pausaJuego = v; h.videoOpcion("PauseMode", v ? 0 : 3) } }
            FilaSi { dice: "Pausar con poca batería"; puesto: h.pausaBateria; onCambia: v => { h.pausaBateria = v; h.videoOpcion("BatteryPausesVideo", v) } } },
        Tarjeta { titulo: "Color"
            FilaSi { linea: false; dice: "Tomarlo del fondo"; abajo: "Cambia cuando cambias el fondo"; puesto: h.asp.color; onCambia: v => h.aspecto(["color", v ? "si" : "no"]) }
            Fila { visible: !h.asp.color; dice: "Color principal"
                Row { spacing: 10
                    Repeater { model: ["#e2503a", "#c23a78", "#2f83c4", "#7a55c0", "#c98414", "#2b8570"]
                        Rectangle { required property string modelData; readonly property bool es: Qt.colorEqual(ventana.acento, modelData)
                            width: 24; height: 24; radius: 12; color: modelData; border.width: es ? 2.5 : 1; border.color: es ? "#ffffff" : "#40ffffff"; scale: cm.pressed ? 0.85 : es ? 1.12 : 1
                            Behavior on scale { SpringAnimation { spring: 5; damping: 0.3 } }
                            Accessible.role: Accessible.RadioButton; Accessible.name: "Color " + modelData; Accessible.checked: es
                            MouseArea { id: cm; anchors.fill: parent; anchors.margins: -4; onClicked: { ventana.acento = parent.modelData; sis.abre(["plasma-apply-colorscheme", "--accent-color", parent.modelData]) } } } } } } }
    ]
    derecha: [
        Tarjeta { Va { va: "temas"; linea: false } Va { va: "dock" } Va { va: "isla" } Va { va: "widgets" } Va { va: "animaciones" } Va { va: "puntero" } Va { va: "encendido" } Va { va: "estilo" } },
        Tarjeta { titulo: "Vidrio líquido"
            FilaSi { dice: "Usar vidrio líquido"; abajo: "Apágalo si algún juego va lento"; puesto: ventana.vidrio; onCambia: v => ventana.ponVidrio(v) }
            Fila { visible: ventana.vidrio; dice: "Transparencia"; Deslizador { dice: "Transparencia"; pasos: 20; valor: Number(sis.lee("ondarc", "Vidrio", "transparencia", 50)) / 100
                onMueve: v => ventana.transp = v * 100; onSuelta: v => h.guarda = Math.round(v * 100) } }
            Fila { visible: ventana.vidrio; dice: "Desenfoque"; Deslizador { dice: "Desenfoque"; pasos: 14; valor: (Number(sis.lee("kwinrc", "Effect-blurplus", "BlurStrength", 6)) - 1) / 14
                onMueve: v => { const n = Math.round(v * 14) + 1; if (n !== h.borra) { h.borra = n; sis.pon("kwinrc", "Effect-blurplus", "BlurStrength", n); sis.afina("forceblur") } } } }
            Fila { dice: "Esquinas redondas"; Deslizador { dice: "Esquinas redondas"; pasos: 16; valor: Number(sis.lee("kwinrc", "Round-Corners", "Size", 24)) / 32
                onMueve: v => { const r = Math.round(v * 32); if (r === h.radio) return; h.radio = r; ventana.curva = r; ["Size", "InactiveCornerRadius"].forEach(k => sis.pon("kwinrc", "Round-Corners", k, r)); ["TopCornerRadius", "BottomCornerRadius"].forEach(k => sis.pon("kwinrc", "Effect-blurplus", k, r)); sis.afina("kwin4_effect_shapecorners"); sis.afina("forceblur") } } } }
    ]
}
