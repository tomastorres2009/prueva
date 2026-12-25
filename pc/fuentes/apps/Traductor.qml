import QtQuick
// Traductor: todo pasa dentro de la PC.
Ventana { id: app
    nombre: "Traductor"; prefijo: "X"; lado: false; buscador: ""; width: 940; height: 560
    property string de: "solo"; property string a: "en"; property string visto: "es"      // visto: el idioma que adivino
    property string texto: ""; property string sale: ""; property string error: ""; property bool ocupado: false; property string oye: ""; property bool habla: false; property int turno: 0; signal pon(string t)
    readonly property var py: ["/usr/bin/python3", "-I", "/usr/lib/onda/traductor.py"]; readonly property var nombres: ({ es: "Español", en: "Inglés" })
    onTextoChanged: espera.restart(); onDeChanged: espera.restart()
    Timer { id: espera; interval: 450; onTriggered: app.traduce() }
    function traduce() { turno++; error = ""; if (!texto.trim()) { sale = ""; ocupado = false; return } ocupado = true; sis.para("tr" + (turno - 1)); sis.entrega("tr" + turno, py.concat(["traduce", de, de === "es" ? "en" : "es"]), texto) }
    function voltea() { const t = sale; de = (de === "solo" ? visto : de) === "es" ? "en" : "es"; if (t) pon(t) }
    function escucha() { if (oye) { sis.para("oye"); oye = ""; return } error = ""; oye = "prepara"; sis.sigue("oye", py.concat(["oye"])) }
    function pantalla() { showMinimized(); sis.ejecuta(py.concat(["pantalla"]), t => { showNormal(); raise(); requestActivate(); try { const r = JSON.parse(t); if (r.t) pon(r.t); else if (r.error) error = r.error } catch (e) { } }) }
    function lee(t) { if (habla) { sis.para("dice"); habla = false } else { habla = true; sis.entrega("dice", py.concat(["dice"]), t) } }
    Connections { target: sis
        function onLinea(id, t) { if (t[0] !== "{") return; const r = JSON.parse(t); if (id === "tr" + app.turno) { if (r.error) app.error = r.error; else { app.sale = r.t; app.visto = r.de } } else if (id === "oye") { if (r.listo) app.oye = "oye"; else if (r.t) app.pon(r.t); else if (r.error) app.error = r.error } }
        function onTermino(id, c) { if (id === "tr" + app.turno) app.ocupado = false; else if (id === "oye") app.oye = ""; else if (id === "dice") app.habla = false } }
    onClosing: { sis.para("oye"); sis.para("dice") }
    Component.onCompleted: arranca(paginaInicial); function arranca(p) { if (p === "pantalla") pantalla(); else if (p) pon(p) }
    Connections { target: puerta; function onPide(p) { app.arranca(p) } }
}
