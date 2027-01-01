import QtQuick
import QtQuick.Layouts
// Todas las apps, con lo que pesan, y quitarlas sin salir de aqui.
Hoja { id: h
    property var l: []; property bool lista: false; property string segura: ""; property string dijo: ""
    function lee() { sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/instala.py", "programas"], t => { h.lista = true; try { h.l = JSON.parse(t).l } catch (e) { } }) }
    Component.onCompleted: lee()
    Motor { id: m; onListo: (q, bien) => { if (bien) { h.dijo = "Listo, ya no está"; h.l = h.l.filter(x => x.id !== q) } } }
    function peso(b) { return !b ? "" : b >= 1e9 ? (b / 1e9).toFixed(1).replace(".", ",") + " GB" : Math.max(1, Math.round(b / 1e6)) + " MB" }
    readonly property var ven: { const p = ventana.plano(bu.text.trim()); const v = h.l.filter(x => ventana.plano(x.dice).indexOf(p) >= 0); return orden.elegida === "pesa" ? v.slice().sort((a, b) => b.pesa - a.pesa) : v }
    arriba: [ Dicho { texto: m.error || h.dijo; bien: !m.error },
        RowLayout { Layout.fillWidth: true; spacing: 12; Campo { id: bu; Layout.fillWidth: true; implicitHeight: 42; pista: "Buscar una app" } Segmentos { id: orden; Layout.preferredWidth: 250; elegida: "nombre"; opciones: [{ id: "nombre", dice: "Por nombre" }, { id: "pesa", dice: "Por tamaño" }]; onToque: v => elegida = v } },
        Tarjeta { titulo: h.lista ? h.ven.length + (h.ven.length === 1 ? " app" : " apps") : "Buscando tus apps…"
            Repeater { model: h.ven
                ColumnLayout { id: f; required property var modelData; required property int index; Layout.fillWidth: true; spacing: 0; readonly property bool yendo: m.cual === modelData.id
                    Item { Layout.fillWidth: true; implicitHeight: 52
                        Rectangle { visible: f.index > 0; width: parent.width; height: 1; color: "#1cffffff" }
                        Image { id: ic; width: 34; height: 34; sourceSize: Qt.size(68, 68); source: "image://icono/" + f.modelData.icono; anchors.verticalCenter: parent.verticalCenter }
                        Column { anchors { left: ic.right; leftMargin: 14; right: bo.left; rightMargin: 12; verticalCenter: parent.verticalCenter } Letra { width: parent.width; text: f.modelData.dice } Letra { width: parent.width; font.pixelSize: 13; opacity: 0.9; text: h.segura === f.modelData.id ? "Se quita la app. Tus archivos quedan" : [f.modelData.tipo === "flatpak" ? "De la Tienda" : "", h.peso(f.modelData.pesa)].filter(x => x).join("  ·  ") } }
                        Boton { id: bo; anchors { right: parent.right; verticalCenter: parent.verticalCenter } enabled: !m.anda; fuerte: h.segura === f.modelData.id; dice: f.yendo ? "Quitando…" : h.segura === f.modelData.id ? "Sí, quitar" : "Quitar"
                            onToque: { h.dijo = ""; if (h.segura !== f.modelData.id) { h.segura = f.modelData.id; return } h.segura = ""; const ap = f.modelData.tipo === "apt"; m.corre(f.modelData.id, [ap ? "quita" : "quita-flatpak", f.modelData.id], ap) } } }
                    Avance { visible: f.yendo; paso: m.paso; va: m.va; baja: m.baja } } } } ]
}
