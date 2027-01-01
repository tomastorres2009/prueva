import QtQuick
import QtQuick.Layouts
// Lo que la pagina tiene para decir: aparece con suavidad y se va si no hay nada.
Pliegue { id: d; property string texto: ""; property bool bien: false; property string ultimo: ""
    onTextoChanged: if (texto) ultimo = texto
    abierto: texto !== ""
    Rectangle { Layout.fillWidth: true; implicitHeight: t.implicitHeight + 22; radius: 14; color: d.bien ? "#4d1f8a66" : "#4dc0392b"; border.width: 1; border.color: "#40ffffff"
        Letra { id: t; x: 16; y: 11; width: parent.width - 32; wrapMode: Text.Wrap; text: d.ultimo; font.pixelSize: 14; Accessible.role: Accessible.AlertMessage } }
}
