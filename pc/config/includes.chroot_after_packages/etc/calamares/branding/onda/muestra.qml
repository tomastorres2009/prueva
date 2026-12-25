import QtQuick 2.15
import calamares.slideshow 1.0
Presentation {
    id: p
    function onActivate() {}
    function onLeave() {}
    Rectangle { anchors.fill: parent; z: -1; color: "#1c0d17" }
    Timer { interval: 9000; running: p.activatedInCalamares; repeat: true; onTriggered: p.goToNextSlide() }
    component Lamina: Slide { id: l; property string titulo; property string texto; property var dibujos: []
        Image { anchors.fill: parent; source: "file:///usr/share/wallpapers/Onda-Atardecer/contents/images/2560x1440.jpg"; fillMode: Image.PreserveAspectCrop; sourceSize.width: 1280; opacity: 0.55 }
        Column { anchors.centerIn: parent; width: parent.width * 0.86; spacing: 18
            Row { anchors.horizontalCenter: parent.horizontalCenter; spacing: 18; Repeater { model: l.dibujos; Image { width: 78; height: 78; sourceSize: Qt.size(156, 156); source: "file:///usr/share/icons/Onda/scalable/apps/" + modelData + ".svg" } } }
            Text { width: parent.width; wrapMode: Text.WordWrap; horizontalAlignment: Text.AlignHCenter; color: "white"; font.family: "Onest"; font.pixelSize: 28; font.weight: Font.DemiBold; text: l.titulo }
            Text { width: parent.width; wrapMode: Text.WordWrap; horizontalAlignment: Text.AlignHCenter; color: "white"; font.family: "Onest"; font.pixelSize: 18; lineHeight: 1.25; text: l.texto } } }
    Lamina { titulo: "Se está copiando Onda"; texto: "Tarda entre 10 y 20 minutos. Deja la PC enchufada y no la apagues."; dibujos: ["onda"] }
    Lamina { titulo: "Al terminar, reinicia"; texto: "Si instalaste al lado de Windows, al encender eliges con cuál entrar. Windows y tus archivos quedan donde estaban."; dibujos: ["onda", "preferences-system"] }
    Lamina { titulo: "Lo primero, Bienvenida"; texto: "Revisa que todo ande, trae tus archivos de Windows y prepara tus juegos."; dibujos: ["onda-bienvenida", "onda-archivos", "onda-gaming"] }
    Lamina { titulo: "Di «Oye Esparki»"; texto: "Abre apps, cambia ajustes, busca y te avisa. Tu voz se entiende dentro de la PC."; dibujos: ["onda-esparki"] }
    Lamina { titulo: "Todo con el teclado"; texto: "Windows abre el menú. Windows + G, la barra de juego. Windows + V, lo que copiaste. Windows + Espacio, Esparki."; dibujos: ["onda-portapapeles", "onda-calculadora", "onda-tareas"] }
    Lamina { titulo: "Si algo se daña, vuelve atrás"; texto: "Onda guarda puntos del sistema sola. En Defensa, Volver atrás, regresas al día en que todo servía."; dibujos: ["onda-defensa"] }
}
