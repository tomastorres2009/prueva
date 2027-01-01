import QtQuick
import QtQuick.Layouts
Hoja {
    id: h
    readonly property string rutaFps: sis.casa() + "/.config/plasma-workspace/env/onda-fps.sh"
    izquierda: [
        Tarjeta { titulo: "Tu PC al jugar"
            Fila { linea: false; dice: "Silencioso, Equilibrado o Turbo"; abajo: "Con ventiladores, gráficas y luces"; flecha: true; onToque: ventana.irA("k-pc") }
            Fila { dice: "Un modo para cada situación"; abajo: "Enchufada, con batería o batería baja"; flecha: true; onToque: ventana.irA("bateria") }
            Fila { dice: "Ver qué está abierto"; flecha: true; onToque: sis.abre(["onda-tareas"]) } }
    ]
    derecha: [
        Tarjeta { titulo: "Juegos"
            Fila { dice: "Modo Gaming"; valor: "Cambia todo el aspecto"; flecha: true; onToque: ventana.pagina = "modos" }
            FilaSi { dice: "Modo juego automático"; abajo: "En pantalla completa apaga el vidrio y el video"; archivo: "ondarc"; grupo: "Juegos"; clave: "auto"; defecto: true; onCambia: v => sis.ponOnda("Juegos", "auto", v) }
            Fila { dice: "Barra de juego"; valor: "Windows + G"; flecha: true; onToque: sis.llama("org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Barra") }
            FilaSi { dice: "Mostrar FPS en los juegos"; abajo: "Desde la próxima vez que entres"; puesto: sis.existe(h.rutaFps); onCambia: v => { puesto = v
                sis.corre(v ? "mkdir -p ~/.config/plasma-workspace/env && printf 'export MANGOHUD=1\\n' > ~/.config/plasma-workspace/env/onda-fps.sh" : "rm -f ~/.config/plasma-workspace/env/onda-fps.sh") } }
            Fila { dice: "Steam"; valor: "Abrir"; flecha: true; onToque: sis.abre(["/usr/games/steam"]) }
            Fila { dice: "Control como teclado y mouse"; abajo: "Para juegos que no lo entienden"; flecha: true; onToque: ventana.pagina = "mando" }
            Fila { dice: "Probar un control"; abajo: "Mira si cada botón responde"; flecha: true; onToque: ventana.pagina = "mando" } }
    ]
}
