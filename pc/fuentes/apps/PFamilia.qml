import QtQuick
import QtQuick.Layouts
Hoja { id: h
    property bool invitado: false; property var gente: []; property var lim: []; property string nota: ""; property string yendo: ""
    function lee() { sis.ejecuta(["/usr/bin/python3", "/usr/lib/onda/persona.py", "mira"], t => { try { const r = JSON.parse(t); h.invitado = r.invitado; h.gente = r.otras } catch (e) { } }); sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/limites.py", "mira"], t => { try { h.lim = JSON.parse(t).l } catch (e) { } }) }
    Component.onCompleted: lee()
    function pide(a, id) { nota = ""; yendo = id; sis.sigue("fam", ["pkexec"].concat(a)) }
    Connections { target: sis; function onLinea(id, t) { if (id === "fam") try { const r = JSON.parse(t); if (r.error) h.nota = r.error } catch (e) { } } function onTermino(id, c) { if (id !== "fam") return; h.yendo = ""; if (c && !h.nota) h.nota = c === 126 || c === 127 ? "No se cambió: faltó la clave" : "No se pudo"; h.lee() } }
    readonly property var ratos: [0, 30, 45, 60, 90, 120, 180, 240].map(m => ({ id: m, dice: m === 0 ? "Sin límite" : m < 60 ? m + " minutos" : (m % 60 ? Math.floor(m / 60) + " h y media" : m / 60 === 1 ? "1 hora" : m / 60 + " horas") }))
    readonly property var horas: Array.from({ length: 48 }, (x, i) => { const t = String(Math.floor(i / 2)).padStart(2, "0") + (i % 2 ? ":30" : ":00"); return { id: t, dice: t } })
    arriba: Letra { visible: h.nota !== ""; Layout.fillWidth: true; font.pixelSize: 14; color: "#ffd0c8"; text: h.nota }
    izquierda: Tarjeta { titulo: "Invitado"
        FilaSi { linea: false; dice: "Dejar entrar a un invitado"; abajo: "Sin clave, y sin ver nada tuyo"; puesto: h.invitado; enabled: h.yendo === ""; onCambia: v => h.pide(["/usr/lib/onda/invitado.sh", v ? "si" : "no"], "inv") }
        Fila { dice: "Al salir se borra todo"; abajo: "Lo que baje, sus cuentas y su historial" } }
    derecha: [ Repeater { model: h.gente.filter(p => !p.admin); Tarjeta { id: t; required property var modelData; readonly property var l: h.lim.find(x => x.usuario === modelData.usuario) || { min: 0, de: "00:00", a: "00:00", uso: 0, queda: 9999 }; readonly property bool hay: h.lim.some(x => x.usuario === modelData.usuario); titulo: "Tiempo de " + modelData.nombre
            function pon(x) { const n = Object.assign({}, l, x); h.pide(n.min === 0 && n.de === n.a ? ["/usr/lib/onda/limites.py", "quita", modelData.usuario] : ["/usr/lib/onda/limites.py", "pon", modelData.usuario, String(n.min), n.de, n.a], modelData.usuario) }
            FilaMenu { linea: false; dice: "Cada día"; opciones: h.ratos; elegida: String(t.l.min); onElige: v => t.pon({ min: Number(v) }) }
            FilaMenu { dice: "Desde las"; opciones: h.horas; elegida: t.l.de; onElige: v => t.pon({ de: v }) }
            FilaMenu { dice: "Hasta las"; opciones: h.horas; elegida: t.l.a; onElige: v => t.pon({ a: v }) }
            Fila { visible: t.hay; dice: "Hoy lleva " + t.l.uso + " minutos"; abajo: t.l.queda > 1440 ? "Sin límite" : t.l.queda > 0 ? "Le quedan " + t.l.queda : "Ya se le acabó"; Boton { dice: "Dar 30 más"; enabled: h.yendo === ""; onToque: h.pide(["/usr/lib/onda/limites.py", "regala", t.modelData.usuario, "30"], t.modelData.usuario) } } } },
        Tarjeta { visible: h.gente.filter(p => !p.admin).length === 0; titulo: "Tiempo de los niños"
            Fila { linea: false; dice: "Agrega primero a la persona"; abajo: "Que no sea administradora"; flecha: true; onToque: ventana.pagina = "cuenta" } } ]
}
