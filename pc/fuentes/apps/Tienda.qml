import QtQuick
import QtQuick.Layouts
// La Tienda: programas de Flathub con un toque. El catalogo vive en la PC y se pone al dia solo.
Ventana { id: app
    readonly property var ventana: app
    nombre: "Tienda"; prefijo: "Tienda"; buscador: ""; hojaFija: "TiendaHoja.qml"; inicio: "descubre"; pagina: "descubre"; width: Math.min(1180, 1180); height: 700
    secciones: [{ id: "descubre", dice: "Descubre", glifo: "estrella", tono: "#1787a8" }, { id: "juegos", dice: "Juegos", glifo: "juego", tono: "#7a55c0" }, { id: "internet", dice: "Internet y mensajes", glifo: "globo", tono: "#2f73c4" }, { id: "musica", dice: "Música y video", glifo: "musica", tono: "#c23a58" }, { id: "crear", dice: "Crear", glifo: "pincel", tono: "#ad3f78" }, { id: "oficina", dice: "Oficina", glifo: "nota", tono: "#a58320" }, { id: "estudio", dice: "Estudio", glifo: "libro", tono: "#5a4fc4" }, { id: "programar", dice: "Programar", glifo: "codigo", tono: "#37323f" }, { id: "utiles", dice: "Herramientas", glifo: "llave", tono: "#2b8570" }]
    readonly property var py: ["/usr/bin/python3", "-I", "/usr/lib/onda/tienda.py"]
    property var l: null; property string iconos; property var hay: []; property var propias: ({}); property string busca: ""; property string ve: ""; property string nota: ""; property bool mal: false; property bool trayendo: false; property int toque: 0
    readonly property var esta: ve && l ? l.find(x => x.i === ve) || null : null
    function lee(t) { try { return JSON.parse(t) } catch (e) { return { error: "No me respondió" } } }
    function carga(luego) { sis.ejecuta(py.concat(["lista"]), t => { const r = lee(t); if (r.error) { nota = r.error; mal = true; l = l || []; return } for (const x of r.l) x.p = plano(x.n + " " + x.s + " " + x.k + " " + x.d); l = r.l; iconos = r.iconos || ""; hay = r.hay || []; propias = r.propias || ({}); if ((r.falta || r.vieja) && !trayendo) trae(); if (luego) luego() }) }
    function trae() { trayendo = true; sis.ejecuta(py.concat(["trae"]), t => { trayendo = false; const r = lee(t); if (r.error) { if (!l || !l.length) { nota = r.error; mal = true } return } yaTrajo = true; carga() }) } property bool yaTrajo: false
    function reconoce() { sis.ejecuta(py.concat(["hay"]), t => { const r = lee(t); if (r.hay) hay = r.hay }) }
    function instalada(i) { return hay.indexOf(i) >= 0 || propias[i] !== undefined }
    function abre(i) { sis.abre(propias[i] && hay.indexOf(i) < 0 ? [propias[i]] : ["flatpak", "run", i]) }
    property var cola: []      // lo que se toco mientras se instalaba otra cosa
    function instala(i) { if (motor.anda) { if (motor.cual !== i && cola.indexOf(i) < 0) cola = cola.concat([i]); return } nota = ""; if (suyos[i]) motor.corre(i, ["oficial", suyos[i]], true); else motor.corre(i, ["flatpak", i]) }
    readonly property var suyos: ({ "com.google.Chrome": "chrome", "com.visualstudio.code": "code" })      // estos dos, de su dueño y no de Flathub
    function quita(i) { if (motor.anda) return; nota = ""; motor.corre(i, ["quita-flatpak", i]) }
    function dice(i) { const x = (l || []).find(q => q.i === i); return x ? x.n : i }
    property alias motor: motor
    Motor { id: motor; onListo: (c, bien) => { app.mal = !bien; app.nota = bien ? "" : app.dice(c) + ": " + motor.error; app.suyos[c] ? app.carga() : app.reconoce(); if (app.cola.length) { const s = app.cola[0]; app.cola = app.cola.slice(1); app.instala(s) } } }
    // Los que solo tienen resumen en ingles se traducen aqui mismo, de a tandas, cuando se van viendo
    property var pide: ({}); property bool traduciendo: false
    function falta(i) { if (pide[i] === undefined) { pide[i] = 0; tanda.restart() } }
    Timer { id: tanda; interval: 400; onTriggered: { if (app.traduciendo) return; const f = Object.keys(app.pide).filter(i => app.pide[i] === 0).slice(0, 60); if (!f.length) return; for (const i of f) app.pide[i] = 1; app.traduciendo = true; sis.sigue("tienda-es", app.py.concat(["traduce"], f)) } }
    Connections { target: sis; function onLinea(id, t) { if (id !== "tienda-es" || t[0] !== "{") return; const r = app.lee(t), x = (app.l || []).find(q => q.i === r.i); if (x) { x.s = r.s; delete x.f; x.p += " " + app.plano(r.s); app.toque++ } } function onTermino(id, c) { if (id === "tienda-es") { app.traduciendo = false; tanda.restart() } } }
    function pide_(p) { if (!p) return; if (p.startsWith("busca:")) { busca = p.slice(6); ve = "" } else if (p.endsWith(".flatpakref")) { const m = sis.archivo(p.replace(/^file:\/\//, "")).match(/^Name=(.+)$/m); if (m) ve = m[1].trim() } else if (/^appstream:/.test(p)) ve = p.replace(/^appstream:\/*/, "").replace(/\.desktop$/, ""); else if (secciones.some(s => s.id === p)) { ve = ""; pagina = p } else if (p.indexOf(".") > 0) ve = p }
    onPaginaChanged: { ve = ""; busca = "" }
    Component.onCompleted: { const p = paginaInicial; carga(() => { if (!yaTrajo) pide_(p) }) } Connections { target: puerta; function onPide(p) { app.show(); app.pide_(p) } }
    cabeza: Component { RowLayout { spacing: 12
        Botoncito { visible: app.ve !== "" || app.busca !== ""; glifo: "atras"; dice: "Volver"; onToque: if (app.ve) app.ve = ""; else app.busca = "" }
        Letra { text: app.busca && !app.ve ? "Buscar" : app.ve && app.esta ? "" : app.actual ? app.actual.dice : "Tienda"; font.pixelSize: 26; font.weight: Font.DemiBold; Layout.fillWidth: true }
        Campo { id: q; Layout.preferredWidth: 300; implicitHeight: 36; pista: "Buscar programas"; property string fuera: app.busca; onFueraChanged: if (text !== fuera) text = fuera; onTextChanged: { if (text !== app.busca) { app.busca = text; if (text) app.ve = "" } } Keys.onEscapePressed: app.busca = ""; Shortcut { sequences: [StandardKey.Find]; onActivated: q.enfoca() } }
        Item { Layout.preferredWidth: 4 } } }
}
