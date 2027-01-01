import QtQuick
import QtQuick.Layouts
// Tu cuenta de Frecuencia en la PC. Hasta que el servidor se conecte (/etc/onda/cuenta.json) dice que falta, y lo demas funciona igual.
Hoja { id: h
    property var d: JSON.parse(sis.sabido("PFrecuencia.d") || "null") || ({ conectada: false, entro: false, gustos: {}, perfil: {}, equipos: [], ultima: 0, nombre: "", modelo: "" }); onDChanged: sis.anota("PFrecuencia.d", JSON.stringify(d)); property string nota: ""; property bool bien: false; property string yendo: ""; property var faltan: []; property string segura: ""
    readonly property var py: ["/usr/bin/python3", "-I", "/usr/lib/onda/cuenta.py"]
    function lee() { sis.sigue("cta", py.concat(["mira"])) }
    property string dicho: ""
    function hace(que, args, hecho, dato) { nota = ""; faltan = []; yendo = que; dicho = hecho; sis.entrega("cta2", py.concat(args), dato ? JSON.stringify(dato) : "") }
    function gusto(k, v) { const g = Object.assign({}, d.gustos); g[k] = v; d = Object.assign({}, d, { gustos: g }); sis.sigue("cta3", py.concat(["gusto", k, v ? "si" : "no"])) }
    function ruta(u) { return decodeURIComponent(u.toString().replace(/^file:\/\//, "")) }
    function hace_(s) { const m = Math.floor((Date.now() / 1000 - s) / 60); return !s ? "Nunca" : m < 1 ? "Recién" : m < 60 ? "Hace " + m + " min" : m < 1440 ? "Hace " + Math.floor(m / 60) + " h" : new Date(s * 1000).toLocaleDateString(Qt.locale(), "d 'de' MMMM") }
    Component.onCompleted: lee()
    Connections { target: sis
        function onLinea(id, t) { let r; try { r = JSON.parse(t) } catch (e) { return } if (id === "cta") { h.d = r; if (r.aviso) { h.bien = false; h.nota = r.aviso } } else if (id === "cta2") { h.bien = !r.error; h.nota = r.error || h.dicho; h.faltan = r.faltan || [] } }
        function onTermino(id, c) { if (id === "cta2") { h.yendo = ""; ventana.leeColor(); ventana.vidrio = String(sis.lee("kwinrc", "Plugins", "forceblurEnabled", true)) === "true"; h.lee() } } }
    Selector { id: guarda; title: "Guardar mis ajustes"; modo: "guardar"; defaultSuffix: "onda"; nameFilters: ["Ajustes de Onda (*.onda)"]; onAccepted: h.hace("guarda", ["guarda", h.ruta(selectedFile)], "Guardados. Ábrelos en cualquier PC con Onda") }
    Selector { id: trae; title: "Traer ajustes"; nameFilters: ["Ajustes de Onda (*.onda)"]; onAccepted: h.hace("trae", ["trae", h.ruta(selectedFile)], "Listo: así se ve tu Onda") }
    arriba: [
        Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 112; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#40ffffff"
            Cara { id: ca; visible: h.d.entro; x: 20; lado: 72; nombre: h.d.perfil.nombre || "?"; foto: ""; anchors.verticalCenter: parent.verticalCenter } Image { visible: !h.d.entro; x: 20; width: 72; height: 72; anchors.verticalCenter: parent.verticalCenter; source: "file:///usr/share/icons/Onda/scalable/apps/onda.svg"; sourceSize: Qt.size(160, 160) }
            Column { anchors { left: parent.left; leftMargin: 112; right: be.visible ? be.left : parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter } spacing: 3
                Letra { width: parent.width; text: h.d.entro ? h.d.perfil.nombre : "Una cuenta para todo"; font.pixelSize: 23; font.weight: Font.DemiBold }
                Letra { width: parent.width; wrapMode: Text.Wrap; maximumLineCount: 2; text: h.d.entro ? "Cuenta de Frecuencia, conectada" : h.d.conectada ? "Entra con la misma cuenta que usas en Frecuencia" : "Será la misma cuenta de Frecuencia. Todavía no está conectada en Onda"; font.pixelSize: 14; opacity: 0.9 } }
            Boton { id: be; visible: h.d.entro; anchors { right: parent.right; rightMargin: 20; verticalCenter: parent.verticalCenter } dice: "Cerrar sesión"; enabled: !h.yendo; onToque: h.hace("sal", ["sal"], "Cerraste la sesión en esta PC") } },
        Pliegue { abierto: h.nota !== ""
            Rectangle { Layout.fillWidth: true; implicitHeight: 40; radius: 14; color: h.bien ? "#4d1f8a66" : "#4dc0392b"; border.width: 1; border.color: "#40ffffff"; Letra { x: 16; width: parent.width - 32; anchors.verticalCenter: parent.verticalCenter; text: h.nota; font.pixelSize: 14; Accessible.role: Accessible.AlertMessage } } } ]
    izquierda: [
        Tarjeta { visible: h.d.conectada && !h.d.entro; titulo: "Entrar"
            Campo { id: q; Layout.fillWidth: true; Layout.bottomMargin: 8; pista: "Usuario, correo o número"; onAcepta: k.enfoca() } Campo { id: k; Layout.fillWidth: true; Layout.bottomMargin: 10; tapado: true; pista: "Contraseña"; onAcepta: en.va() }
            RowLayout { Layout.fillWidth: true; Layout.bottomMargin: 10; Boton { dice: "Crear cuenta"; onToque: Qt.openUrlExternally(h.d.crear) } Item { Layout.fillWidth: true }
                Boton { id: en; fuerte: true; dice: h.yendo === "entra" ? "Entrando…" : "Entrar"; enabled: q.text.trim() !== "" && k.text !== "" && !h.yendo; function va() { if (!enabled) return; const c = k.text; k.text = ""; h.hace("entra", ["entra"], "Ya estás dentro", { quien: q.text, clave: c }) } onToque: va() } } },
        Tarjeta { titulo: "Qué se lleva"
            FilaSi { dice: "Fondos, colores y barra"; puesto: h.d.gustos.aspecto !== false; onCambia: v => h.gusto("aspecto", v) }
            FilaSi { dice: "Isla y formato de hora"; puesto: h.d.gustos.isla !== false; onCambia: v => h.gusto("isla", v) }
            FilaSi { dice: "Lista de apps"; abajo: "Solo los nombres, para saber cuáles te faltan"; puesto: h.d.gustos.apps !== false; onCambia: v => h.gusto("apps", v) }
            Letra { Layout.fillWidth: true; Layout.topMargin: 4; Layout.bottomMargin: 12; wrapMode: Text.Wrap; font.pixelSize: 13; opacity: 0.94; text: "Tus archivos, fotos y contraseñas nunca van aquí." } } ]
    derecha: [
        Tarjeta { visible: h.d.entro; titulo: "En tu cuenta"
            Fila { dice: "Última vez"; valor: h.hace_(h.d.ultima) }
            Fila { dice: "Guardar los de esta PC"; Boton { dice: h.yendo === "sube" ? "Guardando…" : "Guardar"; enabled: !h.yendo; onToque: h.hace("sube", ["sube"], "Guardados en tu cuenta") } }
            Fila { dice: "Traer los de mi cuenta"; Boton { dice: h.yendo === "baja" ? "Trayendo…" : "Traer"; enabled: !h.yendo; onToque: h.hace("baja", ["baja"], "Listo: así se ve tu Onda") } } },
        Tarjeta { titulo: "Esparki"
            Fila { linea: false; dice: h.d.entro ? "Conectado a tu cuenta" : "Sin conectar"; abajo: h.d.entro ? "Conversa con el Esparki de Frecuencia. Al cerrar sesión se desconecta" : "Se conecta solo cuando entres con tu cuenta"; flecha: true; onToque: sis.abre(["onda-esparki", "modelos"]) } },
        Tarjeta { titulo: "Llevar en un archivo"
            Fila { dice: "Guardar mis ajustes"; abajo: "Para otra PC, o antes de reinstalar"; Boton { dice: "Guardar"; enabled: !h.yendo; onToque: guarda.open() } }
            Fila { dice: "Traer de un archivo"; Boton { dice: "Elegir"; enabled: !h.yendo; onToque: trae.open() } } },
        Tarjeta { visible: h.faltan.length > 0; titulo: "Te faltan estas apps"
            Repeater { model: h.faltan.slice(0, 12); Fila { required property string modelData; dice: modelData.split(".").pop(); abajo: modelData; Boton { dice: "Instalar"; onToque: sis.abre(["onda-instala", "flatpak:" + parent.modelData]) } } } },
        Tarjeta { titulo: "Mis equipos"
            Fila { visible: !h.d.entro; dice: h.d.nombre || "Esta PC"; abajo: h.d.modelo; valor: "Esta PC" }
            Repeater { model: h.d.equipos; Fila { required property var modelData; readonly property bool esta: modelData.id === h.d.equipo; dice: modelData.nombre; abajo: modelData.modelo; valor: esta ? "Esta PC" : ""; Boton { visible: !parent.esta; dice: h.segura === parent.modelData.id ? "Sí, quitar" : "Quitar"; onToque: { if (h.segura !== parent.modelData.id) h.segura = parent.modelData.id; else { h.segura = ""; h.hace("quita", ["quita", parent.modelData.id], "Se quitó de tu cuenta") } } } } } } ]
}
