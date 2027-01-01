import QtQuick
import QtQuick.Layouts
import QtQuick.Shapes
// Lo que se ve al prender, al reiniciar y al apagar. La muestra es la misma pantalla en chico; se guarda en el arranque con un boton, porque tarda.
Hoja { id: h
    property var d: ({ logo: "#d9432f", fondo: "ciruela", texto: "", letra: "Onest", color: "#fff3e6", tam: 34 }); property var puesto: null; property var letras: []; property string paso: ""; property string nota: ""; property bool bien: false
    readonly property var py: ["/usr/bin/python3", "-I", "/usr/lib/onda/encendido.py"]
    readonly property bool cambio: !!puesto && ["logo", "fondo", "texto", "letra", "color", "tam"].some(k => String(puesto[k]) !== String(d[k]))
    function pon(k, v) { const n = Object.assign({}, d); n[k] = v; d = n; nota = "" }
    function guarda(que) { paso = "Un momento"; nota = ""; sis.entrega("encendido", py.concat([que]), JSON.stringify(d)) }
    function lee() { sis.ejecuta(py.concat(["estado"]), t => { try { const r = JSON.parse(t); h.d = r; h.puesto = r } catch (e) { } }) }
    Component.onCompleted: { lee(); sis.ejecuta(py.concat(["letras"]), t => { try { h.letras = JSON.parse(t) } catch (e) { } }) }
    Connections { target: sis
        function onLinea(id, t) { if (id !== "encendido") return; let r; try { r = JSON.parse(t) } catch (e) { return } if (r.fase) h.paso = r.fase; else if (r.error) { h.bien = false; h.nota = r.error } else if (r.listo) { h.bien = true; h.nota = "Listo. Lo ves la próxima vez que prendas o reinicies" } }
        function onTermino(id, c) { if (id === "encendido") { h.paso = ""; if (h.bien) h.lee() } } }
    function mezcla(a, b, k) { a = Qt.color(a); b = Qt.color(b); return Qt.rgba(a.r + (b.r - a.r) * k, a.g + (b.g - a.g) * k, a.b + (b.b - a.b) * k, 1) }
    arriba: Rectangle { id: m; Layout.fillWidth: true; Layout.preferredHeight: Math.min(330, width * 9 / 16); radius: 22; clip: true; border.width: 1; border.color: "#59ffffff"; readonly property real e: height / 1080
        gradient: Gradient { GradientStop { position: 0; color: h.d.fondo === "negro" ? "#000000" : h.d.fondo === "logo" ? h.mezcla(h.d.logo, "#08040c", 0.9) : "#170a1a" } GradientStop { position: 1; color: h.d.fondo === "negro" ? "#000000" : h.d.fondo === "logo" ? h.mezcla(h.d.logo, "#08040c", 0.74) : "#2b0f24" } }
        Item { width: 48; height: 48; x: m.width / 2 - 24; y: m.height * 0.444 - 24; scale: 176 * m.e * 1.25 / 48
            readonly property bool claro: { const c = Qt.color(h.d.logo); return c.r * 0.299 + c.g * 0.587 + c.b * 0.114 > 0.8 }
            Rectangle { anchors.fill: parent; radius: 13; color: h.d.logo; Behavior on color { ColorAnimation { duration: 160 } } }
            Shape { anchors.fill: parent; preferredRendererType: Shape.CurveRenderer
                ShapePath { strokeWidth: -1; fillColor: h.mezcla(h.d.logo, "#210551", 0.5); PathSvg { path: "M0 30c8-13 16-13 24 0s16 13 24 0v5a13 13 0 0 1-13 13H13A13 13 0 0 1 0 35z" } }
                ShapePath { fillColor: "transparent"; strokeColor: parent.parent.claro ? "#3a1a3c" : "#fff3e6"; strokeWidth: 5; capStyle: ShapePath.RoundCap; PathSvg { path: "M7.5 25c6-13 11-13 16.5 0s10.500 13 16.500 0" } } } }
        Rectangle { width: 400 * m.e; height: Math.max(3, 10 * m.e); radius: height / 2; color: "#2effffff"; x: (m.width - width) / 2; y: m.height * 0.62
            Rectangle { height: parent.height; radius: height / 2; color: h.mezcla(h.d.logo, "#ffffff", 0.3); SequentialAnimation on width { loops: Animation.Infinite; running: h.visible; NumberAnimation { from: 0; to: 400 * m.e; duration: 2600; easing.type: Easing.InOutQuad } PauseAnimation { duration: 500 } } } }
        Text { anchors.horizontalCenter: parent.horizontalCenter; y: m.height * 0.875 - height / 2; text: h.d.texto; textFormat: Text.PlainText; color: h.d.color; font.family: h.d.letra; font.weight: Font.DemiBold; font.pixelSize: Math.max(8, h.d.tam * m.e * 1.6) } }
    izquierda: [
        Tarjeta { titulo: "El logo"
            Colores { elegido: h.d.logo; onElige: c => h.pon("logo", c) }
            FilaMenu { dice: "Fondo"; opciones: [{ id: "ciruela", dice: "Ciruela, el de Onda" }, { id: "logo", dice: "Del color del logo" }, { id: "negro", dice: "Negro" }]; elegida: h.d.fondo; onElige: v => h.pon("fondo", v) } },
        Tarjeta { titulo: "Guardar"
            Letra { Layout.fillWidth: true; Layout.bottomMargin: 8; wrapMode: Text.Wrap; font.pixelSize: 14; font.weight: Font.Normal; color: h.nota && !h.bien ? "#ffb4a8" : h.nota ? "#a8efb8" : "#ffffff"; text: h.paso || h.nota || "Sale al prender, al reiniciar y al apagar. Se guarda en el arranque y pide tu clave." }
            RowLayout { Layout.fillWidth: true; Layout.bottomMargin: 10; spacing: 8; Item { Layout.fillWidth: true }
                Boton { visible: !!h.puesto && !!h.puesto.propio; enabled: !h.paso; dice: "Como venía"; onToque: h.guarda("defecto") }
                Boton { enabled: h.cambio && !h.paso; fuerte: true; dice: h.paso ? "Guardando…" : "Guardar"; onToque: h.guarda("pon") } } } ]
    derecha: [ Tarjeta { visible: !!h.puesto; titulo: "Al prender"
        FilaSi { linea: false; dice: "Mostrar el menú de encendido"; abajo: "Apagado sale al tocar Esc con el logo"; puesto: !!h.puesto && !!h.puesto.menu; onCambia: v => sis.ejecuta(["pkexec", "/usr/lib/onda/encendido.py", "menu", v ? "si" : "no"], () => h.lee()) }
        Fila { visible: !!h.puesto && !!h.puesto.windows; dice: "Ir a Windows"; abajo: "Reinicia y entra directo"; Boton { dice: h.va ? "¿Reiniciar ya?" : "Reiniciar"; fuerte: h.va; onToque: { if (h.va) sis.ejecuta(h.py.concat(["windows"])); else h.va = true } } } },
      Tarjeta { titulo: "El título"
        FilaTexto { linea: false; dice: "Qué dice"; texto: h.d.texto; largo: 60; vacio: true; pista: "Bienvenido: " + sis.lee("ondarc", "Persona", "nombre", "TOMÁS"); onGuarda: t => h.pon("texto", t) }
        FilaMenu { dice: "Letra"; opciones: h.letras.map(x => ({ id: x, dice: x })); elegida: h.d.letra; onElige: v => h.pon("letra", v) }
        Fila { dice: "Tamaño"; Deslizador { dice: "Tamaño del título"; valor: (h.d.tam - 18) / 72; onMueve: v => h.pon("tam", Math.round(18 + v * 72)) } }
        Colores { dice: "Color"; elegido: h.d.color; onElige: c => h.pon("color", c) } } ]
    property bool va: false
}
