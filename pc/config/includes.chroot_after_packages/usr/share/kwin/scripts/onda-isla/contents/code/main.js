// La barra y la isla comparten capa: gana la ultima que aparece o se toca.
// Solo se actua cuando la isla quedo debajo de una barra, asi que no hay bucles.
function esIsla(w) {
    return w.caption === "Isla de Onda" || w.resourceClass === "onda-isla" || w.resourceName === "onda-isla";
}
function revisar() {
    var orden = workspace.stackingOrder, isla = -1, barra = -1;
    for (var i = 0; i < orden.length; i++) {
        if (esIsla(orden[i])) isla = i;
        else if (orden[i].dock) barra = i;
    }
    if (isla >= 0 && isla < barra) workspace.raiseWindow(orden[isla]);
}
workspace.windowAdded.connect(revisar);
workspace.windowActivated.connect(revisar);
revisar();

// La de elegir archivos es parte del programa que la pidio, como en Windows: sin icono propio en la barra.
function esPedida(w) {
    if (String(w.resourceClass) !== "onda-elegir") return;
    var pon = function () { if (w.transient) w.skipTaskbar = true; };
    w.transientChanged.connect(pon); pon();
}
workspace.windowAdded.connect(esPedida);

// Modo juego: una ventana a pantalla completa y activa que no sea un navegador ni un reproductor.
var jugando = false, juegoEs = "";
function pantallaLlena() {
    var w = workspace.activeWindow;
    var si = !!w && w.fullScreen && !/chrome|firefox|brave|edge|haruna|vlc|mpv|gwenview|okular|plasmashell|kscreenlocker|onda/i.test(String(w.resourceClass));
    var es = si ? String(w.resourceClass || w.resourceName) : "";
    if (es !== juegoEs) { juegoEs = es; callDBus("org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "JuegoEs", es, es ? String(w.caption) : ""); }
    if (si !== jugando) { jugando = si; callDBus("org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Juego", si); }
}
function sigueA(w) { if (w && w.fullScreenChanged) w.fullScreenChanged.connect(pantallaLlena); }
workspace.windowList().forEach(sigueA);
workspace.windowAdded.connect(sigueA);
workspace.windowActivated.connect(pantallaLlena);
workspace.windowRemoved.connect(pantallaLlena);

// Donde esta la ventana activa, para que el puntero de Esparki caiga en su lugar (las apps en Wayland no lo saben).
function cuentaLugar() {
    var w = workspace.activeWindow;
    if (w && w.normalWindow) callDBus("org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Ventana", Math.round(w.clientGeometry.x), Math.round(w.clientGeometry.y));
}
function sigueLugar(w) { if (w && w.frameGeometryChanged) w.frameGeometryChanged.connect(function () { if (w.active) cuentaLugar(); }); }
workspace.windowList().forEach(sigueLugar);
workspace.windowAdded.connect(sigueLugar);
workspace.windowActivated.connect(cuentaLugar);
cuentaLugar();

// Si detras de la isla hay una ventana o solo el fondo: sobre el fondo el vidrio va claro, como los widgets; sobre una ventana lleva mas tinte para leerse.
var tapada = null;
function miraDetras(seFue) {
    var orden = workspace.stackingOrder, isla = null, i;
    for (i = 0; i < orden.length; i++) if (esIsla(orden[i])) isla = orden[i];
    if (!isla || !isla.output) return;
    var g = isla.output.geometry, x = g.x + g.width / 2, si = false;
    for (i = 0; i < orden.length && !si; i++) {
        var w = orden[i], f = w.frameGeometry;
        if (w === seFue || w.deleted || !w.normalWindow && !w.dialog || w.minimized || esIsla(w) || w.desktops.length && w.desktops.indexOf(workspace.currentDesktop) < 0) continue;
        si = f.x < x + 160 && f.x + f.width > x - 160 && f.y < g.y + 54 && f.y + f.height > g.y;
    }
    if (si !== tapada) { tapada = si; callDBus("org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Detras", si); }
}
function sigueDetras(w) {
    if (!w) return;
    if (esIsla(w)) tapada = null;
    ["frameGeometryChanged", "minimizedChanged", "desktopsChanged"].forEach(function (s) { if (w[s]) w[s].connect(function () { miraDetras(null); }); });
    miraDetras(null);
}
workspace.windowList().forEach(sigueDetras);
workspace.windowAdded.connect(sigueDetras);
workspace.windowRemoved.connect(miraDetras);
workspace.currentDesktopChanged.connect(function () { miraDetras(null); });
