import QtQuick
// Un modelo recomendado, en grande.
Rectangle { id: t; property var m; property string titulo; property bool fuerte: false
    readonly property var como: app.veces[m.cabe]
    height: 300; radius: 22; color: fuerte ? "#38ffffff" : "#1fffffff"; border.width: 1; border.color: fuerte ? "#b0ffffff" : "#40ffffff"
    Letra { x: 22; y: 18; text: t.titulo; font.pixelSize: 14; opacity: 0.94 }
    Letra { id: n; x: 22; y: 42; text: t.m.nombre; font.pixelSize: 24; font.weight: Font.DemiBold; width: Math.min(implicitWidth, t.width - 44 - tm.width - pe.width - 20) }
    Letra { id: tm; anchors { left: n.right; leftMargin: 8; baseline: n.baseline } text: t.m.tam; font.pixelSize: 16; opacity: 0.9 }
    Letra { id: pe; anchors { right: parent.right; rightMargin: 22; baseline: n.baseline } text: app.gb(t.m.peso); font.weight: Font.DemiBold }
    Letra { x: 22; y: 82; width: t.width - 44; wrapMode: Text.Wrap; maximumLineCount: 3; font.pixelSize: 14; lineHeight: 1.15; text: t.m.dice }
    Flow { x: 22; y: 148; width: t.width - 44; height: 27; clip: true; spacing: 7
        Repeater { model: t.m.sabe; Rectangle { required property string modelData; width: c.implicitWidth + 20; height: 26; radius: 13; color: "#26ffffff"; Letra { id: c; anchors.centerIn: parent; text: parent.modelData; font.pixelSize: 13 } } } }
    Rectangle { x: 22; y: 192; width: t.width - 44; height: 6; radius: 3; color: "#33ffffff"; Rectangle { height: 6; radius: 3; color: t.como[1]; width: parent.width * Math.min(1, t.m.usa / Math.max(0.1, app.d.pc.paraGpu || app.d.pc.paraRam)) } }
    Letra { x: 22; y: 206; width: t.width - 44; font.pixelSize: 13; text: t.m.vel ? "Unas " + Math.round(t.m.vel) + " palabras por segundo" : t.como[0] }
    IaBoton { x: 22; y: 244; width: t.width - 44; m: t.m; ancho: true }
}
