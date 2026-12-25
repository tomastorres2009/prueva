import QtQuick
import org.kde.kwin
// Gestos con tres y cuatro dedos. Cambiar de escritorio (tres dedos a los lados) ya lo trae KWin y sigue al dedo: aqui no se toca.
Item { id: raiz
    // Se lee en cada gesto: el cambio en Ajustes vale enseguida
    function cual(gesto, defecto) { return KWin.readConfig(gesto, defecto) }
    function atajo(parte, nombre) { KWin.callDBus("org.kde.kglobalaccel", "/component/" + parte, "org.kde.kglobalaccel.Component", "invokeShortcut", nombre) }
    function programa(id) { atajo(id + "_desktop", "_launch") }
    readonly property var cosas: ({
        ventanas: () => atajo("kwin", "Overview"), escritorio: () => atajo("kwin", "Show Desktop"), inicio: () => atajo("plasmashell", "activate application launcher"),
        esparki: () => KWin.callDBus("org.onda.Esparki", "/org/onda/Esparki", "org.onda.Esparki", "Escucha"),
        portapapeles: () => programa("onda_portapapeles_atajo"), recoge: () => programa("onda_recoge_atajo"), captura: () => programa("org_kde_spectacle"),
        repartir: () => atajo("kwin", "Repartir ventanas"), mano: () => atajo("kwin", "Ventana con una mano"), bloquear: () => KWin.callDBus("org.freedesktop.ScreenSaver", "/ScreenSaver", "org.freedesktop.ScreenSaver", "Lock"),
        pausa: () => atajo("mediacontrol", "playpausemedia"), siguiente: () => atajo("mediacontrol", "nextmedia"), nada: () => {} })
    function hace(gesto, defecto) { const f = cosas[cual(gesto, defecto)]; if (f) f() }
    SwipeGestureHandler { direction: SwipeGestureHandler.Direction.Up; fingerCount: 3; onActivated: raiz.hace("TresArriba", "ventanas") }
    SwipeGestureHandler { direction: SwipeGestureHandler.Direction.Down; fingerCount: 3; onActivated: raiz.hace("TresAbajo", "escritorio") }
    SwipeGestureHandler { direction: SwipeGestureHandler.Direction.Down; fingerCount: 4; onActivated: raiz.hace("CuatroAbajo", "esparki") }
    PinchGestureHandler { direction: PinchGestureHandler.Direction.Contracting; fingerCount: 4; onActivated: raiz.hace("CuatroJuntos", "inicio") }
    PinchGestureHandler { direction: PinchGestureHandler.Direction.Expanding; fingerCount: 4; onActivated: raiz.hace("CuatroAbiertos", "repartir") }
}
