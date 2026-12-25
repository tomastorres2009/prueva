import QtQuick
// Renglon con un texto que se cambia ahi mismo. Enter guarda, Escape lo deja como estaba.
Fila {
    id: f
    property string texto; property int largo: 60; property string pista: "Escribe un nombre"; property bool vacio: false; property bool edita: false; property bool ocupado: false
    signal guarda(string t)
    function listo() { const t = caja.text.trim(); if (!t && !vacio) return; edita = false; if (t !== texto) guarda(t) }
    function empieza() { caja.text = texto; edita = true; caja.forceActiveFocus(); caja.selectAll() }
    Letra { visible: !f.edita; text: f.texto || "Sin poner"; width: Math.min(implicitWidth, f.width * 0.42); font.pixelSize: 14; opacity: 0.94; anchors.verticalCenter: parent.verticalCenter }
    Rectangle { visible: f.edita; width: f.width * 0.48; height: 32; radius: 11; color: "#33000000"; border.width: 1; border.color: caja.activeFocus ? "#b0ffffff" : "#40ffffff"; anchors.verticalCenter: parent.verticalCenter
        TextInput { id: caja; anchors { fill: parent; leftMargin: 11; rightMargin: 11 } verticalAlignment: TextInput.AlignVCenter; color: "#fff"; font.family: "Onest"; font.pixelSize: 14; clip: true; selectByMouse: true; selectionColor: ventana.acento; maximumLength: f.largo
            Accessible.name: f.dice; onAccepted: f.listo(); Keys.onEscapePressed: f.edita = false }
        Letra { visible: !caja.text; x: 11; width: parent.width - 22; anchors.verticalCenter: parent.verticalCenter; text: f.pista; font.pixelSize: 14; opacity: 0.8 } }
    Boton { dice: f.ocupado ? "Un momento…" : f.edita ? "Guardar" : "Cambiar"; fuerte: f.edita; enabled: !f.ocupado; onToque: { if (f.edita) f.listo(); else f.empieza() } }
}
