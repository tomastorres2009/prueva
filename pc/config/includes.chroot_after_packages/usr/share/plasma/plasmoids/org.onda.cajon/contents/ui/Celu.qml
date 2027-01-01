import QtQuick
import QtQuick.Window
import org.kde.plasma.plasma5support as P5
// Tu celular al lado del menu de inicio. Usa el enlace por wifi que ya se hace en Ajustes: si no hay uno, invita a conectarlo.
Item { id: p
    property var d: null; signal programa(var que); signal oculta()
    readonly property bool hay: !!d && d.hay
    function lee() { o.connectSource("/usr/bin/python3 -I /usr/lib/onda/celular.py mira") }
    P5.DataSource { id: o; engine: "executable"; onNewData: (s, r) => { disconnectSource(s); if (/ mira$/.test(s)) try { p.d = JSON.parse(r.stdout.trim().split("\n").pop()) } catch (e) { p.d = { hay: false } } } }
    Timer { interval: 12000; repeat: true; running: p.visible && !!p.Window.window && p.Window.window.visible; triggeredOnStart: true; onTriggered: p.lee() }
    component Boton: Rectangle { id: b; property string dice; property string glifo; property bool fuerte: false; signal toque(); width: parent.width; height: 40; radius: 20; color: fuerte ? (bm.containsMouse ? "#f0634c" : "#e2503a") : bm.containsMouse ? "#40ffffff" : "#26ffffff"; border.width: 1; border.color: "#50ffffff"; scale: bm.pressed ? 0.96 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.35 } }
        Accessible.role: Accessible.Button; Accessible.name: dice; Accessible.onPressAction: toque()
        Row { anchors.centerIn: parent; spacing: 9; Glifo { visible: b.glifo !== ""; nombre: b.glifo; tam: 17; anchors.verticalCenter: parent.verticalCenter } Letra { text: b.dice; font.pixelSize: 14; font.weight: Font.DemiBold; anchors.verticalCenter: parent.verticalCenter } }
        MouseArea { id: bm; anchors.fill: parent; hoverEnabled: true; onClicked: b.toque() } }
    // Una compu y un celular de vidrio
    component Dibujo: Item { width: 150; height: 104
        Rectangle { width: 112; height: 74; y: 14; radius: 10; border.width: 2; border.color: "white"; gradient: Gradient { orientation: Gradient.Horizontal; GradientStop { position: 0; color: "#e2503a" } GradientStop { position: 1; color: "#a8407f" } } }
        Rectangle { x: -8; y: 90; width: 128; height: 6; radius: 3; color: "#c0ffffff" }
        Rectangle { x: 98; width: 48; height: 92; radius: 11; border.width: 2; border.color: "white"; gradient: Gradient { GradientStop { position: 0; color: "#7a55c0" } GradientStop { position: 1; color: "#2f73c4" } } Rectangle { width: 16; height: 4; radius: 2; color: "#c0ffffff"; y: 6; anchors.horizontalCenter: parent.horizontalCenter } }
        Row { x: 16; y: 40; spacing: 6; Repeater { model: ["campana", "celular", "enviar"]; Rectangle { required property string modelData; width: 24; height: 24; radius: 8; color: "white"; opacity: 0.92; Glifo { anchors.centerIn: parent; nombre: parent.modelData; tam: 14; tinta: "indigo" } } } } }

    Column { visible: !p.hay; anchors.verticalCenter: parent.verticalCenter; width: parent.width; spacing: 14
        Dibujo { anchors.horizontalCenter: parent.horizontalCenter }
        Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap; elide: Text.ElideNone; text: "Tu celular, aquí al lado"; font.pixelSize: 17; font.weight: Font.DemiBold }
        Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap; elide: Text.ElideNone; text: "Mira sus avisos y su batería, pásale archivos y hazlo sonar si no lo encuentras."; font.pixelSize: 14; opacity: 0.9 }
        Boton { dice: "Conectar mi celular"; fuerte: true; onToque: p.programa(["onda-ajustes", "red"]) }
        Boton { dice: "Ocultar este panel"; onToque: p.oculta() } }

    Item { visible: p.hay; anchors.fill: parent
        Column { id: ca; width: parent.width; spacing: 10
            Rectangle { width: 54; height: 96; radius: 13; anchors.horizontalCenter: parent.horizontalCenter; border.width: 2; border.color: "white"; opacity: p.hay && p.d.cerca ? 1 : 0.5; gradient: Gradient { GradientStop { position: 0; color: "#7a55c0" } GradientStop { position: 1; color: "#e2503a" } } Rectangle { width: 18; height: 4; radius: 2; color: "#c0ffffff"; y: 7; anchors.horizontalCenter: parent.horizontalCenter }
                Letra { visible: p.hay && p.d.carga >= 0; anchors.centerIn: parent; text: p.hay ? p.d.carga + "%" : ""; color: "white"; font.pixelSize: 14; font.weight: Font.DemiBold } }
            Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; text: p.hay ? p.d.nombre : ""; font.pixelSize: 17; font.weight: Font.DemiBold }
            Letra { width: parent.width; horizontalAlignment: Text.AlignHCenter; opacity: 0.9; wrapMode: Text.Wrap; elide: Text.ElideNone; text: !p.hay ? "" : !p.d.cerca ? "No lo veo. Ponlo en el mismo wifi" : p.d.cargando ? "Conectado y cargando" : "Conectado" }
            Row { visible: p.hay && p.d.cerca; anchors.horizontalCenter: parent.horizontalCenter; spacing: 12
                Redondo { glifo: "enviar"; dice: "Enviarle un archivo"; implicitWidth: 46; implicitHeight: 46; radius: 23; onToque: p.programa(["onda-compartir"]) }
                Redondo { glifo: "campana"; dice: "Hacerlo sonar"; implicitWidth: 46; implicitHeight: 46; radius: 23; onToque: o.connectSource("/usr/bin/python3 -I /usr/lib/onda/celular.py suena " + p.d.id.replace(/\W/g, "")) }
                Redondo { glifo: "celular"; dice: "Ver su pantalla"; implicitWidth: 46; implicitHeight: 46; radius: 23; onToque: p.programa(["onda-ajustes", "celular"]) } } }
        Letra { id: ta; visible: p.hay && p.d.cerca; anchors { top: ca.bottom; topMargin: 18 } text: "Avisos"; font.pixelSize: 15; font.weight: Font.DemiBold }
        Letra { visible: ta.visible && p.d.avisos.length === 0; anchors { top: ta.bottom; topMargin: 8 } text: "Nada nuevo"; opacity: 0.88 }
        ListView { visible: ta.visible; anchors { top: ta.bottom; topMargin: 8; bottom: oc.top; bottomMargin: 10 } width: parent.width; clip: true; spacing: 7; model: p.hay ? p.d.avisos : []; boundsBehavior: Flickable.StopAtBounds
            delegate: Rectangle { id: av; required property var modelData; width: ListView.view.width; height: at.implicitHeight + 18; radius: 14; color: "#22ffffff"; border.width: 1; border.color: "#33ffffff"
                Column { id: at; x: 12; y: 9; width: parent.width - 24; Letra { width: parent.width; text: av.modelData.app; font.pixelSize: 12; opacity: 0.85 } Letra { visible: text !== ""; width: parent.width; text: av.modelData.titulo; font.weight: Font.DemiBold } Letra { visible: text !== ""; width: parent.width; text: av.modelData.texto; wrapMode: Text.Wrap; maximumLineCount: 2 } } } }
        Boton { id: oc; anchors.bottom: parent.bottom; dice: "Ocultar este panel"; onToque: p.oculta() } }
}
