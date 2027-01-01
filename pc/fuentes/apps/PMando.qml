import QtQuick
import QtQuick.Layouts
Hoja { id: h
    property var d: JSON.parse(sis.sabido("PMando.d") || "null") || ({ si: false, hay: false, puede: true, l: [], teclas: [] }); onDChanged: sis.anota("PMando.d", JSON.stringify(d)); property string error: ""
    property int van: 0      // una respuesta vieja que llega tarde no pisa a la nueva
    function manda(a) { const n = ++van; sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/mandoteclas.py"].concat(a), t => { if (n !== h.van) return; try { const r = JSON.parse(t); h.error = r.error || ""; if (r.error && h.antes) h.d = h.antes; if (!r.error && JSON.stringify(r) !== JSON.stringify(h.d)) h.d = r } catch (e) { } }) }   // si viene lo mismo no se rehacen las filas: se cerraba la lista que uno acababa de abrir
    property var antes: null
    function pon(id, v) { h.antes = h.d; h.d = Object.assign({}, h.d, { l: h.d.l.map(x => x.id === id ? Object.assign({}, x, { tecla: v }) : x) }); manda(["pon", id, v]) } Component.onCompleted: { manda(["estado"]); if (ve) sis.sigue("mando", ["/usr/bin/python3", "-I", "/usr/lib/onda/mandoteclas.py", "prueba"]) }
    readonly property var teclas: d.teclas.map(x => ({ id: x, dice: x }))
    component Botones: Tarjeta { id: b; property var l: []; Repeater { model: b.l; FilaMenu { required property var modelData; required property int index; linea: index > 0; dice: modelData.dice; opciones: h.teclas; elegida: modelData.tecla; onElige: v => { const k = modelData.id; Qt.callLater(h.pon, k, v) } } } }
    property var v: ({ nada: true, b: [], e: [0, 0, 0, 0], g: [0, 0] })
    Connections { target: sis; function onLinea(id, t) { if (id !== "mando") return; try { h.v = Object.assign({ b: [], e: [0, 0, 0, 0], g: [0, 0] }, JSON.parse(t)) } catch (e) { } } }
    readonly property bool ve: ventana.active; onVeChanged: ve ? sis.sigue("mando", ["/usr/bin/python3", "-I", "/usr/lib/onda/mandoteclas.py", "prueba"]) : sis.para("mando"); Component.onDestruction: sis.para("mando")
    component Luz: Rectangle { property string b; property string t; readonly property bool si: h.v.b.indexOf(b) >= 0; width: Math.max(34, lt.implicitWidth + 20); height: 34; radius: 17; color: si ? ventana.acento : "#26ffffff"; border.width: 1; border.color: si ? "#ffffff" : "#40ffffff"; scale: si ? 1.1 : 1; Behavior on scale { NumberAnimation { duration: 90 } } Letra { id: lt; anchors.centerIn: parent; text: parent.t; font.pixelSize: 13; font.weight: Font.DemiBold } }
    component Palo: Rectangle { property real px; property real py; property string b; width: 74; height: 74; radius: 37; color: "#26000000"; border.width: 1; border.color: "#59ffffff"; Rectangle { width: 32; height: 32; radius: 16; x: 21 + parent.px * 20; y: 21 + parent.py * 20; color: h.v.b.indexOf(parent.b) >= 0 ? ventana.acento : "#e6ffffff" } }
    component Gatillo: Rectangle { property real v; property string t; width: 110; height: 26; radius: 13; color: "#26ffffff"; clip: true; Rectangle { height: 26; radius: 13; width: parent.width * parent.v; color: ventana.acento } Letra { anchors.centerIn: parent; text: parent.t; font.pixelSize: 13 } }
    arriba: Tarjeta { titulo: h.v.nada ? "Probar el control" : h.v.nombre
        Letra { visible: !!h.v.nada; Layout.fillWidth: true; Layout.bottomMargin: 10; wrapMode: Text.Wrap; font.pixelSize: 14; opacity: 0.94; text: h.v.cerrado ? "Veo un control, pero no me deja leerlo. Desconéctalo y conéctalo otra vez." : "Conecta un control por cable o Bluetooth. Al apretar cada botón se prende aquí." }
        RowLayout { visible: !h.v.nada; Layout.fillWidth: true; Layout.topMargin: 4; Layout.bottomMargin: 12; spacing: 18
            Column { spacing: 8; Gatillo { t: "LT / L2"; v: h.v.g[0] } Luz { b: "lb"; t: "LB / L1" } } Palo { px: h.v.e[0]; py: h.v.e[1]; b: "l3" }
            Grid { columns: 3; spacing: 4; Item { width: 34; height: 34 } Luz { b: "arriba"; t: "↑" } Item { width: 34; height: 34 } Luz { b: "izquierda"; t: "←" } Item { width: 34; height: 34 } Luz { b: "derecha"; t: "→" } Item { width: 34; height: 34 } Luz { b: "abajo"; t: "↓" } }
            Item { Layout.fillWidth: true } Column { spacing: 8; Luz { b: "ver"; t: "Ver" } Luz { b: "casa"; t: "Inicio" } Luz { b: "menu"; t: "Menú" } } Item { Layout.fillWidth: true }
            Grid { columns: 3; spacing: 4; Item { width: 34; height: 34 } Luz { b: "y"; t: "Y" } Item { width: 34; height: 34 } Luz { b: "x"; t: "X" } Item { width: 34; height: 34 } Luz { b: "b"; t: "B" } Item { width: 34; height: 34 } Luz { b: "a"; t: "A" } }
            Palo { px: h.v.e[2]; py: h.v.e[3]; b: "r3" } Column { spacing: 8; Gatillo { t: "RT / R2"; v: h.v.g[1] } Luz { b: "rb"; t: "RB / R1" } } } }
    izquierda: [ Tarjeta { titulo: "Control como teclado y mouse"
            FilaSi { linea: false; dice: "Usarlo así"; abajo: "Para juegos que no entienden el control"; puesto: h.d.si; onCambia: v => h.manda([v ? "si" : "no"]) }
            Fila { dice: "Palanca izquierda"; valor: "W A S D" } Fila { dice: "Palanca derecha"; valor: "Mueve el mouse" }
            Letra { Layout.fillWidth: true; Layout.bottomMargin: 12; wrapMode: Text.WordWrap; font.pixelSize: 13; color: h.error ? "#ffd0c8" : "#ffffff"; text: h.error || (h.d.hay ? "Mientras está puesto, los juegos ven un teclado y no un control." : "Conecta un control por cable o Bluetooth.") } },
        Botones { titulo: "Botones"; l: h.d.l.slice(0, 8) } ]
    derecha: [ Botones { titulo: "Los demás"; l: h.d.l.slice(8) }, Tarjeta { titulo: "Volver"; Fila { linea: false; dice: "Dejarlo como venía"; Boton { dice: "Restaurar"; onToque: h.manda(["fabrica"]) } } } ]
}
