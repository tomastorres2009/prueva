import QtQuick
import QtQuick.Layouts
// Dejar que Claude vea y maneje la PC. Todo lo hace claude.py; prenderlo lo pregunta el sistema, con clave.
Hoja { id: h
    property var d: ({ si: false, hasta: "", app: true, puesta: false, diario: [] }); property string error: ""; property bool yendo: false; property bool reabre: false; property string rato: "60"
    function manda(a) { yendo = a[0] !== "estado"; if (yendo) { error = ""; reabre = false } sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/claude.py"].concat(a), t => { let r; try { r = JSON.parse(t.trim().split("\n").pop()) } catch (e) { r = { error: "No me respondió" } } if (a[0] !== "estado") { h.yendo = false; h.error = r.error || ""; h.reabre = !!r.reabre } if (r.diario) h.d = r; inter.puesto = h.d.si }) }
    Component.onCompleted: manda(["estado"])
    Motor { id: motor; onListo: h.manda(["estado"]) }
    Timer { interval: 4000; repeat: true; running: h.visible && !h.yendo; onTriggered: h.manda(["estado"]) }
    izquierda: [
        Tarjeta { titulo: "Claude en tu PC"
            FilaSi { id: inter; linea: false; dice: "Que Claude maneje mi PC"; abajo: h.yendo ? "Un momento…" : h.d.si ? h.d.hasta : "Apagado"; puesto: h.d.si; enabled: !h.yendo && h.d.app; onCambia: v => { puesto = v; h.manda(v ? ["prende", h.rato] : ["apaga"]) } }
            FilaMenu { dice: "Durante"; enabled: !h.d.si; opciones: [{ id: "60", dice: "Una hora" }, { id: "240", dice: "4 horas" }, { id: "0", dice: "Hasta apagar la PC" }]; elegida: h.rato; onElige: v => h.rato = v }
            Fila { visible: !h.d.app; dice: "Falta la app de Claude"; abajo: motor.anda ? motor.paso + (motor.va > 0 ? " " + Math.round(motor.va * 100) + " %" : "") : motor.error || "Se baja del sitio de Anthropic"; Boton { dice: motor.anda ? "…" : "Instalar"; enabled: !motor.anda; onToque: motor.corre("claude", ["oficial", "claude"], true) } }
            Fila { visible: h.d.app; dice: "Claude"; abajo: h.d.puesta ? "Conectada" : "Se conecta al prenderlo"; Boton { dice: "Abrir"; onToque: sis.abre(["claude-desktop"]) } }
            Letra { visible: text !== ""; Layout.fillWidth: true; Layout.bottomMargin: 12; wrapMode: Text.Wrap; font.pixelSize: 14; color: h.error ? "#ffd0c8" : "#ffffff"; text: h.error || (h.reabre ? "Cierra Claude del todo y ábrela otra vez para que vea tu PC." : ""); Accessible.role: Accessible.AlertMessage } },
        Tarjeta { titulo: "Para pararlo"
            Fila { linea: false; dice: "Botón de parar"; valor: "En la isla" }
            Fila { dice: "Con el teclado"; valor: "Ctrl + Alt + Esc" }
            Fila { dice: "Con la voz"; valor: "«Para a Claude»" } } ]
    derecha: [
        Tarjeta { titulo: "Qué puede hacer"
            Fila { linea: false; dice: "Ver y tocar"; abajo: "Pantalla, puntero, teclado y ventanas" }
            Fila { dice: "Tus archivos y tus apps"; abajo: "Lo mismo que puedes hacer tú" }
            Fila { dice: "Administrador"; abajo: "Te muestra la orden y pide tu clave, cada vez" }
            Letra { Layout.fillWidth: true; Layout.topMargin: 2; Layout.bottomMargin: 12; wrapMode: Text.Wrap; font.pixelSize: 14; font.weight: Font.Normal; opacity: 0.94; text: "Lo que ve en tu pantalla le llega a Claude. Cierra antes lo que no quieras mostrar." } },
        Tarjeta { titulo: "Lo último que hizo"
            Repeater { model: h.d.diario.slice(0, 8); Fila { required property var modelData; required property int index; linea: index > 0; dice: modelData.que; abajo: modelData.t } }
            Letra { visible: !h.d.diario.length; Layout.fillWidth: true; Layout.bottomMargin: 12; font.pixelSize: 14; opacity: 0.94; text: "Todavía nada" } },
        Tarjeta { visible: h.d.puesta; titulo: "Quitar"
            Fila { linea: false; dice: "Desconectar de Claude"; Boton { dice: "Desconectar"; enabled: !h.yendo; onToque: h.manda(["olvida"]) } } } ]
}
