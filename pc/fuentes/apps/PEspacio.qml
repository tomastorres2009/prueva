import QtQuick
import QtQuick.Layouts
Hoja {
    id: h
    property real total: 0; property real libre: 0; property var pesos: ({}); property bool listo: false; property string segura: ""; property var discos: []
    readonly property var partes: [["sistema", "Onda y programas", "#8d8aa0"], ["apps", "Apps de la Tienda", "#36a9c9"], ["juegos", "Juegos", "#d02a78"], ["fotos", "Fotos", "#f0b13c"], ["videos", "Videos", "#8a63d8"], ["musica", "Música", "#ff7a5c"], ["documentos", "Documentos", "#4f93e6"], ["descargas", "Descargas", "#3fb488"], ["papelera", "Papelera", "#b9b4c4"]]
    function gb(b) { return b >= 1e12 ? (b / 1e12).toLocaleString(Qt.locale(), "f", 1) + " TB" : b >= 1e10 ? Math.round(b / 1e9) + " GB" : b >= 1e9 ? (b / 1e9).toLocaleString(Qt.locale(), "f", 1) + " GB" : b >= 1e6 ? Math.round(b / 1e6) + " MB" : b > 0 ? "Menos de 1 MB" : "Nada" }
    function mide() { listo = false; pesos = {}; sis.sigue("espacio", ["/usr/bin/python3", "-I", "/usr/lib/onda/espacio.py"]) }
    Component.onCompleted: { mide(); sis.corre("lsblk -J -b -o NAME,SIZE,FSUSED,FSSIZE,MOUNTPOINT,LABEL,RM,TYPE", t => { try { const l = []; const baja = x => { if (x.mountpoint && !/^\/(boot|$)|^\[|^\/run\/live|^\/home$/.test(x.mountpoint) && x.fssize) l.push(x); (x.children || []).forEach(baja) }; JSON.parse(t).blockdevices.forEach(baja); h.discos = l } catch (e) {} }) }
    Connections { target: sis; function onLinea(id, t) { if (id !== "espacio") return; let r; try { r = JSON.parse(t) } catch (e) { return } if (r.total) { h.total = r.total; h.libre = r.libre } else { const p = Object.assign({}, h.pesos); p[r.parte] = r.pesa; h.pesos = p; if (r.listo) h.listo = true } }
        function onTermino(id, c) { if (id === "vacia") h.mide() } }
    arriba: Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 132; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#40ffffff"
        Letra { x: 20; y: 16; text: "Este disco"; font.pixelSize: 18; font.weight: Font.DemiBold }
        Letra { anchors { right: parent.right; rightMargin: 20 } y: 18; font.pixelSize: 14; opacity: 0.9; text: h.total ? h.gb(h.libre) + " libres de " + h.gb(h.total) : "" }
        Rectangle { id: barra; x: 20; y: 52; width: parent.width - 40; height: 24; radius: 8; color: "#30ffffff"; clip: true
            Row { anchors.fill: parent; spacing: 1.5
                Repeater { model: h.partes; Rectangle { required property var modelData; height: 24; radius: 3; color: modelData[2]; width: h.total ? Math.max(0, (barra.width - 14) * (h.pesos[modelData[0]] || 0) / h.total) : 0; visible: width >= 1; Behavior on width { NumberAnimation { duration: 420; easing.type: Easing.OutCubic } } } } } }
        Flow { x: 20; y: 92; width: parent.width - 40; spacing: 16
            Repeater { model: h.partes.filter(p => (h.pesos[p[0]] || 0) > h.total * 0.003).slice(0, 7); Row { required property var modelData; spacing: 7; Rectangle { width: 11; height: 11; radius: 5.5; color: modelData[2]; anchors.verticalCenter: parent.verticalCenter } Letra { text: modelData[1]; font.pixelSize: 13 } } }
            Letra { visible: !h.listo; text: "Midiendo…"; font.pixelSize: 13; opacity: 0.94 } } }
    izquierda: Tarjeta { titulo: "En qué se va"
        Repeater { model: h.partes.filter(p => p[0] !== "papelera")
            Fila { id: q; required property var modelData; readonly property string carpeta: ({ fotos: "PICTURES", videos: "VIDEOS", musica: "MUSIC", documentos: "DOCUMENTS", descargas: "DOWNLOAD" })[modelData[0]] || ""
                dice: modelData[1]; flecha: carpeta !== "" || modelData[0] === "apps"; valor: h.pesos[modelData[0]] === undefined ? "…" : h.gb(h.pesos[modelData[0]])
                onToque: modelData[0] === "apps" ? sis.abre(["plasma-discover", "--mode", "installed"]) : sis.corre("xdg-open \"$(xdg-user-dir " + carpeta + ")\"") } } }
    derecha: [
        Tarjeta { titulo: "Hacer espacio"
            Fila { dice: "Papelera"; abajo: h.segura === "papelera" ? "Se borra para siempre" : ""; Letra { text: h.gb(h.pesos.papelera || 0); font.pixelSize: 14; opacity: 0.94; anchors.verticalCenter: parent.verticalCenter }
                Boton { dice: h.segura === "papelera" ? "Sí, vaciar" : "Vaciar"; fuerte: h.segura === "papelera"; enabled: (h.pesos.papelera || 0) > 0; onToque: { if (h.segura !== "papelera") h.segura = "papelera"; else { h.segura = ""; sis.sigue("vacia", ["gio", "trash", "--empty"]) } } } }
            Fila { id: li; property var r: null; property bool anda: false; function va(a) { anda = true; sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/limpia.py"].concat(a), t => { li.anda = false; try { li.r = Object.assign({}, li.r || {}, JSON.parse(t)) } catch (e) { } }) } Component.onCompleted: va(["mira"])
                dice: "Limpieza rápida"; abajo: !r ? "Mirando" : r.hecho ? "Listo, liberé " + h.gb(r.total) : r.total > 5e6 ? h.gb(r.total) + " que ya no sirven" : "Todo limpio"; Boton { dice: li.anda && li.r ? "Un momento" : "Limpiar"; enabled: !li.anda && !!li.r && !li.r.hecho && li.r.total > 5e6; onToque: li.va(["ahora"]) } }
            FilaSi { dice: "Limpiar cada mes"; abajo: "Solo cosas que se vuelven a crear, y la papelera de hace un mes"; puesto: !!li.r && li.r.cada === true; onCambia: v => li.va(["cada", v ? "si" : "no"]) }
            Fila { dice: "Quitar lo que no uses"; valor: "Limpieza"; flecha: true; onToque: sis.abre(["onda-bienvenida", "limpieza"]) }
            Fila { dice: "Quedarme solo con Onda"; valor: "Borrar Windows"; flecha: true; onToque: ventana.pagina = "solo" }
            Fila { dice: "Carpeta por carpeta, y repetidos"; flecha: true; onToque: sis.abre(["onda-archivos", "espacio"]) } },
        Tarjeta { visible: h.discos.length > 0; titulo: "Otros discos"
            Repeater { model: h.discos; Fila { required property var modelData; dice: modelData.label || modelData.name; abajo: h.gb(Number(modelData.fssize) - Number(modelData.fsused)) + " libres de " + h.gb(Number(modelData.fssize)); flecha: true; onToque: Qt.openUrlExternally("file://" + modelData.mountpoint) } } }
    ]
}
