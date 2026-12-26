import QtQuick
import QtQuick.Window
Ventana { id: app
    nombre: "Centro de tu PC"; prefijo: "K"; buscador: ""; inicio: "pc"
    readonly property var ventana: app; property var d: null; property string nota: ""; property bool sopla: false
    secciones: [ { id: "pc", dice: "Mi PC", glifo: "equipo", tono: "#e2402c" }, { id: "ventiladores", dice: "Ventiladores", glifo: "vent", tono: "#1787a8" }, { id: "potencia", dice: "Potencia y gráficas", glifo: "rayo", tono: "#c98414" }, { id: "sonido", dice: "Sonido", glifo: "bocina", tono: "#7a55c0" }, { id: "luces", dice: "Luces", glifo: "teclado", tono: "#b54a86" },
        { id: ">pantalla", dice: "Pantalla", glifo: "pantalla", tono: "#4c9a3a" }, { id: ">bateria", dice: "Batería", glifo: "pila", tono: "#4c9a3a" }, { id: ">rendimiento", dice: "Juegos", glifo: "juego", tono: "#8a2850" }, { id: ">teclado", dice: "Teclas y atajos", glifo: "codigo", tono: "#6d6a80" } ].map(s => Object.assign({ sub: "", busca: "" }, s))
    function vaA(id) { if (id[0] === ">") sis.abre(["onda-ajustes", id.slice(1)]); else pagina = id }
    function json(t, x) { try { return JSON.parse(t) } catch (e) { return x } }
    function manda(a, listo) { sis.ejecuta(["pkexec", "/usr/lib/onda/notebook.py"].concat(a), (t, c) => { const r = json(t, {}); nota = r.error || (c > 1 ? "No se pudo cambiar" : ""); if (listo) listo(!nota) }) }
    function miles(n) { return Number(n).toLocaleString(Qt.locale("es_CO"), "f", 0) }
    Connections { target: sis; function onLinea(id, t) { if (id === "centro") { const r = app.json(t, null); if (r && r.cpu) app.d = r } } }
    // Solo mira mientras se ve: medir tambien gasta.
    onActiveChanged: ritmo.restart(); onVisibilityChanged: ritmo.restart(); Timer { id: ritmo; interval: 100; onTriggered: if (app.visibility === Window.Minimized || app.visibility === Window.Hidden) sis.para("centro"); else if (!app.mira) { app.mira = true; sis.sigue("centro", ["/usr/bin/python3", "-I", "/usr/lib/onda/notebook.py", "sigue"]) } } property bool mira: false
    onNotaChanged: borra.restart(); Timer { id: borra; interval: 6000; onTriggered: app.nota = "" }
    Component.onCompleted: { sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/notebook.py", "mira"], t => { const r = json(t, null); if (r && r.cpu) d = r }); ritmo.start() }
    pieLado: Component { Rectangle { height: 58; radius: 16; color: "#1fffffff"; visible: !!app.d; Letra { x: 14; y: 10; width: parent.width - 28; text: app.d ? app.d.modelo || "Tu PC" : ""; font.weight: Font.DemiBold } Letra { x: 14; y: 31; width: parent.width - 28; text: app.d ? app.d.cpu.nombre + (app.d.gpu ? ", " + app.d.gpu.nombre : "") : ""; font.pixelSize: 13; opacity: 0.9 } } }
}
