import QtQuick
import QtQuick.Window
import QtQuick.Layouts
// Instalar un programa viendo todo: que es, cuanto pesa, cuanto falta, y «Abrir» al final.
// Llega como RUTA.deb, «flatpak:ID», «apt:PAQUETE:Nombre» o «steam». Steam contesta «si» o «no» por la salida, porque quien espera es su propio guion.
Window { id: v
    readonly property var ventana: v; readonly property bool quieto: Number(sis.lee("kdeglobals", "KDE", "AnimationDurationFactor", 1)) === 0
    readonly property color acento: { const p = String(sis.lee("kdeglobals", "Colors:Window", "DecorationFocus", "226,80,58")).split(","); return Qt.rgba(p[0] / 255, p[1] / 255, p[2] / 255, 1) }
    readonly property string que: paginaInicial.replace(/^deb:/, ""); readonly property string tipo: que === "steam" ? "steam" : que.startsWith("flatpak:") ? "flatpak" : que.startsWith("apt:") ? "apt" : "deb"
    readonly property string id: tipo === "flatpak" ? que.slice(8) : tipo === "apt" ? que.split(":")[1] : ""
    readonly property string ruta: tipo !== "deb" ? "" : que.startsWith("file:") ? decodeURIComponent(que.replace(/^file:\/\//, "")) : que
    property var f: null; property string estado: tipo === "deb" ? "mira" : "listo"      // mira, listo, anda, fin, mal
    property string error: ""; property string abre: ""; property bool contesto: false
    readonly property string nombre: tipo === "steam" ? "Steam" : f ? f.dice : tipo === "apt" ? que.split(":")[2] || id : id.split(".").pop() || "Programa"
    function peso(b) { return b >= 1e9 ? (b / 1e9).toFixed(1).replace(".", ",") + " GB" : Math.max(1, Math.round(b / 1e6)) + " MB" }
    function di(t) { if (!contesto) { contesto = true; sis.responde(t) } }
    title: "Instalar " + nombre; visible: true; color: "transparent"; flags: Qt.Window | Qt.FramelessWindowHint; width: 560; height: c.implicitHeight + 56; minimumWidth: width; maximumWidth: width
    onClosing: e => { if (estado === "anda" && tipo !== "steam") { e.accepted = false; v.showMinimized(); return } if (tipo === "steam") di("no") }
    Component.onCompleted: if (tipo === "deb") sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/instala.py", "mira", "deb", ruta], t => { let r = {}; try { r = JSON.parse(t.split("\n").pop()) } catch (e) { r = { error: "No pude leer ese archivo" } } if (r.error) { v.error = r.error; v.estado = "mal" } else { v.f = r; v.estado = "listo" } })
        else if (tipo === "flatpak") sis.corre("flatpak remote-info --cached flathub '" + id.replace(/[^\w.-]/g, "") + "' 2>/dev/null | head -12", t => { const g = k => (t.match(new RegExp("^\\s*" + k + ":\\s*(.+)$", "m")) || ["", ""])[1]; const cab = (t.split("\n").find(l => / - /.test(l)) || "").split(" - "); v.f = { dice: cab[0].trim() || v.id.split(".").pop(), sub: cab.slice(1).join(" - ").trim(), version: g("Version"), de: "Flathub", baja: g("Download"), ocupa: g("Installed"), icono: v.id, pesa: 0, quita: [], ademas: 0, no: "", tiene: "" } })
    Motor { id: m; onListo: (q, bien) => { if (bien) { v.abre = m.abre; v.estado = "fin" } else { v.error = m.error; v.estado = "mal" } } }
    function instala() { estado = "anda"; error = ""
        if (tipo === "steam") { di("si"); baja.start(); return }
        if (tipo === "flatpak") m.corre("uno", ["flatpak", id], false); else if (tipo === "apt") m.corre("uno", ["apt", id], true); else m.corre("uno", ["deb", ruta, f.suma], true) }
    function abrela() { sis.abre(["gtk-launch", abre.replace(/\.desktop$/, "")]); v.close() }
    // Steam baja lo suyo con su propio programa: aqui se lee su diario para decir cuanto falta.
    property string sp: "Descargando Steam"; property real sv: -1; property string sb: ""
    Timer { id: baja; interval: 900; repeat: true; onTriggered: sis.corre("L=$HOME/.steam/debian-installation/logs/bootstrap_log.txt; T=$(ls -S $HOME/.steam/debian-installation/deb-installer/steam_*.tar.gz* 2>/dev/null | head -1); echo \"t $(stat -c %s \"$T\" 2>/dev/null)\"; [ -f \"$L\" ] && echo \"l $(tail -n 3 \"$L\" | tr '\\n' ' ')\"; pgrep -f steamwebhelper >/dev/null && echo w; true", t => {
        if (/^w$/m.test(t)) { baja.stop(); v.sv = 1; v.estado = "fin"; cierra.start(); return }
        const x = t.match(/Downloading update \(([\d,.]+) of ([\d,.]+) KB\)/gi), u = x ? x.pop().match(/([\d,.]+) of ([\d,.]+)/) : null
        if (u) { const a = Number(u[1].replace(/\D/g, "")), b = Number(u[2].replace(/\D/g, "")); v.sp = "Descargando lo que falta"; v.sv = b ? a / b : -1; v.sb = v.peso(a * 1000) + " de " + v.peso(b * 1000) } else if (/Extracting|Installing/i.test(t)) { v.sp = "Instalando"; v.sv = -1; v.sb = "" } }) }
    Timer { id: cierra; interval: 4000; onTriggered: v.close() }
    Rectangle { id: marco; anchors.fill: parent; radius: 24; color: "#f52a1634"; border.width: 1; border.color: "#73ffffff"
        ParallelAnimation { running: true; NumberAnimation { target: marco; property: "opacity"; from: 0; to: 1; duration: 160 } NumberAnimation { target: marco; property: "scale"; from: 0.95; to: 1; duration: 260; easing.type: Easing.OutCubic } }
        DragHandler { target: null; onActiveChanged: if (active) v.startSystemMove() }
        ColumnLayout { id: c; x: 28; y: 26; width: parent.width - 56; spacing: 12
            RowLayout { Layout.fillWidth: true; spacing: 18
                Image { Layout.preferredWidth: 72; Layout.preferredHeight: 72; sourceSize: Qt.size(144, 144); source: "image://icono/" + (v.tipo === "steam" ? "steam" : v.f && v.f.icono && v.f.icono[0] !== "/" ? v.f.icono : "package-x-generic") }
                ColumnLayout { Layout.fillWidth: true; spacing: 2
                    Letra { Layout.fillWidth: true; text: v.estado === "mira" ? "Revisando el archivo…" : v.estado === "fin" ? v.nombre + " ya está" : v.nombre; font.pixelSize: 24; font.weight: Font.DemiBold }
                    Letra { Layout.fillWidth: true; wrapMode: Text.Wrap; maximumLineCount: 2; font.pixelSize: 14; opacity: 0.94; text: v.tipo === "steam" ? "La tienda de juegos de Valve" : v.f ? v.f.sub : v.tipo === "deb" ? v.ruta.split("/").pop() : "" } } }
            Tarjeta { visible: v.estado === "listo" && (!!v.f || v.tipo === "steam"); Layout.fillWidth: true
                Fila { linea: false; dice: "De"; valor: v.tipo === "steam" ? "Valve" : v.f ? v.f.de || "Sin nombre" : "" }
                Fila { visible: !!v.f && v.f.version !== ""; dice: v.f && v.f.tiene ? "Tienes la " + v.f.tiene.split("-")[0] : "Versión"; valor: v.f ? v.f.version.split("-")[0] : "" }
                Fila { dice: v.tipo === "flatpak" ? "Descarga" : "Ocupa"; valor: v.tipo === "steam" ? "Cerca de 1 GB, sin contar los juegos" : !v.f ? "" : v.tipo === "flatpak" ? v.f.baja || "Según lo que ya tengas" : v.peso(v.f.pesa || v.f.archivo) }
                Fila { visible: !!v.f && v.f.ademas > 0; dice: "También pone"; valor: v.f ? v.f.ademas + (v.f.ademas === 1 ? " pieza que necesita" : " piezas que necesita") : "" } }
            Letra { Layout.fillWidth: true; visible: v.estado === "listo" && text !== ""; wrapMode: Text.Wrap; font.pixelSize: 14; color: v.f && v.f.no ? "#ffb4a8" : "#ffffff"; text: v.f && v.f.no ? v.f.no : v.f && v.f.quita.length ? "Quitaría otros programas, así que no lo voy a instalar: " + v.f.quita.slice(0, 4).join(", ") : v.tipo === "deb" && v.f ? "Instálalo solo si lo bajaste de la página de quien lo hace: un programa así puede tocar toda la PC." : v.tipo === "steam" ? "Se descarga ahora desde Valve. Solo pasa la primera vez." : "" }
            Avance { visible: v.estado === "anda"; paso: v.tipo === "steam" ? v.sp : m.paso; va: v.tipo === "steam" ? v.sv : m.va; baja: v.tipo === "steam" ? v.sb : m.baja }
            Letra { visible: v.estado === "anda"; Layout.fillWidth: true; font.pixelSize: 13; opacity: 0.9; text: "Puedes minimizar esta ventana y seguir en lo tuyo" }
            Letra { visible: v.estado === "mal"; Layout.fillWidth: true; wrapMode: Text.Wrap; text: v.error; color: "#ffb4a8" }
            Letra { visible: v.estado === "fin"; Layout.fillWidth: true; wrapMode: Text.Wrap; font.pixelSize: 15; opacity: 0.94; text: v.tipo === "steam" ? "Se está abriendo. Entra con tu cuenta" : "Está en el menú de inicio, con tus demás apps" }
            RowLayout { Layout.fillWidth: true; Layout.topMargin: 4; spacing: 10; Item { Layout.fillWidth: true }
                Boton { visible: v.estado === "anda"; dice: "Minimizar"; onToque: v.showMinimized() }
                Boton { visible: v.estado !== "anda"; dice: v.estado === "listo" ? "Ahora no" : "Cerrar"; onToque: v.close() }
                Boton { visible: v.estado === "listo" && !(v.f && (v.f.no || v.f.quita.length)); enabled: v.tipo !== "flatpak" || !!v.f; fuerte: true; dice: v.f && v.f.tiene ? "Poner esta versión" : "Instalar"; onToque: v.instala() }
                Boton { visible: v.estado === "mal" && (!!v.f || v.tipo === "steam"); fuerte: true; dice: "Intentar otra vez"; onToque: v.instala() }
                Boton { visible: v.estado === "fin" && v.abre !== ""; fuerte: true; dice: "Abrir"; onToque: v.abrela() } } } }
    Shortcut { sequence: "Escape"; enabled: v.estado !== "anda"; onActivated: v.close() }
}
