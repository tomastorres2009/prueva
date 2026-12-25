import QtQuick
import QtQuick.Layouts
Column {
    id: cal
    property date hoy; property var idioma; property bool abierto
    property int salto: 0      // meses desde el actual
    property var cosas: []     // lo del mes que se ve, para marcar los dias
    property Orden orden: Orden { }
    function mira() { const m = x => x.getFullYear() + "-" + String(x.getMonth() + 1).padStart(2, "0") + "-"; const c = m(mes); orden.corre("/usr/bin/python3 -I /usr/lib/onda/calendario.py entre " + c + "01 " + c + dias, t => { try { cal.cosas = JSON.parse(t).l || [] } catch (e) { cal.cosas = [] } }) }
    onAbiertoChanged: if (!abierto) salto = 0; else mira()
    onMesChanged: if (abierto) mira(); Component.onCompleted: if (abierto) mira()
    readonly property date mes: new Date(hoy.getFullYear(), hoy.getMonth() + salto, 1)
    readonly property int hueco: (mes.getDay() + 6) % 7        // la semana empieza el lunes
    readonly property int dias: new Date(mes.getFullYear(), mes.getMonth() + 1, 0).getDate()
    spacing: 6
    RowLayout { width: parent.width; height: 34
        Letra { text: { const t = cal.mes.toLocaleDateString(cal.idioma, "MMMM yyyy"); return t.charAt(0).toUpperCase() + t.slice(1) } font.pixelSize: 17; font.weight: Font.DemiBold; Layout.fillWidth: true }
        Redondo { glifo: "atras"; dice: "Mes anterior"; implicitWidth: 32; implicitHeight: 32; radius: 16; onToque: cal.salto-- }
        Redondo { glifo: "adelante"; dice: "Mes siguiente"; implicitWidth: 32; implicitHeight: 32; radius: 16; onToque: cal.salto++ } }
    Grid {
        id: g; columns: 7; width: parent.width; readonly property real lado: width / 7
        Repeater { model: ["L", "M", "M", "J", "V", "S", "D"]
            Letra { required property string modelData; width: g.lado; height: 28; text: modelData; color: "#d9c9da"; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter } }
        Repeater { model: 42
            Item { id: dia; required property int index; readonly property int n: index - cal.hueco + 1; readonly property bool es: n === cal.hoy.getDate() && cal.salto === 0; readonly property var hay: n < 1 || n > cal.dias ? [] : cal.cosas.filter(c => Number(c.cae.slice(8)) === n)
                width: g.lado; height: Math.ceil((cal.hueco + cal.dias) / 7) * 7 > index ? 36 : 0; visible: height > 0
                Rectangle { anchors.centerIn: parent; width: 38; height: 33; radius: 11; visible: dia.es; gradient: Gradient { GradientStop { position: 0; color: "#f4735c" } GradientStop { position: 1; color: "#dc4630" } } border.width: 1; border.color: "#60ffffff" }
                Letra { anchors.centerIn: parent; visible: dia.n >= 1 && dia.n <= cal.dias; text: dia.n; font.pixelSize: 14; font.weight: dia.es ? Font.DemiBold : Font.Medium; color: !dia.es && dia.hay.some(c => c.festivo) ? "#ffb3a6" : "#fdf6f2" }
                Rectangle { visible: dia.hay.some(c => !c.festivo); anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: 3 } width: 5; height: 5; radius: 3; color: dia.es ? "#fff" : "#ff8a70" }
                MouseArea { anchors.fill: parent; enabled: dia.n >= 1 && dia.n <= cal.dias; cursorShape: Qt.PointingHandCursor; onClicked: cal.orden.corre("onda-calendario " + cal.mes.getFullYear() + "-" + String(cal.mes.getMonth() + 1).padStart(2, "0") + "-" + String(dia.n).padStart(2, "0")) } } }
    }
}
