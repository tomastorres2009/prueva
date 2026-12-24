import QtQuick
import QtQuick.Effects
import org.kde.plasma.private.mpris as Mpris
Item { id: w
    Mpris.Mpris2Model { id: m } readonly property var j: m.currentPlayer; readonly property bool hay: !!j && !!j.track; readonly property bool suena: hay && j.playbackStatus === Mpris.PlaybackStatus.Playing
    Timer { interval: 1000; repeat: true; running: w.suena && w.visible; onTriggered: w.j.updatePosition() }
    readonly property real tapa: Math.min(96, height - 104)
    Rectangle { id: t; visible: w.tapa > 40; x: 18; y: 18; width: w.tapa; height: width; radius: 16; gradient: Gradient { GradientStop { position: 0; color: "#f49a62" } GradientStop { position: 1; color: "#9b2f58" } } Glifo { anchors.centerIn: parent; nombre: "musica"; tam: parent.width * 0.4 }
        Image { id: im; anchors.fill: parent; source: w.hay ? w.j.artUrl : ""; sourceSize: Qt.size(220, 220); asynchronous: true; fillMode: Image.PreserveAspectCrop; visible: status === Image.Ready; layer.enabled: true; layer.effect: MultiEffect { maskEnabled: true; maskSource: mo; maskThresholdMin: 0.5; maskSpreadAtMin: 1 } } Rectangle { id: mo; anchors.fill: parent; radius: 16; visible: false; layer.enabled: true } }
    Column { anchors { left: t.visible ? t.right : parent.left; leftMargin: t.visible ? 16 : 20; right: parent.right; rightMargin: 18 } y: t.visible ? t.y + (t.height - height) / 2 : 18; spacing: 3
        Letra { width: parent.width; text: w.hay ? w.j.track : "Nada sonando"; font.pixelSize: 18; font.weight: Font.DemiBold; wrapMode: Text.Wrap; maximumLineCount: t.visible ? 2 : 1 } Letra { width: parent.width; text: w.hay ? w.j.artist : "Abre tu música"; font.pixelSize: 14 } }
    Rectangle { x: 20; width: parent.width - 40; anchors { bottom: bo.top; bottomMargin: 12 } height: 5; radius: 2.5; color: "#48ffffff"; Rectangle { height: 5; radius: 2.5; color: "#fff"; width: w.hay && w.j.length > 0 ? parent.width * Math.min(1, w.j.position / w.j.length) : 0 } }
    Row { id: bo; anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: 14 } spacing: 14
        Redondo { glifo: "atras"; dice: "Anterior"; anchors.verticalCenter: parent.verticalCenter; enabled: w.hay; onToque: w.j.Previous() }
        Rectangle { width: 48; height: 48; radius: 24; color: "#ff5a3c"; border.width: 1; border.color: "#66ffffff"; scale: pz.pressed ? 0.9 : 1; Behavior on scale { SpringAnimation { spring: 5; damping: 0.3 } } Accessible.role: Accessible.Button; Accessible.name: w.suena ? "Pausar" : "Reproducir"
            Row { visible: w.suena; anchors.centerIn: parent; spacing: 5; Repeater { model: 2; Rectangle { width: 5; height: 18; radius: 2 } } } Glifo { visible: !w.suena; anchors.centerIn: parent; anchors.horizontalCenterOffset: 2; nombre: "adelante"; grosor: 3; tam: 24 }
            MouseArea { id: pz; anchors.fill: parent; onClicked: if (w.hay) w.j.PlayPause(); else o.corre("onda-musica"); Orden { id: o } } }
        Redondo { glifo: "adelante"; dice: "Siguiente"; anchors.verticalCenter: parent.verticalCenter; enabled: w.hay; onToque: w.j.Next() } }
}
