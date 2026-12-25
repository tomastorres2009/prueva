import QtQuick
import QtQuick.Layouts
// Copias de los archivos en otro disco. «Volver atrás» cuida el sistema; esto cuida lo tuyo.
Hoja { id: h
    property var d: ({}); property var discos: null; property string paso: ""; property real va: 0; property string error: ""; property bool elige: false
    readonly property var py: ["/usr/bin/python3", "-I", "/usr/lib/onda/copias.py"]
    function gb(b) { return b >= 1e12 ? (b / 1e12).toFixed(1).replace(".", ",") + " TB" : Math.round(b / 1e9) + " GB" }
    function manda(a, cb) { sis.ejecuta(py.concat(a), t => { let r = {}; try { r = JSON.parse(t.trim().split("\n").pop()) } catch (e) { } if (r.error) h.error = r.error; if (cb) cb(r) }) }
    function lee() { manda(["estado"], r => { h.d = r; if (r.va && !h.paso) h.paso = "Copiando" }) } function busca() { manda(["discos"], r => h.discos = r.l || []) }
    function ahora() { error = ""; paso = "Preparando"; va = 0; sis.sigue("copias", py.concat(["ahora"])) }
    Component.onCompleted: { lee(); busca() } Timer { interval: 5000; repeat: true; running: app.visible && h.paso === ""; onTriggered: { h.lee(); if (!h.d.uuid || h.elige) h.busca() } }
    Connections { target: sis
        function onLinea(id, t) { if (id !== "copias" || t[0] !== "{") return; const r = JSON.parse(t); if (r.error) h.error = r.error; else if (r.paso) { h.paso = r.paso; h.va = r.va } }
        function onTermino(id, c) { if (id === "copias") { h.paso = ""; h.lee() } } }
    arriba: Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 118; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#40ffffff"
        Loseta { id: lo; x: 20; lado: 58; glifo: "disco"; tono: "#1f8a66"; anchors.verticalCenter: parent.verticalCenter }
        Column { anchors { left: lo.right; leftMargin: 18; right: bo.left; rightMargin: 14; verticalCenter: parent.verticalCenter } spacing: 3
            Letra { width: parent.width; font.pixelSize: 21; font.weight: Font.DemiBold; text: h.paso ? h.paso : !h.d.uuid ? "Guarda tus archivos en otro disco" : h.d.ultima ? "Última copia: " + app.cuando(h.d.ultima) : "Falta la primera copia" }
            Letra { visible: !h.paso; width: parent.width; font.pixelSize: 14; opacity: 0.9; wrapMode: Text.WordWrap; maximumLineCount: 2; color: h.error ? "#ffd0c8" : "#ffffff"; text: h.error || (!h.d.uuid ? "Si esta PC se daña o se pierde, lo tuyo sigue a salvo." : !h.d.conectado ? "Conecta «" + h.d.nombre + "»" + (h.d.solas ? " y se hace sola" : "") : h.d.sin ? h.d.sin + " archivos no se dejaron leer" : "En «" + h.d.nombre + "»") }
            Rectangle { visible: h.paso !== ""; width: parent.width; height: 6; radius: 3; color: "#38ffffff"; Rectangle { height: 6; radius: 3; color: app.acento; width: parent.width * h.va; Behavior on width { NumberAnimation { duration: 300 } } } } }
        Boton { id: bo; visible: !!h.d.uuid; anchors { right: parent.right; rightMargin: 20; verticalCenter: parent.verticalCenter } dice: h.paso ? "Parar" : "Copiar ahora"; fuerte: !h.paso; enabled: h.paso !== "" || !!h.d.conectado; onToque: h.paso ? sis.para("copias") : h.ahora() } }
    izquierda: [
        Tarjeta { visible: !h.d.uuid || h.elige; titulo: "Elige el disco"
            Repeater { model: h.discos || []; Fila { required property var modelData; required property int index; linea: index > 0; dice: modelData.nombre; abajo: (modelData.fijo ? "Otro disco de esta PC, " : "Por USB, ") + (modelData.libre === null ? h.gb(modelData.total) : h.gb(modelData.libre) + " libres de " + h.gb(modelData.total)); Boton { dice: "Usar este"; fuerte: true; onToque: h.manda(["pon", modelData.uuid], r => { h.elige = false; h.lee() }) } } }
            Letra { visible: !!h.discos && !h.discos.length; Layout.fillWidth: true; Layout.bottomMargin: 12; wrapMode: Text.WordWrap; font.pixelSize: 14; text: "Conecta una USB o un disco externo y aparece aquí. No se borra nada de lo que tenga." } },
        Tarjeta { visible: !!h.d.uuid && !h.elige; titulo: "Tu copia"
            FilaSi { linea: false; dice: "Copiar sola cada día"; abajo: "Cuando el disco esté conectado"; puesto: !!h.d.solas; onCambia: v => h.manda(["solas", v ? "si" : "no"], () => h.lee()) }
            Fila { dice: "Abrir lo copiado"; abajo: "También lo que borraste o cambiaste, por fecha"; flecha: true; enabled: !!h.d.conectado; opacity: enabled ? 1 : 0.5; onToque: sis.abre(["onda-archivos", h.d.carpeta]) }
            Fila { dice: "Usar otro disco"; flecha: true; onToque: { h.elige = true; h.busca() } } } ]
    derecha: Tarjeta { titulo: "Qué se guarda"
        Fila { linea: false; dice: "Toda tu carpeta personal"; abajo: "Documentos, fotos, música y tus ajustes" }
        Fila { dice: "Lo que cambias o borras"; valor: "Tres meses" }
        Fila { dice: "No se copia"; abajo: "Juegos de Steam, la papelera y lo que se vuelve a bajar" }
        Fila { dice: "La copia no lleva clave"; abajo: "Quien tenga el disco la puede abrir" } }
}
