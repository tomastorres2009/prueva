import QtQuick
import QtQuick.Layouts
Hoja {
    izquierda: Tarjeta { titulo: "Novedades de la 0.8"
        Repeater { model: ["Modos: el escritorio cambia entero de un toque", "Escritorio Gaming con tus juegos", "Widgets de apps en la pantalla de bloqueo", "Todo desde la terminal con «onda»", "Internet: consumo y velocidad", "Ventana con una mano: Windows + Z"]
            Fila { required property string modelData; dice: modelData } } }
    derecha: [ Tarjeta { titulo: "Quién la hace"
        Fila { dice: "Creador"; valor: "Tomás Torres" }
        Fila { dice: "Base"; valor: "Debian 13 y KDE Plasma" } },
      Tarjeta { titulo: "Participa"
        Fila { dice: "Ver el código"; flecha: true; onToque: Qt.openUrlExternally("https://github.com/tomastorres2009/prueva/tree/onda") }
        Fila { dice: "Reportar un error"; flecha: true; onToque: Qt.openUrlExternally("https://github.com/tomastorres2009/prueva/issues/new") }
        Fila { dice: "Preparar datos para un reporte"; abajo: "Revisa el equipo y arma un resumen"; flecha: true; onToque: sis.abre(["gtk-launch", "onda-revisar"]) } } ]
}
