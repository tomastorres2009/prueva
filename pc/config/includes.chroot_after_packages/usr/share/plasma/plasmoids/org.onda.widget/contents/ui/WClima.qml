import QtQuick
import QtCore
// El clima de Open-Meteo: sin cuenta ni clave. Solo sale de la PC la ciudad que la persona escribio.
Item { id: w
    property var d: null; property string falla: ""; readonly property var lugar: { try { return JSON.parse(raiz.conf.lugar) } catch (e) { return null } }
    function pide(u, f) { const x = new XMLHttpRequest(); x.onreadystatechange = () => { if (x.readyState !== XMLHttpRequest.DONE) return; try { f(x.status === 200 ? JSON.parse(x.responseText) : null) } catch (e) { f(null) } }; x.open("GET", u); x.send() }
    function busca(c) { falla = "Buscando…"; pide("https://geocoding-api.open-meteo.com/v1/search?count=1&language=es&name=" + encodeURIComponent(c), r => { const q = r && r.results && r.results[0]; if (!q) { falla = r ? "No encontré esa ciudad" : "Sin internet"; return } falla = ""; raiz.conf.ciudad = q.name; raiz.conf.lugar = JSON.stringify([q.latitude, q.longitude]); if (!comun.value("lugar")) { comun.setValue("ciudad", q.name); comun.setValue("lugar", raiz.conf.lugar) } }) }
    function lee() { if (!lugar) return; pide("https://api.open-meteo.com/v1/forecast?timezone=auto&forecast_days=6&current=temperature_2m,weather_code,is_day&daily=weather_code,temperature_2m_max,temperature_2m_min&latitude=" + lugar[0] + "&longitude=" + lugar[1], r => { if (r && r.current) { d = r; falla = "" } else if (!d) falla = "Sin internet" }) }
    // La ciudad es la misma en la app Clima y en Esparki; un widget puede tener otra.
    Settings { id: comun; location: StandardPaths.writableLocation(StandardPaths.GenericConfigLocation) + "/ondarc"; category: "Clima" }
    onLugarChanged: lee(); Component.onCompleted: { if (!lugar && comun.value("lugar")) { raiz.conf.ciudad = String(comun.value("ciudad")); raiz.conf.lugar = String([].concat(comun.value("lugar")).join(",")) } lee() } Timer { interval: w.d ? 1800000 : 60000; repeat: true; running: !!w.lugar; onTriggered: w.lee() }
    function que(c) { return c === 0 ? "Despejado" : c <= 2 ? "Algo de nubes" : c === 3 ? "Nublado" : c <= 48 ? "Neblina" : c <= 57 ? "Llovizna" : c <= 67 || c >= 80 && c <= 82 ? "Lluvia" : c <= 77 || c <= 86 ? "Nieve" : "Tormenta" }
    Item { anchors.fill: parent; visible: !!w.d && !!w.lugar
        Letra { x: 20; y: 16; width: parent.width - 40; text: raiz.conf.ciudad; font.pixelSize: 15; font.weight: Font.DemiBold; MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: raiz.conf.lugar = "" } }
        Letra { x: 19; y: 34; text: w.d ? Math.round(w.d.current.temperature_2m) + "°" : ""; font.pixelSize: 52; font.weight: Font.DemiBold; MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: o.corre("onda-clima") } Orden { id: o } }
        Cielo { anchors { right: parent.right; rightMargin: 20 } y: 34; lado: 58; c: w.d ? w.d.current.weather_code : 0; dia: !w.d || w.d.current.is_day === 1 }
        Letra { x: 20; y: 98; width: parent.width - 40; text: w.d ? w.que(w.d.current.weather_code) + ", entre " + Math.round(w.d.daily.temperature_2m_min[0]) + "° y " + Math.round(w.d.daily.temperature_2m_max[0]) + "°" : ""; font.pixelSize: 14 }
        Row { visible: w.height > 210; anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 16 }
            Repeater { model: w.d ? Math.min(5, Math.floor((w.width - 32) / 52)) : 0; Column { id: dd; required property int index; width: (w.width - 32) / Math.min(5, Math.floor((w.width - 32) / 52)); spacing: 4; readonly property var f: w.d.daily.time[index + 1]
                Letra { anchors.horizontalCenter: parent.horizontalCenter; text: new Date(dd.f + "T12:00").toLocaleDateString(Qt.locale(), "ddd").replace(".", ""); font.pixelSize: 13 } Cielo { anchors.horizontalCenter: parent.horizontalCenter; lado: 28; c: w.d.daily.weather_code[dd.index + 1] } Letra { anchors.horizontalCenter: parent.horizontalCenter; text: Math.round(w.d.daily.temperature_2m_max[dd.index + 1]) + "°"; font.pixelSize: 14; font.weight: Font.DemiBold } } } } }
    Column { visible: !w.lugar || !w.d; anchors { left: parent.left; right: parent.right; margins: 16; verticalCenter: parent.verticalCenter } spacing: 12
        Cielo { anchors.horizontalCenter: parent.horizontalCenter; lado: 46; c: 1 } Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; text: w.falla || (w.lugar ? "Mirando el cielo…" : "¿De qué ciudad?"); font.pixelSize: 15 } Campo { visible: !w.lugar; width: parent.width; pista: "Escribe tu ciudad"; onListo: t => w.busca(t) } }
}
