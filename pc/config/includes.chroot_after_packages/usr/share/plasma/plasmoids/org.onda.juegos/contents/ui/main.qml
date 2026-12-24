import QtQuick
import QtQuick.Layouts
import QtQuick.Shapes
import QtQuick.Effects
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5
import org.kde.ksysguard.sensors as Sensores
import org.kde.kirigami as Kirigami

// El escritorio del modo Gaming: medidores, tus juegos y la potencia.
PlasmoidItem {
    id: raiz
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    property var juegos: null; property bool turbo: false; property string abriendo: ""
    P5.DataSource { id: orden; engine: "executable"
        onNewData: (s, d) => { disconnectSource(s); const t = (d.stdout || "").trim()
            if (s.indexOf("juegos.py lista") >= 0) { try { raiz.juegos = JSON.parse(t) } catch (e) { raiz.juegos = [] } }
            else if (s.indexOf("onda-acelera.json") >= 0) raiz.turbo = t === "si" }
        function corre(c) { connectSource(c) } }
    readonly property string py: "/usr/bin/python3 -I /usr/lib/onda/"
    Timer { interval: 3000; running: true; repeat: true; onTriggered: orden.corre("test -e \"$XDG_RUNTIME_DIR/onda-acelera.json\" && echo si || echo no") }
    function mira() { orden.corre(py + "juegos.py lista"); orden.corre("test -e \"$XDG_RUNTIME_DIR/onda-acelera.json\" && echo si || echo no") }
    // Los identificadores salen de la lista; igual se cita y se quita cualquier comilla.
    function abre(j) { abriendo = j.id; espera.restart(); orden.corre(py + "juegos.py abre '" + j.id.replace(/'/g, "") + "'") }
    Timer { id: espera; interval: 9000; onTriggered: { raiz.abriendo = ""; raiz.mira() } }
    Timer { interval: 60000; repeat: true; running: true; triggeredOnStart: true; onTriggered: raiz.mira() }
    function tono(n) { let h = 0; for (let i = 0; i < n.length; i++) h = (h * 31 + n.charCodeAt(i)) % 360; return Qt.hsla(h / 360, 0.6, 0.42, 1) }
    component Tarjeta: Rectangle { radius: 26; border.width: 1.4; border.color: "#8038e1ff"
        gradient: Gradient { GradientStop { position: 0; color: "#a81a0f3c" } GradientStop { position: 1; color: "#8f12092c" } } }
    component Aro: Item { id: a; property string dice; property alias sensor: s.sensorId; property alias otro: o.sensorId; property color tinta; property real tope: 100; property string unidad: " %"; property string pie: ""
        implicitWidth: 108; implicitHeight: 128
        Sensores.Sensor { id: s; updateRateLimit: 1500 } Sensores.Sensor { id: o; updateRateLimit: 3000 }
        readonly property bool hay: s.value !== undefined && !isNaN(s.value)
        readonly property real v: hay ? Math.max(0, Math.min(1, s.value / tope)) : 0
        property real suave: v; Behavior on suave { NumberAnimation { duration: 700; easing.type: Easing.OutCubic } }
        Shape { width: 98; height: 98; anchors.horizontalCenter: parent.horizontalCenter; preferredRendererType: Shape.CurveRenderer
            ShapePath { strokeColor: "#28ffffff"; strokeWidth: 8; fillColor: "transparent"; PathAngleArc { centerX: 49; centerY: 49; radiusX: 43; radiusY: 43; startAngle: 0; sweepAngle: 360 } }
            ShapePath { strokeColor: a.tinta; strokeWidth: 8; fillColor: "transparent"; capStyle: ShapePath.RoundCap; PathAngleArc { centerX: 49; centerY: 49; radiusX: 43; radiusY: 43; startAngle: -90; sweepAngle: Math.max(0.5, 360 * a.suave) } } }
        Column { anchors.horizontalCenter: parent.horizontalCenter; y: 28
            Letra { anchors.horizontalCenter: parent.horizontalCenter; text: a.hay ? Math.round(s.value) + a.unidad : "–"; font.pixelSize: 19; font.weight: Font.Bold }
            Letra { anchors.horizontalCenter: parent.horizontalCenter; visible: text !== ""; text: o.value !== undefined && !isNaN(o.value) && o.value > 0 ? Math.round(o.value) + "°" : a.pie; font.pixelSize: 13; opacity: 0.85 } }
        Letra { anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom } text: a.dice; font.pixelSize: 14 } }
    component Caratula: Item { id: c; property var j; property bool grande: false
        activeFocusOnTab: true; Keys.onReturnPressed: raiz.abre(j); Accessible.role: Accessible.Button; Accessible.name: "Jugar " + j.nombre; Accessible.onPressAction: raiz.abre(j)
        scale: z.pressed ? 0.97 : z.containsMouse ? 1.02 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } }
        Rectangle { id: base; anchors.fill: parent; radius: 18; gradient: Gradient { GradientStop { position: 0; color: Qt.lighter(raiz.tono(c.j.nombre), 1.5) } GradientStop { position: 1; color: Qt.darker(raiz.tono(c.j.nombre), 1.7) } } }
        Image { id: f; anchors.fill: parent; source: c.j.foto ? "file://" + encodeURI(c.j.foto) : ""; fillMode: Image.PreserveAspectCrop; asynchronous: true; sourceSize.width: 600; visible: false }
        Rectangle { id: m; anchors.fill: parent; radius: 18; visible: false; layer.enabled: true }
        MultiEffect { anchors.fill: parent; source: f; maskEnabled: true; maskSource: m; visible: f.status === Image.Ready }
        Kirigami.Icon { visible: f.status !== Image.Ready && !!c.j.icono; source: c.j.icono || ""; width: Math.min(parent.width, parent.height) * 0.42; height: width; anchors.centerIn: parent; anchors.verticalCenterOffset: -10 }
        Rectangle { anchors { left: parent.left; right: parent.right; bottom: parent.bottom } height: Math.min(parent.height, 74); radius: 18; gradient: Gradient { GradientStop { position: 0; color: "#00000000" } GradientStop { position: 1; color: "#cc06031a" } } }
        Letra { anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 13 } text: raiz.abriendo === c.j.id ? "Abriendo…" : c.j.nombre; font.pixelSize: c.grande ? 20 : 14; font.weight: Font.DemiBold; elide: Text.ElideRight }
        Rectangle { anchors.fill: parent; radius: 18; color: "transparent"; border.width: 2.5; border.color: "#38e1ff"; visible: c.activeFocus || z.containsMouse }
        MouseArea { id: z; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: raiz.abre(c.j) } }
    component Mando: Rectangle { id: b; property string glifo; property string dice; property string sub: ""; property bool puesto: false; signal toque(); width: parent ? parent.width : 0; height: 56; radius: 16
        color: puesto ? "#d02a78" : y.containsMouse ? "#3cffffff" : "#22ffffff"; Behavior on color { ColorAnimation { duration: 160 } } scale: y.pressed ? 0.97 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } }
        activeFocusOnTab: true; Keys.onReturnPressed: toque(); border.width: activeFocus ? 2 : 1; border.color: activeFocus ? "#ffffff" : "#38ffffff"; Accessible.role: Accessible.Button; Accessible.name: dice; Accessible.onPressAction: toque()
        Glifo { x: 16; nombre: b.glifo; tam: 22; anchors.verticalCenter: parent.verticalCenter }
        Column { x: 52; anchors.verticalCenter: parent.verticalCenter; Letra { text: b.dice; font.weight: Font.DemiBold } Letra { visible: b.sub !== ""; text: b.sub; font.pixelSize: 13; opacity: 0.88 } }
        MouseArea { id: y; anchors.fill: parent; hoverEnabled: true; onClicked: b.toque() } }

    fullRepresentation: Item { id: todo
        Layout.minimumWidth: 700; Layout.minimumHeight: 400; Layout.preferredWidth: 1400; Layout.preferredHeight: 480
        readonly property bool angosto: width < 1080
        Row { anchors.fill: parent; spacing: 18
            Tarjeta { id: maq; width: 276; height: 352
                Row { x: 20; y: 17; spacing: 10; Loseta { lado: 28; glifo: "monitor"; tono: "#4b8f2f" } Letra { text: "Tu máquina"; font.pixelSize: 17; font.weight: Font.DemiBold; anchors.verticalCenter: parent.verticalCenter } }
                Grid { columns: 2; x: 20; y: 62; columnSpacing: 20; rowSpacing: 12
                    Aro { dice: "Gráfica"; sensor: "gpu/all/usage"; otro: "gpu/gpu0/temperature"; tinta: "#ff4fa3" }
                    Aro { dice: "Procesador"; sensor: "cpu/all/usage"; otro: "cpu/all/averageTemperature"; tinta: "#38e1ff" }
                    Aro { dice: "Memoria"; sensor: "memory/physical/usedPercent"; tinta: "#ffc46b" }
                    Aro { dice: "Disco"; sensor: "disk/all/usedPercent"; tinta: "#7fe0a8" } } }
            Tarjeta { id: bib; width: parent.width - maq.width - (todo.angosto ? 0 : 290 + 18) - 18; height: Math.min(parent.height, 480)
                readonly property var l: raiz.juegos || []
                Item { x: 20; y: 17; width: parent.width - 40; height: 28; Loseta { lado: 28; glifo: "juego"; tono: "#d02a78" } Letra { x: 38; anchors.verticalCenter: parent.verticalCenter; text: "Seguir jugando"; font.pixelSize: 17; font.weight: Font.DemiBold }
                    Letra { anchors { right: parent.right; verticalCenter: parent.verticalCenter } font.pixelSize: 14; opacity: 0.88; text: bib.l.length ? (bib.l.length === 1 ? "1 juego" : bib.l.length + " juegos") : "" } }
                Item { id: g; anchors { fill: parent; margins: 20; topMargin: 60 }
                    readonly property int cols: Math.max(1, Math.floor((width * 0.56 + 12) / 150)); readonly property real an: (width * 0.56 - 12 * (cols - 1)) / cols
                    Caratula { visible: bib.l.length > 0; j: bib.l[0] || ({ id: "", nombre: "" }); grande: true; width: g.width * 0.44 - 14; height: g.height }
                    Grid { x: g.width * 0.44; columns: g.cols; spacing: 12; Repeater { model: bib.l.slice(1, 1 + g.cols * 2); Caratula { required property var modelData; j: modelData; width: g.an; height: (g.height - 12) / 2 } } }
                    Column { visible: raiz.juegos !== null && !bib.l.length; anchors.centerIn: parent; spacing: 14
                        Letra { anchors.horizontalCenter: parent.horizontalCenter; text: "Aquí van a salir tus juegos"; font.pixelSize: 20; font.weight: Font.DemiBold }
                        Letra { anchors.horizontalCenter: parent.horizontalCenter; text: "Los de Steam, Heroic, Lutris y la Tienda, todos juntos"; opacity: 0.9 }
                        Row { anchors.horizontalCenter: parent.horizontalCenter; spacing: 12
                            Mando { width: 170; glifo: "juego"; dice: "Abrir Steam"; puesto: true; onToque: orden.corre("gtk-launch steam") } Mando { width: 190; glifo: "tienda"; dice: "Buscar juegos"; onToque: orden.corre("onda-bienvenida juegos") } } } } }
            Tarjeta { visible: !todo.angosto; width: 290; height: 418
                Row { x: 20; y: 17; spacing: 10; Loseta { lado: 28; glifo: "rayo"; tono: "#c98414" } Letra { text: "Potencia"; font.pixelSize: 17; font.weight: Font.DemiBold; anchors.verticalCenter: parent.verticalCenter } }
                Column { x: 20; y: 62; width: parent.width - 40; spacing: 10
                    Mando { glifo: "maxi"; dice: "Pantalla completa"; sub: "Con control o teclado"; onToque: orden.corre("setsid -f onda-gaming") }
                    Mando { glifo: "rayo"; dice: "Turbo"; sub: raiz.turbo ? "Encendido, sin avisos" : "Apagado"; puesto: raiz.turbo; onToque: { raiz.turbo = !raiz.turbo; orden.corre(raiz.py + "juego.py acelera " + (raiz.turbo ? "si" : "no")) } }
                    Mando { glifo: "camara"; dice: "Barra de juego"; sub: "Windows + G"; onToque: orden.corre("gdbus call --session -d org.onda.Isla -o /org/onda/Isla -m org.onda.Isla.Barra") }
                    Mando { glifo: "ajustes"; dice: "Ajustes de juego"; onToque: orden.corre("onda-ajustes rendimiento") }
                    Mando { glifo: "casa"; dice: "Salir de Gaming"; onToque: orden.corre("setsid -f onda modo dia") } } } }
    }
}
