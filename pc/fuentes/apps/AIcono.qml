import QtQuick
// Como se ve cada cosa: carpeta de color, miniatura u hoja con su tipo.
Item { id: i; property var f; property real lado: 92; property string mini: ""
    readonly property string t: f ? app.tipo(f) : ""; readonly property string e: f ? app.ext(f).split(".").pop() : ""
    readonly property color tono: { if (!f) return "#d08a16"; const c = app.colores[f.q]; if (c) return c; if (!f.d) return app.tonos[t] || "#6d6a80"; const s = app.secciones.find(x => x.ruta === f.r && x.ruta !== app.casa); return s ? s.tono : "#d08a16" }
    width: lado; height: lado * 0.78
    Image { visible: !!i.f && i.f.d; anchors.centerIn: parent; width: i.lado * 0.82; height: width * 0.78; sourceSize: Qt.size(Math.ceil(width * 2), Math.ceil(height * 2)); smooth: true
        source: visible ? "data:image/svg+xml;utf8," + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 90 70"><path d="M2 10q0-7 7-7h20q4 0 6 3l4 6h42q7 0 7 7v20H2z" fill="' + String(Qt.darker(i.tono, 1.3)) + '"/><path d="M2 24q0-6 6-6h74q6 0 6 6v36q0 7-7 7H9q-7 0-7-7z" fill="' + String(i.tono) + '"/><path d="M2 36c18-9 30-5 44-1s28 3 42-5V24q0-6-6-6H8q-6 0-6 6z" fill="#fff" fill-opacity=".2"/><path d="M3 24q0-5 5-5h74q5 0 5 5" fill="none" stroke="#fff" stroke-opacity=".85" stroke-width="1.8" stroke-linecap="round"/></svg>') : "" }
    Item { visible: !!i.f && !i.f.d && i.mini !== ""; anchors.centerIn: parent; width: i.lado; height: i.lado * 0.72
        Redonda { anchors.fill: parent; radio: 10; fuente: i.mini } Rectangle { anchors.fill: parent; radius: 10; color: "transparent"; border.width: 2; border.color: "#d9ffffff" }
        Rectangle { visible: i.t === "video"; anchors.centerIn: parent; width: 28; height: 28; radius: 14; color: "#a6150a20"; Signo { anchors.centerIn: parent; nombre: "toca"; tam: 17 } } }
    Loseta { visible: i.lado < 60 && !!i.f && !i.f.d && i.mini === ""; anchors.centerIn: parent; lado: i.lado * 0.78; glifo: i.t || "hoja2"; tono: i.tono }
    Rectangle { visible: i.lado >= 60 && !!i.f && !i.f.d && i.mini === ""; anchors.centerIn: parent; height: i.lado * 0.76; width: height * 0.79; radius: 9; border.width: 1; border.color: "#80ffffff"; gradient: Gradient { GradientStop { position: 0; color: "#f7f3fa" } GradientStop { position: 1; color: "#cfc7d8" } }
        Glifo { visible: i.t !== ""; nombre: i.t; tinta: i.tono; tam: i.lado * 0.27; grosor: 2; anchors { horizontalCenter: parent.horizontalCenter; top: parent.top; topMargin: i.lado * 0.11 } }
        Rectangle { visible: i.e !== "" && i.e.length < 9; anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom; bottomMargin: i.lado * 0.09 } width: Math.min(parent.width - 6, te.implicitWidth + 12); height: i.lado * 0.21; radius: 5; color: i.tono; Letra { id: te; anchors.centerIn: parent; width: Math.min(implicitWidth, parent.width - 4); text: i.e === "appimage" ? "APP" : i.e.toUpperCase(); font.pixelSize: Math.max(9, i.lado * 0.125); font.weight: Font.Bold } } }
    Rectangle { visible: !!i.f && !!i.f.q && !i.f.d && !!app.colores[i.f.q]; anchors { right: parent.right; top: parent.top } width: 14; height: 14; radius: 7; color: i.tono; border.width: 2; border.color: "#fff" }
    Glifo { visible: !!i.f && i.f.e === true; anchors { left: parent.left; bottom: parent.bottom } nombre: "adelante"; tam: 16; grosor: 3 }
}
