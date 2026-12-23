import QtQuick
import QtQuick.Layouts
Hoja { id: h
    property var abiertos: []
    Component.onCompleted: sis.corre("ss -H -tuln 2>/dev/null | awk '$5 !~ /^(127\\.|\\[::1\\]|.*%lo)/{print $1, $5}' | sed 's/ .*:/ /' | sort -u | head -8", t => h.abiertos = t ? t.split("\n") : [])
    izquierda: Tarjeta { titulo: "Cortafuegos"
        FilaSi { dice: "Bloquear lo que intente entrar"; abajo: "Tus apps salen a internet como siempre"; puesto: app.muro; onCambia: v => sis.corre(v ? "pkexec /usr/sbin/ufw --force enable" : "pkexec /usr/sbin/ufw disable", () => app.refresca()) }
        Fila { dice: "Permitir una app o un juego"; flecha: true; onToque: app.abreKde("kcm_firewall") } }
    derecha: Tarjeta { titulo: "Puertas que usan tus apps"
        Letra { Layout.fillWidth: true; Layout.bottomMargin: 8; wrapMode: Text.WordWrap; font.pixelSize: 13; opacity: 0.88; text: app.muro ? "Están detrás del cortafuegos: desde afuera no se ven." : "El cortafuegos está apagado: se ven desde tu red." }
        Repeater { model: h.abiertos; Fila { required property string modelData; dice: ({ "5353": "Encontrar equipos cerca", "631": "Impresoras", "1714": "KDE Connect", "1716": "KDE Connect", "22": "Acceso remoto SSH", "68": "Dirección de red" })[modelData.split(" ")[1]] || "Puerto " + modelData.split(" ")[1]; valor: modelData.split(" ")[0].toUpperCase() } }
        Letra { visible: !h.abiertos.length; Layout.fillWidth: true; Layout.bottomMargin: 12; text: "Ninguna"; font.pixelSize: 14 } }
}
