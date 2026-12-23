import QtQuick 2.15
import calamares.slideshow 1.0
Presentation {
    id: p
    function onActivate() {}
    function onLeave() {}
    Rectangle { anchors.fill: parent; z: -1; color: "#1c0d17" }
    Timer { interval: 9000; running: p.activatedInCalamares; repeat: true; onTriggered: p.goToNextSlide() }
    Slide { Text { anchors.centerIn: parent; width: parent.width * 0.86; wrapMode: Text.WordWrap; color: "white"; font.family: "Onest"; font.pixelSize: 24; lineHeight: 1.25; horizontalAlignment: Text.AlignHCenter; text: "Instalando Onda\nTus drivers, juegos y programas ya vienen incluidos" } }
    Slide { Text { anchors.centerIn: parent; width: parent.width * 0.86; wrapMode: Text.WordWrap; color: "white"; font.family: "Onest"; font.pixelSize: 24; lineHeight: 1.25; horizontalAlignment: Text.AlignHCenter; text: "La isla de arriba muestra tu música, la batería y un temporizador\nTócala para abrirla" } }
    Slide { Text { anchors.centerIn: parent; width: parent.width * 0.86; wrapMode: Text.WordWrap; color: "white"; font.family: "Onest"; font.pixelSize: 24; lineHeight: 1.25; horizontalAlignment: Text.AlignHCenter; text: "La tecla Windows abre el menú con todas tus aplicaciones" } }
    Slide { Text { anchors.centerIn: parent; width: parent.width * 0.86; wrapMode: Text.WordWrap; color: "white"; font.family: "Onest"; font.pixelSize: 24; lineHeight: 1.25; horizontalAlignment: Text.AlignHCenter; text: "Esto puede tardar varios minutos\nNo apagues ni desconectes el equipo" } }
}
