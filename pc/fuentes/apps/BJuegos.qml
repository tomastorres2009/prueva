import QtQuick
import QtQuick.Layouts
Hoja {
    arriba: BNota {}
    izquierda: [
        Tienda1 { dice: "Steam"; sub: "Con Proton para los de Windows"; glifo: "juego"; tono: "#1c5a9c"; esta: true; abre: ["steam"] },
        Tienda1 { dice: "Lutris"; sub: "Rockstar, EA, Ubisoft y más"; glifo: "juego"; tono: "#c4702a"; esta: true; abre: ["lutris"] },
        Tienda1 { dice: "Proton GE"; sub: "Más juegos compatibles"; glifo: "rayo"; tono: "#6b45a8"; flat: "com.vysp3r.ProtonPlus" } ]
    derecha: [
        Tienda1 { dice: "Heroic"; sub: "Epic, GOG y Amazon"; glifo: "estrella"; tono: "#8a2850"; flat: "com.heroicgameslauncher.hgl" },
        Tienda1 { dice: "Minecraft"; sub: "Con Prism Launcher"; glifo: "caja"; tono: "#3f8a3a"; flat: "org.prismlauncher.PrismLauncher" },
        Tarjeta { titulo: "Mientras juegas"
            FilaSi { dice: "Modo juego automático"; abajo: "En pantalla completa apaga el vidrio y el video"; archivo: "ondarc"; grupo: "Juegos"; clave: "auto"; defecto: true; onCambia: v => sis.ponOnda("Juegos", "auto", v) }
            Fila { dice: "Ver los FPS"; valor: "Mayús derecha + F12"; abajo: "En Steam: mangohud %command%" } } ]
}
