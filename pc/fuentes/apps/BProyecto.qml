import QtQuick
import QtQuick.Layouts
Hoja {
    izquierda: Tarjeta { titulo: "Novedades de la 0.13"
        Repeater { model: ["Frecuencia viene instalada, con sus avisos y llamadas", "Chrome y las demás apps abren mucho más rápido", "Portapapeles: todo lo que copiaste, con Windows + V", "Saca el texto de cualquier cosa en la pantalla", "Gestos del panel táctil con tres y cuatro dedos", "Calculadora que pasa pesos a dólares", "Alarmas que suenan con la ventana cerrada", "Calendario con los festivos de Colombia", "Notas que se pegan en la pantalla", "Grabadora que escribe lo que se dijo, sin internet", "Clima de tu ciudad por horas y por días", "Traductor de español e inglés sin internet", "Cámara con fotos, videos y códigos QR", "Subtítulos en vivo en la isla, con el inglés en español", "Copias de tus archivos en otro disco", "Quedarte solo con Onda cuando quieras borrar Windows", "Las versiones nuevas de Onda se descargan solas", "Todo esto también por voz y con el comando onda"]
            Fila { required property string modelData; dice: modelData } } }
    derecha: [ Tarjeta { titulo: "Quién la hace"
        Fila { dice: "Creador"; valor: "Tomás Torres" }
        Fila { dice: "Base"; valor: "Debian 13 y KDE Plasma" } },
      Tarjeta { titulo: "Participa"
        Fila { dice: "Ver el código"; flecha: true; onToque: Qt.openUrlExternally("https://github.com/tomastorres2009/prueva/tree/onda") }
        Fila { dice: "Reportar un error"; flecha: true; onToque: Qt.openUrlExternally("https://github.com/tomastorres2009/prueva/issues/new") }
        Fila { dice: "Preparar datos para un reporte"; abajo: "Revisa el equipo y arma un resumen"; flecha: true; onToque: { app.codigoYa = true; app.pagina = "equipo" } } } ]
}
