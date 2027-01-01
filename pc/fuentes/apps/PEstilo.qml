import QtQuick
import QtQuick.Layouts
Hoja { id: h
    property var d: JSON.parse(sis.sabido("PEstilo.d") || "null") || ({ temas: { iconos: [], punteros: [], sonidos: [] }, reglas: [] }); onDChanged: sis.anota("PEstilo.d", JSON.stringify(d)); property var progs: []; property var letras: []; property string prog: ""; property string error: ""; property string nota: ""
    function manda(a, listo) { sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/estilo.py"].concat(a), t => { let r = {}; try { r = JSON.parse(t) } catch (e) { r = { error: "No me respondió" } } h.error = r.error || ""; if (listo) listo(r); else if (!r.error) h.d = r }) }
    Component.onCompleted: { manda(["estado"]); manda(["programas"], r => h.progs = Array.isArray(r) ? r : []); manda(["letras"], r => h.letras = Array.isArray(r) ? r : []) }
    function nombreDe(p) { const x = progs.find(q => q.id === p); return x ? x.dice : p }
    arriba: Letra { visible: h.error !== "" || h.nota !== ""; Layout.fillWidth: true; wrapMode: Text.WordWrap; font.pixelSize: 14; color: h.error ? "#ffd0c8" : "#ffffff"; text: h.error || h.nota }
    izquierda: [
        Tarjeta { titulo: "Cómo se ve"
            FilaMenu { linea: false; dice: "Iconos"; opciones: h.d.temas.iconos; elegida: h.d.iconos || ""; onElige: v => h.manda(["iconos", v]) }
            FilaMenu { dice: "Paquete de punteros"; opciones: h.d.temas.punteros; elegida: h.d.puntero || ""; onElige: v => h.manda(["puntero", v]) }
            FilaMenu { dice: "Sonidos"; opciones: h.d.temas.sonidos; elegida: h.d.sonidos || ""; onElige: v => h.manda(["sonidos", v]) } } ]
    derecha: Tarjeta { titulo: "Letra por programa"
        Repeater { model: h.d.reglas; Fila { required property var modelData; required property int index; linea: index > 0; dice: h.nombreDe(modelData.id); abajo: modelData.letra; Boton { dice: "Quitar"; onToque: h.manda(["letra", modelData.id, "-"]) } } }
        FilaMenu { linea: h.d.reglas.length > 0; dice: "Programa"; opciones: h.progs; elegida: h.prog; onElige: v => h.prog = v }
        FilaMenu { visible: h.prog !== ""; dice: "Con la letra"; opciones: h.letras.map(x => ({ id: x, dice: x })); elegida: "Elegir"; onElige: v => { h.manda(["letra", h.prog, v]); h.nota = "Se ve al volver a abrir " + h.nombreDe(h.prog); h.prog = "" } }
        Letra { Layout.fillWidth: true; Layout.bottomMargin: 12; wrapMode: Text.WordWrap; font.pixelSize: 13; opacity: 0.94; text: "Cambia al volver a abrir el programa. Las páginas web usan su propia letra." } }
}
