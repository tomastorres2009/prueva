import QtQuick
import QtQuick.Layouts
// Lo menos frecuente de la red: VPN, DNS, direccion fija, proxy y las redes que la PC recuerda.
Hoja { id: h
    Pide { id: r; que: "red" } Pide { id: v; que: "vpn"; onHecho: d => h.falta = d.falta || "" } Pide { id: p; que: "proxy" } property string falta: ""; property bool fija: false; property bool todas: false; property string dns: ""; property bool oculta: false
    readonly property var a: r.d ? r.d.ahora : null
    readonly property var nombres: ({ "1.1.1.1, 1.0.0.1": "Cloudflare", "8.8.8.8, 8.8.4.4": "Google", "1.1.1.3, 1.0.0.3": "Familia", "9.9.9.9, 149.112.112.112": "Quad9" })
    function nombreDns(m) { const k = (m || "").replace(/\s*,\s*/g, ", "); return nombres[k] ? k : k ? "mio" : "auto" }
    Motor { id: m; onListo: (q, bien) => { if (bien) { h.falta = ""; v.manda(["trae", h.archivo]) } } } property string archivo: ""
    Selector { id: elige; title: "Archivo de tu VPN"; nameFilters: ["VPN (*.conf *.ovpn)"]; onAccepted: { h.archivo = sis.ruta(selectedFile); v.manda(["trae", h.archivo]) } }
    arriba: Dicho { texto: r.error || v.error || p.error || m.error }
    izquierda: [
        Tarjeta { titulo: "VPN"
            Letra { visible: !!v.d && !v.d.l.length; Layout.fillWidth: true; Layout.bottomMargin: 8; wrapMode: Text.Wrap; font.pixelSize: 14; opacity: 0.94; text: "Tu VPN te da un archivo: de WireGuard (.conf) o de OpenVPN (.ovpn). Ábrelo aquí y queda con su botón." }
            Repeater { model: v.d ? v.d.l : []
                Fila { id: fv; required property var modelData; required property int index; linea: index > 0; dice: modelData.dice; abajo: modelData.tipo
                    Boton { dice: h.segura === fv.modelData.uuid ? "¿Seguro?" : "Quitar"; enabled: !v.yendo; onToque: { if (h.segura !== fv.modelData.uuid) h.segura = fv.modelData.uuid; else { h.segura = ""; v.manda(["quita", fv.modelData.uuid]) } } }
                    Interruptor { dice: fv.modelData.dice; puesto: fv.modelData.si; anchors.verticalCenter: parent.verticalCenter; onToque: s => v.manda([s ? "si" : "no", fv.modelData.uuid]) } } }
            Fila { dice: "Agregar una VPN"; Boton { dice: v.yendo ? "Un momento…" : "Elegir archivo"; enabled: !v.yendo && !m.anda; onToque: elige.open() } }
            Fila { visible: h.falta !== "" && !m.anda; dice: "Falta la pieza de OpenVPN"; abajo: "Es pequeña y de Debian"; Boton { dice: "Instalar"; fuerte: true; onToque: m.corre("ovpn", ["apt", h.falta], true) } }
            Avance { visible: m.anda; paso: m.paso; va: m.va; baja: m.baja } },
        Tarjeta { titulo: "Proxy"
            Segmentos { Layout.fillWidth: true; Layout.bottomMargin: 8; property string pide: ""; id: sp; elegida: pide || (p.d ? p.d.tipo : ""); opciones: [{ id: "no", dice: "Ninguno" }, { id: "mano", dice: "A mano" }, { id: "auto", dice: "Automático" }]; onToque: t => { pide = t; if (t === "no") p.manda(["no"], "", () => sp.pide = "") } }
            Pliegue { abierto: sp.elegida === "mano"; RowLayout { Layout.fillWidth: true; Layout.bottomMargin: 10; spacing: 8; Campo { id: ps; Layout.fillWidth: true; implicitHeight: 40; pista: "Servidor"; text: p.d ? p.d.servidor : "" } Campo { id: pp; Layout.preferredWidth: 92; implicitHeight: 40; pista: "Puerto"; text: p.d ? p.d.puerto : "" } Boton { dice: "Guardar"; fuerte: true; enabled: ps.text.trim() !== "" && /^\d+$/.test(pp.text.trim()); onToque: p.manda(["mano", ps.text.trim(), pp.text.trim()], "", ok => { if (ok) sp.pide = "" }) } } }
            Pliegue { abierto: sp.elegida === "auto"; RowLayout { Layout.fillWidth: true; Layout.bottomMargin: 10; spacing: 8; Campo { id: pa; Layout.fillWidth: true; implicitHeight: 40; pista: "https://…/proxy.pac"; text: p.d ? p.d.auto : "" } Boton { dice: "Guardar"; fuerte: true; enabled: pa.text.trim() !== ""; onToque: p.manda(["auto", pa.text.trim()], "", ok => { if (ok) sp.pide = "" }) } } } }
    ]
    property string segura: ""
    derecha: [
        Tarjeta { titulo: h.a ? h.a.dice : "Sin conexión"
            Letra { visible: !h.a; Layout.fillWidth: true; Layout.bottomMargin: 8; text: "Conéctate a una red para cambiar sus opciones"; font.pixelSize: 14; opacity: 0.94; wrapMode: Text.Wrap }
            Fila { visible: !!h.a; linea: false; dice: "Dirección de esta PC"; valor: h.a ? h.a.ip.split("/")[0] : "" }
            FilaMenu { visible: !!h.a; dice: "DNS"; abajo: h.a && h.a.dns ? "Ahora: " + h.a.dns : ""; valor: r.yendo ? "Un momento…" : h.a && h.a.mia ? h.nombres[h.a.mia.replace(/\s*,\s*/g, ", ")] || "El tuyo" : "El de tu internet"; elegida: h.a ? h.nombreDns(h.a.mia) : ""
                opciones: [{ id: "auto", dice: "El de tu internet" }, { id: "1.1.1.1, 1.0.0.1", dice: "Cloudflare, rápido" }, { id: "8.8.8.8, 8.8.4.4", dice: "Google" }, { id: "9.9.9.9, 149.112.112.112", dice: "Quad9, bloquea sitios peligrosos" }, { id: "1.1.1.3, 1.0.0.3", dice: "Familia, bloquea contenido adulto" }, { id: "mio", dice: "Otro…" }]
                onElige: x => { if (x === "mio") h.dns = h.a.mia || " "; else { h.dns = ""; r.manda(["dns", x.replace(/ /g, "")]) } } }
            Pliegue { abierto: h.dns !== ""; RowLayout { Layout.fillWidth: true; Layout.bottomMargin: 8; spacing: 8; Campo { id: cd; Layout.fillWidth: true; implicitHeight: 40; pista: "1.1.1.1, 8.8.8.8"; text: h.dns.trim() } Boton { dice: "Guardar"; fuerte: true; enabled: cd.text.trim() !== "" && !r.yendo; onToque: r.manda(["dns", cd.text.replace(/\s/g, "")], "", ok => { if (ok) h.dns = "" }) } } }
            FilaSi { visible: !!h.a; dice: "Dirección fija"; abajo: h.a && h.a.fija ? "No la cambia el router" : "Para juegos o para compartir"; puesto: !!h.a && h.a.fija || h.fija; onCambia: x => { if (x) h.fija = true; else { h.fija = false; if (h.a.fija) r.manda(["ip", "auto"]) } } }
            Pliegue { abierto: h.fija || !!h.a && h.a.fija
                Campo { id: ci; Layout.fillWidth: true; implicitHeight: 40; pista: "192.168.1.50"; text: h.a ? h.a.ip : "" } Campo { id: cp; Layout.fillWidth: true; Layout.topMargin: 8; implicitHeight: 40; pista: "La del router: 192.168.1.1"; text: h.a ? h.a.puerta : "" }
                RowLayout { Layout.fillWidth: true; Layout.topMargin: 8; Layout.bottomMargin: 10; Item { Layout.fillWidth: true } Boton { dice: r.yendo ? "Un momento…" : "Guardar"; fuerte: true; enabled: !r.yendo; onToque: r.manda(["ip", ci.text.trim(), cp.text.trim()], "", ok => { if (ok) h.fija = false }) } } }
            FilaSi { visible: !!h.a; dice: "Internet con límite"; abajo: "Onda no descarga cosas grandes por su cuenta"; puesto: !!h.a && h.a.medida; onCambia: x => r.manda(["medida", x ? "si" : "no"]) } },
        Tarjeta { titulo: "Redes guardadas"
            Letra { visible: !!r.d && !r.d.guardadas.length; Layout.fillWidth: true; Layout.bottomMargin: 8; text: "Ninguna todavía"; font.pixelSize: 14; opacity: 0.94 }
            Repeater { model: r.d ? (h.todas ? r.d.guardadas : r.d.guardadas.slice(0, 6)) : []; Fila { id: fg; required property var modelData; required property int index; linea: index > 0; dice: modelData.dice; valor: modelData.es ? "Conectada" : ""; Boton { dice: h.segura === fg.modelData.uuid ? "¿Seguro?" : "Olvidar"; enabled: !r.yendo; onToque: { if (h.segura !== fg.modelData.uuid) h.segura = fg.modelData.uuid; else { h.segura = ""; r.manda(["olvida", fg.modelData.uuid]) } } } } }
            Fila { visible: !!r.d && r.d.guardadas.length > 6; dice: h.todas ? "Ver menos" : "Ver las " + (r.d ? r.d.guardadas.length : 0); flecha: true; onToque: h.todas = !h.todas }
            Fila { dice: "Entrar a una red oculta"; flecha: true; onToque: h.oculta = !h.oculta }
            Pliegue { abierto: h.oculta; Campo { id: on; Layout.fillWidth: true; implicitHeight: 40; pista: "Nombre exacto de la red" } Campo { id: oc; Layout.fillWidth: true; Layout.topMargin: 8; implicitHeight: 40; tapado: true; pista: "Clave" }
                RowLayout { Layout.fillWidth: true; Layout.topMargin: 8; Layout.bottomMargin: 10; Item { Layout.fillWidth: true } Boton { dice: r.yendo ? "Conectando…" : "Conectar"; fuerte: true; enabled: on.text.trim() !== "" && !r.yendo; onToque: r.manda(["oculta", on.text.trim()], oc.text, ok => { oc.text = ""; if (ok) h.oculta = false }) } } } }
    ]
}
