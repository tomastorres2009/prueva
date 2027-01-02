import QtQuick
import QtQuick.Layouts
Hoja {
    izquierda: Tarjeta { titulo: "Novedades de la 0.29"
        Repeater { model: ["Buscar tiene su propio panel: sugeridos, ajustes de un toque y tus apps. Escribes en la misma barra", "Ajustes con tu foto y el botón Inicio siempre a la vista, y una portada con lo que más cambias", "Archivos con Inicio: acceso rápido, recientes, favoritos y lo que te llega. Cortar, ordenar, ver y filtrar en la barra", "En la barra: ver las ventanas abiertas, emojis e idioma del teclado", "Suspender siempre responde: si tu PC no sabe despertar, te pregunta qué hacer", "Tienda propia: busca un programa como lo dirías tú, mira sus fotos y cuánto pesa, e instálalo", "Textos, para escribir y abrir código: pestañas, colores, buscar y cambiar. Si cierras sin guardar, no se pierde", "PDF se lee aquí mismo: páginas, índice, buscar, imprimir y firmar. Recuerda en qué página ibas", "Reproductor de video: subtítulos, velocidad, ventanita encima de todo y sigue donde lo dejaste", "Onda gasta casi la mitad de memoria al encender", "La entrada con PIN ya no muestra un teclado: escribes los números y entra solo", "Lo que tenías fijado en la barra cambia solo a las apps nuevas", "Un cambio hecho justo antes de cerrar una ventana ya no se pierde"]
            Item { required property string modelData; required property int index; Layout.fillWidth: true; implicitHeight: nl.implicitHeight + 22; Rectangle { visible: parent.index > 0; width: parent.width; height: 1; color: "#1cffffff" } Letra { id: nl; y: 11; width: parent.width; wrapMode: Text.Wrap; text: parent.modelData } } } }
    derecha: [ Tarjeta { titulo: "Quién la hace"
        Fila { dice: "Creador"; valor: "Tomás Torres" }
        Fila { dice: "Base"; valor: "Debian 13 y KDE Plasma" } },
      Tarjeta { titulo: "Participa"
        Fila { dice: "Ver el código"; flecha: true; onToque: Qt.openUrlExternally("https://github.com/tomastorres2009/prueva/tree/onda") }
        Fila { dice: "Reportar un error"; flecha: true; onToque: Qt.openUrlExternally("https://github.com/tomastorres2009/prueva/issues/new") }
        Fila { dice: "Preparar datos para un reporte"; abajo: "Revisa el equipo y arma un resumen"; flecha: true; onToque: { app.codigoYa = true; app.vaA("equipo") } } } ]
}
