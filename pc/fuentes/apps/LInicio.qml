import QtQuick
import QtQuick.Layouts
Item { id: h
    property var ed: null       // la que se esta creando o cambiando
    function nueva() { const d = new Date(Date.now() + 3600000); ed = { h: d.getHours(), m: 0, dias: [], nombre: "", si: true }; nom.text = "" }
    function cambia(c) { ed = Object.assign({}, ed, c) }
    component Rueda: Item { id: r; property int v; property string dice; property var pinta: x => String(x).padStart(2, "0"); signal mueve(int d); property real resto: 0; implicitWidth: 112; implicitHeight: 150
        activeFocusOnTab: true; Keys.onUpPressed: mueve(1); Keys.onDownPressed: mueve(-1); Accessible.role: Accessible.SpinBox; Accessible.name: dice + " " + pinta(v); Accessible.onIncreaseAction: mueve(1); Accessible.onDecreaseAction: mueve(-1)
        Rectangle { anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter } height: 82; radius: 22; color: "#26ffffff"; border.width: r.activeFocus ? 2 : 1; border.color: r.activeFocus ? "#ffffff" : "#40ffffff" }
        Letra { anchors.centerIn: parent; text: r.pinta(r.v); font.pixelSize: 54; font.weight: Font.DemiBold; font.features: ({ "tnum": 1 }) }
        Glifo { anchors.horizontalCenter: parent.horizontalCenter; y: 4; nombre: "adelante"; rotation: -90; tam: 20; MouseArea { anchors { fill: parent; margins: -10 } onClicked: r.mueve(1); onPressAndHold: sube.d = 1; onReleased: sube.d = 0 } }
        Glifo { anchors.horizontalCenter: parent.horizontalCenter; y: parent.height - 24; nombre: "adelante"; rotation: 90; tam: 20; MouseArea { anchors { fill: parent; margins: -10 } onClicked: r.mueve(-1); onPressAndHold: sube.d = -1; onReleased: sube.d = 0 } }
        Timer { id: sube; property int d: 0; interval: 90; repeat: true; running: d !== 0; onTriggered: r.mueve(d) }
        WheelHandler { onWheel: e => { r.resto += e.angleDelta.y / 120; const n = Math.trunc(r.resto); if (n) { r.resto -= n; r.mueve(n) } } } }
    component Dia: Rectangle { id: di; required property int index; readonly property bool es: !!h.ed && h.ed.dias.indexOf(index) >= 0; function va() { h.cambia({ dias: es ? h.ed.dias.filter(x => x !== index) : h.ed.dias.concat([index]).sort() }) }
        width: 46; height: 46; radius: 23; color: es ? app.acento : dz.containsMouse ? "#40ffffff" : "#26ffffff"; border.width: activeFocus ? 2 : 1; border.color: activeFocus ? "#ffffff" : "#40ffffff"; scale: dz.pressed ? 0.9 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } } Behavior on color { ColorAnimation { duration: 140 } }
        activeFocusOnTab: true; Keys.onSpacePressed: va(); Accessible.role: Accessible.CheckBox; Accessible.name: app.dia[index]; Accessible.checked: es; Accessible.onPressAction: va(); Letra { anchors.centerIn: parent; color: di.es ? "white" : "#fdf6f2"; text: app.dia[di.index]; font.pixelSize: 13; font.weight: Font.DemiBold } MouseArea { id: dz; anchors.fill: parent; hoverEnabled: true; onClicked: di.va() } }
    RowLayout { anchors { fill: parent; bottomMargin: 22 } spacing: 18
        ColumnLayout { Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 50; spacing: 12
            ListView { id: li; Layout.fillWidth: true; Layout.fillHeight: true; clip: true; spacing: 10; model: app.l || []; boundsBehavior: Flickable.StopAtBounds
                delegate: Rectangle { id: f; required property var modelData; readonly property bool esta: !!h.ed && h.ed.id === modelData.id; width: li.width; height: 96; radius: 22; color: esta ? "#4dffffff" : z.containsMouse ? "#30ffffff" : "#1fffffff"; border.width: 1; border.color: esta ? "#80ffffff" : "#38ffffff"; Behavior on color { ColorAnimation { duration: 130 } }
                    function va() { h.ed = Object.assign({}, modelData); nom.text = modelData.nombre } Accessible.role: Accessible.Button; Accessible.name: app.hora(modelData.h, modelData.m) + " " + app.lado12(modelData.h) + ", " + app.dias(modelData.dias); Accessible.onPressAction: va()
                    MouseArea { id: z; anchors.fill: parent; hoverEnabled: true; onClicked: f.va() }
                    Row { x: 20; y: 12; spacing: 7; opacity: f.modelData.si ? 1 : 0.6; Letra { id: gh; text: app.hora(f.modelData.h, f.modelData.m); font.pixelSize: 36; font.weight: Font.DemiBold; font.features: ({ "tnum": 1 }) } Letra { anchors.baseline: gh.baseline; text: app.lado12(f.modelData.h); font.pixelSize: 16 } }
                    Letra { x: 20; y: 61; width: parent.width - 100; text: (f.modelData.nombre ? f.modelData.nombre + ", " + app.dias(f.modelData.dias).toLowerCase() : app.dias(f.modelData.dias)) + (f.modelData.si && f.modelData.falta !== null ? ". Suena " + app.falta(f.modelData.falta) : ""); font.pixelSize: 13; opacity: 0.88 }
                    Interruptor { anchors { right: parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter } dice: "Alarma prendida"; puesto: f.modelData.si; onToque: v => app.guarda(Object.assign({}, f.modelData, { si: v })) } }
                Column { visible: !!app.l && !app.l.length; anchors.centerIn: parent; spacing: 6; Letra { anchors.horizontalCenter: parent.horizontalCenter; text: "No tienes alarmas"; font.pixelSize: 18; font.weight: Font.DemiBold } Letra { anchors.horizontalCenter: parent.horizontalCenter; text: "También puedes decir «alarma a las 6 y media»"; font.pixelSize: 13; opacity: 0.85 } } }
            RowLayout { Layout.fillWidth: true; spacing: 10; Letra { Layout.fillWidth: true; text: app.error || app.dicho || "Con la PC apagada o suspendida no suenan"; font.pixelSize: 13; opacity: 0.88 } Boton { dice: "Nueva alarma"; fuerte: true; onToque: h.nueva() } } }
        ColumnLayout { Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 50; spacing: 12
            Rectangle { visible: !!h.ed; Layout.fillWidth: true; implicitHeight: ce.implicitHeight + 40; radius: 22; color: "#1fffffff"; border.width: 1; border.color: "#38ffffff"
                ColumnLayout { id: ce; x: 20; y: 20; width: parent.width - 40; spacing: 16
                    Row { Layout.alignment: Qt.AlignHCenter; spacing: 10
                        Rueda { dice: "Hora"; v: h.ed ? h.ed.h : 0; pinta: x => app.h24 ? String(x).padStart(2, "0") : String((x + 11) % 12 + 1); onMueve: d => h.cambia({ h: (h.ed.h + d + 24) % 24 }) } Letra { text: ":"; font.pixelSize: 48; font.weight: Font.DemiBold; anchors.verticalCenter: parent.verticalCenter } Rueda { dice: "Minutos"; v: h.ed ? h.ed.m : 0; onMueve: d => h.cambia({ m: (h.ed.m + d + 60) % 60 }) }
                        Column { visible: !app.h24; anchors.verticalCenter: parent.verticalCenter; spacing: 8; Boton { dice: "a. m."; implicitWidth: 66; fuerte: !!h.ed && h.ed.h < 12; onToque: if (h.ed.h >= 12) h.cambia({ h: h.ed.h - 12 }) } Boton { dice: "p. m."; implicitWidth: 66; fuerte: !!h.ed && h.ed.h >= 12; onToque: if (h.ed.h < 12) h.cambia({ h: h.ed.h + 12 }) } } }
                    Row { Layout.alignment: Qt.AlignHCenter; spacing: 5; Repeater { model: 7; Dia {} } }
                    Letra { Layout.alignment: Qt.AlignHCenter; Layout.topMargin: -8; text: h.ed ? app.dias(h.ed.dias) : ""; font.pixelSize: 13; opacity: 0.88 }
                    Campo { id: nom; Layout.fillWidth: true; pista: "Para qué es (si quieres)"; onAcepta: bg.toque() }
                    RowLayout { Layout.fillWidth: true; spacing: 8; Boton { visible: !!h.ed && !!h.ed.id; dice: "Eliminar"; onToque: { app.manda(["quita", h.ed.id], () => app.trae()); h.ed = null } } Item { Layout.fillWidth: true } Boton { dice: "Cancelar"; onToque: h.ed = null } Boton { id: bg; dice: "Guardar"; fuerte: true; onToque: { app.guarda(Object.assign({}, h.ed, { nombre: nom.text.trim(), si: true })); h.ed = null } } } } }
            Tarjeta { visible: !h.ed; titulo: "Temporizador"
                Letra { Layout.fillWidth: true; wrapMode: Text.Wrap; text: "La cuenta la ves en la isla, y suena al terminar."; font.pixelSize: 14; opacity: 0.88 }
                Flow { id: tt; Layout.fillWidth: true; Layout.topMargin: 12; Layout.bottomMargin: 14; spacing: 8; Repeater { model: [1, 3, 5, 10, 15, 25, 45, 60]; Boton { required property int modelData; dice: modelData === 60 ? "1 hora" : modelData + " min"; onToque: { sis.llama("org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Tiempo", [modelData * 1.0]); app.dicho = "Temporizador de " + (modelData === 60 ? "1 hora" : modelData + (modelData === 1 ? " minuto" : " minutos")) } } } } }
            Item { Layout.fillHeight: true } } }
}
