import QtQuick
import QtQuick.Layouts
// Que apps estan hablando con internet ahora mismo, y con quien.
Flickable { id: h; contentHeight: c.implicitHeight + 20; clip: true; boundsBehavior: Flickable.StopAtBounds
    property var d: ({ apps: [], sistema: 0 }); property bool listo: false; property string abierta: ""; property string segura: ""
    readonly property int total: d.apps.reduce((n, a) => n + a.total, 0)
    function lee() { sis.corre("/usr/lib/onda/centro.py conexiones", t => { try { const r = JSON.parse(t); if (r.apps) { h.d = r; h.listo = true } } catch (e) {} }) }
    Component.onCompleted: lee()
    Timer { interval: 3000; repeat: true; running: app.active && h.visible; onTriggered: h.lee() }
    ColumnLayout { id: c; width: h.width - 6; spacing: 14
        RowLayout { Layout.fillWidth: true; spacing: 14; uniformCellSizes: true
            Repeater { model: [["Apps conectadas", h.d.apps.length], ["Conexiones abiertas", h.total], ["Del sistema", h.d.sistema]]
                Rectangle { required property var modelData; Layout.fillWidth: true; Layout.preferredHeight: 78; radius: 18; color: "#1affffff"; border.width: 1; border.color: "#38ffffff"
                    Column { x: 17; anchors.verticalCenter: parent.verticalCenter; spacing: 1; Letra { text: h.listo ? modelData[1] : "…"; font.pixelSize: 25; font.weight: Font.DemiBold } Letra { text: modelData[0]; font.pixelSize: 13; opacity: 0.88 } } } } }
        Tarjeta { visible: h.d.apps.length > 0; titulo: "Ahora mismo"
            Repeater { model: h.d.apps
                ColumnLayout { id: k; required property var modelData; required property int index; Layout.fillWidth: true; spacing: 0; readonly property bool abierto: h.abierta === modelData.nombre
                    Fila { linea: k.index > 0; dice: k.modelData.nombre; flecha: true; valor: k.modelData.total + (k.modelData.total === 1 ? " conexión" : " conexiones")
                        abajo: k.modelData.claras ? "Hay " + k.modelData.claras + " sin cifrar" : k.modelData.casa === k.modelData.total ? "Solo en tu red" : ""
                        onToque: { h.abierta = k.abierto ? "" : k.modelData.nombre; h.segura = "" } }
                    Pliegue { abierto: k.abierto
                        Repeater { model: k.modelData.van
                            RowLayout { required property var modelData; Layout.fillWidth: true; Layout.leftMargin: 12; Layout.preferredHeight: 25; spacing: 10
                                Glifo { nombre: modelData.lugar === "casa" ? "casa" : "globo"; tam: 14; opacity: 0.8 }
                                Letra { text: modelData.ip; font.pixelSize: 13; Layout.fillWidth: true; font.weight: Font.Normal }
                                Letra { font.pixelSize: 13; opacity: 0.85; color: modelData.clara ? "#ffcf8a" : "#ffffff"; text: ({ "443": "Web cifrada", "80": "Web sin cifrar", "22": "SSH", "53": "Nombres de internet", "5228": "Avisos de Google", "1716": "KDE Connect", "853": "Nombres cifrados", "993": "Correo cifrado" })[modelData.puerto] || "Puerto " + modelData.puerto } } }
                        RowLayout { Layout.fillWidth: true; Layout.topMargin: 6; Layout.bottomMargin: 12; spacing: 8
                            Letra { Layout.fillWidth: true; Layout.leftMargin: 12; font.pixelSize: 13; opacity: 0.85; text: h.segura === k.modelData.nombre ? "Lo que no guardaste se pierde" : k.modelData.total > k.modelData.van.length ? "y " + (k.modelData.total - k.modelData.van.length) + " más" : "" }
                            Boton { visible: k.modelData.app !== ""; dice: "Sus permisos"; onToque: app.pagina = "permisos" }
                            Boton { dice: h.segura === k.modelData.nombre ? "Sí, cerrar" : "Cerrar la app"; fuerte: h.segura === k.modelData.nombre; onToque: { if (h.segura !== k.modelData.nombre) { h.segura = k.modelData.nombre; return } h.segura = ""; sis.corre("/usr/lib/onda/centro.py cierra " + k.modelData.procesos.map(p => p[0] + ":" + p[1]).join(" "), () => h.lee()) } } } } } } }
        Letra { visible: h.listo && !h.d.apps.length; Layout.alignment: Qt.AlignHCenter; Layout.topMargin: 70; text: "Ninguna app está usando internet"; font.pixelSize: 17; font.weight: Font.DemiBold }
        Letra { Layout.fillWidth: true; wrapMode: Text.WordWrap; font.pixelSize: 13; opacity: 0.85; text: "Una app conectada no es mala señal: casi todas buscan avisos o actualizaciones. Fíjate en las que no reconozcas." } }
}
