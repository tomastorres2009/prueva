import QtQuick
// Foto de perfil redonda; sin foto, la primera letra.
Rectangle {
    id: c; property string nombre; property string foto; property real lado: 64; property color tono: ventana.acento
    width: lado; height: lado; radius: lado / 2; color: tono; border.width: 1; border.color: "#59ffffff"
    Letra { visible: !c.foto; color: "white"; anchors.centerIn: parent; text: c.nombre.charAt(0).toUpperCase(); font.pixelSize: c.lado * 0.43; font.weight: Font.DemiBold }
    Redonda { visible: c.foto !== ""; anchors.fill: parent; anchors.margins: 1; radio: c.lado / 2; fuente: c.foto ? "file://" + c.foto.split("/").map(encodeURIComponent).join("/") : "" }
}
