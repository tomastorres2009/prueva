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
