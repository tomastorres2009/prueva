import QtQuick
import QtQuick.Layouts
Hoja { id: h
    property var d: ({ si: false, hay: false, puede: true, l: [], teclas: [] }); property string error: ""
    function manda(a) { sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/mandoteclas.py"].concat(a), t => { try { const r = JSON.parse(t); h.error = r.error || ""; if (!r.error) h.d = r } catch (e) { } }) } Component.onCompleted: manda(["estado"])
    readonly property var teclas: d.teclas.map(x => ({ id: x, dice: x }))
    component Botones: Tarjeta { id: b; property var l: []; Repeater { model: b.l; FilaMenu { required property var modelData; required property int index; linea: index > 0; dice: modelData.dice; opciones: h.teclas; elegida: modelData.tecla; onElige: v => h.manda(["pon", modelData.id, v]) } } }
    izquierda: [ Tarjeta { titulo: "Control como teclado y mouse"
            FilaSi { linea: false; dice: "Usarlo así"; abajo: "Para juegos que no entienden el control"; puesto: h.d.si; onCambia: v => h.manda([v ? "si" : "no"]) }
            Fila { dice: "Palanca izquierda"; valor: "W A S D" } Fila { dice: "Palanca derecha"; valor: "Mueve el mouse" }
            Letra { Layout.fillWidth: true; Layout.bottomMargin: 12; wrapMode: Text.WordWrap; font.pixelSize: 13; color: h.error ? "#ffd0c8" : "#ffffff"; text: h.error || (h.d.hay ? "Mientras está puesto, los juegos ven un teclado y no un control." : "Conecta un control por cable o Bluetooth.") } },
        Botones { titulo: "Botones"; l: h.d.l.slice(0, 8) } ]
    derecha: [ Botones { titulo: "Los demás"; l: h.d.l.slice(8) }, Tarjeta { titulo: "Volver"; Fila { linea: false; dice: "Dejarlo como venía"; Boton { dice: "Restaurar"; onToque: h.manda(["fabrica"]) } } } ]
}
