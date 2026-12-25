import QtQuick
import QtQuick.Layouts
import QtQuick.Shapes
Item { id: h
    property var d: ({ va: null, semana: [], racha: 0 }); property real ya: Date.now() / 1000; property int min: Number(sis.lee("ondarc", "Estudio", "Minutos", 25)); property int des: Number(sis.lee("ondarc", "Estudio", "Descanso", 5)); property int vue: Number(sis.lee("ondarc", "Estudio", "Vueltas", 4))
    readonly property bool va: !!d.va; readonly property real falta: va ? Math.max(0, d.va.fin - ya) : min * 60; readonly property real parte: va ? falta / d.va.dura : 1
    function lee() { app.manda(["estado"], r => { if (!r.error) h.d = r }) } Component.onCompleted: lee()
    Timer { interval: 500; repeat: true; running: app.visible && h.va; onTriggered: { h.ya = Date.now() / 1000; if (h.falta <= 0) h.lee() } } Timer { interval: 5000; repeat: true; running: app.visible; onTriggered: h.lee() }
    function reloj(s) { s = Math.ceil(s); return String(Math.floor(s / 60)).padStart(2, "0") + ":" + String(s % 60).padStart(2, "0") }
    function pon(k, v) { h[k] = v; sis.pon("ondarc", "Estudio", { min: "Minutos", des: "Descanso", vue: "Vueltas" }[k], v) }
    component Cuenta: RowLayout { id: c; property string dice; property int valor; property int de: 1; property int a: 180; property int paso: 5; signal pone(int v); Layout.fillWidth: true; enabled: !h.va; opacity: enabled ? 1 : 0.55
        Letra { Layout.fillWidth: true; text: c.dice } Botoncito { glifo: "mini"; dice: "Menos"; onToque: c.pone(Math.max(c.de, c.valor - c.paso)) } Letra { Layout.preferredWidth: 38; horizontalAlignment: Text.AlignHCenter; text: c.valor; font.pixelSize: 18; font.weight: Font.DemiBold } Botoncito { glifo: "mas"; dice: "Más"; onToque: c.pone(Math.min(c.a, c.valor + c.paso)) } }
    RowLayout { anchors { fill: parent; bottomMargin: 18 } spacing: 18
        Item { Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 10
            Item { id: aro; anchors.centerIn: parent; anchors.verticalCenterOffset: -34; width: Math.min(parent.width - 20, parent.height - 110, 340); height: width
                Shape { anchors.fill: parent; preferredRendererType: Shape.CurveRenderer
                    ShapePath { strokeWidth: 16; strokeColor: "#26ffffff"; fillColor: "transparent"; PathAngleArc { centerX: aro.width / 2; centerY: aro.height / 2; radiusX: aro.width / 2 - 10; radiusY: radiusX; startAngle: 0; sweepAngle: 360 } }
                    ShapePath { strokeWidth: 16; strokeColor: h.va && h.d.va.fase === "descanso" ? "#1f8a66" : app.acento; capStyle: ShapePath.RoundCap; fillColor: "transparent"; PathAngleArc { centerX: aro.width / 2; centerY: aro.height / 2; radiusX: aro.width / 2 - 10; radiusY: radiusX; startAngle: -90; sweepAngle: Math.max(0.01, 359.9 * h.parte); Behavior on sweepAngle { NumberAnimation { duration: 480 } } } } }
                Column { anchors.centerIn: parent; spacing: 2
                    Letra { anchors.horizontalCenter: parent.horizontalCenter; text: h.reloj(h.falta); font.pixelSize: aro.width * 0.24; font.weight: Font.DemiBold; font.features: ({ "tnum": 1 }) }
                    Letra { anchors.horizontalCenter: parent.horizontalCenter; text: !h.va ? h.vue + (h.vue === 1 ? " vuelta" : " vueltas") : h.d.va.fase === "descanso" ? "Descansa" : "Vuelta " + h.d.va.vuelta + " de " + h.d.va.de; opacity: 0.9 } } }
            Boton { anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: 8 } implicitWidth: 190; implicitHeight: 46; radius: 23; dice: h.va ? "Parar" : "Empezar"; fuerte: !h.va; onToque: app.manda(h.va ? ["para"] : ["concentra", h.min, h.des, h.vue].map(String), r => { h.ya = Date.now() / 1000; if (!r.error) h.d = r }) } }
        ColumnLayout { Layout.preferredWidth: 300; Layout.maximumWidth: 320; Layout.fillHeight: true; spacing: 14
            Tarjeta { titulo: "Cada vuelta"; Cuenta { dice: "Minutos de estudio"; valor: h.min; de: 5; onPone: v => h.pon("min", v) } Item { implicitHeight: 8 } Cuenta { dice: "Minutos de descanso"; valor: h.des; a: 60; paso: 1; onPone: v => h.pon("des", v) } Item { implicitHeight: 8 } Cuenta { dice: "Vueltas"; valor: h.vue; a: 12; paso: 1; onPone: v => h.pon("vue", v) }
                Letra { Layout.fillWidth: true; Layout.topMargin: 10; Layout.bottomMargin: 10; wrapMode: Text.WordWrap; font.pixelSize: 13; opacity: 0.88; text: "Mientras estudias no salen avisos. Vuelven en el descanso." } }
            Tarjeta { titulo: "Tu semana"
                RowLayout { id: ba; Layout.fillWidth: true; Layout.preferredHeight: 96; spacing: 8; readonly property real tope: Math.max(30, ...h.d.semana.map(x => x.min))
                    Repeater { model: h.d.semana; Column { required property var modelData; required property int index; Layout.fillWidth: true; Layout.alignment: Qt.AlignBottom; spacing: 5; Accessible.name: modelData.dia + ", " + modelData.min + " minutos"
                        Rectangle { width: parent.width; height: Math.max(4, 70 * modelData.min / ba.tope); radius: Math.min(7, height / 2); color: index === 6 ? app.acento : "#59ffffff" } Letra { anchors.horizontalCenter: parent.horizontalCenter; text: modelData.dia; font.pixelSize: 12 } } } }
                Letra { Layout.fillWidth: true; Layout.topMargin: 8; Layout.bottomMargin: 10; font.pixelSize: 14; text: (h.d.semana.length ? h.d.semana[6].min : 0) + " minutos hoy" + (h.d.racha > 1 ? ", " + h.d.racha + " días seguidos" : "") } }
            Item { Layout.fillHeight: true } } }
}
