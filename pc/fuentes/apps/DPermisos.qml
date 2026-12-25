import QtQuick
import QtQuick.Layouts
// Permisos de las apps que viven en su propia caja (las de Flathub), y quien usa ahora el microfono o la camara.
Flickable { id: h; contentHeight: c.implicitHeight + 20; clip: true; boundsBehavior: Flickable.StopAtBounds
    property var apps: []; property bool listo: false; property string abierta: ""; property string error: ""; property var usa: ({ mic: [], camara: [], pantalla: [] })
    readonly property var cosas: [["red", "Internet", "globo"], ["camara", "Cámara y aparatos", "camara"], ["sonido", "Micrófono y sonido", "mic"], ["archivos", "Tus carpetas", "carpeta"]]
    function mira() { sis.corre("/usr/lib/onda/centro.py usando", t => { try { h.usa = JSON.parse(t) } catch (e) {} }) }
    function cambia(a, cual, v) { error = ""; sis.corre("/usr/lib/onda/centro.py permiso " + a.id + " " + cual + (v ? " si" : " no"), t => { let r = {}; try { r = JSON.parse(t) } catch (e) {} if (r.id) h.apps = h.apps.map(x => x.id === r.id ? r : x); else { h.error = r.error || "No se pudo cambiar"; h.apps = h.apps.slice() } }) }
    Component.onCompleted: { mira(); sis.corre("/usr/lib/onda/centro.py permisos", t => { try { h.apps = JSON.parse(t) } catch (e) {} h.listo = true }) }
    Timer { interval: 3000; repeat: true; running: app.active && h.visible; onTriggered: h.mira() }
    ColumnLayout { id: c; width: h.width - 6; spacing: 14
        RowLayout { Layout.fillWidth: true; spacing: 14; uniformCellSizes: true
            Repeater { model: [["mic", "Micrófono", "mic"], ["camara", "Cámara", "camara"], ["pantalla", "Tu pantalla", "pantalla"]]
                Rectangle { id: u; required property var modelData; readonly property var quien: h.usa[modelData[0]] || []; Layout.fillWidth: true; Layout.preferredHeight: 78; radius: 18; color: quien.length ? "#3df2a53a" : "#1affffff"; border.width: 1; border.color: quien.length ? "#a0f2a53a" : "#38ffffff"; Behavior on color { ColorAnimation { duration: 200 } }
                    Glifo { id: g; x: 17; nombre: u.modelData[2]; tam: 24; anchors.verticalCenter: parent.verticalCenter }
                    Column { anchors { left: g.right; leftMargin: 13; right: parent.right; rightMargin: 10; verticalCenter: parent.verticalCenter } spacing: 1; Letra { width: parent.width; text: u.modelData[1]; font.weight: Font.DemiBold } Letra { width: parent.width; font.pixelSize: 13; opacity: 0.9; text: u.quien.length ? "Lo usa " + u.quien.join(", ") : "Nadie lo usa" } } } } }
        Letra { visible: h.error !== ""; text: h.error; font.pixelSize: 14; color: "#ffd0c8" }
        Tarjeta { visible: h.apps.length > 0; titulo: "Qué puede tocar cada app"
            Repeater { model: h.apps
                ColumnLayout { id: k; required property var modelData; required property int index; Layout.fillWidth: true; spacing: 0; readonly property bool abierto: h.abierta === modelData.id
                    Fila { linea: k.index > 0; dice: k.modelData.nombre; flecha: true; onToque: h.abierta = k.abierto ? "" : k.modelData.id
                        abajo: { const s = h.cosas.filter(x => k.modelData[x[0]] === true).map(x => x[1].toLowerCase()); return s.length ? "Puede usar: " + s.join(", ") : "No puede salir de su caja" } }
                    Pliegue { abierto: k.abierto
                        Repeater { model: h.cosas.filter(x => k.modelData[x[0]] !== undefined)
                            FilaSi { required property var modelData; Layout.leftMargin: 14; linea: false; dice: modelData[1]; puesto: k.modelData[modelData[0]] === true; onCambia: v => h.cambia(k.modelData, modelData[0], v)
                                abajo: modelData[0] === "archivos" ? (k.modelData.cuales.some(x => /^(host|home|~|\/)/.test(x)) ? "Pide ver todo lo tuyo" : "") : "" } }
                        Letra { Layout.leftMargin: 14; Layout.bottomMargin: 12; Layout.fillWidth: true; font.pixelSize: 13; opacity: 0.94; text: "Cierra y abre la app para que valga" } } } } }
        Letra { visible: h.listo && !h.apps.length; Layout.fillWidth: true; Layout.topMargin: 30; horizontalAlignment: Text.AlignHCenter; text: "Aún no tienes apps de Flathub"; font.pixelSize: 17; font.weight: Font.DemiBold }
        Letra { visible: h.listo; Layout.fillWidth: true; wrapMode: Text.WordWrap; font.pixelSize: 13; opacity: 0.94; text: "Las apps de Flathub vienen en su propia caja y aquí decides qué tocan. Los programas de Debian, como Chrome, no traen caja: pueden ver lo mismo que tú." } }
}
