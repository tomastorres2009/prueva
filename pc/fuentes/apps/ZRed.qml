import QtQuick
import QtQuick.Layouts
import QtQuick.Dialogs
// Carpetas que otras PC de la casa abren como si fueran suyas. Piden usuario y clave, y no salen a internet.
Hoja { id: h
    property var d: ({ l: [], pc: "", ip: "", usuario: "", hay: true }); property bool anda: false; property string dijo: ""; property bool mal: false
    function pon(r) { anda = false; if (r.error) { mal = true; dijo = r.error; return false } d = r; return true }
    Component.onCompleted: app.hace(["red"], r => h.pon(r))
    property string salio: ""
    Connections { target: sis
        function onLinea(id, t) { if (id === "red") h.salio = t }
        function onTermino(id, c) { if (id !== "red") return; const n = h.salio; h.salio = ""; if (h.pon(app.json(n || "{}"))) { h.mal = false; h.dijo = "Ya la ven las otras PC"; app.carpeta = ""; cl.text = "" } } }
    function comparte() { anda = true; dijo = ""; sis.entrega("red", app.py.concat(["red", "comparte", app.carpeta]), cl.text) }
    FolderDialog { id: elige; title: "Carpeta para compartir"; onAccepted: app.carpeta = sis.ruta(selectedFolder) }
    arriba: Letra { visible: h.dijo !== ""; Layout.fillWidth: true; wrapMode: Text.WordWrap; font.pixelSize: 17; font.weight: Font.DemiBold; text: h.dijo }
    izquierda: [ Tarjeta { titulo: "Compartidas"
            Repeater { model: h.d.l; Fila { id: f; required property var modelData; required property int index; linea: index > 0; dice: modelData.nombre; abajo: modelData.ruta.replace(sis.casa(), "~"); Boton { dice: "Dejar de compartir"; enabled: !h.anda; onToque: { h.anda = true; app.hace(["red", "quita", f.modelData.nombre], r => { if (h.pon(r)) { h.mal = false; h.dijo = "Ya nadie más la ve" } }) } } } }
            Letra { visible: !h.d.l.length; Layout.fillWidth: true; Layout.bottomMargin: 12; opacity: 0.94; text: "Ninguna todavía" } },
        Tarjeta { visible: h.d.l.length > 0; titulo: "Cómo se abren en otra PC"
            Fila { linea: false; dice: "En Windows, escribe arriba en el Explorador"; abajo: "\\\\" + (h.d.ip || h.d.pc); Botoncito { glifo: "copiar"; dice: "Copiar la dirección"; onToque: sis.ponTexto("\\\\" + (h.d.ip || h.d.pc)) } }
            Fila { dice: "Usuario"; valor: h.d.usuario }
            Fila { dice: "Clave"; valor: "La que elegiste para la red" } } ]
    derecha: [ Tarjeta { titulo: "Compartir una carpeta"
            Fila { linea: false; dice: app.carpeta ? app.carpeta.split("/").pop() : "Ninguna elegida"; abajo: app.carpeta ? app.carpeta.replace(sis.casa(), "~") : "Tiene que estar en tu carpeta personal"; Boton { dice: "Elegir"; enabled: !h.anda; onToque: elige.open() } }
            Campo { id: cl; Layout.fillWidth: true; Layout.topMargin: 8; tapado: true; pista: h.d.l.length ? "Clave nueva para la red (opcional)" : "Clave para la red, 6 letras o más"; onAcepta: if (co.enabled) h.comparte() }
            Letra { Layout.fillWidth: true; Layout.topMargin: 8; wrapMode: Text.WordWrap; font.pixelSize: 13; opacity: 0.94; text: "Que sea distinta a la de tu PC. Quien la tenga podrá ver, cambiar y borrar lo de esa carpeta." }
            Boton { id: co; Layout.topMargin: 8; Layout.bottomMargin: 14; Layout.alignment: Qt.AlignRight; fuerte: true; dice: h.anda ? "Un momento…" : "Compartir"; enabled: !h.anda && app.carpeta !== "" && (h.d.l.length > 0 && cl.text === "" || cl.text.length >= 6); onToque: h.comparte() } },
        Tarjeta { titulo: "Ver lo de otras PC"; Fila { linea: false; dice: "Buscar en la red"; abajo: "Las carpetas que comparten otras PC de la casa"; flecha: true; onToque: sis.abre(["dolphin", "--new-window", "smb:/"]) } Fila { dice: "Pasar un archivo suelto"; abajo: "A un celular o a otra PC, sin dejar nada compartido"; flecha: true; onToque: sis.abre(["onda-compartir"]) } } ]
}
