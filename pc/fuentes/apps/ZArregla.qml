import QtQuick
import QtQuick.Layouts
// Cada boton revisa paso a paso, arregla lo que puede y dice con palabras simples lo que falta.
Hoja { id: h
    readonly property var cosas: [["internet", "No tengo internet", "wifi", "#2f73c4"], ["sonido", "No se escucha nada", "bocina", "#1787a8"], ["bluetooth", "Falla el Bluetooth", "bt", "#4a5fa8"], ["impresora", "No imprime", "impresora", "#8a6234"], ["escritorio", "La barra o la isla se trabó", "barra", "#ad3f78"], ["programas", "No instala programas", "caja", "#8f5a2a"]]
    property string que: ""; property bool anda: false; property string ahora: ""; property var l: []
    readonly property int faltan: l.filter(x => x.falta).length
    function empieza(q) { if (anda) return; que = q.split("-")[0]; l = []; ahora = "Empezando"; anda = true; sis.sigue("arregla", app.py.concat(["arregla", q])) }
    function yendo() { if (app.arreglaYa) { const q = app.arreglaYa; app.arreglaYa = ""; if (q === "brillo" || cosas.some(c => c[0] === q)) empieza(q) } }
    Component.onCompleted: yendo(); Connections { target: app; function onArreglaYaChanged() { h.yendo() } }
    Component.onDestruction: sis.para("arregla")
    Connections { target: sis
        function onLinea(id, t) { if (id !== "arregla") return; let d; try { d = JSON.parse(t) } catch (e) { return } if (d.paso) h.ahora = d.paso; else if (d.error) h.l = h.l.concat([{ falta: d.error, abajo: "", va: "" }]); else if (!d.fin) h.l = h.l.concat([d]) }
        function onTermino(id, c) { if (id !== "arregla") return; h.anda = false; h.ahora = "" } }
    function lleva(v) { if (v === "brillo-otro") empieza(v); else if (v === "reinicia") sis.abre(["qdbus6", "org.kde.LogoutPrompt", "/LogoutPrompt", "promptReboot"]); else if (v === "impresoras" || v === "red") sis.abre(["onda-ajustes", v]); else if (v === "sonido") sis.abre(["onda-centro", "sonido"]); else if (v === "espacio") sis.abre(["onda-archivos", "espacio"]) }
    arriba: [
        Letra { Layout.fillWidth: true; text: "¿Qué está fallando?"; font.pixelSize: 21; font.weight: Font.DemiBold },
        GridLayout { Layout.fillWidth: true; columns: h.width < 620 ? 2 : 3; columnSpacing: 12; rowSpacing: 12; uniformCellWidths: true
            Repeater { model: h.cosas
                Rectangle { id: c; required property var modelData; readonly property bool esta: h.que === modelData[0]
                    Layout.fillWidth: true; implicitHeight: 74; radius: 20; color: esta ? "#40ffffff" : m.containsMouse ? "#2effffff" : "#1affffff"; border.width: 1; border.color: esta ? "#90ffffff" : "#38ffffff"; opacity: h.anda && !esta ? 0.55 : 1; scale: m.pressed ? 0.97 : 1
                    Behavior on color { ColorAnimation { duration: 140 } } Behavior on scale { SpringAnimation { spring: 5; damping: 0.4 } } Behavior on opacity { NumberAnimation { duration: 160 } }
                    activeFocusOnTab: true; Keys.onReturnPressed: h.empieza(modelData[0]); Keys.onSpacePressed: h.empieza(modelData[0]); Accessible.role: Accessible.Button; Accessible.name: modelData[1]; Accessible.onPressAction: h.empieza(modelData[0])
                    Loseta { id: lo; x: 15; lado: 40; anchors.verticalCenter: parent.verticalCenter; glifo: c.modelData[2]; tono: c.modelData[3] }
                    Letra { anchors { left: lo.right; leftMargin: 13; right: parent.right; rightMargin: 12; verticalCenter: parent.verticalCenter } wrapMode: Text.WordWrap; maximumLineCount: 2; text: c.modelData[1]; font.pixelSize: 15; font.weight: Font.DemiBold }
                    MouseArea { id: m; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: h.empieza(c.modelData[0]) } } } },
        Tarjeta { visible: h.que !== ""; titulo: h.anda ? h.ahora + "…" : h.faltan ? "Esto necesita tu ayuda" : h.l.some(x => x.hice) ? "Listo, lo arreglé" : "Todo está bien"
            Repeater { model: h.l
                Item { id: r; required property var modelData; readonly property string clase: modelData.falta ? "falta" : modelData.hice ? "hice" : "bien"
                    Layout.fillWidth: true; implicitHeight: Math.max(42, co.implicitHeight + 18); opacity: 0; Component.onCompleted: opacity = 1; Behavior on opacity { NumberAnimation { duration: ventana.quieto ? 0 : 260 } }
                    Rectangle { id: b; y: 10; width: 22; height: 22; radius: 11; color: r.clase === "falta" ? "#b8651a" : r.clase === "hice" ? "#2f73c4" : "#1f8a66"; Glifo { anchors.centerIn: parent; nombre: r.clase === "falta" ? "alerta" : r.clase === "hice" ? "rayo" : "si"; tam: 12; grosor: 2.8 } }
                    Column { id: co; anchors { left: b.right; leftMargin: 12; right: bo.visible ? bo.left : parent.right; rightMargin: 12 } y: 10; spacing: 2
                        Letra { width: parent.width; wrapMode: Text.WordWrap; text: r.modelData[r.clase]; font.weight: r.clase === "bien" ? Font.Normal : Font.DemiBold }
                        Letra { visible: text !== ""; width: parent.width; wrapMode: Text.WordWrap; text: r.modelData.abajo || ""; font.pixelSize: 14; opacity: 0.94 } }
                    Boton { id: bo; visible: !!r.modelData.va; anchors.right: parent.right; y: 6; dice: ({ "brillo-otro": /\?$/.test(r.modelData.falta) ? "No cambió" : "Probar otra", reinicia: "Reiniciar" })[r.modelData.va] || "Abrir"; fuerte: true; onToque: h.lleva(r.modelData.va) } } }
            RowLayout { visible: !h.anda; Layout.fillWidth: true; Layout.topMargin: 4; Layout.bottomMargin: 12; Letra { Layout.fillWidth: true; wrapMode: Text.WordWrap; font.pixelSize: 13; opacity: 0.94; text: h.faltan ? "Cuando lo hagas, revisa otra vez." : "" } Boton { dice: "Revisar otra vez"; onToque: h.empieza(h.que) } } },
        Tarjeta { visible: !h.anda; titulo: "Si no es nada de eso"
            Fila { linea: false; dice: "La PC anda rara desde hace poco"; abajo: "Vuelve el sistema a un día en que funcionaba, sin tocar tus archivos"; flecha: true; onToque: sis.abre(["onda-defensa", "volver"]) }
            Fila { dice: "Mandar un reporte"; abajo: "Reúne lo que falló en un código que lees con el celular"; flecha: true; onToque: sis.abre(["onda-bienvenida", "codigo"]) } } ]
}
