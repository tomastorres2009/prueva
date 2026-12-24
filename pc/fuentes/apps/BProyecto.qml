import QtQuick
import QtQuick.Layouts
Hoja {
    izquierda: Tarjeta { titulo: "Novedades de la 0.11"
        Repeater { model: ["División de pantalla: arrastra una ventana hacia arriba", "Repisa: suelta archivos en la isla y sácalos en otra ventana", "Widgets que se tocan: música, pendientes, clima y más", "Animaciones: completas, ligeras o ninguna", "Tareas: qué está abierto y cuánto gasta", "Galería: tus fotos por mes, editar y leer su texto", "Música: con letra, y sonido en varias salidas a la vez", "Menú de inicio a tu gusto, con carpetas", "Dock que crece, rebota y muestra tus ventanas", "Temas: vidrio líquido, clásico, minimalista o el tuyo", "Gaming a pantalla completa, con control", "Centro de seguridad y volver atrás"]
            Fila { required property string modelData; dice: modelData } } }
    derecha: [ Tarjeta { titulo: "Quién la hace"
        Fila { dice: "Creador"; valor: "Tomás Torres" }
        Fila { dice: "Base"; valor: "Debian 13 y KDE Plasma" } },
      Tarjeta { titulo: "Participa"
        Fila { dice: "Ver el código"; flecha: true; onToque: Qt.openUrlExternally("https://github.com/tomastorres2009/prueva/tree/onda") }
        Fila { dice: "Reportar un error"; flecha: true; onToque: Qt.openUrlExternally("https://github.com/tomastorres2009/prueva/issues/new") }
        Fila { dice: "Preparar datos para un reporte"; abajo: "Revisa el equipo y arma un resumen"; flecha: true; onToque: sis.abre(["gtk-launch", "onda-revisar"]) } } ]
}
