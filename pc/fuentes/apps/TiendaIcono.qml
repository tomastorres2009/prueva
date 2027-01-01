import QtQuick
Item { id: t
    property string i; property real lado: 52; width: lado; height: lado
    Image { id: f; anchors.fill: parent; source: t.i && app.iconos ? sis.direccion(app.iconos + "/" + t.i + ".png") : ""; sourceSize: Qt.size(128, 128); asynchronous: true; mipmap: true; fillMode: Image.PreserveAspectFit; visible: status === Image.Ready }
    Image { id: r; anchors.fill: parent; source: f.status === Image.Error ? "https://dl.flathub.org/media/icons/128x128/" + t.i + ".png" : ""; asynchronous: true; mipmap: true; fillMode: Image.PreserveAspectFit; visible: status === Image.Ready }
    Loseta { visible: !f.visible && !r.visible; lado: t.lado; glifo: "apps"; tono: "#50505e" }
}
