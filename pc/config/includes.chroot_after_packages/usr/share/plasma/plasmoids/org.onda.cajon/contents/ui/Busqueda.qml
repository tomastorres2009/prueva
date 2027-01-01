import QtQuick
import org.kde.kirigami as Kirigami
// Lo que sale al tocar la caja Buscar, antes de escribir: sugeridos, ajustes de un toque y tus apps principales.
Item { id: b
    property var usadas; property var recientes; property var diario; property int marca: -1
    signal abrio(); signal lanza(var que)
    readonly property int nApps: Math.min(3, usadas ? usadas.count : 0); readonly property int nDocs: Math.min(4, recientes ? recientes.count : 0)
    readonly property var siempre: [{ d: "Buscar actualizaciones", g: "vuelta", q: ["onda-ajustes", "actualizar"] }, { d: "Capturar la pantalla", g: "camara", q: ["sh", "-c", "sleep 0.5; gdbus call --session -d org.onda.Isla -o /org/onda/Captura -m org.onda.Captura.Toma elige"] }, { d: "Instalar un programa", g: "bajar", q: ["onda-tienda"] }, { d: "Temas y colores", g: "paleta", q: ["onda-ajustes", "temas"] }, { d: "Conectar tu celular", g: "celular", q: ["onda-ajustes", "celular"] }, { d: "Archivos recientes", g: "reloj", q: ["onda-archivos", "recientes"] }, { d: "Calculadora", g: "teclado", q: ["onda-calculadora"] }, { d: "Ver qué gasta la PC", g: "medidor", q: ["onda-tareas"] }, { d: "Arreglar un problema", g: "llave", q: ["onda-ajustes", "z-arregla"] }, { d: "Novedades de Onda", g: "info", q: ["onda-ajustes", "b-proyecto"] }]
    readonly property int filas: Math.max(6, Math.floor((height - 34) / 48)); readonly property var resto: siempre.slice(0, Math.max(0, filas - nApps - nDocs)); readonly property int cuantos: nApps + nDocs + resto.length
    function abre(i) { if (i < 0) return; if (i < nApps) { usadas.trigger(i, "", null); abrio() } else if (i < nApps + nDocs) { recientes.trigger(i - nApps, "", null); abrio() } else if (resto[i - nApps - nDocs]) lanza(resto[i - nApps - nDocs].q) }
    component Ren: Rectangle { id: r; property int n; property string dice; property var icono; property string glifo; property string tipo; width: izq.width; height: 48; radius: 14; color: rm.pressed ? "#4dffffff" : b.marca === n ? "#40ffffff" : rm.containsMouse ? "#2bffffff" : "transparent"; Behavior on color { ColorAnimation { duration: 110 } }
        Accessible.role: Accessible.Button; Accessible.name: dice; Accessible.onPressAction: b.abre(n)
        Kirigami.Icon { visible: !r.glifo; x: 12; width: 30; height: 30; anchors.verticalCenter: parent.verticalCenter; source: r.icono || ""; animated: false }
        Rectangle { visible: !!r.glifo; x: 12; width: 30; height: 30; radius: 9; color: "#30ffffff"; anchors.verticalCenter: parent.verticalCenter; Glifo { anchors.centerIn: parent; nombre: r.glifo; tam: 17 } }
        Letra { x: 56; width: parent.width - 66 - (ti.visible ? ti.width + 8 : 0); anchors.verticalCenter: parent.verticalCenter; text: r.dice; font.pixelSize: 15; elide: Text.ElideMiddle } Letra { id: ti; visible: r.tipo !== ""; text: r.tipo; opacity: 0.85; anchors { right: parent.right; rightMargin: 12; verticalCenter: parent.verticalCenter } }
        MouseArea { id: rm; anchors.fill: parent; hoverEnabled: true; onClicked: b.abre(r.n) } }
    Column { id: izq; width: Math.round(b.width * 0.47)
        Letra { text: "Sugerido"; font.pixelSize: 16; font.weight: Font.DemiBold; height: 32; leftPadding: 6 }
        Repeater { model: b.usadas; Ren { required property int index; required property var model; visible: index < b.nApps; n: index; dice: model.display || ""; icono: model.decoration } }
        Repeater { model: b.recientes; Ren { required property int index; required property var model; visible: index < b.nDocs; n: b.nApps + index; dice: model.display || ""; icono: model.decoration; tipo: "Reciente" } }
        Repeater { model: b.resto; Ren { required property int index; required property var modelData; n: b.nApps + b.nDocs + index; dice: modelData.d; glifo: modelData.g } } }
    Column { id: der; x: izq.width + 26; width: b.width - x; spacing: 12
        Letra { text: "Búsquedas rápidas"; font.pixelSize: 16; font.weight: Font.DemiBold }
        Rectangle { width: parent.width; height: fl.implicitHeight + 28; radius: 20; color: "#14ffffff"; border.width: 1; border.color: "#33ffffff"
            Flow { id: fl; x: 14; y: 14; width: parent.width - 28; spacing: 9
                Repeater { model: [["Sonido", "pantalla"], ["Bluetooth", "red"], ["Pantalla", "pantalla"], ["Colores", "apariencia"], ["No molestar", "avisos"], ["Batería", "bateria"], ["Modos", "modos"], ["Bloqueo", "bloqueo"], ["Teclado", "teclado"]]
                    Rectangle { id: ch; required property var modelData; width: ct.implicitWidth + 30; height: 38; radius: 19; color: cm.pressed ? "#59ffffff" : cm.containsMouse ? "#40ffffff" : "#26ffffff"; border.width: 1; border.color: "#40ffffff"; Accessible.role: Accessible.Button; Accessible.name: modelData[0]; Accessible.onPressAction: b.lanza(["onda-ajustes", modelData[1]]); scale: cm.pressed ? 0.95 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } }
                        Letra { id: ct; anchors.centerIn: parent; text: ch.modelData[0]; font.pixelSize: 14 } MouseArea { id: cm; anchors.fill: parent; hoverEnabled: true; onClicked: b.lanza(["onda-ajustes", ch.modelData[1]]) } } } } }
        Letra { text: "Principales aplicaciones"; font.pixelSize: 16; font.weight: Font.DemiBold; topPadding: 6 }
        Grid { id: gr; columns: 3; spacing: 10; width: parent.width; readonly property var de: b.usadas && b.usadas.count >= 6 ? b.usadas : b.diario
            Repeater { model: gr.de
                Rectangle { id: q; required property int index; required property var model; visible: index < 6; width: (gr.width - 20) / 3; height: 108; radius: 18; color: qm.pressed ? "#40ffffff" : qm.containsMouse ? "#2effffff" : "#17ffffff"; border.width: 1; border.color: "#2effffff"; Behavior on color { ColorAnimation { duration: 110 } }
                    Accessible.role: Accessible.Button; Accessible.name: model.display || ""; Accessible.onPressAction: abre() 
                    function abre() { gr.de.trigger(index, "", null); b.abrio() }
                    Kirigami.Icon { width: 48; height: 48; y: 15; anchors.horizontalCenter: parent.horizontalCenter; source: q.model.decoration; animated: false; scale: qm.containsMouse ? 1.06 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } } }
                    Letra { x: 8; width: parent.width - 16; y: 74; horizontalAlignment: Text.AlignHCenter; text: q.model.display || ""; font.pixelSize: 14 }
                    MouseArea { id: qm; anchors.fill: parent; hoverEnabled: true; onClicked: q.abre() } } } } }
}
