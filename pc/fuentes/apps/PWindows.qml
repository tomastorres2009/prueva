import QtQuick
import QtQuick.Layouts
Hoja { id: h
    property var discos: null; property var pers: []; property string quien: ""; property var l: []; property var va: null; property string error: ""; property string nota: ""; property string anda: ""; property var sin: ({}); property string nodo: ""; property bool pideClave: false; property var ids: []
    readonly property var py: ["/usr/bin/python3", "-I", "/usr/lib/onda/windows.py"]
    function json(t) { try { return JSON.parse(t.trim().split("\n").pop()) } catch (e) { return { error: "Esa parte de Onda no contestó" } } }
    // Se llama desde aqui y no desde windows.py: asi el sistema recuerda el permiso y la clave de Onda se pide una sola vez
    readonly property var raiz: ["pkexec", "/usr/lib/onda/windows_raiz.py"]
    function dijo(t, c) { return !t.trim() && (c === 126 || c === 127) ? { error: "Hace falta tu clave de Onda para abrir ese disco" } : json(t) }
    function gb(b) { return b >= 1e9 ? (b / 1e9).toFixed(1).replace(".", ",") + " GB" : Math.max(1, Math.round(b / 1e6)) + " MB" }
    Component.onCompleted: sis.ejecuta(py.concat(["discos"]), t => { const r = json(t); discos = r.l || [] })
    function abre(d) { error = ""; nodo = d.nodo; ids = []; if (d.cerrado) { pideClave = true; anda = "Mirando BitLocker"; sis.ejecuta(raiz.concat(["mira", d.nodo]), (t, c) => { anda = ""; const r = dijo(t, c); ids = r.ids || []; if (r.error) error = r.error; ck.enfoca() }); return } pideClave = false; anda = "Abriendo Windows, solo para leer"; if (d.ruta) abrio(d); else sis.ejecuta(raiz.concat(["abre", d.nodo]), (t, c) => abrio(dijo(t, c))) }
    // Mientras se escribe: cuantos numeros van y, si un grupo no puede ser, cual (cada uno es multiplo de 11)
    function comoVa(t) { const d = t.replace(/\D/g, ""); if (!t || /[^\d\s\u2010-\u2015.,_-]/.test(t)) return ""; for (let i = 0; i + 6 <= d.length && i < 48; i += 6) if (Number(d.slice(i, i + 6)) % 11) return "Revisa el grupo " + (i / 6 + 1) + ": " + d.slice(i, i + 6); return d.length < 48 ? "Van " + d.length + " de 48 números" : d.length > 48 ? "Sobran números: son 48" : "Está completa" }
    function abrio(r) { if (r.error) { anda = ""; error = r.error; return } pideClave = false; anda = "Buscando tus carpetas"; sis.ejecuta(py.concat(["personas", r.ruta]), t => { anda = ""; const q = json(t); if (q.error) { error = q.error; return } pers = q.personas; mira(q.personas[0].carpeta) }) }
    function mira(c) { quien = c; l = []; anda = "Midiendo lo que tienes"; sis.ejecuta(py.concat(["mira", c]), t => { anda = ""; const r = json(t); if (r.error) error = r.error; else l = r.l }) }
    readonly property var elegidas: l.filter(x => !sin[x.id]); readonly property real total: elegidas.reduce((a, x) => a + x.pesa, 0)
    Connections { target: sis
        function onLinea(id, t) { if (id === "wabre") { if (t[0] !== "{") return; const r = h.json(t); if (!r.error) ck.text = ""; h.abrio(r); return } if (id !== "wtrae" || t[0] !== "{") return; const r = JSON.parse(t); if (r.error) h.error = r.error; else if (r.fin) h.nota = "Listo. Ya está en tus carpetas" + (r.nota ? ". " + r.nota : "") + (r.ojo ? ". " + r.ojo : ""); else h.va = r }
        function onTermino(id, c) { if (id === "wtrae") h.va = null; if (id === "wabre" && h.anda === "Abriendo BitLocker") { h.anda = ""; h.error = c === 126 || c === 127 ? "Hace falta tu clave de Onda para abrir ese disco" : "No pude abrirlo. Vuelve a probar" } } }
    arriba: Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 108; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#40ffffff"
        Loseta { id: lo; x: 20; lado: 56; glifo: "bajar"; tono: "#2370a0"; anchors.verticalCenter: parent.verticalCenter }
        Column { anchors { left: lo.right; leftMargin: 18; right: bo.left; rightMargin: 14; verticalCenter: parent.verticalCenter } spacing: 5
            Letra { width: parent.width; font.pixelSize: 20; font.weight: Font.DemiBold; text: h.va ? "Trayendo " + h.va.paso.toLowerCase() : h.anda || (h.nota ? "Terminó" : h.discos && !h.discos.length ? "No veo Windows en esta PC" : "Trae lo tuyo de Windows") }
            Letra { visible: !h.va; width: parent.width; font.pixelSize: 14; opacity: 0.92; wrapMode: Text.WordWrap; maximumLineCount: 3; color: h.error && !h.pideClave ? "#ffd0c8" : "#ffffff"; text: !h.pideClave && h.error || h.nota || "Se copia a tus carpetas de aquí. En Windows no se cambia nada." }
            Rectangle { visible: !!h.va; width: parent.width; height: 6; radius: 3; color: "#38ffffff"; Rectangle { height: 6; radius: 3; color: ventana.acento; width: parent.width * (h.va ? h.va.va : 0); Behavior on width { NumberAnimation { duration: 300 } } } } }
        Boton { id: bo; visible: h.l.length > 0; anchors { right: parent.right; rightMargin: 20; verticalCenter: parent.verticalCenter } fuerte: !h.va; enabled: !!h.va || h.elegidas.length > 0; dice: h.va ? "Parar" : "Traer " + h.gb(h.total); onToque: { if (h.va) { sis.para("wtrae"); return } h.error = h.nota = ""; h.va = { paso: "Preparando", va: 0 }; sis.sigue("wtrae", h.py.concat(["trae", h.quien, h.elegidas.map(x => x.id).join(",")])) } } }
    izquierda: [
        Tarjeta { visible: h.pers.length === 0 && !!h.discos && h.discos.length > 0; titulo: "¿Dónde está Windows?"
            Repeater { model: h.discos || []; Fila { required property var modelData; required property int index; linea: index > 0; dice: modelData.nombre; abajo: h.gb(modelData.pesa) + (modelData.cerrado ? ", protegido con BitLocker" : ""); flecha: true; onToque: h.abre(modelData) } }
            ColumnLayout { visible: h.pideClave; Layout.fillWidth: true; Layout.topMargin: 8; Layout.bottomMargin: 12; spacing: 8
                Letra { Layout.fillWidth: true; wrapMode: Text.WordWrap; font.pixelSize: 14; Accessible.role: Accessible.StaticText; Accessible.name: text; text: "Escribe la clave de recuperación: 48 números, con guiones o sin ellos." + (h.ids.length ? " Si en tu cuenta hay varias, es la del identificador " + h.ids.join(" o ") + "." : "") }
                Campo { id: ck; Layout.fillWidth: true; pista: "Clave de recuperación de BitLocker"; onAcepta: ab.va() }
                Letra { Layout.fillWidth: true; visible: text !== ""; wrapMode: Text.WordWrap; font.pixelSize: 14; text: h.error || h.comoVa(ck.text); color: h.error || text[0] === "R" || text[0] === "S" ? "#ffd0c8" : "#ffffff"; Accessible.role: Accessible.StaticText; Accessible.name: text }
                RowLayout { spacing: 8
                    Boton { id: ab; dice: "Abrir"; fuerte: true; enabled: ck.text.trim() !== "" && !h.anda; onToque: va()
                        function va() { if (!enabled) return; h.error = ""; h.anda = "Abriendo BitLocker"; sis.entrega("wabre", h.raiz.concat(["abre", h.nodo]), ck.text.trim() + "\n") } }
                    Boton { dice: "Ver mis claves en Microsoft"; onToque: Qt.openUrlExternally("https://account.microsoft.com/devices/recoverykey") } } } },
        Tarjeta { visible: h.l.length > 0; titulo: "Qué traer"
            Repeater { model: h.l; FilaSi { required property var modelData; required property int index; linea: index > 0; dice: modelData.dice; abajo: modelData.n + (modelData.n === 1 ? " cosa" : " cosas") + (modelData.pesa ? ", " + h.gb(modelData.pesa) : ""); enabled: !h.va; puesto: !h.sin[modelData.id]; onCambia: v => { const n = Object.assign({}, h.sin); n[modelData.id] = !v; h.sin = n } } } } ]
    derecha: [
        Tarjeta { visible: h.pers.length > 1; titulo: "De quién"; Repeater { model: h.pers; Fila { required property var modelData; required property int index; linea: index > 0; dice: modelData.nombre; flecha: true; valor: h.quien === modelData.carpeta ? "Elegida" : ""; onToque: h.mira(modelData.carpeta) } } },
        Tarjeta { titulo: "Las claves del navegador"
            Letra { Layout.fillWidth: true; Layout.bottomMargin: 8; wrapMode: Text.WordWrap; font.pixelSize: 14; text: "Windows las cifra y no se pueden leer desde aquí. Si entras a Chrome con tu cuenta de Google, llegan solas. O en Chrome de Windows expórtalas a un archivo CSV y ábrelo en Claves." }
            Fila { dice: "Abrir Claves"; flecha: true; onToque: sis.abre(["onda-claves"]) } } ]
}
