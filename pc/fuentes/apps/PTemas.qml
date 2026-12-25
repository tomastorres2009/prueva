import QtQuick
import QtQuick.Layouts
import QtQuick.Dialogs
Hoja { id: h
    property var d: ({ puesto: "", temas: [] }); property string yendo: ""; property string nota: ""; property string borra: ""
    readonly property string py: "/usr/lib/onda/temas.py"
    function lee() { sis.sigue("temas", ["/usr/bin/python3", "-I", py, "lista"]) }
    function hace(que, x) { nota = ""; borra = ""; yendo = x; sis.sigue("tema", ["/usr/bin/python3", "-I", py, que, x]) }
    function tema(a, listo) { if (["comunidad"].indexOf(a[0]) < 0) h.yendo = "x"; sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/temas_comparte.py"].concat(a), t => { h.yendo = ""; let r = {}; try { r = JSON.parse(t) } catch (e) { r = { error: "No me respondió" } } h.nota = r.error || ""; if (!r.error) listo(r) }) }
    FileDialog { id: abre; title: "Abrir un tema"; nameFilters: ["Temas de Onda (*.ondatema)"]; onAccepted: h.tema(["pon", sis.ruta(selectedFile)], r => { h.nota = "Puse «" + r.nombre + "»"; h.lee() }) }
    FileDialog { id: guarda; title: "Guardar mi tema"; fileMode: FileDialog.SaveFile; defaultSuffix: "ondatema"; nameFilters: ["Temas de Onda (*.ondatema)"]; onAccepted: h.tema(["guarda", sis.ruta(selectedFile)], r => { h.nota = "Guardado. Ya lo puedes mandar"; sis.abre(["onda-archivos", r.carpeta]) }) }
    Component.onCompleted: lee()
    Connections { target: sis
        function onLinea(id, t) { if (id !== "temas" && id !== "tema") return; let r; try { r = JSON.parse(t) } catch (e) { return } if (id === "temas") h.d = r; else if (r.error) h.nota = r.error }
        function onTermino(id, c) { if (id === "tema") { h.yendo = ""; h.lee(); ventana.vidrio = String(sis.lee("kwinrc", "Plugins", "forceblurEnabled", true)) === "true" } } }
    // La muestra se dibuja con los valores del tema: asi tambien sirve para los tuyos.
    component Vent: Rectangle { property var p: ({}); radius: Math.max(2, (p.radio || 0) * 0.42); color: p.vidrio ? "#5cffffff" : "#ff2a1634"; border.width: 1; border.color: p.vidrio ? "#b0ffffff" : "#60ffffff"
            Rectangle { x: 8; y: 8; width: parent.width * 0.42; height: 5; radius: 2.5; color: "#c0ffffff" } Rectangle { x: 8; y: 19; width: parent.width * 0.62; height: 4; radius: 2; color: "#60ffffff" } }
    component Muestra: Item { id: m; property var p: ({})
        Redonda { anchors.fill: parent; radio: 14; fuente: "file:///usr/share/wallpapers/Onda-Lago/contents/images/2560x1440.jpg"; opacity: m.p.tarjeta === false && !m.p.vidrio ? 0.45 : 1 }
        Vent { p: m.p; x: parent.width * 0.1; y: parent.height * 0.13; width: parent.width * 0.5; height: parent.height * 0.5 }
        Vent { p: m.p; x: parent.width * 0.47; y: parent.height * 0.32; width: parent.width * 0.42; height: parent.height * 0.42 }
        Rectangle { readonly property bool corta: m.p.ancho === "fit" || typeof m.p.ancho === "number"; readonly property bool pega: m.p.flota === false
            width: pega ? parent.width : corta ? parent.width * 0.46 : parent.width * 0.94; height: m.p.oculta === "none" || m.p.oculta === undefined ? 13 : 5; radius: pega ? 0 : height / 2; bottomLeftRadius: pega ? 14 : radius; bottomRightRadius: bottomLeftRadius; anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: pega ? 0 : 5 }
            color: m.p.vidrio ? "#70ffffff" : "#ff2a1634"; border.width: pega ? 0 : 1; border.color: "#90ffffff" } }
    arriba: [
        Letra { Layout.fillWidth: true; wrapMode: Text.Wrap; opacity: 0.9; text: "Cambia cómo se ve todo de un toque. Tus fondos, colores y apps se quedan igual." },
        GridLayout { Layout.fillWidth: true; columns: width > 780 ? 3 : 2; rowSpacing: 12; columnSpacing: 12; uniformCellWidths: true
            Repeater { model: h.d.temas
                Rectangle { id: t; required property var modelData; readonly property bool es: modelData.id === h.d.puesto
                    Layout.fillWidth: true; Layout.preferredHeight: 296; radius: 20; color: z.containsMouse ? "#33ffffff" : "#1affffff"; border.width: es || activeFocus ? 2.5 : 1; border.color: es ? "#ff8a6b" : activeFocus ? "#ffffff" : "#38ffffff"
                    scale: z.pressed ? 0.97 : 1; opacity: h.yendo && h.yendo !== modelData.id ? 0.6 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } } Behavior on opacity { NumberAnimation { duration: 160 } }
                    function va() { if (!es && !h.yendo) h.hace("pon", modelData.id) }
                    activeFocusOnTab: true; Keys.onReturnPressed: va(); Keys.onSpacePressed: va(); Accessible.role: Accessible.Button; Accessible.name: "Tema " + modelData.nombre; Accessible.description: modelData.dice; Accessible.onPressAction: va()
                    Muestra { x: 11; y: 11; width: parent.width - 22; height: 148; p: t.modelData.pone }
                    Letra { x: 15; y: 173; width: parent.width - est.width - 38; text: t.modelData.nombre; font.pixelSize: 17; font.weight: Font.DemiBold }
                    Letra { id: est; anchors { right: parent.right; rightMargin: 15 } y: 175; text: h.yendo === t.modelData.id ? "Cambiando…" : t.es ? "En uso" : ""; font.pixelSize: 14; color: "#ffc0ac" }
                    Letra { x: 15; y: 201; width: parent.width - 30; height: 44; wrapMode: Text.Wrap; maximumLineCount: 2; text: t.modelData.dice; font.pixelSize: 14; font.weight: Font.Normal; opacity: 0.9 }
                    Letra { x: 15; y: 258; visible: t.modelData.grafica !== ""; text: "Uso de gráfica: " + t.modelData.grafica; font.pixelSize: 13; opacity: 0.88 }
                    MouseArea { id: z; anchors.fill: parent; hoverEnabled: true; onClicked: t.va() }
                    Boton { visible: t.modelData.propio; anchors { right: parent.right; rightMargin: 11; bottom: parent.bottom; bottomMargin: 11 } dice: h.borra === t.modelData.id ? "Sí, borrar" : "Borrar"; onToque: if (h.borra === t.modelData.id) h.hace("borra", t.modelData.id); else h.borra = t.modelData.id } } } } ]
    izquierda: [ Tarjeta { titulo: "Guardar mi mezcla"
        Letra { Layout.fillWidth: true; Layout.bottomMargin: 8; wrapMode: Text.Wrap; font.pixelSize: 14; font.weight: Font.Normal; opacity: 0.9; text: "Mueve el vidrio, las esquinas y el dock hasta que te guste, y guárdalo aquí." }
        RowLayout { Layout.fillWidth: true; Layout.bottomMargin: 10; spacing: 10
            Campo { id: n; Layout.fillWidth: true; pista: "Nombre del tema"; onAcepta: t => { if (t) { h.hace("guarda", t); text = "" } } }
            Boton { dice: "Guardar"; fuerte: true; enabled: n.text.trim() !== "" && !h.yendo; onToque: { h.hace("guarda", n.text.trim()); n.text = "" } } }
        Letra { visible: h.nota !== ""; Layout.fillWidth: true; Layout.bottomMargin: 10; wrapMode: Text.Wrap; text: h.nota; font.pixelSize: 14 } },
        Tarjeta { titulo: "Compartir mi tema"
            Fila { linea: false; dice: "Guardarlo para compartir"; abajo: "Fondo, colores, vidrio, iconos y puntero"; flecha: true; onToque: guarda.open() }
            Fila { dice: "Abrir uno que me mandaron"; abajo: "Solo cambia la apariencia"; flecha: true; onToque: abre.open() }
            Fila { visible: sis.existe(sis.casa() + "/.local/share/onda/temas/antes.ondatema"); dice: "Volver a como estaba"; flecha: true; onToque: h.tema(["vuelve"], r => { h.nota = "Listo, como antes"; h.lee() }) } } ]
    derecha: [ Tarjeta { titulo: "Más a tu gusto"
        Fila { dice: "Vidrio, esquinas y fondos"; valor: "Apariencia"; flecha: true; onToque: ventana.pagina = "apariencia" }
        Fila { dice: "Forma y tamaño de la barra"; valor: "Dock"; flecha: true; onToque: ventana.pagina = "dock" }
        Fila { dice: "Apps y potencia según lo que haces"; valor: "Modos"; flecha: true; onToque: ventana.pagina = "modos" } },
        Tarjeta { id: com; titulo: "De la comunidad"; property var l: null; Component.onCompleted: h.tema(["comunidad"], r => com.l = r.l || [])
            Repeater { model: com.l || []; Fila { required property var modelData; required property int index; linea: index > 0; dice: modelData.nombre; abajo: "De " + modelData.autor; Boton { dice: "Poner"; onToque: h.tema(["baja", modelData.id], r => { h.nota = "Puse «" + r.nombre + "»"; h.lee() }) } } }
            Fila { visible: !com.l || com.l.length === 0; linea: false; dice: com.l ? "Todavía no hay temas" : "Buscando"; abajo: "Los que comparta la gente aparecen aquí" } } ]
}
