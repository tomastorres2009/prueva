import QtQuick
import QtQuick.Layouts
// Lo que se puede poner en el escritorio. Tocar uno lo agrega en el primer hueco libre.
Item { id: h
    property var puestos: []; property string nota: ""; property string tam: "mediano"; property bool va: false
    readonly property string py: "/usr/bin/python3 -I /usr/lib/onda/widgets.py "
    readonly property var todos: [["musica", "Música", "musica", "#c23a58", "Portada y botones"], ["pendientes", "Pendientes", "si", "#d9432f", "Tu lista, para ir tachando"], ["interruptores", "Interruptores", "ajustes", "#5b6070", "Wifi, turbo, no molestar"], ["clima", "Clima", "gota", "#3f77d9", "Hoy y los próximos días"], ["calendario", "Calendario", "calc", "#e2503a", "El día o el mes"], ["fotos", "Fotos", "foto", "#3f77a6", "Tus favoritas, cambian solas"], ["tiempo", "Temporizador", "reloj", "#c98414", "Avisa en la isla"], ["bateria", "Batería", "pila", "#2b8570", "Cuánto queda"], ["notas", "Notas", "nota", "#a98a1c", "Escribe y se guarda"], ["equipo", "Tu notebook", "equipo", "#4a8f3c", "Hora y uso del equipo"]]
    function json(t, d) { try { return JSON.parse(t) } catch (e) { return d } }
    function mira() { sis.corre(py + "lista", t => puestos = json(t, puestos)) }
    function pon(q) { if (va) return; va = true; nota = ""; sis.corre(py + "pon " + q + " " + tam, t => { va = false; const r = json(t, {}); nota = r.lleno ? "No queda espacio en el escritorio. Quita uno o elige un tamaño menor" : r.id ? "" : "No pude agregarlo"; mira() }) }
    Component.onCompleted: mira(); Connections { target: ventana; function onActiveChanged() { if (ventana.active) h.mira() } }
    ColumnLayout { anchors { fill: parent; bottomMargin: 14 } spacing: 12
        RowLayout { Layout.fillWidth: true; spacing: 8; Letra { Layout.fillWidth: true; text: h.nota || "Tócalo para ponerlo en el escritorio"; font.pixelSize: 14; color: h.nota ? "#ffd0b8" : "#fdf0ea" }
            Repeater { model: [["chico", "Chico"], ["mediano", "Mediano"], ["grande", "Grande"]]; Boton { required property var modelData; dice: modelData[1]; fuerte: h.tam === modelData[0]; onToque: h.tam = modelData[0] } } }
        GridView { id: g; Layout.fillWidth: true; Layout.fillHeight: true; clip: true; boundsBehavior: Flickable.StopAtBounds; readonly property int col: Math.max(1, Math.floor(width / 215)); cellWidth: width / col; cellHeight: 138; model: h.todos
            delegate: Item { id: c; required property var modelData; readonly property var mios: h.puestos.filter(x => x.que === modelData[0]); width: g.cellWidth; height: g.cellHeight
                Rectangle { anchors { fill: parent; margins: 6 } radius: 20; color: z.containsMouse ? "#33ffffff" : "#1fffffff"; border.width: c.activeFocus ? 2 : 1; border.color: c.activeFocus ? "#fff" : "#38ffffff"; scale: z.pressed ? 0.97 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.4 } } Behavior on color { ColorAnimation { duration: 120 } }
                    Loseta { x: 16; y: 16; glifo: c.modelData[2]; tono: c.modelData[3]; scale: 1.25 } Letra { x: 16; y: 62; width: parent.width - 32; text: c.modelData[1]; font.pixelSize: 16; font.weight: Font.DemiBold } Letra { x: 16; y: 86; width: parent.width - 32; text: c.modelData[4]; font.pixelSize: 13; opacity: 0.9 }
                    MouseArea { id: z; anchors.fill: parent; hoverEnabled: true; onClicked: h.pon(c.modelData[0]) }
                    Boton { visible: c.mios.length > 0; anchors { right: parent.right; top: parent.top; margins: 12 } dice: "Quitar"; onToque: { const i = c.mios[c.mios.length - 1].id; sis.corre(h.py + "quita " + i, () => h.mira()) } } }
                activeFocusOnTab: true; Keys.onReturnPressed: h.pon(modelData[0]); Accessible.role: Accessible.Button; Accessible.name: "Agregar " + modelData[1]; Accessible.onPressAction: h.pon(modelData[0]) } } } }
