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

// Modo juego: una ventana a pantalla completa y activa que no sea un navegador ni un reproductor.
var jugando = false;
function pantallaLlena() {
    var w = workspace.activeWindow;
    var si = !!w && w.fullScreen && !/chrome|firefox|brave|edge|haruna|vlc|mpv|gwenview|okular|plasmashell|kscreenlocker|onda/i.test(String(w.resourceClass));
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
