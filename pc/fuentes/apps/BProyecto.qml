import QtQuick
import QtQuick.Layouts
Hoja {
    izquierda: Tarjeta { titulo: "Novedades de la 0.12"
        Repeater { model: ["Archivos: pestañas, doble panel, vista previa y deshacer", "Qué ocupa espacio, con repetidos y descargas viejas", "Centro de tu PC: ventiladores, luces y sonido envolvente", "Todo obedece al comando onda, a Esparki y al teclado", "Windows + flecha: elige qué va en la otra mitad", "División de pantalla: arrastra una ventana hacia arriba", "Repisa: suelta archivos en la isla y sácalos en otra ventana", "Tareas: qué está abierto y cuánto gasta", "Widgets que se tocan: música, pendientes, clima y más", "Animaciones: completas, ligeras o ninguna", "Galería y Música de Onda", "Tu cuenta de Frecuencia, lista para conectar"]
            Fila { required property string modelData; dice: modelData } } }
    derecha: [ Tarjeta { titulo: "Quién la hace"
        Fila { dice: "Creador"; valor: "Tomás Torres" }
        Fila { dice: "Base"; valor: "Debian 13 y KDE Plasma" } },
      Tarjeta { titulo: "Participa"
        Fila { dice: "Ver el código"; flecha: true; onToque: Qt.openUrlExternally("https://github.com/tomastorres2009/prueva/tree/onda") }
        Fila { dice: "Reportar un error"; flecha: true; onToque: Qt.openUrlExternally("https://github.com/tomastorres2009/prueva/issues/new") }
        Fila { dice: "Preparar datos para un reporte"; abajo: "Revisa el equipo y arma un resumen"; flecha: true; onToque: sis.abre(["gtk-launch", "onda-revisar"]) } } ]
}
