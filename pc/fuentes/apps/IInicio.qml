import QtQuick
import QtQuick.Layouts
RowLayout { id: h; spacing: 18
    readonly property var pc: app.d.pc; readonly property var r: app.d.recomendados
    readonly property var tres: [["rapido", "Más rápido"], ["equilibrio", "El mejor para tu PC"], ["capaz", "El más capaz"]].map(x => ({ m: app.modelo(r[x[0]] || ""), t: x[1], f: x[0] === "equilibrio" })).filter(x => x.m)
    // El mejor de cada tema que no este ya arriba, y primero los que esta PC mueve sin esfuerzo
    readonly property var especiales: { const o = ["completo", "casi", "procesador", "mitad", "lento"], u = tres.map(y => y.m.id); return [["programar", "Programar"], ["fotos", "Entender fotos"]].map(x => { const l = app.d.modelos.filter(m => m.para.indexOf(x[0]) >= 0 && m.cabe !== "no" && u.indexOf(m.id) < 0).sort((a, b) => b.esta - a.esta || o.indexOf(a.cabe) - o.indexOf(b.cabe) || b.nota - a.nota); if (!l.length) return null; u.push(l[0].id); return { m: l[0], t: x[1] } }).filter(x => x) }
    Rectangle { Layout.preferredWidth: 292; Layout.fillHeight: true; Layout.bottomMargin: 18; radius: 22; color: "#1fffffff"; border.width: 1; border.color: "#40ffffff"; clip: true
        Column { x: 22; y: 18; width: parent.width - 44; spacing: 18; opacity: app.listo ? 1 : 0; Behavior on opacity { NumberAnimation { duration: 220 } }
            Letra { text: "Tu PC"; font.pixelSize: 18; font.weight: Font.DemiBold }
            IaBarra { width: parent.width; visible: h.pc.gpu > 0; dice: h.pc.grafica; valor: h.pc.gpu + " GB"; v: h.pc.paraGpu / Math.max(1, h.pc.gpu * 1.0737) }
            IaBarra { width: parent.width; dice: "Memoria"; valor: h.pc.ram + " GB"; v: h.pc.paraRam / Math.max(1, h.pc.ram * 1.0737); tinta: "#ffb35c" }
            IaBarra { width: parent.width; dice: "Libre en el disco"; valor: Math.round(h.pc.libre) + " GB"; v: h.pc.libre / Math.max(1, sis.disco(sis.casa()).total / 1e9); tinta: "#8fb4ff" }
            Letra { width: parent.width; wrapMode: Text.Wrap; font.pixelSize: 14; lineHeight: 1.2
                text: h.pc.gpu ? "Tu gráfica puede darle " + h.pc.paraGpu.toFixed(1).replace(".", ",").replace(",0", "") + " GB a la IA. Lo que pase de ahí usa también la memoria y va más lento." : "Tu PC no tiene gráfica dedicada: los modelos chicos van bien con el procesador." }
            Rectangle { width: parent.width; height: 1; color: "#33ffffff" }
            Letra { text: app.tengo.length ? "En tu PC, " + String(app.d.ocupa).replace(".", ",") + " GB" : "Todavía no tienes ninguno"; font.pixelSize: 18; font.weight: Font.DemiBold; width: parent.width }
            Letra { visible: !app.tengo.length; width: parent.width; wrapMode: Text.Wrap; font.pixelSize: 14; lineHeight: 1.2; text: "Descarga uno y queda contigo, sin cuenta y sin internet. La primera vez baja también el motor" + (app.d.motor.peso ? ", que pesa " + app.gb(app.d.motor.peso) + "." : ".") }
            Repeater { model: app.tengo.slice(0, 3)
                Item { id: q; required property var modelData; width: parent.width; height: 44
                    Rectangle { anchors { fill: parent; margins: -6 } radius: 14; color: "#ffffff"; opacity: qz.containsMouse ? 0.12 : 0 }
                    Loseta { id: lo; glifo: "chat"; tono: "#e2503a"; anchors.verticalCenter: parent.verticalCenter }
                    Column { anchors { left: lo.right; leftMargin: 12; right: parent.right; verticalCenter: parent.verticalCenter } Letra { width: parent.width; text: q.modelData.nombre + " " + q.modelData.tam; font.weight: Font.DemiBold } Letra { width: parent.width; text: app.d.usa === q.modelData.id ? "Lo usa Esparki" : app.gb(q.modelData.peso); font.pixelSize: 13 } }
                    MouseArea { id: qz; anchors.fill: parent; hoverEnabled: true; onClicked: app.habla(q.modelData.id) } Accessible.role: Accessible.Button; Accessible.name: "Conversar con " + modelData.nombre; Accessible.onPressAction: app.habla(modelData.id) } }
        } }
    Flickable { id: fl; Layout.fillWidth: true; Layout.fillHeight: true; contentHeight: co.height + 24; clip: true; boundsBehavior: Flickable.StopAtBounds
        Column { id: co; width: fl.width; spacing: 14; opacity: app.listo ? 1 : 0; Behavior on opacity { NumberAnimation { duration: 260 } }
            Rectangle { visible: app.nota !== ""; width: parent.width; height: no.implicitHeight + 26; radius: 16; color: "#30ffffff"; border.width: 1; border.color: "#59ffffff"; Letra { id: no; x: 18; anchors.verticalCenter: parent.verticalCenter; width: parent.width - 70; wrapMode: Text.Wrap; font.pixelSize: 14; text: app.nota } Botoncito { anchors { right: parent.right; rightMargin: 10; verticalCenter: parent.verticalCenter } glifo: "x"; dice: "Cerrar el aviso"; onToque: app.nota = "" } }
            Letra { text: "Recomendados para tu PC"; font.pixelSize: 19; font.weight: Font.DemiBold }
            Row { id: fi; width: parent.width; spacing: 14; Repeater { model: h.tres; IaTarjeta { required property var modelData; m: modelData.m; titulo: modelData.t; fuerte: modelData.f; width: Math.min(420, (fi.width - 14 * (h.tres.length - 1)) / h.tres.length) } } }
            Letra { visible: h.especiales.length > 0; topPadding: 6; text: "Para algo en especial"; font.pixelSize: 19; font.weight: Font.DemiBold }
            Repeater { model: h.especiales; IaFila { required property var modelData; m: modelData.m; titulo: modelData.t; width: co.width } }
            Row { spacing: 10; Boton { dice: "Ver todos los modelos"; onToque: app.vaA("todos") } Boton { visible: app.d.motor.nueva === true && !app.baja; dice: "Actualizar el motor"; onToque: { app.baja = "motor"; sis.sigue("baja", app.py.concat(["motor"])) } } }
        } }
}
