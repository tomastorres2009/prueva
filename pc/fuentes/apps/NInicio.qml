import QtQuick
import QtQuick.Layouts
import QtQuick.Shapes
Item { id: h
    readonly property var ult: app.gasto.ultima || ({})
    readonly property var zona: app.red.zona
    function num(v) { return v === undefined || v === null ? "–" : v < 10 ? Number(v).toFixed(1).replace(".", ",") : String(Math.round(v)) }
    property bool cambia: false
    function edita() { cambia = !cambia; if (cambia) { cn.text = zona.nombre; ck.text = zona.clave; cn.enfoca() } }
    function guarda() { sis.sigue("llama", app.motor.concat(["llama", cn.text.trim(), ck.text.trim()])); cambia = false }
    component Dato: Column { id: da; property string rotulo; property var valor; property string unidad; property bool vivo: false; spacing: 0
        Letra { text: da.rotulo; font.pixelSize: 14; opacity: 0.88 }
        Row { spacing: 5; Letra { id: nu; text: h.num(da.valor); font.pixelSize: 44; font.weight: Font.Bold; opacity: da.vivo ? 1 : 0.95 } Letra { anchors.baseline: nu.baseline; text: da.unidad; font.pixelSize: 17 } } }
    RowLayout { anchors.fill: parent; anchors.bottomMargin: 22; spacing: 18
        ColumnLayout { Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 58; spacing: 14
            Item { Layout.fillWidth: true; implicitHeight: 80
                Row { spacing: 34; anchors.verticalCenter: parent.verticalCenter
                    Dato { rotulo: "Bajada"; unidad: "Mbps"; vivo: app.midiendo; valor: app.midiendo || app.medida.listo ? app.medida.bajada : h.ult.bajada }
                    Dato { rotulo: "Subida"; unidad: "Mbps"; vivo: app.midiendo; valor: app.midiendo || app.medida.listo ? app.medida.subida : h.ult.subida }
                    Dato { rotulo: "Respuesta"; unidad: "ms"; valor: app.midiendo || app.medida.listo ? app.medida.respuesta : h.ult.respuesta } }
                Boton { anchors { right: parent.right; verticalCenter: parent.verticalCenter } dice: app.midiendo ? "Midiendo…" : "Medir"; fuerte: true; enabled: !app.midiendo && app.red.interfaz !== ""; onToque: app.mide() } }
            Rectangle { Layout.fillWidth: true; Layout.fillHeight: true; Layout.minimumHeight: 120; radius: 20; color: "#1affffff"; border.width: 1; border.color: "#38ffffff"
                readonly property real tope: Math.max(1, ...app.baja, ...app.sube) * 1.15
                id: gra
                Letra { x: 17; y: 13; text: "Ahora mismo"; font.pixelSize: 16; font.weight: Font.DemiBold }
                Row { anchors { right: parent.right; rightMargin: 17; top: parent.top; topMargin: 13 } spacing: 16
                    Repeater { model: [["Baja", "#7cc4ff", app.baja], ["Sube", "#ffb07a", app.sube]]
                        Row { required property var modelData; spacing: 6; Rectangle { width: 10; height: 10; radius: 5; color: modelData[1]; anchors.verticalCenter: parent.verticalCenter } Letra { font.pixelSize: 14; text: modelData[0] + " " + h.num(modelData[2].length ? modelData[2][modelData[2].length - 1] : 0) + " Mbps" } } } }
                Item { id: cv; anchors { fill: parent; leftMargin: 16; rightMargin: 16; topMargin: 50; bottomMargin: 16 } clip: true
                    function puntos(v, cierra) { const p = v.map((x, i) => Qt.point(width - (v.length - 1 - i) * width / 59, height - 2 - x / gra.tope * (height - 4))); return p.length < 2 ? [] : cierra ? [Qt.point(p[0].x, height)].concat(p, [Qt.point(width, height)]) : p }
                    Repeater { model: 4; Rectangle { required property int index; y: index * (cv.height - 1) / 3; width: cv.width; height: 1; color: "#1cffffff" } }
                    Repeater { model: [["#7cc4ff", "#457cc4ff", 0], ["#ffb07a", "#45ffb07a", 1]]
                        Shape { id: sh; required property var modelData; readonly property var v: modelData[2] ? app.sube : app.baja; anchors.fill: parent; preferredRendererType: Shape.CurveRenderer
                            ShapePath { strokeWidth: -1; fillColor: sh.modelData[1]; PathPolyline { path: cv.puntos(sh.v, true) } }
                            ShapePath { strokeWidth: 2.5; strokeColor: sh.modelData[0]; fillColor: "transparent"; joinStyle: ShapePath.RoundJoin; capStyle: ShapePath.RoundCap; PathPolyline { path: cv.puntos(sh.v, false) } } } } } }
            Tarjeta { titulo: ""
                Fila { linea: false; dice: "Gastado este mes"; valor: app.gasto.mes === null ? "Empieza a contar hoy" : app.tam(app.gasto.mes) }
                Rectangle { visible: app.gasto.tope > 0 && app.gasto.mes !== null; Layout.fillWidth: true; implicitHeight: 6; radius: 3; color: "#33ffffff"; Layout.bottomMargin: 10; readonly property real parte: Math.min(1, app.gasto.mes / (app.gasto.tope * 1e9)); Rectangle { width: parent.width * parent.parte; height: 6; radius: 3; color: parent.parte > 0.85 ? "#ff8a66" : "#ffffff" } }
                FilaMenu { dice: "Avisarme al llegar a"; elegida: String(app.gasto.tope); opciones: [{ id: "0", dice: "No avisar" }, { id: "20", dice: "20 GB" }, { id: "50", dice: "50 GB" }, { id: "100", dice: "100 GB" }, { id: "200", dice: "200 GB" }, { id: "500", dice: "500 GB" }]
                    onElige: v => { app.gasto = Object.assign({}, app.gasto, { tope: Number(v) }); sis.sigue("tope", app.motor.concat(["tope", v])) } } } }
        Flickable { id: der; Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 42; contentHeight: cd.implicitHeight; clip: true; boundsBehavior: Flickable.StopAtBounds
          ColumnLayout { id: cd; width: der.width; spacing: 14
            Tarjeta { titulo: "Zona wifi"
                Letra { visible: !h.zona.puede; Layout.fillWidth: true; Layout.bottomMargin: 10; wrapMode: Text.Wrap; font.pixelSize: 14; font.weight: Font.Normal; opacity: 0.88; text: "Reparte tu internet a otros equipos. Esta PC no tiene wifi para hacerlo." }
                FilaSi { visible: h.zona.puede; dice: "Encendida"; abajo: app.cambiando ? "Un momento…" : h.zona.puesta ? (h.zona.equipos === 1 ? "1 equipo conectado" : h.zona.equipos + " equipos conectados") : "Tu PC reparte internet a otros equipos"; puesto: h.zona.puesta; onCambia: v => app.zona(v) }
                Fila { visible: h.zona.puede && h.zona.nombre !== ""; dice: "Nombre"; valor: h.zona.nombre; flecha: true; onToque: h.edita() }
                Fila { visible: h.zona.puede && h.zona.clave !== ""; dice: "Clave"; valor: h.cambia ? h.zona.clave : "●●●●●●●●"; flecha: true; onToque: h.edita() }
                ColumnLayout { visible: h.cambia; Layout.fillWidth: true; Layout.bottomMargin: 10; spacing: 8
                    Campo { id: cn; Layout.fillWidth: true; pista: "Nombre de tu zona wifi"; onAcepta: ck.enfoca() }
                    Campo { id: ck; Layout.fillWidth: true; pista: "Clave, mínimo 8 letras o números"; onAcepta: h.guarda() }
                    RowLayout { spacing: 8; Letra { Layout.fillWidth: true; font.pixelSize: 13; opacity: 0.88; text: h.zona.puesta ? "Vale al volver a prenderla" : "" } Boton { dice: "Cancelar"; onToque: h.cambia = false } Boton { dice: "Guardar"; fuerte: true; enabled: cn.text.trim() !== "" && /^[\x20-\x7e]{8,63}$/.test(ck.text.trim()); onToque: h.guarda() } } }
                Fila { visible: h.zona.puesta; dice: "Conectar con código QR"; Boton { dice: "Mostrar"; onToque: sis.sigue("qr", app.motor.concat(["qr", "zona"])) } } }
            Tarjeta { titulo: app.red.wifi ? "Tu wifi" : "Tu conexión"
                Fila { visible: !!app.red.wifi; dice: "Señal"; valor: !app.red.wifi ? "" : (app.red.wifi.senal >= 70 ? "Fuerte, " : app.red.wifi.senal >= 40 ? "Regular, " : "Débil, ") + app.red.wifi.senal + " %" }
                Fila { dice: "Red"; valor: app.red.wifi ? app.red.wifi.nombre : app.red.cable ? "Por cable" : "Sin conexión" }
                Fila { visible: !!app.red.wifi; dice: "Banda"; valor: app.red.wifi ? app.red.wifi.red : "" }
                Fila { visible: !!app.red.wifi; dice: "Compartir con código QR"; Boton { dice: "Mostrar"; onToque: sis.sigue("qr", app.motor.concat(["qr", "mia"])) } }
                Fila { dice: "Arreglar la conexión"; Boton { dice: app.arreglando ? "Revisando…" : "Revisar"; enabled: !app.arreglando; onToque: app.arregla() } }
                Repeater { model: app.pasos; Fila { required property var modelData; dice: modelData.paso; Glifo { nombre: modelData.bien ? "si" : "x"; tam: 18; grosor: 2.4; anchors.verticalCenter: parent ? parent.verticalCenter : undefined } } }
                Letra { visible: app.fin !== ""; Layout.fillWidth: true; Layout.topMargin: 6; Layout.bottomMargin: 10; wrapMode: Text.Wrap; text: app.fin; font.weight: Font.DemiBold }
                Fila { dice: "Cambiar de red"; flecha: true; onToque: sis.abre(["onda-ajustes", "red"]) } }
            Letra { visible: app.nota !== ""; Layout.fillWidth: true; wrapMode: Text.Wrap; text: app.nota; font.pixelSize: 14 } } } }
    // El codigo del wifi, por encima de todo.
    Rectangle { parent: app.contentItem; visible: !!app.codigo; anchors.fill: parent; radius: 24; color: "#b3180a22"; MouseArea { anchors.fill: parent; onClicked: app.codigo = null }
        Column { anchors.centerIn: parent; spacing: 16
            CodigoQr { width: 300; height: 300; anchors.horizontalCenter: parent.horizontalCenter; filas: app.codigo ? app.codigo.qr : []; dice: "Código QR del wifi" }
            Letra { anchors.horizontalCenter: parent.horizontalCenter; text: app.codigo ? app.codigo.nombre : ""; font.pixelSize: 20; font.weight: Font.DemiBold }
            Letra { anchors.horizontalCenter: parent.horizontalCenter; text: "Apunta con la cámara del celular y se conecta solo"; font.pixelSize: 14 }
            Boton { anchors.horizontalCenter: parent.horizontalCenter; dice: "Cerrar"; onToque: app.codigo = null } } }
}
