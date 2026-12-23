import QtQuick 2.15
import calamares.slideshow 1.0
Presentation {
    id: p
    function onActivate() {} function onLeave() {}
    Timer { interval: 9000; running: p.activatedInCalamares; repeat: true; onTriggered: p.goToNextSlide() }
    Repeater { model: 1; Item {} }
    Slide { Rectangle { anchors.fill: parent; color: "#1c0d17"; Text { anchors.centerIn: parent; color: "white"; font.pixelSize: 26; horizontalAlignment: Text.AlignHCenter; text: "Instalando Onda\nTus drivers, juegos y programas ya vienen incluidos" } } }
    Slide { Rectangle { anchors.fill: parent; color: "#1c0d17"; Text { anchors.centerIn: parent; color: "white"; font.pixelSize: 26; horizontalAlignment: Text.AlignHCenter; text: "Casi listo\nAl terminar, sacá el USB y reiniciá" } } }
}
