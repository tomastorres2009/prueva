import QtQuick
// Barra de juego de Onda. Los paneles se arrastran; la barra de abajo los muestra o los guarda.
Item { id: r
    readonly property var d: barra.datos
    property var ver: ({ captura: true, sonido: true, monitor: true, acelera: true })
    property var h: ({ cpu: [], gpu: [], ram: [] })
    readonly property bool lista: barra.abierta
    onListaChanged: if (lista) { entra.restart(); vidrio.restart(); r.forceActiveFocus() }
    onDChanged: { const c = Object.assign({}, h), v = { cpu: d.cpu || 0, gpu: d.gpu || 0, ram: (d.ram || 0) * 3 }; for (const k in v) c[k] = c[k].concat([v[k]]).slice(-24); h = c }
    onVerChanged: vidrio.restart(); onWidthChanged: vidrio.restart()
    focus: true; Keys.onEscapePressed: barra.alterna()
    Timer { id: vidrio; interval: 60; onTriggered: barra.vidrio([pc, ps, pm, pa, pie].filter(x => x.visible).map(x => Qt.rect(x.x, x.y, x.width, x.height))) }
    NumberAnimation { id: entra; target: r; property: "opacity"; from: 0; to: 1; duration: 180 }
    MouseArea { anchors.fill: parent; onClicked: barra.alterna() }
    Rectangle { anchors.fill: parent; color: "#b0000000" }

    component Letra: Text { color: "#ffffff"; font.family: "Onest"; font.pixelSize: 15; font.weight: Font.Medium; elide: Text.ElideRight; renderType: Text.NativeRendering }
    component Losa: Rectangle { property string g; property color c; property real lado: 28; width: lado; height: lado; radius: lado * 0.28; border.width: 1; border.color: "#59ffffff"
        gradient: Gradient { GradientStop { position: 0; color: Qt.lighter(c, 1.35) } GradientStop { position: 0.7; color: c } } Glifo { anchors.centerIn: parent; nombre: g; tam: lado * 0.56 } }
    component Panel: Rectangle { id: p; property string titulo; property string g; property color c; default property alias dentro: col.data
        width: 330; height: col.implicitHeight + 34; radius: 24; color: "#d91c1230"; border.width: 1; border.color: "#66ffffff"
        onHeightChanged: vidrio.restart()
        MouseArea { anchors.fill: parent; drag.target: p; drag.minimumX: 0; drag.minimumY: 0; drag.maximumX: r.width - p.width; drag.maximumY: r.height - p.height; onPositionChanged: vidrio.restart() }
        Column { id: col; x: 18; y: 16; width: p.width - 36; spacing: 8
            Row { spacing: 10; bottomPadding: 4; Losa { g: p.g; c: p.c } Letra { text: p.titulo; font.pixelSize: 17; font.weight: Font.DemiBold; anchors.verticalCenter: parent.verticalCenter; topPadding: -4 } } } }
    component Interruptor: Rectangle { property bool puesto; signal toque(bool v); width: 44; height: 25; radius: 13; color: puesto ? "#e2503a" : "#47ffffff"; Behavior on color { ColorAnimation { duration: 140 } }
        Rectangle { width: 19; height: 19; radius: 10; y: 3; x: parent.puesto ? 22 : 3; Behavior on x { SpringAnimation { spring: 5; damping: 0.4 } } } MouseArea { anchors.fill: parent; onClicked: parent.toque(!parent.puesto) } }
    component Renglon: Item { property string t; property string v; default property alias dentro: der.data; width: parent.width; height: 40
        Rectangle { width: parent.width; height: 1; color: "#26ffffff" } Letra { anchors.verticalCenter: parent.verticalCenter; width: parent.width - der.width - 10; text: t }
        Row { id: der; anchors { right: parent.right; verticalCenter: parent.verticalCenter } Letra { visible: v !== ""; text: v; opacity: 0.85 } } }
    component Tecla: Column { id: k; property string g; property string t; property bool viva: false; signal toque(); width: 68; spacing: 6
        Rectangle { width: 50; height: 50; radius: 25; anchors.horizontalCenter: parent.horizontalCenter; color: k.viva ? "#e2402c" : z.containsMouse ? "#4dffffff" : "#30ffffff"; border.width: 1; border.color: "#59ffffff"; scale: z.pressed ? 0.9 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } }
            Accessible.role: Accessible.Button; Accessible.name: k.t; Accessible.onPressAction: k.toque()
            Glifo { anchors.centerIn: parent; nombre: k.g; tam: 23 } MouseArea { id: z; anchors.fill: parent; hoverEnabled: true; onClicked: k.toque() } }
        Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; text: k.t; font.pixelSize: 12 } }
    component Medida: Column { id: m; property string t; property string v; property var l: []; property color c; width: 138; spacing: 3
        Letra { text: m.t; font.pixelSize: 13; opacity: 0.85 } Letra { text: m.v; font.pixelSize: 25; font.weight: Font.DemiBold }
        Row { height: 30; spacing: 1.75; layoutDirection: Qt.RightToLeft; width: parent.width
            Repeater { model: m.l.length; Rectangle { required property int index; width: 4; radius: 2; anchors.bottom: parent.bottom; color: m.c; opacity: 1 - index / 34; height: 3 + 27 * Math.min(1, (m.l[m.l.length - 1 - index] || 0) / 100) } } } }

    Panel { id: pc; visible: r.ver.captura; x: 28; y: 76; titulo: "Capturar"; g: "camara"; c: "#c23a58"
        Row { Tecla { g: "camara"; t: "Foto"; onToque: barra.orden(["foto"], true) }
            Tecla { g: "circulo"; t: r.d.graba ? "Parar" : "Grabar"; viva: r.d.graba === true; onToque: barra.orden([r.d.graba ? "para" : "graba"], true) }
            Tecla { g: "reloj"; t: "30 s atrás"; opacity: r.d.repite ? 1 : 0.5; onToque: barra.orden(["rescata"], true) }
            Tecla { g: "carpeta"; t: "Mis videos"; onToque: barra.abre(["onda-archivos", barra.capturas()]) } }
        Renglon { visible: r.d.tiene === true; t: "Guardar lo que acaba de pasar"; Interruptor { puesto: r.d.repite === true; onToque: v => barra.orden(["repite", v ? "si" : "no"], v) } }
        Renglon { visible: r.d.tiene === false; t: "Para guardar lo que ya pasó falta una pieza"
            Rectangle { width: 84; height: 32; radius: 12; color: "#e2503a"; Letra { anchors.centerIn: parent; text: "Instalar"; font.pixelSize: 14 } MouseArea { anchors.fill: parent; onClicked: barra.orden(["instala"]) } } } }
    Panel { id: ps; visible: r.ver.sonido; x: 28; y: 76 + (r.ver.captura ? pc.height + 20 : 0); titulo: "Sonido"; g: "sonido"; c: "#6b45a8"
        Letra { visible: !(r.d.sonidos || []).length; text: "Nada está sonando"; opacity: 0.85 }
        Repeater { model: r.d.sonidos || []
            Item { id: so; required property var modelData; property int v: modelData.v; width: 294; height: 38
                Letra { width: 92; anchors.verticalCenter: parent.verticalCenter; text: so.modelData.nombre; font.pixelSize: 14 }
                Rectangle { x: 102; width: 150; height: 6; radius: 3; color: "#40ffffff"; anchors.verticalCenter: parent.verticalCenter; Rectangle { height: 6; radius: 3; width: parent.width * so.v / 100 }
                    Rectangle { width: 16; height: 16; radius: 8; anchors.verticalCenter: parent.verticalCenter; x: parent.width * so.v / 100 - 8 }
                    MouseArea { anchors.fill: parent; anchors.margins: -14; function pon(e) { so.v = Math.max(0, Math.min(100, Math.round((e.x - 14) * 100 / 150))) } onPressed: e => pon(e); onPositionChanged: e => pon(e); onReleased: barra.orden(["volumen", String(so.modelData.id), String(so.v)]) } }
                Letra { anchors { right: parent.right; verticalCenter: parent.verticalCenter } text: so.v; font.pixelSize: 14 } } } }
    Panel { id: pm; visible: r.ver.monitor; x: r.width - width - 28; y: 76; titulo: "Rendimiento"; g: "monitor"; c: "#4b8f2f"
        Row { spacing: 18; Medida { t: "Gráfica"; v: r.d.gpu === null || r.d.gpu === undefined ? "Sin dato" : r.d.gpu + " %"; l: r.h.gpu; c: "#ff8a6b" } Medida { t: "Procesador"; v: (r.d.cpu || 0) + " %"; l: r.h.cpu; c: "#7fd0ff" } }
        Row { spacing: 18; Medida { t: "Memoria"; v: (r.d.ram || 0).toLocaleString(Qt.locale(), "f", 1) + " GB"; l: r.h.ram; c: "#d7a8ff" }
            Column { width: 138; spacing: 3; Letra { text: "Temperatura"; font.pixelSize: 13; opacity: 0.85 } Letra { text: r.d.gpuT || r.d.cpuT ? Math.max(r.d.gpuT || 0, r.d.cpuT || 0) + "°" : "Sin dato"; font.pixelSize: 25; font.weight: Font.DemiBold } Letra { text: r.d.gpuT ? "Gráfica " + r.d.gpuT + "°, CPU " + (r.d.cpuT || 0) + "°" : ""; font.pixelSize: 12; opacity: 0.85 } } }
        Renglon { t: "FPS en pantalla"; v: "Mayús der. + F12" } }
    Panel { id: pa; visible: r.ver.acelera; x: r.width - width - 28; y: 76 + (r.ver.monitor ? pm.height + 20 : 0); titulo: "Acelerar"; g: "rayo"; c: "#c98414"
        Letra { width: parent.width; wrapMode: Text.Wrap; font.pixelSize: 14; opacity: 0.9; text: r.d.acelera ? "Turbo puesto, avisos callados y tareas de fondo en pausa." : "Pone turbo, calla los avisos y pausa tareas de fondo. Al soltarlo todo vuelve a como estaba." }
        Rectangle { width: parent.width; height: 42; radius: 14; color: r.d.acelera ? "#40ffffff" : az.containsMouse ? "#f0624c" : "#e2503a"; scale: az.pressed ? 0.97 : 1; Row { anchors.centerIn: parent; spacing: 9; Glifo { nombre: "rayo"; tam: 19; anchors.verticalCenter: parent.verticalCenter } Letra { text: r.d.acelera ? "Volver a lo normal" : "Acelerar este juego"; font.weight: Font.DemiBold } }
            MouseArea { id: az; anchors.fill: parent; hoverEnabled: true; onClicked: barra.orden(["acelera", r.d.acelera ? "no" : "si"]) } }
        Column { visible: !!r.d.este; width: parent.width; spacing: 7
            Letra { width: parent.width; text: r.d.este ? "Siempre en " + r.d.este.nombre : ""; font.pixelSize: 14; opacity: 0.9 }
            Row { spacing: 7; Repeater { model: [["", "Como esté"], ["power-saver", "Silencio"], ["balanced", "Medio"], ["performance", "Turbo"]]
                Rectangle { required property var modelData; readonly property bool es: !!r.d.este && r.d.este.modo === modelData[0]; width: 68; height: 30; radius: 11; color: es ? "#e2503a" : "#30ffffff"; Accessible.role: Accessible.RadioButton; Accessible.name: modelData[1]; Accessible.checked: es
                    Letra { anchors.centerIn: parent; text: parent.modelData[1]; font.pixelSize: 12 } MouseArea { anchors.fill: parent; onClicked: barra.orden(["perfil", parent.modelData[0] || "normal"]) } } } } }
        Renglon { t: "Mira en el centro"; Interruptor { puesto: mira.puesta; onToque: v => mira.alterna() } }
        Row { visible: mira.puesta; width: parent.width; spacing: 7
            Repeater { model: [["abierta", "Abierta"], ["cruz", "Cruz"], ["punto", "Punto"], ["aro", "Aro"]]; Rectangle { required property var modelData; width: 60; height: 30; radius: 11; color: mira.forma === modelData[0] ? "#e2503a" : "#30ffffff"; Letra { anchors.centerIn: parent; text: parent.modelData[1]; font.pixelSize: 13 } MouseArea { anchors.fill: parent; onClicked: mira.pon("forma", parent.modelData[0]) } } } }
        Row { visible: mira.puesta; spacing: 9
            Repeater { model: ["#5dff7a", "#ff4a4a", "#ffe14a", "#4ad8ff", "#ff6af0", "#ffffff"]; Rectangle { required property string modelData; width: 26; height: 26; radius: 13; color: modelData; border.width: mira.color === modelData ? 3 : 1; border.color: "#ffffff"; MouseArea { anchors.fill: parent; onClicked: mira.pon("color", parent.modelData) } } }
            Repeater { model: [["menos", -4], ["mas", 4]]; Rectangle { required property var modelData; width: 34; height: 26; radius: 10; color: "#30ffffff"; Letra { anchors.centerIn: parent; text: parent.modelData[1] < 0 ? "−" : "+" } MouseArea { anchors.fill: parent; onClicked: mira.pon("lado", mira.lado + parent.modelData[1]) } } } } }
    Rectangle { id: pie; anchors.horizontalCenter: parent.horizontalCenter; y: r.height - 88; width: fila.width + 30; height: 66; radius: 24; color: "#d91c1230"; border.width: 1; border.color: "#66ffffff"
        MouseArea { anchors.fill: parent }
        Row { id: fila; anchors.centerIn: parent; spacing: 11
            Repeater { model: [["captura", "camara", "#c23a58", "Capturar"], ["sonido", "sonido", "#6b45a8", "Sonido"], ["monitor", "monitor", "#4b8f2f", "Rendimiento"], ["acelera", "rayo", "#c98414", "Acelerar"]]
                Item { required property var modelData; width: 42; height: 50; Losa { lado: 42; g: modelData[1]; c: modelData[2]; opacity: r.ver[modelData[0]] ? 1 : 0.45; scale: bz.pressed ? 0.9 : 1 } Rectangle { visible: r.ver[modelData[0]]; width: 14; height: 3; radius: 2; anchors.horizontalCenter: parent.horizontalCenter; y: 47 }
                    Accessible.role: Accessible.Button; Accessible.name: modelData[3]
                    MouseArea { id: bz; anchors.fill: parent; onClicked: { const v = Object.assign({}, r.ver); v[modelData[0]] = !v[modelData[0]]; r.ver = v } } } }
            Rectangle { width: 1; height: 40; color: "#40ffffff" }
            Repeater { model: [["chat", "#d9432f", ["gtk-launch", "onda-frecuencia"], "Frecuencia"], ["mic", "#1787a8", ["onda-esparki"], "Esparki"], ["ajustes", "#77738a", ["onda-ajustes", "rendimiento"], "Ajustes"]]
                Losa { required property var modelData; lado: 42; g: modelData[0]; c: modelData[1]; Accessible.role: Accessible.Button; Accessible.name: modelData[3]; MouseArea { anchors.fill: parent; onClicked: barra.abre(modelData[2]) } } } } }
}
