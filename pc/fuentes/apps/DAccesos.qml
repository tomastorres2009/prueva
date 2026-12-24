import QtQuick
import QtQuick.Layouts
// Quien entro a la PC, quien lo intento y que se hizo como administrador.
Flickable { id: h; contentHeight: c.implicitHeight + 20; clip: true; boundsBehavior: Flickable.StopAtBounds
    property var d: ({ lista: [], fallos: 0, todo: true }); property bool listo: false; property string error: ""; property string ve: "todo"
    readonly property var lado: ({ sddm: "la pantalla de entrada", kde: "la pantalla de bloqueo", login: "la consola", sshd: "otra PC (SSH)", sudo: "la terminal", su: "la terminal", "su-l": "la terminal", "polkit-1": "la ventana de clave" })
    function por(x) { return h.lado[x] || (/^kscreenlocker/.test(x) ? "la pantalla de bloqueo" : x) }
    function lee() { app.pide("Accesos", [], (t, e) => { if (t) { h.d = JSON.parse(t); h.error = "" } else h.error = "No pude leer el registro"; h.listo = true }) }
    Component.onCompleted: lee()
    Timer { interval: 8000; repeat: true; running: app.active && h.visible; onTriggered: h.lee() }
    ColumnLayout { id: c; width: h.width - 6; spacing: 14
        Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 92; radius: 20; color: h.d.fallos >= 5 ? "#3df2a53a" : "#1affffff"; border.width: 1; border.color: h.d.fallos >= 5 ? "#a0f2a53a" : "#40ffffff"
            Loseta { id: lo; x: 18; lado: 50; glifo: h.d.fallos >= 5 ? "alerta" : "candado"; tono: h.d.fallos >= 5 ? "#c9661a" : "#7a5cc0"; anchors.verticalCenter: parent.verticalCenter }
            Column { anchors { left: lo.right; leftMargin: 16; right: parent.right; rightMargin: 14; verticalCenter: parent.verticalCenter } spacing: 2
                Letra { width: parent.width; font.pixelSize: 19; font.weight: Font.DemiBold; text: !h.listo ? "Leyendo el registro" : h.error ? "No pude leer el registro" : h.d.fallos === 0 ? "Nadie falló la clave hoy" : h.d.fallos === 1 ? "Un intento fallido hoy" : h.d.fallos + " intentos fallidos hoy" }
                Letra { width: parent.width; font.pixelSize: 14; opacity: 0.9; text: h.error ? "La Defensa está despertando; se intenta otra vez sola" : (h.d.fallos >= 5 ? "Si no fuiste tú, cambia tu clave" : h.d.todo ? "Últimos 30 días" : "Solo lo tuyo, últimos 30 días") } } }
        Segmentos { Layout.preferredWidth: 520; opciones: [{ id: "todo", dice: "Todo" }, { id: "entro", dice: "Entradas" }, { id: "fallo", dice: "Fallidos" }, { id: "orden", dice: "Administrador" }]; elegida: h.ve; onToque: i => h.ve = i }
        Tarjeta { visible: rep.count > 0
            Repeater { id: rep; model: h.d.lista.filter(x => h.ve === "todo" || x.tipo === h.ve)
                Fila { id: f; required property var modelData; required property int index; linea: index > 0; valor: app.cuando(modelData.hora)
                    dice: modelData.tipo === "fallo" ? "Clave equivocada" + (modelData.veces > 1 ? ", " + modelData.veces + " veces" : "") : modelData.tipo === "orden" ? modelData.quien + " dio una orden de administrador" : "Entró " + modelData.quien
                    abajo: modelData.tipo === "orden" ? modelData.nota : (modelData.tipo === "fallo" ? modelData.quien + ", en " : "Por ") + h.por(modelData.por) + (modelData.nota ? " desde " + modelData.nota : "")
                    Rectangle { width: 9; height: 9; radius: 4.5; anchors.verticalCenter: parent ? parent.verticalCenter : undefined; color: ({ fallo: "#ff7a5c", orden: "#8fb8ff" })[f.modelData.tipo] || "#3cc48f" } } } }
        Letra { visible: h.listo && !rep.count; Layout.alignment: Qt.AlignHCenter; Layout.topMargin: 60; text: "Nada por aquí"; font.pixelSize: 17; font.weight: Font.DemiBold } }
}
