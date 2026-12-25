import QtQuick
import QtQuick.Layouts
// Borrar Windows y quedarse con todo el disco. No tiene vuelta atras: se ve todo antes y se escribe la palabra.
Hoja { id: h
    property var d: null; property string error: ""; property string paso: ""; property real va: 0; property bool fin: false; property bool reinicia: false; property var no: ({}); property bool trajo: false
    readonly property var elegidas: d && d.l ? d.l.filter(x => no[x.n] === undefined ? x.marca : !no[x.n]) : []; readonly property real gana: elegidas.reduce((a, x) => a + x.pesa, 0)
    function gb(b) { return b >= 1e9 ? Math.round(b / 1e9) + " GB" : Math.round(b / 1e6) + " MB" }
    function mira() { error = ""; paso = "Mirando el disco"; sis.ejecuta(["pkexec", "/usr/lib/onda/solo.py", "mira"], t => { h.paso = ""; try { const r = JSON.parse(t); if (r.error) h.error = r.error; else h.d = r } catch (e) { h.error = "Hace falta la clave para mirar el disco" } }) }
    function hazlo() { error = ""; paso = "Empezando"; va = 0; sis.sigue("solo", ["pkexec", "/usr/lib/onda/solo.py", "hazlo", "BORRAR", elegidas.map(x => x.n).join(",")]) }
    Connections { target: sis
        function onLinea(id, t) { if (id !== "solo" || t[0] !== "{") return; const r = JSON.parse(t); if (r.error) h.error = r.error; else if (r.paso) { h.paso = r.paso; h.va = r.va } else if (r.fin) { h.fin = true; h.reinicia = r.reinicia } }
        function onTermino(id, c) { if (id === "solo") { h.paso = ""; if (c && !h.error) h.error = "No se hizo nada: faltó la clave" } } }
    arriba: Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 118; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#40ffffff"
        Loseta { id: lo; x: 20; lado: 58; glifo: "disco"; tono: "#c9661a"; anchors.verticalCenter: parent.verticalCenter }
        Column { anchors { left: lo.right; leftMargin: 18; right: bo.visible ? bo.left : parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter } spacing: 3
            Letra { width: parent.width; font.pixelSize: 21; font.weight: Font.DemiBold; text: h.paso ? h.paso : h.fin ? "Listo. Ya es solo Onda" : !h.d ? "Todo el disco para Onda" : !h.d.l.length ? "Aquí ya no hay nada de Windows" : "Vas a recuperar " + h.gb(h.gana) }
            Letra { visible: !h.paso; width: parent.width; font.pixelSize: 14; opacity: 0.9; wrapMode: Text.WordWrap; maximumLineCount: 2; color: h.error ? "#ffd0c8" : "#ffffff"; text: h.error || (h.fin ? (h.reinicia ? "Reinicia. Al encender paso tus archivos al espacio nuevo; puede tardar" : "Reinicia para terminar") : !h.d ? "Primero miro el disco. Eso no cambia nada." : h.d.l.length ? "Borrar Windows no se puede deshacer." : "") }
            Letra { visible: h.paso !== "" && h.va > 0; width: parent.width; font.pixelSize: 14; text: "No apagues la PC ni la desconectes" } Rectangle { visible: h.paso !== ""; width: parent.width; height: 6; radius: 3; color: "#38ffffff"; Rectangle { height: 6; radius: 3; color: ventana.acento; width: parent.width * h.va; Behavior on width { NumberAnimation { duration: 300 } } } } }
        Boton { id: bo; visible: !h.paso && (!h.d || h.fin || h.error !== ""); anchors { right: parent.right; rightMargin: 20; verticalCenter: parent.verticalCenter } dice: h.fin ? "Reiniciar" : "Mirar el disco"; fuerte: true; onToque: h.fin ? sis.abre(["qdbus6", "org.kde.LogoutPrompt", "/LogoutPrompt", "promptReboot"]) : h.mira() } }
    izquierda: [ Tarjeta { visible: !h.d; titulo: "Qué hace"
            Fila { linea: false; dice: "Borra Windows y su recuperación" } Fila { dice: "Borra la copia que usaste para instalar" } Fila { dice: "Le da ese espacio a Onda"; abajo: "Tus carpetas pasan al espacio nuevo" } Fila { dice: "No toca otros discos ni lo que no marques" } },
        Tarjeta { visible: !!h.d && h.d.l.length > 0 && !h.fin; titulo: "Qué se borra"
        Repeater { model: h.d ? h.d.l : []; Fila { id: f; required property var modelData; required property int index; linea: index > 0; dice: modelData.texto; abajo: h.gb(modelData.pesa) + (modelData.nombre && modelData.nombre !== modelData.texto ? ", " + modelData.nombre : "") + (modelData.que === "datos" ? ". Si la marcas, se pierde" : ""); Interruptor { dice: "Borrar " + f.modelData.texto; enabled: h.paso === ""; puesto: h.elegidas.some(x => x.n === f.modelData.n); onToque: v => { const o = Object.assign({}, h.no); o[f.modelData.n] = !v; h.no = o } } } } } ]
    derecha: [
        Tarjeta { visible: !!h.d && h.d.l.length > 0 && !h.fin; titulo: "Antes de borrar"
            Fila { linea: false; dice: "Trae lo que quieras de Windows"; abajo: "Ábrelo en Archivos, en «Dispositivos», y cópialo aquí"; flecha: true; onToque: sis.abre(["onda-archivos"]) }
            FilaSi { dice: "Ya traje lo que necesitaba"; puesto: h.trajo; onCambia: v => { puesto = v; h.trajo = v } }
            Fila { visible: h.d && h.d.encendidas < 3; dice: "Usa Onda unos días antes"; abajo: "Tiene que prender bien al menos tres veces" }
            Campo { id: pa; Layout.fillWidth: true; Layout.topMargin: 8; pista: "Escribe BORRAR para confirmar"; enabled: h.trajo && h.paso === ""; opacity: enabled ? 1 : 0.5 }
            Boton { Layout.alignment: Qt.AlignRight; Layout.topMargin: 10; Layout.bottomMargin: 14; dice: "Borrar y quedarme con Onda"; fuerte: true; enabled: h.trajo && h.paso === "" && pa.text.trim() === "BORRAR" && h.elegidas.length > 0 && h.d.encendidas >= 3; onToque: h.hazlo() } } ]
}
