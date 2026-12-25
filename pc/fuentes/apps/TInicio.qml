import QtQuick
import QtQuick.Layouts
import QtQuick.Shapes
Item { id: h
    property string ver: "apps"; property string elegida: ""; property string segura: ""; property string nota: ""; property string orden: "cpu"
    readonly property var l: { const x = app.d ? app.d.l.filter(p => ver === "apps" ? p.app : ver === "fondo" ? p.mio && !p.app : !p.mio) : [], q = app.plano(b.text); const y = q ? app.d.l.filter(p => app.plano(p.nombre).indexOf(q) >= 0) : x; return orden === "nombre" ? y.sort((a, c) => a.nombre.localeCompare(c.nombre)) : orden === "mem" ? y.sort((a, c) => c.mem - a.mem) : y }
    readonly property var e: app.d ? app.d.l.find(p => p.id === elegida) || null : null
    function cierra(fuerte) { if (!e) return; const n = e.nombre; sis.corre("/usr/bin/python3 -I /usr/lib/onda/tareas.py " + (fuerte ? "mata " : "cierra ") + e.pid + " " + e.inicio, t => { let r = {}; try { r = JSON.parse(t) } catch (x) { } nota = r.error || (fuerte ? "Corté " + n : "Le pedí a " + n + " que se cierre"); quita.restart() }) }
    Timer { id: quita; interval: 4500; onTriggered: h.nota = "" }
    component Curva: Rectangle { id: c; property string dice; property string valor; property var puntos: []; property color tono; property real tope: 1; Layout.fillWidth: true; Layout.preferredHeight: 128; radius: 20; color: "#1affffff"; border.width: 1; border.color: "#38ffffff"
        Letra { x: 16; y: 13; text: c.dice; font.pixelSize: 15; font.weight: Font.DemiBold } Letra { anchors { right: parent.right; rightMargin: 16 } y: 14; text: c.valor; font.pixelSize: 14 }
        Item { id: z; x: 14; y: 46; width: parent.width - 28; height: parent.height - 60
            readonly property var p: { const n = c.puntos.length, v = []; for (let i = 0; i < n; i++) v.push(Qt.point(width * (40 - n + i) / 39, height - 2 - (height - 4) * Math.min(1, c.puntos[i] / Math.max(1e-9, c.tope)))); return v }
            Shape { anchors.fill: parent; visible: z.p.length > 1; preferredRendererType: Shape.CurveRenderer
                ShapePath { strokeWidth: -1; fillColor: Qt.alpha(c.tono, 0.3); PathPolyline { path: z.p.length > 1 ? [Qt.point(z.p[0].x, z.height)].concat(z.p, [Qt.point(z.width, z.height), Qt.point(z.p[0].x, z.height)]) : [] } }
                ShapePath { strokeColor: c.tono; strokeWidth: 2.5; fillColor: "transparent"; joinStyle: ShapePath.RoundJoin; PathPolyline { path: z.p } } } } }
    ColumnLayout { anchors { fill: parent; bottomMargin: 18 } spacing: 12
        RowLayout { Layout.fillWidth: true; spacing: 12
            Curva { dice: "Procesador"; tono: "#ffd166"; puntos: app.hist.cpu; valor: app.d ? app.d.cpu + " %" : "" }
            Curva { dice: "Memoria"; tono: "#7cc4ff"; puntos: app.hist.mem; valor: app.d ? app.mide(app.d.mem) + " de " + Math.round(app.d.memt / 1073741824) + " GB" : "" }
            Curva { visible: !!app.d && app.d.gpu !== null; dice: "Gráfica"; tono: "#ff9a6b"; puntos: app.hist.gpu; valor: app.d ? app.d.gpu + " %" : "" }
            Curva { visible: h.width > 640; dice: "Red"; tono: "#7fe0a0"; puntos: app.hist.red; tope: Math.max(200000, ...app.hist.red); valor: app.d ? app.va(app.d.baja + app.d.sube) : "" } }
        RowLayout { Layout.fillWidth: true; spacing: 8
            Repeater { model: [["apps", "Apps"], ["fondo", "Segundo plano"], ["sistema", "Sistema"]]; Boton { required property var modelData; dice: modelData[1]; fuerte: h.ver === modelData[0] && !b.text; onToque: { b.text = ""; h.ver = modelData[0]; h.elegida = "" } } }
            Boton { dice: "Al encender"; onToque: sis.abre(["onda-ajustes", "apps"]) }
            Campo { id: b; Layout.fillWidth: true; Layout.maximumWidth: 260; implicitHeight: 34; pista: "Buscar" } Item { Layout.fillWidth: true; Layout.minimumWidth: 0 }
            Letra { visible: !!h.e && h.e.vital; text: "El sistema lo necesita"; font.pixelSize: 13; opacity: 0.9 }
            Boton { visible: h.segura === h.elegida && h.elegida !== ""; dice: "Cortar ya"; enabled: !!h.e && !h.e.vital; onToque: h.cierra(true) }
            Boton { dice: "Cerrar app"; fuerte: true; enabled: !!h.e && !h.e.vital; onToque: { h.cierra(false); terco.quien = h.elegida; terco.restart() } } }
        // Si no hizo caso en unos segundos, se ofrece cortarlo.
        Timer { id: terco; property string quien; interval: 3500; onTriggered: if (app.d && app.d.l.some(p => p.id === quien)) { h.segura = quien; h.nota = "Sigue abierto. Puedes cortarlo, pero pierdes lo que no guardaste"; quita.restart() } }
        Rectangle { Layout.fillWidth: true; Layout.fillHeight: true; radius: 20; color: "#1affffff"; border.width: 1; border.color: "#38ffffff"
            component Cab: Letra { property string por; font.pixelSize: 13; opacity: h.orden === por ? 1 : 0.8; font.weight: h.orden === por ? Font.DemiBold : Font.Medium; MouseArea { anchors.fill: parent; anchors.margins: -8; cursorShape: Qt.PointingHandCursor; onClicked: h.orden = parent.por } }
            Cab { x: 18; y: 13; text: "Nombre"; por: "nombre" } Cab { x: parent.width - 230 - width; y: 13; text: "Procesador"; por: "cpu" } Cab { x: parent.width - 110 - width; y: 13; text: "Memoria"; por: "mem" } Letra { x: parent.width - 20 - width; y: 13; text: "Partes"; font.pixelSize: 13; opacity: 0.94 }
            ListView { id: li; anchors { fill: parent; topMargin: 40; margins: 8 } clip: true; model: h.l.length; boundsBehavior: Flickable.StopAtBounds
                delegate: Rectangle { id: f; required property int index; readonly property var p: h.l[index] || ({}); readonly property bool es: p.id === h.elegida; width: li.width; height: 46; radius: 13; color: es ? "#4dffffff" : z.containsMouse ? "#1fffffff" : "transparent"
                    activeFocusOnTab: true; Keys.onReturnPressed: h.elegida = p.id; border.width: activeFocus ? 2 : 0; border.color: "#c0ffffff"; Accessible.role: Accessible.ListItem; Accessible.name: (p.nombre || "") + ", procesador " + p.cpu + " por ciento"
                    Image { x: 10; width: 30; height: 30; anchors.verticalCenter: parent.verticalCenter; sourceSize: Qt.size(60, 60); source: "image://icono/" + (f.p.icono && f.p.icono[0] !== "/" ? f.p.icono : "application-x-executable") }
                    Letra { x: 52; width: parent.width - 52 - 330; anchors.verticalCenter: parent.verticalCenter; text: f.p.nombre || "" }
                    Letra { x: parent.width - 222 - width; anchors.verticalCenter: parent.verticalCenter; text: Number(f.p.cpu || 0).toLocaleString(Qt.locale(), "f", f.p.cpu >= 10 ? 0 : 1) + " %"; font.weight: f.p.cpu > 25 ? Font.DemiBold : Font.Medium; color: f.p.cpu > 50 ? "#ffb09a" : "#fdf0ea" } Letra { x: parent.width - 102 - width; anchors.verticalCenter: parent.verticalCenter; text: app.mide(f.p.mem || 0) } Letra { x: parent.width - 12 - width; anchors.verticalCenter: parent.verticalCenter; text: f.p.n || ""; opacity: 0.94 }
                    MouseArea { id: z; anchors.fill: parent; hoverEnabled: true; onClicked: { h.elegida = f.p.id; f.forceActiveFocus() } } } }
            Letra { visible: !!app.d && !h.l.length; anchors.centerIn: parent; text: b.text ? "No encontré nada con eso" : "No hay apps abiertas" }
            Rectangle { visible: opacity > 0; opacity: h.nota ? 1 : 0; Behavior on opacity { NumberAnimation { duration: 150 } } anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: 14 } width: nt.implicitWidth + 36; height: 40; radius: 20; color: "#f02a1634"; border.width: 1; border.color: "#66ffffff"; Letra { id: nt; anchors.centerIn: parent; text: h.nota; font.pixelSize: 14 } } } }
}
