import QtQuick
import QtQuick.Layouts
Hoja {
    izquierda: Tarjeta { titulo: "Novedades de la 0.29"
        Repeater { model: ["Instalador nuevo, hecho para Onda: te muestra el disco dibujado, dice qué se borra y qué no, y avisa si falta espacio antes de empezar", "La isla se recoge en una línea cuando una ventana llega arriba, y baja si acercas el puntero. Se cambia en Ajustes, La isla", "Chrome, Firefox, LibreOffice y los demás programas abren y guardan archivos con la misma ventana de Onda", "LibreOffice vuelve a guardar: mostraba la ventana y no guardaba nada", "Traer de Windows abre los discos con BitLocker: dice cuál de tus claves es y avisa si copiaste mal un número", "En esa ventana el teclado ya funciona sin tocar antes, y los archivos salen con su terminación aunque no la escribas", "Firefox no manda datos de uso ni abre avisos en inglés", "La tecla Tab pasa de una casilla a otra en todas las apps"]
            Item { required property string modelData; required property int index; Layout.fillWidth: true; implicitHeight: nl.implicitHeight + 22; Rectangle { visible: parent.index > 0; width: parent.width; height: 1; color: "#1cffffff" } Letra { id: nl; y: 11; width: parent.width; wrapMode: Text.Wrap; text: parent.modelData } } } }
    derecha: [ Tarjeta { titulo: "Quién la hace"
        Fila { dice: "Creador"; valor: "Tomás Torres" }
        Fila { dice: "Base"; valor: "Debian 13 y KDE Plasma" } },
      Tarjeta { titulo: "Participa"
        Fila { dice: "Ver el código"; flecha: true; onToque: Qt.openUrlExternally("https://github.com/tomastorres2009/prueva/tree/onda") }
        Fila { dice: "Reportar un error"; flecha: true; onToque: Qt.openUrlExternally("https://github.com/tomastorres2009/prueva/issues/new") }
        Fila { dice: "Preparar datos para un reporte"; abajo: "Revisa el equipo y arma un resumen"; flecha: true; onToque: { app.codigoYa = true; app.vaA("equipo") } } } ]
}
