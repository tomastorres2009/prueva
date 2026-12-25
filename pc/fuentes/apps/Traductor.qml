import QtQuick
// Traductor: todo pasa dentro de la PC.
Ventana { id: app
    nombre: "Traductor"; prefijo: "X"; lado: false; buscador: ""; width: 940; height: 560
    property string de: "solo"; property string a: "en"; property string visto: "es"      // visto: el idioma que adivino
    property string texto: ""; property string sale: ""; property string error: ""; property bool ocupado: false; property string oye: ""; property bool habla: false; property int turno: 0; signal pon(string t)
    readonly property var py: ["/usr/bin/python3", "-I", "/usr/lib/onda/traductor.py"]; property var idiomas: [{ id: "es", dice: "Español", esta: true }, { id: "en", dice: "Inglés", esta: true }]; readonly property var nombres: { const n = {}; idiomas.forEach(x => n[x.id] = x.dice); return n }
    property string baja: ""; property real va: 0; readonly property string deVerdad: de === "solo" ? visto : de; readonly property string aVerdad: a === deVerdad ? (a === "es" ? "en" : "es") : a
    function elige(cual, i) { const x = idiomas.find(q => q.id === i); if (x && !x.esta) { if (baja) return; baja = i; va = 0; error = ""; sis.sigue("baja", py.concat(["baja", i])); return } if (cual === "de") de = i; else a = i }
    onAChanged: espera.restart()
    onTextoChanged: espera.restart(); onDeChanged: espera.restart()
    Timer { id: espera; interval: 450; onTriggered: app.traduce() }
    function traduce() { turno++; error = ""; if (!texto.trim()) { sale = ""; ocupado = false; return } ocupado = true; sis.para("tr" + (turno - 1)); sis.entrega("tr" + turno, py.concat(["traduce", de, de === "solo" ? a : aVerdad]), texto) }
    function voltea() { const t = sale; const d = deVerdad, e = aVerdad; de = e; a = d; if (t) pon(t) }
    function escucha() { if (oye) { sis.para("oye"); oye = ""; return } error = ""; oye = "prepara"; sis.sigue("oye", py.concat(["oye"])) }
    function pantalla() { showMinimized(); sis.ejecuta(py.concat(["pantalla"]), t => { showNormal(); raise(); requestActivate(); try { const r = JSON.parse(t); if (r.t) pon(r.t); else if (r.error) error = r.error } catch (e) { } }) }
    function lee(t) { if (habla) { sis.para("dice"); habla = false } else { habla = true; sis.entrega("dice", py.concat(["dice"]), t) } }
    Connections { target: sis
        function onLinea(id, t) { if (t[0] !== "{") return; const r = JSON.parse(t); if (id === "tr" + app.turno) { if (r.error) app.error = r.error; else { app.sale = r.t; app.visto = r.de } } else if (id === "baja") { if (r.va !== undefined) app.va = r.va; if (r.error) app.error = r.error; if (r.l) app.idiomas = r.l } else if (id === "oye") { if (r.listo) app.oye = "oye"; else if (r.t) app.pon(r.t); else if (r.error) app.error = r.error } }
        function onTermino(id, c) { if (id === "tr" + app.turno) app.ocupado = false; else if (id === "baja") { const b = app.baja; app.baja = ""; if (!c && app.idiomas.some(x => x.id === b && x.esta)) app.a = b } else if (id === "oye") app.oye = ""; else if (id === "dice") app.habla = false } }
    onClosing: { sis.para("oye"); sis.para("dice") }
    Component.onCompleted: { arranca(paginaInicial); sis.ejecuta(py.concat(["idiomas"]), t => { try { app.idiomas = JSON.parse(t).l } catch (e) { } }) } function arranca(p) { if (p === "pantalla") pantalla(); else if (p) pon(p) }
    Connections { target: puerta; function onPide(p) { app.arranca(p) } }
}
