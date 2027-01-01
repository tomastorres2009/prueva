import QtQuick
import QtQuick.Layouts
Hoja { id: h
    property var d: JSON.parse(sis.sabido("PModos.d") || "null") || ({ modo: "dia", modos: [] }); onDChanged: sis.anota("PModos.d", JSON.stringify(d)); property string yendo: ""; property string nota: ""; property bool nuevo: false
    readonly property var fotos: ({ dia: "Onda-Atardecer/contents/images/2560x1440.jpg", gaming: "Onda-Neon/contents/images/1920x1080.jpg", programar: "Onda-Aurora/contents/images/2560x1440.jpg", infraestructura: "Onda-Lago/contents/images/2560x1440.jpg", seguridad: "Onda-Aurora/contents/images/2560x1440.jpg" })
    readonly property var actual: d.modos.find(m => m.id === d.modo) || ({ nombre: "" })
    function lee() { sis.sigue("modos", ["/usr/bin/python3", "-I", "/usr/lib/onda/modos.py", "lista"]) }
    function hace(que, x) { nota = ""; yendo = x; sis.sigue("modo", ["/usr/bin/python3", "-I", "/usr/lib/onda/modos.py", que, x]) }
    Component.onCompleted: lee()
    Connections { target: sis
        function onLinea(id, t) { if (id !== "modos" && id !== "modo") return; let r; try { r = JSON.parse(t) } catch (e) { return } if (id === "modos") h.d = r; else if (r.error) h.nota = r.error }
        function onTermino(id, c) { if (id === "modo") { h.yendo = ""; h.lee(); ventana.leeColor() } } }
    arriba: [
        Letra { Layout.fillWidth: true; wrapMode: Text.Wrap; opacity: 0.9; text: "Un toque cambia el aspecto, las apps de la barra y la potencia. Tus archivos no se mueven." },
        GridLayout { Layout.fillWidth: true; columns: width > 860 ? 3 : 2; rowSpacing: 12; columnSpacing: 12; uniformCellWidths: true
            Repeater { model: h.d.modos
                Rectangle { id: t; required property var modelData; readonly property bool es: modelData.id === h.d.modo
                    Layout.fillWidth: true; Layout.preferredHeight: 206; radius: 20; color: z.containsMouse ? "#33ffffff" : "#1affffff"; border.width: es || activeFocus ? 2.5 : 1; border.color: es ? "#ff8a6b" : activeFocus ? "#ffffff" : "#38ffffff"
                    scale: z.pressed ? 0.97 : 1; opacity: h.yendo && h.yendo !== modelData.id ? 0.6 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } } Behavior on opacity { NumberAnimation { duration: 160 } }
                    function va() { if (!es && !h.yendo) h.hace("pon", modelData.id) }
                    activeFocusOnTab: true; Keys.onReturnPressed: va(); Keys.onSpacePressed: va(); Accessible.role: Accessible.Button; Accessible.name: "Modo " + modelData.nombre; Accessible.description: modelData.dice; Accessible.onPressAction: va()
                    Redonda { x: 10; y: 10; width: parent.width - 20; height: 104; radio: 14; fuente: h.fotos[t.modelData.id] ? "file:///usr/share/wallpapers/" + h.fotos[t.modelData.id] : "" }
                    Rectangle { visible: !h.fotos[t.modelData.id]; x: 10; y: 10; width: parent.width - 20; height: 104; radius: 14; gradient: Gradient { GradientStop { position: 0; color: Qt.lighter(t.modelData.tono, 1.4) } GradientStop { position: 1; color: Qt.darker(t.modelData.tono, 1.8) } } }
                    Loseta { id: lo; x: 14; y: 128; lado: 34; glifo: t.modelData.glifo; tono: t.modelData.tono }
                    Letra { anchors { left: lo.right; leftMargin: 11; right: est.left; rightMargin: 8; verticalCenter: lo.verticalCenter } text: t.modelData.nombre; font.pixelSize: 17; font.weight: Font.DemiBold }
                    Sello { id: est; anchors { right: parent.right; rightMargin: 13; verticalCenter: lo.verticalCenter } dice: h.yendo === t.modelData.id ? "Cambiando…" : t.es ? "En uso" : "" }
                    Letra { x: 15; y: 171; width: parent.width - 30; text: t.modelData.dice; font.pixelSize: 14; font.weight: Font.Normal; opacity: 0.94 }
                    MouseArea { id: z; anchors.fill: parent; hoverEnabled: true; onClicked: t.va() } } } } ]
    izquierda: Tarjeta { titulo: "Al jugar"
        FilaSi { dice: "Pasar a Gaming al abrir un juego"; abajo: "Y volver solo cuando lo cierras"; puesto: String(sis.lee(sis.casa() + "/.config/ondarc", "Juegos", "modo", false)) === "true"; onCambia: v => { puesto = v; sis.ponOnda("Juegos", "modo", v) } }
        Fila { dice: "Cambiar por voz"; valor: "«Oye Esparki, modo gaming»" }
        Fila { dice: "En la terminal"; valor: "onda modo gaming" } }
    derecha: [ Tarjeta { titulo: "Tu propio modo"
        Letra { Layout.fillWidth: true; Layout.bottomMargin: 8; wrapMode: Text.Wrap; font.pixelSize: 14; font.weight: Font.Normal; opacity: 0.94; text: "Deja el escritorio a tu gusto y guárdalo con un nombre. Lo que cambies estando en un modo queda en ese modo." }
        RowLayout { Layout.fillWidth: true; Layout.bottomMargin: 10; spacing: 10
            Campo { id: n; Layout.fillWidth: true; pista: "Nombre del modo"; onAcepta: t => { if (t) { h.hace("guarda", t); text = "" } } }
            Boton { dice: "Guardar"; fuerte: true; enabled: n.text.trim() !== "" && !h.yendo; onToque: { h.hace("guarda", n.text.trim()); n.text = "" } } }
        Fila { visible: !!h.actual.propio; dice: "Borrar " + h.actual.nombre; Boton { dice: "Borrar"; onToque: h.hace("borra", h.d.modo) } }
        Fila { visible: !!h.actual.tocado && !h.actual.propio; dice: h.actual.nombre + " tiene cambios tuyos"; Boton { dice: "Dejar como venía"; onToque: h.hace("fabrica", h.d.modo) } }
        Letra { visible: h.nota !== ""; Layout.fillWidth: true; Layout.bottomMargin: 10; wrapMode: Text.Wrap; text: h.nota; font.pixelSize: 14 } },
        Tarjeta { id: tt; titulo: "Trabajos guardados"; property var l: []; property string nota: ""; property bool anda: false
            function manda(a) { anda = true; nota = ""; sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/ventanas.py"].concat(a), t => { anda = false; let r = {}; try { r = JSON.parse(t.trim().split("\n").pop()) } catch (e) { } if (Array.isArray(r)) { l = r; return } nota = r.error || ""; manda(["lista"]) }) }
            Component.onCompleted: manda(["lista"])
            Letra { Layout.fillWidth: true; Layout.bottomMargin: 8; wrapMode: Text.Wrap; font.pixelSize: 14; opacity: 0.94; text: "Guarda los programas abiertos, con su lugar y tamaño, y vuelve a abrirlos o escóndelos todos de una vez." }
            RowLayout { Layout.fillWidth: true; Layout.bottomMargin: 10; spacing: 10; Campo { id: nt; Layout.fillWidth: true; pista: "Nombre, por ejemplo Tareas" } Boton { dice: "Guardar"; fuerte: true; enabled: nt.text.trim() !== "" && !tt.anda; onToque: { tt.manda(["guarda", nt.text.trim()]); nt.text = "" } } }
            Repeater { model: tt.l; Fila { required property var modelData; dice: modelData.nombre; abajo: modelData.cuantas + (modelData.cuantas === 1 ? " ventana" : " ventanas"); Botoncito { glifo: "papelera"; dice: "Borrar"; onToque: tt.manda(["borra", modelData.nombre]) } Boton { dice: "Esconder"; enabled: !tt.anda; onToque: tt.manda(["esconde", modelData.nombre]) } Boton { dice: "Abrir"; enabled: !tt.anda; onToque: tt.manda(["abre", modelData.nombre]) } } }
            Letra { visible: tt.nota !== ""; Layout.fillWidth: true; Layout.bottomMargin: 10; wrapMode: Text.Wrap; text: tt.nota; font.pixelSize: 14 } } ]
}
