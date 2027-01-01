import QtQuick
import QtQuick.Window
import org.kde.layershell as Capas
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid

// El dock de Onda: los iconos crecen al pasar y respiran mientras su app abre.
// La barra recorta lo que se sale de ella, asi que los iconos grandes se pintan en una capa transparente encima.
// Esa capa no recibe el raton: los clics, menus y arrastres siguen siendo los de Plasma.
Item { id: dock
    required property Item tareas        // el plasmoide
    required property Item fila          // la fila de iconos
    required property var lista          // su Repeater
    property alias raton: rh
    readonly property var c: Plasmoid.configuration
    readonly property bool quieto: Kirigami.Units.longDuration <= 1
    readonly property bool abajo: Plasmoid.location !== PlasmaCore.Types.TopEdge
    // En X11 (los graficos basicos) la capa taparia el raton: ahi la barra se queda como siempre.
    readonly property bool sirve: Qt.platform.pluginName !== "xcb" && !quieto && !tareas.vertical && fila.rows <= 1
    readonly property real cuanto: sirve && c.ondaCrece ? Math.max(0, Math.min(1.2, c.ondaCuanto / 100)) : 0
    property int menus: 0; property int saltos: 0
    // Al abrir una app la fila se corre para hacerle lugar: la capa la sigue cuadro a cuadro. Antes solo miraba al empezar, y el icono quedaba a un lado y su recuadro al otro.
    FrameAnimation { running: dock.hace; onTriggered: capa.ubica() }
    readonly property bool sobre: cuanto > 0 && rh.hovered && rh.px > -6 && rh.px < fila.width + 6 && !tareas.dragSource && !tareas.groupDialog && !menus
    readonly property bool conVista: !!tareas.toolTipAreaItem && tareas.toolTipAreaItem.toolTipOpen
    property real fuerza: sobre && limpia ? 1 : 0; Behavior on fuerza { NumberAnimation { duration: 170; easing.type: Easing.OutCubic } }
    // Con la vista previa abierta los iconos se acomodan dentro de la barra, para no taparla.
    property real posa: conVista ? 1 : 0; Behavior on posa { NumberAnimation { duration: 180; easing.type: Easing.OutCubic } }
    readonly property bool hace: sobre || fuerza > 0.002 || saltos > 0 || cola.running
    // El relevo, para que nunca se vean dos juegos de iconos ni la barra vacia. En reposo la capa calza justo encima de la barra, asi que
    // tenerlas a la vez no se nota. Al entrar: la capa se pinta, la barra esconde los suyos, se repinta, y recien ahi crecen.
    // Al salir: la barra muestra los suyos y la capa espera un rato encima antes de volverse transparente.
    // La capa no se abre y cierra en cada pasada (abrir una ventana tarda y dejaba huecos): se va tras un rato sin uso, para no estorbar a los juegos.
    property bool pintada: false; property bool limpia: false; property bool puesta: false; property int cuadros: 0; property bool seVe: false; property bool nueva: true; property real desde: 0
    Connections { target: dock.Window.window; enabled: dock.tapa && !dock.limpia
        function onAfterSynchronizing() { dock.puesta = true } function onFrameSwapped() { if (dock.puesta && dock.tapa) dock.limpia = true } }
    Timer { interval: 400; running: dock.tapa && !dock.limpia; onTriggered: dock.limpia = true }   // por si la barra no llega a repintar
    Timer { id: retira; interval: 700; onTriggered: if (!dock.hace) dock.seVe = false }
    Timer { interval: 20000; running: capa.visible && !dock.hace; onTriggered: capa.visible = false }
    readonly property bool tapa: hace && pintada
    onHaceChanged: { puesta = false; cuadros = 0; if (hace) { retira.stop(); capa.ubica(); seVe = true; nueva = !capa.visible; desde = Date.now() + (capa.visible ? 0 : 160); capa.visible = true } else { pintada = false; limpia = false; retira.restart() } }
    onSaltosChanged: cola.restart()
    Timer { id: cola; interval: 620 }   // que el ultimo rebote termine de caer
    HoverHandler { id: rh; parent: dock.tareas; property real px: dock.tareas.mapToItem(dock.fila, point.position.x, 0).x }

    // Donde queda cada icono. El punto bajo el raton no se mueve; los vecinos se corren para hacer lugar.
    function reparte(px, f, n) {
        const t = [], v = []; let suma = 0, ancla = null
        for (let i = 0; i < n; i++) { const q = lista.itemAt(i); if (q) t.push({ x: q.x, w: q.width }) }
        for (const q of t) { const d = Math.min(1, Math.abs(q.x + q.w / 2 - px) / (q.w * 2.7)), s = 1 + cuanto * f * Math.pow(Math.cos(d * Math.PI / 2), 2); const e = 1 + (s - 1) * 0.22; v.push({ s: s, e: e, ini: suma }); suma += q.w * e }   // entre iconos sobra aire: el lugar crece menos que el dibujo
        for (let i = 0; i < t.length && ancla === null; i++) if (px <= t[i].x + t[i].w || i === t.length - 1) ancla = px - (v[i].ini + Math.max(0, Math.min(1, (px - t[i].x) / t[i].w)) * t[i].w * v[i].e)
        return v.map((q, i) => ({ s: q.s, e: q.e, x: f > 0 ? q.ini + (ancla || 0) + t[i].w * q.e / 2 : t[i].x + t[i].w / 2 })) }

    // El recuadro de la app abierta lo pinta Plasma en su lugar de siempre: esto lo lleva debajo de su icono y le da el mismo ancho.
    function lleva(i, w) { const q = tapa ? tela.sitio[i] : null, t = q ? lista.itemAt(i) : null
        return t ? Qt.matrix4x4(q.e, 0, 0, q.x - t.x - t.width / 2 + w / 2 * (1 - q.e), 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1) : Qt.matrix4x4() }

    // Una franja de lado a lado pegada al borde. No recibe el raton ni el teclado, y no aparta ventanas.
    Window { id: capa; visible: false; color: "transparent"; title: "Dock de Onda"; screen: dock.Screen
        readonly property bool x11: Qt.platform.pluginName === "xcb"
        flags: Qt.FramelessWindowHint | Qt.WindowTransparentForInput | Qt.WindowDoesNotAcceptFocus | (x11 ? Qt.ToolTip | Qt.X11BypassWindowManagerHint : 0)
        Capas.Window.scope: "tooltip"; Capas.Window.layer: Capas.Window.LayerOverlay; Capas.Window.exclusionZone: -1; Capas.Window.keyboardInteractivity: Capas.Window.KeyboardInteractivityNone
        Capas.Window.anchors: (dock.abajo ? Capas.Window.AnchorBottom : Capas.Window.AnchorTop) | Capas.Window.AnchorLeft | Capas.Window.AnchorRight
        readonly property int aire: 112
        property real x0: 0; property real pie: 0       // donde empieza la fila y cuanto la separa del borde
        width: dock.Screen.width; height: Math.ceil(dock.fila.height + pie) + aire; x: dock.Screen.virtualX; y: dock.Screen.virtualY + (dock.abajo ? dock.Screen.height - height : 0)
        // La ventana de la barra siempre toca el borde. En Wayland no dice su lugar a lo ancho: ocupa todo o va centrada.
        function ubica() { const w = dock.Window.window, p = dock.fila.mapToItem(null, 0, 0); if (!w) return
            pie = dock.abajo ? w.height - p.y - dock.fila.height : p.y
            x0 = p.x + (x11 ? w.x - dock.Screen.virtualX : Math.max(0, (dock.Screen.width - w.width) / 2)) }
        // Mientras se espera, un punto invisible que se mueve obliga a pintar cuadro tras cuadro.
        Rectangle { width: 1; height: 1; color: "#01000000"; NumberAnimation on x { running: dock.hace && !dock.pintada; from: 0; to: 40; duration: 700; loops: Animation.Infinite } }
        Item { id: tela; anchors.fill: parent; visible: dock.seVe
            Connections { target: tela.Window.window; enabled: dock.hace && !dock.pintada; function onFrameSwapped() { if (++dock.cuadros > (dock.nueva ? 2 : 0) && Date.now() >= dock.desde) dock.pintada = true } }   // los primeros cuadros pueden salir antes que los iconos
            property var sitio: dock.seVe ? dock.reparte(rh.px, dock.fuerza, rep.count) : []
            readonly property int bajo: { if (!dock.sobre) return -1; for (let i = 0; i < rep.count; i++) { const q = dock.lista.itemAt(i); if (q && rh.px >= q.x && rh.px <= q.x + q.width) return i } return -1 }
            // El nombre de la app, encima de su icono. Si hay ventana abierta, despues sale la vista previa y este se va.
            Rectangle { id: cartel; readonly property Item ic: rep.count > tela.bajo && tela.bajo >= 0 ? rep.itemAt(tela.bajo) : null; property Item ult: null; onIcChanged: if (ic) ult = ic
                opacity: ic && !dock.conVista ? dock.fuerza : 0; visible: opacity > 0.01; Behavior on opacity { NumberAnimation { duration: 110 } }
                width: ct.implicitWidth + 26; height: 30; radius: 15; color: "#e62a1634"; border.width: 1; border.color: "#66ffffff"; x: ult ? Math.max(2, Math.min(tela.width - width - 2, ult.x + ult.width / 2 - width / 2)) : 0; y: ult ? (dock.abajo ? ult.y - height - 8 : ult.y + ult.height + 8) : 0
                Text { id: ct; anchors.centerIn: parent; text: cartel.ult && cartel.ult.t ? cartel.ult.t.model.IsLauncher ? cartel.ult.t.model.display : cartel.ult.t.model.AppName : ""; color: "#fff"; font.family: "Onest"; font.pixelSize: 14; font.weight: Font.Medium; textFormat: Text.PlainText } }
            // El ratón quieto fuera de la fila deja el ultimo punto: asi se encoge donde estaba y no salta.
            Repeater { id: rep; model: dock.lista.count
                Item { id: ic; required property int index
                    readonly property Item t: dock.lista.itemAt(index); readonly property Item o: t ? t.ondaIcono : null; readonly property var q: tela.sitio[index] || ({ s: 1, x: 0 })
                    readonly property real base: o ? Math.max(o.paintedWidth, 16) : 16; readonly property real alto: dock.fila.height
                    readonly property real tope: Math.min(q.s, (alto - 8) / base); readonly property real s: q.s + (Math.max(1, tope) - q.s) * dock.posa
                    readonly property real tam: base * s; readonly property real suelo: (alto - base) / 2 * (1 - dock.posa) + (alto - tam) / 2 * dock.posa   // crece desde su apoyo
                    property real pulso: 1; readonly property bool va: !!t && t.ondaArranca
                    visible: !!o; width: tam; height: tam; x: capa.x0 + q.x - tam / 2; y: dock.abajo ? tela.height - capa.pie - suelo - tam : capa.pie + suelo; opacity: pulso; scale: 0.8 + pulso * 0.2
                    Kirigami.Icon { readonly property real lleno: ic.base * (1 + Math.max(dock.cuanto, 0.01)); width: lleno; height: lleno; roundToIconSize: false; animated: false; source: ic.t ? ic.t.model.decoration : ""; scale: ic.tam / lleno; transformOrigin: Item.TopLeft; smooth: true; opacity: ic.o && ic.t.model.IsMinimized ? 0.86 : 1 }
                    SequentialAnimation { id: bote; loops: Animation.Infinite; running: false
                        NumberAnimation { target: ic; property: "pulso"; to: 0.5; duration: 620; easing.type: Easing.InOutSine } NumberAnimation { target: ic; property: "pulso"; to: 1; duration: 620; easing.type: Easing.InOutSine } }
                    NumberAnimation { id: cae; target: ic; property: "pulso"; to: 1; duration: 220; easing.type: Easing.OutCubic }
                    onVaChanged: if (va && dock.c.ondaRebota && dock.sirve) bote.start(); else if (bote.running) { bote.stop(); cae.start() }
                    readonly property var av: t ? t.smartLauncherItem : null
                    Rectangle { visible: !!ic.av && ic.av.countVisible; height: Math.max(17, ic.tam * 0.34); width: Math.max(height, nu.implicitWidth + height * 0.55); radius: height / 2; x: parent.width - width * 0.72; y: -height * 0.24; color: "#f4f1f6"
                        Text { id: nu; anchors.centerIn: parent; text: ic.av ? (ic.av.count > 99 ? "99+" : ic.av.count) : ""; color: "#a3271a"; font.family: "Onest"; font.weight: Font.Bold; font.pixelSize: parent.height * 0.62 } }
                    Rectangle { visible: !!ic.av && ic.av.progressVisible; x: parent.width * 0.1; width: parent.width * 0.8; height: Math.max(4, ic.tam * 0.09); y: parent.height - height * 1.8; radius: height / 2; color: "#90000000"
                        Rectangle { height: parent.height; radius: height / 2; color: "#fff"; width: parent.width * (ic.av ? Math.max(0, Math.min(100, ic.av.progress)) / 100 : 0) } } } } } }
}
