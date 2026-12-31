import QtQuick
import org.kde.kwin
// Gestos con tres y cuatro dedos. Cambiar de escritorio (tres dedos a los lados) ya lo trae KWin y sigue al dedo: aqui no se toca.
Item { id: raiz
    // Se lee en cada gesto: el cambio en Ajustes vale enseguida
    function cual(gesto, defecto) { return KWin.readConfig(gesto, defecto) }
    // En los guiones con dibujo, KWin no trae callDBus: las llamadas van con esta pieza.
    DBusCall { id: bus }
    function llama(s, r, i, m, a) { bus.service = s; bus.path = r; bus.dbusInterface = i; bus.method = m; bus.arguments = a || []; bus.call() }
    function atajo(parte, nombre) { llama("org.kde.kglobalaccel", "/component/" + parte, "org.kde.kglobalaccel.Component", "invokeShortcut", [nombre]) }
    function foto(modo) { llama("org.onda.Isla", "/org/onda/Captura", "org.onda.Captura", "Toma", [modo]) }
    function programa(id) { atajo(id + "_desktop", "_launch") }
    readonly property var cosas: ({
        ventanas: () => atajo("kwin", "Overview"), escritorio: () => atajo("kwin", "Show Desktop"), inicio: () => atajo("plasmashell", "activate application launcher"),
        esparki: () => llama("org.onda.Esparki", "/org/onda/Esparki", "org.onda.Esparki", "Escucha"),
        portapapeles: () => programa("onda_portapapeles_atajo"), recoge: () => foto("texto"),
        captura: () => foto("entera"), elegir: () => foto("elige"), grabar: () => foto("graba"),
        repartir: () => atajo("kwin", "Repartir ventanas"), mano: () => atajo("kwin", "Ventana con una mano"), bloquear: () => llama("org.freedesktop.ScreenSaver", "/ScreenSaver", "org.freedesktop.ScreenSaver", "Lock"),
        pausa: () => atajo("mediacontrol", "playpausemedia"), siguiente: () => atajo("mediacontrol", "nextmedia"), nada: () => {} })
    function hace(gesto, defecto) { const f = cosas[cual(gesto, defecto)]; if (f) f() }
    // Esquinas: llevar el puntero hasta el fondo y empujar
    ScreenEdgeHandler { edge: ScreenEdgeHandler.TopLeftEdge; onActivated: raiz.hace("EsquinaArribaIzq", "ventanas") }
    ScreenEdgeHandler { edge: ScreenEdgeHandler.TopRightEdge; onActivated: raiz.hace("EsquinaArribaDer", "nada") }
    ScreenEdgeHandler { edge: ScreenEdgeHandler.BottomLeftEdge; onActivated: raiz.hace("EsquinaAbajoIzq", "nada") }
    ScreenEdgeHandler { edge: ScreenEdgeHandler.BottomRightEdge; onActivated: raiz.hace("EsquinaAbajoDer", "nada") }
    SwipeGestureHandler { direction: SwipeGestureHandler.Direction.Up; fingerCount: 3; onActivated: raiz.hace("TresArriba", "ventanas") }
    SwipeGestureHandler { direction: SwipeGestureHandler.Direction.Down; fingerCount: 3; onActivated: raiz.hace("TresAbajo", "escritorio") }
    SwipeGestureHandler { direction: SwipeGestureHandler.Direction.Down; fingerCount: 4; onActivated: raiz.hace("CuatroAbajo", "captura") }
    SwipeGestureHandler { direction: SwipeGestureHandler.Direction.Up; fingerCount: 4; onActivated: raiz.hace("CuatroArriba", "esparki") }
    // La pieza onda-dedos atiende los de cuatro dedos antes que KWin, que les tiene puesta su vista de escritorios. Los de arriba quedan por si falta.
    ShortcutHandler { name: "Cuatro dedos abajo"; text: "Cuatro dedos hacia abajo en el panel táctil"; onActivated: raiz.hace("CuatroAbajo", "captura") }
    ShortcutHandler { name: "Cuatro dedos arriba"; text: "Cuatro dedos hacia arriba en el panel táctil"; onActivated: raiz.hace("CuatroArriba", "esparki") }
    // Dejarlos quietos lo siente la pieza onda-dedos, que dispara este atajo
    ShortcutHandler { name: "Cuatro dedos quietos"; text: "Cuatro dedos quietos en el panel táctil"; onActivated: raiz.hace("CuatroQuietos", "elegir") }
    // --- teclas de Windows que KWin no trae
    property var bajadas: []
    function sirve(v) { return !!v && v.normalWindow && v.minimizable && !v.minimized && !v.skipTaskbar && (!v.desktops.length || v.desktops.indexOf(Workspace.currentDesktop) >= 0) }
    function baja(menos) { const l = Workspace.stackingOrder.filter(v => sirve(v) && v !== menos); if (!l.length) return false; l.forEach(v => v.minimized = true); bajadas = l; return true }
    function sube() { bajadas.forEach(v => { try { v.minimized = false } catch (e) { } }); bajadas = [] }
    ShortcutHandler { name: "Minimizar todo"; text: "Minimizar todas las ventanas"; sequence: "Meta+M"; onActivated: raiz.baja(null) }
    ShortcutHandler { name: "Traer lo minimizado"; text: "Traer de vuelta lo que se minimizó"; sequence: "Meta+Shift+M"; onActivated: raiz.sube() }
    ShortcutHandler { name: "Dejar solo esta ventana"; text: "Minimizar las demás ventanas, o traerlas"; sequence: "Meta+Home"; onActivated: { const l = Workspace.stackingOrder.filter(w => raiz.sirve(w)), v = raiz.sirve(Workspace.activeWindow) ? Workspace.activeWindow : l[l.length - 1] || null; if (!raiz.baja(v)) { raiz.sube(); if (v) Workspace.activeWindow = v } } }
    ShortcutHandler { name: "Mandar al fondo"; text: "Mandar la ventana al fondo y pasar a la siguiente"; sequence: "Alt+Esc"; onActivated: { const l = Workspace.stackingOrder.filter(v => raiz.sirve(v)); if (l.length > 1) { Workspace.slotWindowLower(); Workspace.activeWindow = l[l.length - 2] } } }
    PinchGestureHandler { direction: PinchGestureHandler.Direction.Contracting; fingerCount: 4; onActivated: raiz.hace("CuatroJuntos", "inicio") }
    PinchGestureHandler { direction: PinchGestureHandler.Direction.Expanding; fingerCount: 4; onActivated: raiz.hace("CuatroAbiertos", "repartir") }
}
