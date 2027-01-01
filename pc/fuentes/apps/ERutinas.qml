import QtQuick
import QtQuick.Layouts
Hoja { id: h
    property var l: []; property var ed: null; property string error: ""
    readonly property var dias: ["L", "M", "X", "J", "V", "S", "D"]; readonly property var horas: [{ id: "", dice: "Solo cuando la digo" }].concat(Array.from({ length: 96 }, (x, i) => { const t = String(Math.floor(i / 4)).padStart(2, "0") + ":" + String(i % 4 * 15).padStart(2, "0"); return { id: t, dice: t } }))
    function manda(a, listo) { sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/rutinas.py"].concat(a), t => { let r = {}; try { r = JSON.parse(t) } catch (e) { r = { error: "No me respondió" } } h.error = r.error || ""; if (!r.error) listo(r) }) }
    function lee() { manda(["lista"], r => h.l = r) } Component.onCompleted: lee()
    function cambia(x) { ed = Object.assign({}, ed, x) }
    function cuando(r) { return (r.tecla ? "Windows + F" + r.tecla + ". " : "") + (!r.hora ? "Al decir su nombre" : r.hora + (r.dias.length === 0 || r.dias.length === 7 ? ", todos los días" : ", " + r.dias.map(i => dias[i]).join(" "))) }
    arriba: Letra { Layout.fillWidth: true; wrapMode: Text.WordWrap; font.pixelSize: 14; color: h.error ? "#ffd0c8" : "#ffffff"; text: h.error || "Dices una frase y Esparki hace varias cosas seguidas. Cada paso es algo que ya le dirías. También «escribe…» y «toca…», para repetir tareas en cualquier programa." }
    izquierda: [ Tarjeta { titulo: "Tus rutinas"
            Repeater { model: h.l; Fila { required property var modelData; required property int index; linea: index > 0; dice: modelData.nombre; abajo: h.cuando(modelData) + ". " + modelData.pasos.length + (modelData.pasos.length === 1 ? " paso" : " pasos")
                Row { spacing: 6; Boton { dice: "Probar"; onToque: { app.pagina = ""; app.dile("Escribe", [modelData.nombre]) } } Boton { dice: "Cambiar"; onToque: { h.error = ""; h.ed = JSON.parse(JSON.stringify(modelData)) } } } } }
            Fila { linea: h.l.length > 0; dice: "Rutina nueva"; flecha: true; onToque: { h.error = ""; h.ed = { nombre: "", pasos: ["", ""], hora: "", dias: [] } } } } ]
    derecha: Tarjeta { visible: !!h.ed; titulo: h.ed && h.ed.id ? "Cambiar" : "Nueva"
        Campo { id: cn; Layout.fillWidth: true; Layout.topMargin: 4; pista: "Lo que vas a decir"; property string de: h.ed ? h.ed.nombre : ""; onDeChanged: if (text !== de) text = de; onTextChanged: if (h.ed && text !== h.ed.nombre) h.cambia({ nombre: text }) }
        Repeater { model: h.ed ? h.ed.pasos.length : 0; Campo { required property int index; Layout.fillWidth: true; Layout.topMargin: 8; pista: "Paso " + (index + 1) + (index === 0 ? ", por ejemplo «abre Spotify»" : ""); Component.onCompleted: text = h.ed.pasos[index]; onTextChanged: if (h.ed && h.ed.pasos[index] !== text) h.ed.pasos[index] = text } }
        Fila { visible: h.ed && h.ed.pasos.length < 12; dice: "Otro paso"; flecha: true; onToque: h.cambia({ pasos: h.ed.pasos.concat([""]) }) }
        FilaMenu { dice: "Con una tecla"; opciones: [{ id: 0, dice: "Ninguna" }].concat([1, 2, 3, 4].map(n => ({ id: n, dice: "Windows + F" + n }))); elegida: String(h.ed && h.ed.tecla || 0); onElige: v => h.cambia({ tecla: Number(v) }) }
        FilaMenu { dice: "Sola a las"; opciones: h.horas; elegida: h.ed ? h.ed.hora : ""; onElige: v => h.cambia({ hora: v }) }
        Row { visible: h.ed && h.ed.hora !== ""; Layout.topMargin: 6; spacing: 7; Repeater { model: h.dias; Rectangle { required property string modelData; required property int index; readonly property bool si: !!h.ed && h.ed.dias.indexOf(index) >= 0; width: 32; height: 32; radius: 16; color: si ? app.acento : "#26ffffff"; border.width: 1; border.color: "#40ffffff"; Letra { anchors.centerIn: parent; text: parent.modelData; font.pixelSize: 13; color: parent.si ? "white" : "#ffffff" } MouseArea { anchors.fill: parent; onClicked: h.cambia({ dias: parent.si ? h.ed.dias.filter(x => x !== parent.index) : h.ed.dias.concat([parent.index]) }) } } } }
        Row { Layout.topMargin: 14; Layout.bottomMargin: 12; spacing: 8; Boton { dice: "Cancelar"; onToque: { h.ed = null; h.error = "" } } Boton { visible: !!h.ed && !!h.ed.id; dice: "Quitar"; onToque: h.manda(["quita", h.ed.id], () => { h.ed = null; h.lee() }) } Boton { fuerte: true; dice: "Guardar"; onToque: h.manda(["pon", JSON.stringify(h.ed)], () => { h.ed = null; h.lee() }) } } }
}
