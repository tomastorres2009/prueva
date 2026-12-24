import QtQuick
import QtQuick.Layouts
// Hoja para conectar algo nuevo: busca, se toca lo que aparece y se ve como se unen.
Item {
    id: n; anchors.fill: parent; z: 40; visible: hoja.opacity > 0.01
    property Item detras: null; property bool abierto: false; property string clase: "bt"
    property string fase: "busca"; property var quien: null; property string clave: ""; property string nota: ""
    readonly property bool cel: clase === "celular"
    function abre(c) { clase = c; vuelve(); abierto = true; motor.active = false; motor.active = true; forceActiveFocus() }
    function cierra() { if (!abierto) return; abierto = false; motor.active = false }
    function vuelve() { fase = "busca"; quien = null; clave = ""; nota = "" }
    function termina(bien, texto) { nota = texto || ""; fase = bien ? "listo" : "fallo"; if (bien) sola.restart() }
    Timer { id: sola; interval: 2600; onTriggered: n.cierra() }
    Keys.onEscapePressed: cierra()
    Loader { id: motor; active: false; source: n.cel ? "EnlazarCelular.qml" : "EnlazarBt.qml"; onLoaded: item.hoja = n }
    Rectangle { anchors.fill: parent; radius: 24; color: "#000000"; opacity: n.abierto ? 0.34 : 0; Behavior on opacity { NumberAnimation { duration: 200 } } }
    MouseArea { anchors.fill: parent; enabled: n.abierto; hoverEnabled: true; onClicked: n.cierra(); onWheel: w => w.accepted = true }
    Item { id: hoja; width: Math.min(680, n.width - 60); height: Math.min(500, n.height - 60); anchors.horizontalCenter: parent.horizontalCenter
        y: (n.height - height) / 2 + (n.abierto ? 0 : 46); opacity: n.abierto ? 1 : 0; scale: n.abierto ? 1 : 0.95
        Behavior on y { enabled: !ventana.quieto; SpringAnimation { spring: 4; damping: 0.4; epsilon: 0.2 } } Behavior on opacity { NumberAnimation { duration: 180 } } Behavior on scale { enabled: !ventana.quieto; SpringAnimation { spring: 4; damping: 0.42; epsilon: 0.002 } }
        Esmerilado { width: hoja.width; height: hoja.height; radio: 30; tinte: "#a62c1442"; detras: n.detras }
        MouseArea { anchors.fill: parent }
        Letra { x: 28; y: 22; width: parent.width - 100; font.pixelSize: 23; font.weight: Font.DemiBold; text: n.fase === "busca" ? (n.cel ? "Conectar tu celular" : "Conectar por Bluetooth") : n.fase === "listo" ? "Conectado" : n.fase === "fallo" ? "No se conectó" : "Conectando…" }
        Botoncito { anchors { right: parent.right; rightMargin: 20; top: parent.top; topMargin: 20 } glifo: "x"; dice: "Cerrar"; onToque: n.cierra() }
        // buscar
        Item { anchors { fill: parent; topMargin: 62; bottomMargin: 18; leftMargin: 20; rightMargin: 20 } opacity: n.fase === "busca" ? 1 : 0; visible: opacity > 0.01; scale: n.fase === "busca" ? 1 : 1.12; Behavior on opacity { NumberAnimation { duration: 220 } } Behavior on scale { NumberAnimation { duration: 260; easing.type: Easing.OutCubic } }
            readonly property bool conQr: n.cel && !!motor.item && motor.item.qr.length > 0 && motor.item.equipos.length === 0; id: bu
            Radar { id: ra; clip: true; anchors { fill: parent; bottomMargin: 46; rightMargin: bu.conQr ? 210 : 0 } equipos: motor.item ? motor.item.equipos : []; busca: n.abierto && n.fase === "busca"; onElige: id => { n.quien = equipos.find(x => x.id === id); n.fase = "uniendo"; motor.item.une(id) } }
            Column { visible: bu.conQr; anchors { right: parent.right; verticalCenter: parent.verticalCenter; verticalCenterOffset: -20 } width: 200; spacing: 10
                CodigoQr { anchors.horizontalCenter: parent.horizontalCenter; filas: motor.item && n.cel ? motor.item.qr : []; dice: "Código para bajar KDE Connect" }
                Letra { width: parent.width; wrapMode: Text.Wrap; horizontalAlignment: Text.AlignHCenter; font.pixelSize: 13; text: "¿Tu celular no tiene la app? Escanea, instálala y ábrela." } }
            Letra { anchors { bottom: parent.bottom; bottomMargin: 8; horizontalCenter: parent.horizontalCenter } width: parent.width - 20; horizontalAlignment: Text.AlignHCenter; font.pixelSize: 14; opacity: 0.92
                text: n.nota || (motor.item && motor.item.equipos.length ? "Toca el que quieres conectar" : n.cel ? "Abre KDE Connect en el celular, en el mismo wifi" : "Prende el Bluetooth del aparato y déjalo en modo de emparejar") } }
        // unir
        Column { anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; verticalCenterOffset: 6; margins: 26 } spacing: 20; opacity: n.fase === "busca" ? 0 : 1; visible: opacity > 0.01; Behavior on opacity { NumberAnimation { duration: 260 } }
            Enlace { width: parent.width; lado: 96; fase: n.fase === "busca" ? "uniendo" : n.fase; a: n.quien ? n.quien.glifo : "bt"; modelo: n.quien && n.quien.modelo || ""; tonoA: n.quien ? n.quien.tono : "#2f73c4" }
            Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; font.pixelSize: 21; font.weight: Font.DemiBold; text: n.quien ? n.quien.nombre : "" }
            Row { visible: n.clave !== "" && n.fase === "uniendo"; anchors.horizontalCenter: parent.horizontalCenter; spacing: 7
                Repeater { model: n.clave.split(""); Rectangle { id: di; required property string modelData; required property int index; width: 36; height: 46; radius: 12; color: "#33ffffff"; border.width: 1; border.color: "#59ffffff"; Letra { anchors.centerIn: parent; text: parent.modelData; font.pixelSize: 22; font.weight: Font.DemiBold }
                    scale: 0; Component.onCompleted: sa.start(); SequentialAnimation { id: sa; PauseAnimation { duration: 45 * di.index } NumberAnimation { target: di; property: "scale"; to: 1; duration: 300; easing.type: Easing.OutBack } } } } }
            Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap; font.pixelSize: 15; opacity: 0.92; text: n.nota || (n.fase === "listo" ? "Ya puedes usarlo" : n.fase === "uniendo" ? (n.clave ? "Acepta en el celular si ves el mismo código" : n.cel ? "Acepta en el celular" : "Si el aparato muestra un número, compáralo y acepta") : "") }
            Row { visible: n.fase === "fallo"; anchors.horizontalCenter: parent.horizontalCenter; spacing: 10; Boton { dice: "Buscar otra vez"; onToque: { n.vuelve(); motor.active = false; motor.active = true } } Boton { dice: "Reintentar"; fuerte: true; onToque: { n.nota = ""; n.clave = ""; n.fase = "uniendo"; motor.item.une(n.quien.id) } } } }
    }
}
