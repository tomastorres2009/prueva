import QtQuick
import QtQuick.Layouts
Hoja {
    izquierda: Tarjeta { titulo: "Novedades de la 0.23"
        Repeater { model: ["Menú de encendido con letras suaves y el logo nítido", "La primera vez, Onda te recibe y te cuenta qué está preparando, en vez de una pantalla negra", "Desbloquea con PIN o con patrón, además de tu contraseña: Ajustes, Bloqueo y seguridad", "Menú de inicio con tu celular al lado: batería, avisos, hacerlo sonar", "Caja «Buscar» en la barra y el tiempo en la esquina izquierda", "Buscar muestra la app en grande, con abrir, fijar y desinstalar; y ya encuentra tus documentos", "Barra de Transparencia: ventanas, menús, barra y programas a la vez", "Desenfoque y Esquinas redondas cambian al momento", "Elegir y guardar archivos con la ventana de Onda, en todos los programas", "Botones de ventana ─ ☐ ✕ como en Windows, y la bandeja en una fila", "Apagar sale pegado al botón, al instante", "Alt + 64 escribe @, y los demás códigos de Windows", "«Oye Esparki» te oye aunque hables bajito", "Los comandos de Windows sirven en la Terminal: dir, ipconfig, tasklist, notepad… Escribe help", "Biblioteca de IA: modelos que corren en tu PC, sin internet, y cuáles le van a tu gráfica", "Esparki puede pensar con un modelo de tu PC", "Desliza cuatro dedos y captura la pantalla; déjalos quietos y elige qué parte", "Marca la captura: flechas, texto, números y tapar lo privado", "Página larga: baja por una página y queda en una sola imagen", "Copia, traduce o pregunta por lo que se ve en una captura", "Graba la pantalla con sonido y micrófono, con el tiempo en la isla", "La captura queda en la isla: arrástrala a cualquier app", "Poner Onda de nuevo sin perder tus archivos, desde el instalador", "La ola de Esparki se mueve con la voz", "Alt + Enter y Mayús + Supr en Archivos", "El celular oye en su propia isla, y el teclado ya no tapa donde escribes"]
            Fila { required property string modelData; dice: modelData } } }
    derecha: [ Tarjeta { titulo: "Quién la hace"
        Fila { dice: "Creador"; valor: "Tomás Torres" }
        Fila { dice: "Base"; valor: "Debian 13 y KDE Plasma" } },
      Tarjeta { titulo: "Participa"
        Fila { dice: "Ver el código"; flecha: true; onToque: Qt.openUrlExternally("https://github.com/tomastorres2009/prueva/tree/onda") }
        Fila { dice: "Reportar un error"; flecha: true; onToque: Qt.openUrlExternally("https://github.com/tomastorres2009/prueva/issues/new") }
        Fila { dice: "Preparar datos para un reporte"; abajo: "Revisa el equipo y arma un resumen"; flecha: true; onToque: { app.codigoYa = true; app.pagina = "equipo" } } } ]
}
