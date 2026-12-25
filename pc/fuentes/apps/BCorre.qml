import QtQuick
import QtQuick.Layouts
Hoja { id: h
    property var l: null; property bool anda: false; property string error: ""
    readonly property var tonos: ({ bien: "#1f8a66", medio: "#b97812", mal: "#c9661a", no: "#c23a48", "": "#6c6a7c" })
    function busca() { const q = campo.text.trim(); if (!q || anda) return; anda = true; error = ""; sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/corre.py", q], t => { anda = false; let r = {}; try { r = JSON.parse(t) } catch (e) { r = { error: "No me respondió" } } h.error = r.error || ""; h.l = r.l || null }) }
    arriba: RowLayout { Layout.fillWidth: true; spacing: 10; Campo { id: campo; Layout.fillWidth: true; pista: "Escribe un juego, por ejemplo GTA V"; onAcepta: h.busca(); Component.onCompleted: enfoca() } Boton { dice: h.anda ? "Buscando" : "Buscar"; fuerte: true; enabled: !h.anda; onToque: h.busca() } }
    izquierda: [ Letra { visible: h.error !== "" || !!h.l && h.l.length === 0; Layout.fillWidth: true; wrapMode: Text.WordWrap; font.pixelSize: 14; text: h.error || "No encontré ese juego en Steam" },
        Tarjeta { visible: !!h.l && h.l.length > 0; titulo: "¿Anda en Onda?"
            Repeater { model: h.l || []; Fila { required property var modelData; required property int index; linea: index > 0; dice: modelData.nombre; abajo: modelData.dice; flecha: modelData.id > 0; onToque: if (modelData.id) sis.abre(["xdg-open", "https://www.protondb.com/app/" + modelData.id])
                Rectangle { width: 74; height: 28; radius: 14; color: h.tonos[modelData.que] || "#6c6a7c"; Letra { anchors.centerIn: parent; color: "white"; font.pixelSize: 13; font.weight: Font.DemiBold; text: ({ bien: "Sí", medio: "A medias", mal: "Mal", no: "No" })[modelData.que] || "No sé" } } } } } ]
    derecha: Tarjeta { titulo: "De dónde sale"
        Fila { linea: false; dice: "Lo que cuentan los jugadores"; abajo: "En ProtonDB, con sus propias PC" }
        Fila { dice: "Antitrampas"; abajo: "Algunos juegos en línea no dejan entrar desde Linux" }
        Fila { dice: "No es una promesa"; abajo: "Puede cambiar con cada parche del juego" } }
}
