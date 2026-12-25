import QtQuick
import QtQuick.Layouts
Hoja { id: h
    property var d: ({}); property string error: ""; property bool anda: false
    function lee() { sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/privada.py", "estado"], t => { try { h.d = JSON.parse(t) } catch (e) { } }) } Component.onCompleted: lee()
    Timer { interval: 4000; repeat: true; running: app.visible && !h.anda; onTriggered: h.lee() }
    function manda(o, clave) { error = ""; anda = true; sis.entrega("priv", ["/usr/bin/python3", "-I", "/usr/lib/onda/privada.py", o], clave + "\n") }
    Connections { target: sis; function onLinea(id, t) { if (id !== "priv") return; let r = {}; try { r = JSON.parse(t) } catch (e) { } if (r.error) h.error = r.error; else { const recien = !h.d.abierta && r.abierta; h.d = r; if (recien) sis.abre(["onda-archivos", r.carpeta]) } } function onTermino(id, c) { if (id === "priv") { h.anda = false; c1.text = c2.text = "" } } }
    arriba: Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 104; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#40ffffff"
        Loseta { id: lo; x: 20; lado: 56; glifo: "candado"; tono: h.d.abierta ? "#c9661a" : "#1f8a66"; anchors.verticalCenter: parent.verticalCenter }
        Column { anchors { left: lo.right; leftMargin: 18; right: bs.left; rightMargin: 14; verticalCenter: parent.verticalCenter } spacing: 3
            Letra { width: parent.width; font.pixelSize: 20; font.weight: Font.DemiBold; text: h.anda ? "Un momento" : !h.d.hay ? "Una carpeta que solo abres tú" : h.d.abierta ? "Está abierta" : "Está cerrada" }
            Letra { width: parent.width; font.pixelSize: 14; opacity: 0.92; wrapMode: Text.WordWrap; maximumLineCount: 2; color: h.error ? "#ffd0c8" : "#ffffff"; text: h.error || (h.d.abierta ? "Se cierra sola cuando se bloquea la PC." : "Lo de adentro queda cifrado. Sin la clave no se ve ni sacando el disco.") } }
        Row { id: bs; anchors { right: parent.right; rightMargin: 20; verticalCenter: parent.verticalCenter } spacing: 8; Boton { visible: !!h.d.abierta; dice: "Ver"; onToque: sis.abre(["onda-archivos", h.d.carpeta]) } Boton { visible: !!h.d.abierta; dice: "Cerrar"; fuerte: true; enabled: !h.anda; onToque: h.manda("cierra", "") } } }
    izquierda: Tarjeta { visible: !h.d.abierta && h.d.puede !== undefined; titulo: h.d.hay ? "Abrir" : "Crear la carpeta"
        Campo { id: c1; Layout.fillWidth: true; Layout.topMargin: 4; tapado: true; pista: "Clave"; onAcepta: if (h.d.hay) h.manda("abre", text); else c2.enfoca() } Campo { id: c2; visible: !h.d.hay; Layout.fillWidth: true; Layout.topMargin: 8; tapado: true; pista: "Otra vez" }
        Boton { Layout.topMargin: 10; Layout.bottomMargin: 12; fuerte: true; dice: h.d.hay ? "Abrir" : "Crear"; enabled: !h.anda && c1.text.length > 0 && (h.d.hay || c1.text.length >= 6 && c1.text === c2.text); onToque: h.manda(h.d.hay ? "abre" : "crea", c1.text) } }
    derecha: Tarjeta { titulo: "Ten en cuenta"
        Fila { linea: false; dice: "Si olvidas la clave, se pierde"; abajo: "Nadie la puede recuperar, ni yo" } Fila { dice: "Mejor una frase larga"; abajo: "Cuatro palabras que solo tú juntarías" } Fila { dice: "Las copias la llevan cifrada"; abajo: "En el disco de copias tampoco se ve" } }
}
