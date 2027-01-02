import QtQuick
import QtQuick.Layouts
Hoja {
    izquierda: Tarjeta { titulo: "Novedades de la 0.31"
        Repeater { model: ["Traer de Windows abre los discos con BitLocker. Antes rechazaba la clave aunque estuviera bien", "Te dice cuál de tus claves de Microsoft es, y si copiaste mal un número te señala el grupo", "También trae lo que OneDrive guardó en su carpeta: documentos, imágenes y escritorio", "El disco de Windows abre desde Archivos, siempre solo para leer"]
            Item { required property string modelData; required property int index; Layout.fillWidth: true; implicitHeight: nl.implicitHeight + 22; Rectangle { visible: parent.index > 0; width: parent.width; height: 1; color: "#1cffffff" } Letra { id: nl; y: 11; width: parent.width; wrapMode: Text.Wrap; text: parent.modelData } } } }
    derecha: [ Tarjeta { titulo: "Quién la hace"
        Fila { dice: "Creador"; valor: "Tomás Torres" }
        Fila { dice: "Base"; valor: "Debian 13 y KDE Plasma" } },
      Tarjeta { titulo: "Participa"
        Fila { dice: "Ver el código"; flecha: true; onToque: Qt.openUrlExternally("https://github.com/tomastorres2009/prueva/tree/onda") }
        Fila { dice: "Reportar un error"; flecha: true; onToque: Qt.openUrlExternally("https://github.com/tomastorres2009/prueva/issues/new") }
        Fila { dice: "Preparar datos para un reporte"; abajo: "Revisa el equipo y arma un resumen"; flecha: true; onToque: { app.codigoYa = true; app.vaA("equipo") } } } ]
}
