import QtQuick
// Renglon que despliega una lista de opciones: [{ id, dice }].
Fila {
    id: f
    property var opciones: []; property string elegida; signal elige(string id)
    flecha: true
    valor: { const o = opciones.find(x => String(x.id) === elegida); return o ? o.dice : elegida }
    onToque: ventana.despliega(f, opciones, elegida, id => f.elige(id))
}
