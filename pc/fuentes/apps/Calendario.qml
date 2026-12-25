import QtQuick
Ventana { id: app
    nombre: "Calendario"; prefijo: "H"; lado: false; buscador: ""; width: 980; height: 640
    property date hoy: new Date(); property string dia: fecha(hoy); property date mes: new Date(hoy.getFullYear(), hoy.getMonth(), 1); property var l: []; property string error: ""; property var ed: null; property bool otros: false; property bool sumando: false; property var cuentas: []
    readonly property date primero: { const x = new Date(mes); x.setDate(1 - (mes.getDay() + 6) % 7); return x }
    readonly property bool h24: String(sis.lee("ondarc", "Hora", "h24", false)) === "true"
    function fecha(d) { return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0") }
    function suma(t, n) { const d = new Date(t + "T12:00"); d.setDate(d.getDate() + n); return fecha(d) }
    function hora(t) { if (!t) return "Todo el día"; if (h24) return t; const h = Number(t.slice(0, 2)); return (h + 11) % 12 + 1 + t.slice(2) + (h < 12 ? " a. m." : " p. m.") }
    function linda(t, f) { const s = new Date(t + "T12:00").toLocaleDateString(Qt.locale("es_CO"), f); return s.charAt(0).toUpperCase() + s.slice(1) }
    function de(t) { return l.filter(e => e.cae === t) }
    function manda(a, cb) { sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/calendario.py"].concat(a), t => { let r = {}; try { r = JSON.parse(t) } catch (e) { r = { error: "No pude abrir el calendario" } } error = r.error || ""; if (cb) cb(r) }) }
    function trae() { manda(["entre", fecha(primero), suma(fecha(primero), 41)], r => { if (r.l) l = r.l }) }
    function va(t) { dia = t; const d = new Date(t + "T12:00"); if (d.getMonth() !== mes.getMonth() || d.getFullYear() !== mes.getFullYear()) mes = new Date(d.getFullYear(), d.getMonth(), 1) }
    function nuevo() { const n = new Date(Date.now() + 3600000); ed = { que: "", dia: dia, hora: String(n.getHours()).padStart(2, "0") + ":00", repite: "", avisa: 15, nota: "" } }
    function guarda(e) { manda(["pon", JSON.stringify(e)], r => { if (!r.error) { ed = null; va(e.dia); trae() } }) }
    function quita(id) { manda(["quita", id], () => { ed = null; trae() }) }
    function abre(p) { if (/^\d{4}-\d\d-\d\d$/.test(p)) va(p); else if (p === "nuevo") nuevo(); trae(); manda(["cuentas"], r => { if (r.l) { cuentas = r.l; if (r.l.length) manda(["trae"], () => trae()) } }) }
    onMesChanged: trae(); onActiveChanged: if (active) { hoy = new Date(); trae() }
    Component.onCompleted: abre(paginaInicial)
    Connections { target: puerta; function onPide(p) { app.abre(p) } }
    Shortcut { sequence: StandardKey.New; onActivated: app.nuevo() } Shortcut { sequence: "Escape"; onActivated: app.ed = null }
    Shortcut { enabled: !app.ed; sequence: "Left"; onActivated: app.va(app.suma(app.dia, -1)) } Shortcut { enabled: !app.ed; sequence: "Right"; onActivated: app.va(app.suma(app.dia, 1)) } Shortcut { enabled: !app.ed; sequence: "Up"; onActivated: app.va(app.suma(app.dia, -7)) } Shortcut { enabled: !app.ed; sequence: "Down"; onActivated: app.va(app.suma(app.dia, 7)) }
}
