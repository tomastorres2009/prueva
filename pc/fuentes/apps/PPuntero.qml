import QtQuick
import QtQuick.Layouts
import QtQuick.Shapes
// El puntero y el raton, en una sola pagina. Lo dibuja puntero.py.
Hoja { id: h
    property var d: JSON.parse(sis.sabido("PPuntero.d") || "null") || ({ forma: "onda", lleno: "onda", borde: "#ffffff", tam: 24, agita: true, esconde: false, velocidad: 0, rueda: 1, natural: false, zurdo: false, pareja: false, doble: 400, raton: "" }); onDChanged: sis.anota("PPuntero.d", JSON.stringify(d)); property bool yendo: false; property string error: ""; property var cola: null
    function pon(...a) { const n = Object.assign({}, d); for (let i = 0; i < a.length; i += 2) n[a[i]] = a[i + 1]; d = n; if (yendo) { cola = (cola || []).concat(a); return } va(a) }
    function va(a) { yendo = true; error = ""; sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/puntero.py", "pon"].concat(a.map(x => x === true ? "si" : x === false ? "no" : String(x))), t => { yendo = false; let r = {}; try { r = JSON.parse(t) } catch (e) { r = { error: "No me respondió" } } if (cola) { const c = cola; cola = null; va(c); return } if (r.error) error = r.error; else d = r }) }
    function lee() { sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/puntero.py", "estado"], t => { try { h.d = JSON.parse(t) } catch (e) { } }) }
    Component.onCompleted: lee()
    readonly property var formas: ({ onda: "M5 3.500V24L10.200 19.400L13.600 27L17.400 25.300L14 17.900L20.800 17.600Z", clasica: "M5 3.500V25.500L9.900 20.900L13 28L15.900 26.700L12.900 19.800L19.500 19.500Z", punta: "M5 3.500L9.500 25.500L13.800 16.800L22.800 13.200Z" })
    component Flecha: Shape { property string forma: h.d.forma; property color lleno: h.d.lleno === "onda" ? "#2f1b3f" : h.d.lleno; property color borde: h.d.borde; width: 32; height: 32; preferredRendererType: Shape.CurveRenderer
        ShapePath { strokeColor: borde; strokeWidth: 3.2; joinStyle: ShapePath.RoundJoin; fillColor: lleno; PathSvg { path: h.formas[forma] } } ShapePath { strokeWidth: -1; fillColor: lleno; PathSvg { path: h.formas[forma] } } }
    arriba: Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 128; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#40ffffff"; clip: true
        Rectangle { x: parent.width / 2; width: parent.width / 2; height: parent.height; color: "#e6f4eef6"; radius: 22 }
        Repeater { model: 2; Flecha { required property int index; x: parent.width * (0.25 + index * 0.5) - 13; y: 48; scale: Math.min(3.2, h.d.tam / 24 * 1.25); Behavior on scale { SpringAnimation { spring: 4; damping: 0.4 } } } } }
    izquierda: [
        Tarjeta { titulo: "Cómo se ve"
            Fila { linea: false; dice: "Forma"
                Row { spacing: 8; Repeater { model: ["onda", "clasica", "punta"]
                    Rectangle { required property string modelData; readonly property bool es: h.d.forma === modelData; width: 42; height: 42; radius: 13; color: es ? "#4dffffff" : fm.containsMouse ? "#2bffffff" : "#1affffff"; border.width: es ? 2 : 1; border.color: es ? "#ffffff" : "#40ffffff"
                        Accessible.role: Accessible.RadioButton; Accessible.name: { return { onda: "La de Onda", clasica: "La clásica", punta: "En punta" }[modelData] } Accessible.checked: es
                        Flecha { anchors.centerIn: parent; anchors.horizontalCenterOffset: 3; forma: parent.modelData; scale: 0.9 }
                        MouseArea { id: fm; anchors.fill: parent; hoverEnabled: true; onClicked: h.pon("forma", parent.modelData) } } } } }
            Fila { dice: "Tamaño"; valor: ""; Deslizador { dice: "Tamaño del puntero"; pasos: 13; valor: (h.d.tam - 24) / 104; onMueve: v => { const n = Object.assign({}, h.d); n.tam = Math.round(24 + v * 104); h.d = n } onSuelta: v => h.pon("tam", Math.round(24 + v * 104)) } }
            Fila { dice: "Estilo"; Row { spacing: 8
                Boton { dice: "Blanco"; onToque: h.pon("lleno", "#ffffff", "borde", "#111014") } Boton { dice: "Negro"; onToque: h.pon("lleno", "#111014", "borde", "#ffffff") } Boton { dice: "Onda"; onToque: h.pon("lleno", "onda", "borde", "#ffffff") } } }
            Colores { dice: "Color"; elegido: h.d.lleno === "onda" ? "" : h.d.lleno; onElige: c => h.pon("lleno", c) }
            Colores { dice: "Borde"; opciones: ["#ffffff", "#111014", "#e3b21c", "#d9432f", "#2f7fd9", "#4fa83d"]; elegido: h.d.borde; onElige: c => h.pon("borde", c) } } ]
    derecha: [
        Tarjeta { titulo: "Encontrarlo"
            FilaSi { linea: false; dice: "Agitarlo para verlo grande"; abajo: "Mueve el ratón rápido de lado a lado"; puesto: h.d.agita; onCambia: v => h.pon("agita", v) }
            FilaSi { dice: "Esconderlo al escribir"; abajo: "Vuelve al moverlo"; puesto: h.d.esconde; onCambia: v => h.pon("esconde", v) } },
        Tarjeta { titulo: "Ratón"
            Fila { visible: !h.d.raton; linea: false; dice: "No hay un ratón conectado"; abajo: "Conéctalo y vuelve a entrar aquí" }
            Fila { visible: !!h.d.raton; linea: false; dice: "Velocidad"; Deslizador { dice: "Velocidad del ratón"; valor: (h.d.velocidad + 1) / 2; onSuelta: v => h.pon("velocidad", (v * 2 - 1).toFixed(2)) } }
            FilaSi { visible: !!h.d.raton && !!h.d.plana; dice: "Velocidad pareja"; abajo: "Sin aceleración: mejor para apuntar en juegos"; puesto: h.d.pareja; onCambia: v => h.pon("pareja", v) }
            Fila { visible: !!h.d.raton; dice: "Cuánto baja la rueda"; Deslizador { dice: "Velocidad de la rueda"; valor: (h.d.rueda - 0.25) / 3; onSuelta: v => h.pon("rueda", (0.25 + v * 3).toFixed(2)) } }
            FilaSi { visible: !!h.d.raton; dice: "Rueda al revés"; abajo: "Como en el celular"; puesto: h.d.natural; onCambia: v => h.pon("natural", v) }
            FilaSi { visible: !!h.d.raton; dice: "Cambiar los botones"; abajo: "Para usarlo con la izquierda"; puesto: h.d.zurdo; onCambia: v => h.pon("zurdo", v) }
            Fila { dice: "Doble clic"; Deslizador { dice: "Rapidez del doble clic"; valor: 1 - (h.d.doble - 200) / 700; onSuelta: v => h.pon("doble", Math.round(200 + (1 - v) * 700)) } } },
        Letra { visible: h.error !== ""; Layout.fillWidth: true; wrapMode: Text.Wrap; font.pixelSize: 14; color: "#ffb4a8"; text: h.error }
    ]
}
