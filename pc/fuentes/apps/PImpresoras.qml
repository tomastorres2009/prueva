import QtQuick
import QtQuick.Layouts
Hoja {
    id: h
    property var cerca: null; property string dijo: ""; property string abierta: ""; property bool mano: false
    Pide { id: p; que: "impresoras" } Pide { id: bu; que: "impresoras"; solo: false; onHecho: r => { h.cerca = r.cerca || h.cerca; p.d = r } }
    Timer { interval: 8000; running: ventana.active && !p.yendo; repeat: true; onTriggered: p.manda([]) }
    function busca() { h.cerca = null; h.dijo = ""; bu.manda(["busca"]) }
    function pon(u, n) { h.dijo = ""; poniendo = u; bu.manda(["pon", u, n], "", ok => { h.poniendo = ""; if (ok) { h.dijo = "Lista para imprimir"; h.mano = false; h.cerca = h.cerca ? h.cerca.filter(x => x.uri !== u) : null } }) } property string poniendo: ""
    arriba: Dicho { texto: bu.error || h.dijo; bien: !bu.error }
    izquierda: Tarjeta { titulo: "Tus impresoras"
        Letra { visible: !!p.d && !p.d.l.length; Layout.fillWidth: true; Layout.bottomMargin: 10; wrapMode: Text.Wrap; font.pixelSize: 14; font.weight: Font.Normal; opacity: 0.94; text: "Todavía no hay ninguna. Las que estén en tu wifi aparecen solas en unos segundos." }
        Repeater { model: p.d ? p.d.l : []
            ColumnLayout { id: f; required property var modelData; required property int index; Layout.fillWidth: true; spacing: 0; readonly property bool abre: h.abierta === modelData.id; readonly property bool esta: p.d.defecto === modelData.id
                Fila { linea: f.index > 0; dice: f.modelData.id.replace(/_/g, " "); abajo: f.modelData.parada ? "Detenida" : f.modelData.espera ? f.modelData.espera + (f.modelData.espera === 1 ? " hoja en espera" : " en espera") : f.esta ? "La de siempre" : "Lista"; flecha: true; onToque: h.abierta = f.abre ? "" : f.modelData.id }
                Pliegue { abierto: f.abre
                    Fila { visible: !f.esta; dice: "Usarla siempre"; Boton { dice: "Usar"; onToque: { sis.ejecuta(["lpoptions", "-d", f.modelData.id], () => p.manda([])) } } }
                    Fila { dice: "Hoja de prueba"; Boton { dice: "Imprimir"; onToque: bu.manda(["prueba", f.modelData.id], "", ok => { if (ok) h.dijo = "Va en camino a la impresora" }) } }
                    Fila { visible: f.modelData.espera > 0 || f.modelData.parada; dice: "Lo que está en espera"; Boton { dice: "Cancelar todo"; onToque: bu.manda(["cancela", f.modelData.id]) } }
                    Fila { visible: f.modelData.uri !== ""; dice: "Quitarla de esta PC"; Boton { dice: "Quitar"; onToque: { h.abierta = ""; bu.manda(["quita", f.modelData.id]) } } } } } } }
    derecha: Tarjeta { titulo: "Agregar"
        Fila { linea: false; dice: "Buscar impresoras"; abajo: bu.yendo && !h.poniendo ? "Buscando por cable y en tu red…" : "Por cable o en tu wifi"; Boton { dice: bu.yendo && !h.poniendo ? "Buscando…" : "Buscar"; fuerte: true; enabled: !bu.yendo; onToque: h.busca() } }
        Letra { visible: !!h.cerca && !h.cerca.length; Layout.fillWidth: true; Layout.bottomMargin: 10; wrapMode: Text.Wrap; font.pixelSize: 14; text: "No encontré otra. Mira que esté prendida y en la misma red que esta PC." }
        Repeater { model: h.cerca || []; Fila { required property var modelData; dice: modelData.dice; abajo: modelData.como; Boton { dice: h.poniendo === modelData.uri ? "Agregando…" : "Agregar"; enabled: !bu.yendo; onToque: h.pon(modelData.uri, modelData.dice) } } }
        Fila { dice: "Con su dirección"; abajo: "Si sabes la IP de la impresora"; flecha: true; onToque: h.mano = !h.mano }
        Pliegue { abierto: h.mano
            Campo { id: di; Layout.fillWidth: true; Layout.topMargin: 4; implicitHeight: 40; pista: "192.168.1.50" } Campo { id: no; Layout.fillWidth: true; Layout.topMargin: 8; implicitHeight: 40; pista: "Un nombre para reconocerla" }
            RowLayout { Layout.fillWidth: true; Layout.topMargin: 8; Layout.bottomMargin: 10; Item { Layout.fillWidth: true } Boton { dice: h.poniendo ? "Agregando…" : "Agregar"; fuerte: true; enabled: di.text.trim() !== "" && !bu.yendo; onToque: h.pon(di.text.trim(), no.text.trim() || "Impresora") } } }
        Fila { dice: "Escanear una hoja"; flecha: true; onToque: ventana.irA("z-escaner") } }
}
