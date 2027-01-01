import QtQuick
import QtQuick.Layouts
Hoja { id: h
    property var abiertos: []; property var mios: ({}); property bool abre: false; property bool yendo: false; property string dijo: ""
    function leeMios() { try { h.mios = JSON.parse(sis.archivo("/etc/onda/puertos.json") || "{}") } catch (e) { h.mios = {} } }
    function manda(t) { yendo = true; dijo = ""; sis.ejecuta(["pkexec", "/usr/lib/onda/raiz.py", "puerto", t], (s, c) => { h.yendo = false; h.leeMios(); if (c === 0) { h.abre = false; pn.text = ""; pp.text = "" } else h.dijo = c === 126 || c === 127 ? "Faltó autorizarlo con tu clave" : "Revisa el nombre y el puerto" }) }
    Component.onCompleted: { leeMios(); mira() } function mira() { sis.corre("ss -H -tuln 2>/dev/null | awk '$5 !~ /^(127\\.|\\[::1\\]|.*%lo)/{print $1, $5}' | sed 's/ .*:/ /' | sort -u | head -8", t => h.abiertos = t ? t.split("\n") : []) }
    izquierda: Tarjeta { titulo: "Cortafuegos"
        FilaSi { dice: "Bloquear lo que intente entrar"; abajo: "Tus apps salen a internet como siempre"; puesto: app.muro; onCambia: v => sis.corre(v ? "pkexec /usr/sbin/ufw --force enable" : "pkexec /usr/sbin/ufw disable", () => app.refresca()) }
        Letra { visible: h.dijo !== ""; Layout.fillWidth: true; Layout.bottomMargin: 8; wrapMode: Text.Wrap; text: h.dijo; font.pixelSize: 14 }
        Repeater { model: Object.keys(h.mios); Fila { required property string modelData; dice: modelData; abajo: "Puerto " + h.mios[modelData] + ", solo desde tu casa"; Boton { dice: "Cerrar"; enabled: !h.yendo; onToque: h.manda("no " + parent.modelData) } } }
        Fila { dice: "Permitir una app o un juego"; abajo: "Para que otra PC de tu casa pueda entrar"; flecha: true; onToque: h.abre = !h.abre }
        Pliegue { abierto: h.abre
            FilaMenu { dice: "Cuál"; valor: "Elegir"; opciones: [["Minecraft", "25565"], ["Servidor web", "8000-8080"], ["Terraria", "7777"], ["Juegos de Steam en casa", "27031-27037"], ["Conectarme por SSH", "22"], ["Jellyfin o Plex", "8096"]].map(x => ({ id: x.join("|"), dice: x[0] + ", " + x[1] })); onElige: v => { const x = v.split("|"); pn.text = x[0]; pp.text = x[1] } }
            Campo { id: pn; Layout.fillWidth: true; implicitHeight: 40; pista: "Nombre" } Campo { id: pp; Layout.fillWidth: true; Layout.topMargin: 8; implicitHeight: 40; pista: "Puerto: 25565, o 8000-8080" }
            RowLayout { Layout.fillWidth: true; Layout.topMargin: 8; Layout.bottomMargin: 10; Item { Layout.fillWidth: true } Boton { dice: h.yendo ? "Un momento…" : "Permitir"; fuerte: true; enabled: !h.yendo && /\w/.test(pn.text) && /^\d{1,5}(-\d{1,5})?$/.test(pp.text.trim()); onToque: h.manda("si " + pn.text.replace(/[^\wáéíóúñÁÉÍÓÚÑ .:+-]/g, "").trim() + " " + pp.text.trim()) } } } }
    derecha: Tarjeta { titulo: "Puertas que usan tus apps"
        Letra { Layout.fillWidth: true; Layout.bottomMargin: 8; wrapMode: Text.WordWrap; font.pixelSize: 13; opacity: 0.94; text: app.muro ? "Están detrás del cortafuegos: desde afuera no se ven." : "El cortafuegos está apagado: se ven desde tu red." }
        Repeater { model: h.abiertos; Fila { required property string modelData; dice: ({ "5353": "Encontrar equipos cerca", "631": "Impresoras", "1714": "KDE Connect", "1716": "KDE Connect", "22": "Acceso remoto SSH", "68": "Dirección de red" })[modelData.split(" ")[1]] || "Puerto " + modelData.split(" ")[1]; valor: modelData.split(" ")[0].toUpperCase() } }
        Letra { visible: !h.abiertos.length; Layout.fillWidth: true; Layout.bottomMargin: 12; text: "Ninguna"; font.pixelSize: 14 } }
}
