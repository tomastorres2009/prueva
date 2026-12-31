import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
// El tiempo en la esquina izquierda, como en Windows. Un toque abre la app Clima.
PlasmoidItem { id: raiz
    property var d: null; property bool sin: false; property int espera: 0
    readonly property var a: d ? d.ahora : null
    preferredRepresentation: fullRepresentation; toolTipMainText: d ? d.ciudad || "El tiempo" : "El tiempo"; toolTipSubText: a ? "Se siente como " + Math.round(a.apparent_temperature) + "°" : ""
    Orden { id: o }
    function lee() { o.corre("/usr/bin/python3 -I /usr/lib/onda/clima.py trae", t => { try { const r = JSON.parse(t); raiz.sin = !!r.sin; if (r.ahora) raiz.d = r } catch (e) { } }) }
    // Cada cuarto de hora. Al arrancar puede no haber internet todavia, y al elegir la ciudad se quiere ver ya: ahi mira mas seguido.
    Timer { interval: raiz.a && !raiz.espera ? 900000 : raiz.espera ? 8000 : 60000; repeat: true; running: true; triggeredOnStart: true; onTriggered: { if (raiz.espera) raiz.espera--; raiz.lee() } }
    function que(c) { return c === 0 ? "Despejado" : c <= 2 ? "Algo de nubes" : c === 3 ? "Nublado" : c <= 48 ? "Neblina" : c <= 57 ? "Llovizna" : c <= 67 || c >= 80 && c <= 82 ? "Lluvia" : c <= 77 || c <= 86 ? "Nieve" : "Tormenta" }
    fullRepresentation: MouseArea { id: m
        Layout.minimumWidth: fila.implicitWidth + 28; Layout.preferredWidth: Layout.minimumWidth; Layout.maximumWidth: Layout.minimumWidth; hoverEnabled: true
        onClicked: { raiz.espera = 20; o.corre("onda-clima") }
        Accessible.role: Accessible.Button; Accessible.name: raiz.a ? Math.round(raiz.a.temperature_2m) + " grados, " + raiz.que(raiz.a.weather_code) : "El tiempo"; Accessible.onPressAction: m.clicked(null)
        Rectangle { anchors.fill: parent; anchors.margins: 5; radius: 13; color: "#ffffff"; opacity: m.containsMouse ? 0.12 : 0; Behavior on opacity { NumberAnimation { duration: 140 } } }
        Row { id: fila; anchors.centerIn: parent; spacing: 10; scale: m.pressed ? 0.95 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } }
            Cielo { c: raiz.a ? raiz.a.weather_code : 1; dia: raiz.a ? !!raiz.a.is_day : true; lado: 32; anchors.verticalCenter: parent.verticalCenter }
            Column { anchors.verticalCenter: parent.verticalCenter
                Letra { text: raiz.a ? Math.round(raiz.a.temperature_2m) + "°" : "El tiempo"; font.pixelSize: 15; font.weight: Font.DemiBold }
                Letra { text: raiz.a ? raiz.que(raiz.a.weather_code) : raiz.sin ? "Elige tu ciudad" : "Buscando…"; font.pixelSize: 13; opacity: 0.92 } } } }
}
