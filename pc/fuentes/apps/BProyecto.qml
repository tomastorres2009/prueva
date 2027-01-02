import QtQuick
import QtQuick.Layouts
Hoja { id: h
    property string apoyo: String(sis.lee("ondarc", "Apoyo", "enlace", ""))      // el enlace de donaciones va en /etc/xdg/ondarc; sin el, la fila no sale
    izquierda: Tarjeta { titulo: "Novedades de la 0.31"
        Repeater { model: ["Chrome, Claude y VS Code se ponen con un toque, desde el sitio oficial de cada uno", "Reconoce la gráfica de cualquier PC: Intel, AMD y NVIDIA nuevas o viejas", "Usa menos memoria al encender", "Traer de Windows abre los discos con BitLocker, te dice cuál de tus claves es y qué número está mal", "También trae lo que OneDrive guardó en su carpeta"]
            Item { required property string modelData; required property int index; Layout.fillWidth: true; implicitHeight: nl.implicitHeight + 22; Rectangle { visible: parent.index > 0; width: parent.width; height: 1; color: "#1cffffff" } Letra { id: nl; y: 11; width: parent.width; wrapMode: Text.Wrap; text: parent.modelData } } } }
    derecha: [ Tarjeta { titulo: "Quién la hace"
        Fila { dice: "Creador"; valor: "Tomás Torres" }
        Fila { dice: "Base"; valor: "Debian 13 y KDE Plasma" } },
      Tarjeta { titulo: "Participa"
        Fila { visible: h.apoyo.startsWith("https://"); dice: "Apoya a Onda"; abajo: "Donar es opcional. Onda es gratis"; flecha: true; onToque: Qt.openUrlExternally(h.apoyo) }
        Fila { dice: "Ver el código"; flecha: true; onToque: Qt.openUrlExternally("https://github.com/tomastorres2009/prueva/tree/onda") }
        Fila { dice: "Reportar un error"; flecha: true; onToque: Qt.openUrlExternally("https://github.com/tomastorres2009/prueva/issues/new") }
        Fila { dice: "Preparar datos para un reporte"; abajo: "Revisa el equipo y arma un resumen"; flecha: true; onToque: { app.codigoYa = true; app.vaA("equipo") } } } ]
}
