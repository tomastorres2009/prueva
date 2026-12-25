import QtQuick
import QtQuick.Layouts
import org.kde.plasma.networkmanagement as Red
// Lista de redes wifi dentro del panel. Los datos y la conexion los maneja NetworkManager
// por medio del mismo modelo que usa KDE; aca solo se dibuja y se pide la clave.
ColumnLayout {
    id: p
    property var manejo
    property bool prendido: true
    property string abierta: ""
    signal volver(); signal ajustes(); signal enciende(bool si)
    spacing: 12

    Red.NetworkModel { id: base }
    Red.AppletProxyModel { id: lista; sourceModel: base }
    // Solo busca redes nuevas mientras la lista esta a la vista: buscar gasta bateria.
    Timer { interval: 10000; repeat: true; running: p.visible && p.prendido; triggeredOnStart: true; onTriggered: p.manejo.requestScan() }

    RowLayout {
        Layout.fillWidth: true; spacing: 10
        Redondo { glifo: "atras"; dice: "Volver"; onToque: p.volver() }
        Letra { Layout.fillWidth: true; text: "Wifi"; font.pixelSize: 17; font.weight: Font.DemiBold }
        Rectangle {
            implicitWidth: 50; implicitHeight: 28; radius: 14; color: p.prendido ? "#ff5a3c" : "#33ffffff"; border.width: 1; border.color: "#40ffffff"
            Behavior on color { ColorAnimation { duration: 160 } }
            Accessible.role: Accessible.CheckBox; Accessible.name: "Wifi"; Accessible.checked: p.prendido
            Rectangle { width: 22; height: 22; radius: 11; color: "#ffffff"; y: 3; x: p.prendido ? 25 : 3; Behavior on x { NumberAnimation { duration: 180; easing.type: Easing.OutCubic } } }
            MouseArea { anchors.fill: parent; onClicked: p.enciende(!p.prendido) }
        }
    }
    Letra { visible: !p.prendido || vista.count === 0; Layout.fillWidth: true; Layout.topMargin: 24; Layout.bottomMargin: 24; horizontalAlignment: Text.AlignHCenter; opacity: 0.94
        text: p.prendido ? "Buscando redes…" : "El wifi está apagado" }
    ListView {
        id: vista
        visible: p.prendido && count > 0
        Layout.fillWidth: true; Layout.preferredHeight: Math.min(contentHeight, 330)
        clip: true; spacing: 6; model: lista; boundsBehavior: Flickable.StopAtBounds
        delegate: Rectangle {
            id: d
            required property var model
            readonly property bool wifi: model.Type === Red.Enums.Wireless
            readonly property bool conectada: model.ConnectionState === Red.Enums.Activated
            readonly property bool yendo: model.ConnectionState === Red.Enums.Activating
            readonly property bool guardada: !!model.Uuid
            readonly property int seguro: model.SecurityType
            readonly property bool conClave: seguro === Red.Enums.StaticWep || seguro === Red.Enums.WpaPsk || seguro === Red.Enums.Wpa2Psk || seguro === Red.Enums.SAE
            readonly property string yo: model.ItemUniqueName + "|" + model.DevicePath
            readonly property bool pide: p.abierta === yo && !guardada
            readonly property bool claveBuena: seguro === Red.Enums.StaticWep ? /^(?:.{5}|[0-9a-fA-F]{10}|.{13}|[0-9a-fA-F]{26})$/.test(clave.text) : clave.text.length >= 8 && clave.text.length <= 64
            function conecta() {
                if (!claveBuena) return
                p.manejo.addAndActivateConnection(model.DevicePath, model.SpecificPath, clave.text)
                clave.text = ""; p.abierta = ""
            }
            function toca() {
                if (conectada || yendo) p.manejo.deactivateConnection(model.ConnectionPath, model.DevicePath)
                else if (guardada) p.manejo.activateConnection(model.ConnectionPath, model.DevicePath, model.SpecificPath)
                else if (wifi && conClave) { p.abierta = pide ? "" : yo; if (p.abierta) clave.forceActiveFocus() }
                else p.manejo.addAndActivateConnection(model.DevicePath, model.SpecificPath)
            }
            width: vista.width; height: pide ? 104 : 54; radius: 15; clip: true
            color: conectada ? "#59ffffff" : r.containsMouse || pide ? "#2effffff" : "#17ffffff"; border.width: 1; border.color: conectada ? "#80ffffff" : "#30ffffff"
            Behavior on height { NumberAnimation { duration: 180; easing.type: Easing.OutCubic } }
            Accessible.role: Accessible.Button; Accessible.name: model.ItemUniqueName; Accessible.onPressAction: toca()
            MouseArea { id: r; width: parent.width; height: 54; hoverEnabled: true; onClicked: d.toca() }
            Glifo { x: 14; y: 16; nombre: d.wifi ? "wifi" : "cable"; tam: 22; opacity: !d.wifi || d.model.Signal > 60 ? 1 : d.model.Signal > 30 ? 0.75 : 0.5 }
            Column {
                x: 48; width: parent.width - 90; y: 27 - height / 2; spacing: 1
                Letra { width: parent.width; text: d.model.ItemUniqueName; font.pixelSize: 14; font.weight: Font.DemiBold }
                Letra { width: parent.width; font.pixelSize: 12; opacity: 0.94; text: d.conectada ? "Conectado" : d.yendo ? "Conectando…" : d.guardada ? "Guardada" : d.conClave ? "Con clave" : d.wifi && d.seguro !== Red.Enums.NoneSecurity ? "Red protegida" : "Abierta" }
            }
            Glifo { visible: d.wifi && d.seguro !== Red.Enums.NoneSecurity; anchors.right: parent.right; anchors.rightMargin: 15; y: 18; nombre: "candado"; tam: 17; opacity: 0.75 }
            Rectangle {
                visible: d.pide; x: 12; y: 56; width: parent.width - 66; height: 38; radius: 13; color: "#33000000"; border.width: 1; border.color: clave.activeFocus ? "#a0ffffff" : "#40ffffff"
                TextInput { id: clave; anchors { fill: parent; leftMargin: 13; rightMargin: 13 } verticalAlignment: TextInput.AlignVCenter; clip: true
                    color: "#ffffff"; selectionColor: "#ff5a3c"; font.family: "Onest"; font.pixelSize: 14; echoMode: TextInput.Password; passwordCharacter: "●"; inputMethodHints: Qt.ImhSensitiveData | Qt.ImhNoPredictiveText
                    onAccepted: d.conecta(); Keys.onEscapePressed: { text = ""; p.abierta = "" } }
                Letra { visible: !clave.text; x: 13; anchors.verticalCenter: parent.verticalCenter; opacity: 0.8; text: "Clave del wifi"; font.pixelSize: 14 }
            }
            Redondo { visible: d.pide; anchors.right: parent.right; anchors.rightMargin: 12; y: 56; glifo: "adelante"; dice: "Conectar"; enabled: d.claveBuena; opacity: enabled ? 1 : 0.45; onToque: d.conecta() }
        }
    }
    Letra { Layout.fillWidth: true; text: "Más ajustes de internet"; opacity: m.containsMouse ? 1 : 0.8; MouseArea { id: m; anchors.fill: parent; anchors.margins: -6; hoverEnabled: true; onClicked: p.ajustes() } }
}
