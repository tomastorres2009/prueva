import QtQuick
// Un modelo en un renglón.
Rectangle { id: f; property var m; property string titulo
    readonly property var como: app.veces[m.cabe]
    height: 76; radius: 20; color: "#1fffffff"; border.width: 1; border.color: "#40ffffff"
    Column { x: 22; anchors.verticalCenter: parent.verticalCenter; spacing: 2; width: f.width * 0.45 - 30
        Letra { width: parent.width; text: f.titulo ? f.titulo : f.m.nombre + (f.m.tam ? " " + f.m.tam : ""); font.pixelSize: 16; font.weight: Font.DemiBold }
        Letra { width: parent.width; text: f.titulo ? f.m.nombre + " " + f.m.tam + ". " + f.m.dice : f.m.dice; font.pixelSize: 13 } }
    Letra { x: f.width * 0.45; anchors.verticalCenter: parent.verticalCenter; text: app.gb(f.m.peso); font.weight: Font.DemiBold }
    Row { x: f.width * 0.45 + 84; anchors.verticalCenter: parent.verticalCenter; spacing: 9; visible: width < f.width - x - bo.width - 24
        Rectangle { width: 10; height: 10; radius: 5; color: f.como[1]; anchors.verticalCenter: parent.verticalCenter }
        Letra { text: f.m.vel ? "Unas " + Math.round(f.m.vel) + " palabras por segundo" : f.m.cabe === "completo" ? "Rápido" : f.m.cabe === "procesador" || f.m.cabe === "casi" ? "Va bien" : f.m.cabe === "mitad" ? "Más lento" : f.m.cabe === "lento" ? "Lento" : "No para esta PC"; font.pixelSize: 14 } }
    IaBoton { id: bo; anchors { right: parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter } width: implicitWidth; m: f.m }
}
