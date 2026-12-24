import QtQuick
import QtQuick.Layouts
// Puntos para volver atras. Guardar, volver y borrar piden la clave; ver la lista, no.
Hoja { id: h
    property var d: ({ puntos: [], libre: 0, puede: true }); property bool listo: false
    property string segura: ""; property string borra: ""; property string haciendo: ""; property string dijo: ""; property bool fallo: false
    function lee() { app.pide("Puntos", [], t => { if (t) h.d = JSON.parse(t); h.listo = true }) }
    function haz(que, args) { haciendo = que; dijo = ""; segura = ""; borra = ""; sis.sigue("puntos", ["pkexec", "/usr/lib/onda/puntos.py", que].concat(args || [])) }
    Component.onCompleted: lee()
    Connections { target: sis
        function onLinea(id, t) { if (id !== "puntos") return; try { const r = JSON.parse(t); if (r.error) { h.dijo = r.error; h.fallo = true } } catch (e) {} }
        function onTermino(id, c) { if (id !== "puntos") return; const q = h.haciendo; h.haciendo = ""
            if (c !== 0) { if (!h.dijo) h.dijo = c === 126 || c === 127 ? "No se hizo nada: faltó la clave" : "No se pudo"; h.fallo = true } else { h.fallo = false; h.dijo = q === "crea" ? "Punto guardado" : q === "borra" ? "Punto borrado" : "Listo. Reinicia para terminar de volver"; if (q === "vuelve") h.haciendo = "reinicia" }
            h.lee() } }
    arriba: [
        Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 118; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#40ffffff"
            Loseta { id: lo; x: 20; lado: 58; glifo: "vuelta"; tono: "#2a7fa8"; anchors.verticalCenter: parent.verticalCenter }
            Column { anchors { left: lo.right; leftMargin: 18; right: bo.left; rightMargin: 14; verticalCenter: parent.verticalCenter } spacing: 3
                Letra { width: parent.width; font.pixelSize: 21; font.weight: Font.DemiBold; text: h.haciendo === "crea" ? "Guardando un punto" : h.haciendo === "vuelve" ? "Volviendo atrás" : h.haciendo === "reinicia" ? "Falta reiniciar" : "Si algo se daña, vuelve al día en que servía" }
                Letra { width: parent.width; font.pixelSize: 14; opacity: 0.9; wrapMode: Text.WordWrap; maximumLineCount: 2; color: h.fallo && h.dijo ? "#ffd0c8" : "#ffffff"
                    text: h.haciendo === "crea" ? "El primero tarda varios minutos. Puedes seguir usando la PC." : h.haciendo === "vuelve" ? "No apagues la PC. Tus archivos no se tocan." : h.dijo || "Vuelven el sistema y los programas. Tus archivos quedan como están." } }
            Boton { id: bo; anchors { right: parent.right; rightMargin: 20; verticalCenter: parent.verticalCenter } fuerte: true; enabled: h.d.puede && (h.haciendo === "" || h.haciendo === "reinicia"); dice: h.haciendo === "reinicia" ? "Reiniciar ahora" : h.haciendo ? "Un momento…" : "Guardar un punto"
                onToque: h.haciendo === "reinicia" ? sis.corre("systemctl reboot") : h.haz("crea", ["a mano"]) } }
    ]
    izquierda: Tarjeta { titulo: "Tus puntos"
        Repeater { model: h.d.puntos
            Fila { id: f; required property var modelData; required property int index; linea: index > 0
                dice: app.cuando(modelData.hora); abajo: h.segura === modelData.nombre ? "Los programas que pusiste después se quitan" : h.borra === modelData.nombre ? "Se borra para siempre" : modelData.solo ? "Guardado solo" : modelData.nota === "a mano" ? "Lo guardaste tú" : modelData.nota
                Boton { visible: h.borra !== f.modelData.nombre; enabled: h.haciendo === ""; fuerte: h.segura === f.modelData.nombre; dice: h.segura === f.modelData.nombre ? "Sí, volver" : "Volver"; onToque: if (h.segura === f.modelData.nombre) h.haz("vuelve", [f.modelData.nombre]); else { h.segura = f.modelData.nombre; h.borra = "" } }
                Boton { visible: h.borra === f.modelData.nombre; fuerte: true; dice: "Sí, borrar"; onToque: h.haz("borra", [f.modelData.nombre]) }
                Botoncito { glifo: h.segura === f.modelData.nombre || h.borra === f.modelData.nombre ? "x" : "papelera"; dice: "Borrar este punto"; enabled: h.haciendo === ""; opacity: enabled ? 1 : 0.4; anchors.verticalCenter: parent ? parent.verticalCenter : undefined
                    onToque: if (h.segura === f.modelData.nombre || h.borra === f.modelData.nombre) { h.segura = ""; h.borra = "" } else h.borra = f.modelData.nombre } } }
        Letra { visible: !h.d.puntos.length; Layout.fillWidth: true; Layout.bottomMargin: 12; wrapMode: Text.WordWrap; font.pixelSize: 14; text: !h.listo ? "Buscando…" : h.d.puede ? "Todavía no hay ninguno. Onda guarda el primero sola cuando la PC está enchufada." : "Se pueden guardar cuando Onda está instalada en el disco." } }
    derecha: [
        Tarjeta { titulo: "Cuándo se guardan"
            Fila { linea: false; dice: "Solos"; valor: "Se quedan los 3 últimos" }
            Fila { dice: "Los tuyos"; valor: "Hasta que los borres" }
            Fila { dice: "Espacio libre"; valor: h.d.libre ? Math.round(h.d.libre / 1e9) + " GB" : "…" } },
        Tarjeta { titulo: "Si Onda no enciende"
            Fila { linea: false; dice: "Espera dos intentos"; abajo: "Al tercero entra sola sin NVIDIA" }
            Fila { dice: "O elígelo tú al encender"; abajo: "«Onda sin NVIDIA» o «Onda con gráficos básicos»" }
            Fila { dice: "Ya adentro"; abajo: "Abre esta página y vuelve a un punto" } }
    ]
}
