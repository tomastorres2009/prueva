import QtQuick
import QtQuick.Layouts
import org.kde.plasma.networkmanagement as Red
import org.kde.bluezqt as BluezQt
Hoja {
    id: h
    property string abierta: ""
    // La pantalla en el navegador del celular: lo maneja ventanal.py. La direccion es nueva cada vez.
    property var rem: ({ si: false, enlace: "", quien: "", qr: [] }); property bool remAnda: false; property string remNota: ""
    function remoto(q) { if (q !== "estado") { remAnda = true; remNota = "" } sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/ventanal.py", q], t => { h.remAnda = false; try { h.rem = JSON.parse(t.trim().split("\n").pop()); h.remNota = h.rem.error || "" } catch (e) { } }) }
    Component.onCompleted: remoto("estado"); Timer { interval: 4000; repeat: true; running: h.rem.si && !h.remAnda; onTriggered: h.remoto("estado") }
    readonly property bool bt: BluezQt.Manager.bluetoothOperational; readonly property var radio: BluezQt.Manager.usableAdapter
    Red.EnabledConnections { id: radios }
    Red.Handler { id: manejo }
    Red.NetworkModel { id: base }
    Red.AppletProxyModel { id: redes; sourceModel: base }
    Timer { interval: 12000; repeat: true; running: radios.wirelessEnabled; triggeredOnStart: true; onTriggered: manejo.requestScan() }
    // La conexion se ve: la red elegida y la PC se acercan hasta unirse.
    property string une: ""; property string faseWifi: "uniendo"
    function sigueWifi(nombre, yendo, lista) { if (yendo) { une = nombre; faseWifi = "uniendo"; duda.stop(); guardaW.stop() } else if (une === nombre) { if (lista) { duda.stop(); faseWifi = "listo"; guardaW.interval = 2400; guardaW.restart() } else if (faseWifi === "uniendo") duda.restart() } }
    Timer { id: duda; interval: 1500; onTriggered: { h.faseWifi = "fallo"; guardaW.interval = 4500; guardaW.restart() } }
    Timer { id: guardaW; onTriggered: h.une = "" }
    arriba: Pliegue { abierto: h.une !== ""; property string nombre; Connections { target: h; function onUneChanged() { if (h.une) pw.text = h.une } }
        Rectangle { Layout.fillWidth: true; implicitHeight: 178; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#40ffffff"
            Enlace { y: 10; width: parent.width; lado: 74; a: "router"; tonoA: "#2f73c4"; fase: h.faseWifi }
            Letra { id: pw; y: 126; width: parent.width; horizontalAlignment: Text.AlignHCenter; font.pixelSize: 17; font.weight: Font.DemiBold }
            Letra { y: 149; width: parent.width; horizontalAlignment: Text.AlignHCenter; font.pixelSize: 14; opacity: 0.9; text: h.faseWifi === "listo" ? "Ya tienes internet" : h.faseWifi === "fallo" ? "No se pudo. Revisa la clave o acércate" : "Conectando…" } } }
    izquierda: [
        Tarjeta { titulo: "Wifi"
            FilaSi { dice: "Wifi"; puesto: radios.wirelessEnabled; onCambia: v => manejo.enableWireless(v) }
            Repeater { model: redes
                Item { id: d
                    required property var model; required property int index
                    readonly property bool wifi: model.Type === Red.Enums.Wireless
                    readonly property bool lista: model.ConnectionState === Red.Enums.Activated
                    readonly property bool yendo: model.ConnectionState === Red.Enums.Activating
                    readonly property bool guardada: !!model.Uuid
                    onYendoChanged: h.sigueWifi(model.ItemUniqueName, yendo, lista); onListaChanged: h.sigueWifi(model.ItemUniqueName, yendo, lista)
                    readonly property bool conClave: [Red.Enums.StaticWep, Red.Enums.WpaPsk, Red.Enums.Wpa2Psk, Red.Enums.SAE].indexOf(model.SecurityType) >= 0
                    readonly property bool pide: h.abierta === model.ItemUniqueName && !guardada
                    function entra() { if (clave.text.length < 5) return; manejo.addAndActivateConnection(model.DevicePath, model.SpecificPath, clave.text); clave.text = ""; h.abierta = "" }
                    visible: index < 7; Layout.fillWidth: true; implicitHeight: visible ? 44 + (pide ? 46 : 0) : 0; clip: true
                    Behavior on implicitHeight { NumberAnimation { duration: 180; easing.type: Easing.OutCubic } }
                    Fila { width: parent.width; dice: d.model.ItemUniqueName; flecha: true; valor: d.lista ? "Conectada" : d.yendo ? "Conectando…" : d.guardada ? "Guardada" : d.conClave ? "Con clave" : "Abierta"
                        onToque: { if (d.lista || d.yendo) manejo.deactivateConnection(d.model.ConnectionPath, d.model.DevicePath)
                            else if (d.guardada) manejo.activateConnection(d.model.ConnectionPath, d.model.DevicePath, d.model.SpecificPath)
                            else if (d.wifi && d.conClave) { h.abierta = d.pide ? "" : d.model.ItemUniqueName; if (h.abierta) clave.forceActiveFocus() }
                            else manejo.addAndActivateConnection(d.model.DevicePath, d.model.SpecificPath) } }
                    Rectangle { visible: d.pide; y: 46; width: parent.width - entrar.width - 8; height: 36; radius: 12; color: "#33000000"; border.width: 1; border.color: clave.activeFocus ? "#b0ffffff" : "#40ffffff"
                        TextInput { id: clave; anchors { fill: parent; leftMargin: 12; rightMargin: 12 } verticalAlignment: TextInput.AlignVCenter; color: "#fff"; font.family: "Onest"; font.pixelSize: 14; echoMode: TextInput.Password; passwordCharacter: "●"; clip: true; onAccepted: d.entra(); Keys.onEscapePressed: { text = ""; h.abierta = "" } }
                        Letra { visible: !clave.text; x: 12; anchors.verticalCenter: parent.verticalCenter; text: "Clave del wifi"; font.pixelSize: 14; opacity: 0.8 } }
                    Boton { id: entrar; visible: d.pide; anchors.right: parent.right; y: 47; dice: "Conectar"; fuerte: true; enabled: clave.text.length >= 5; onToque: d.entra() } } }
            Fila { dice: "Redes guardadas, DNS e IP"; flecha: true; onToque: ventana.pagina = "vpn" } },
        Tarjeta { titulo: "Internet y archivos"
            Fila { dice: "Internet"; valor: "Velocidad, datos y zona wifi"; flecha: true; onToque: ventana.irA("n-inicio") }
            Fila { dice: "Conectar tu celular"; abajo: "Por el wifi de la casa"; Boton { dice: "Buscar"; onToque: ventana.enlaza("celular") } }
            Fila { dice: "Mi celular por cable"; abajo: "Su pantalla, su cámara y su micrófono"; flecha: true; onToque: ventana.pagina = "celular" }
            FilaSi { dice: "Ver esta PC desde el celular"; abajo: h.remNota || (h.remAnda ? "Un momento" : h.rem.quien ? "La está viendo " + h.rem.quien : h.rem.si ? "Lee el código con la cámara" : "En el navegador, sin instalar nada"); puesto: h.rem.si; enabled: !h.remAnda; onCambia: v => h.remoto(v ? "prende" : "apaga") }
            Pliegue { abierto: h.rem.si
                CodigoQr { Layout.alignment: Qt.AlignHCenter; Layout.topMargin: 8; Layout.preferredWidth: 190; Layout.preferredHeight: 190; filas: h.rem.qr; dice: "Código para ver esta PC en el celular" }
                Letra { Layout.fillWidth: true; Layout.margins: 12; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap; font.pixelSize: 14; text: "El celular tiene que estar en este mismo wifi. No le pases el código a nadie: quien lo tenga maneja tu PC." } }
            Fila { dice: "Carpetas en la red"; valor: "Para otras PC"; flecha: true; onToque: ventana.irA("z-red") }
            Fila { dice: "Compartir archivos"; valor: "Celular, memoria o código QR"; flecha: true; onToque: sis.abre(["onda-compartir"]) } }
    ]
    derecha: [
        Tarjeta { titulo: "Bluetooth"
            FilaSi { dice: "Bluetooth"; puesto: h.bt; onCambia: v => { BluezQt.Manager.bluetoothBlocked = !v; BluezQt.Manager.adapters.forEach(a => a.powered = v) } }
            FilaTexto { visible: h.bt && !!h.radio; dice: "Nombre de esta PC"; abajo: "Así la ven los demás"; texto: h.radio ? h.radio.name : ""; largo: 40; pista: "La PC de Tomás"; onGuarda: t => h.radio.name = t }
            FilaSi { visible: h.bt && !!h.radio; dice: "Que otros la encuentren"; abajo: "Déjalo puesto solo para emparejar"; puesto: h.radio ? h.radio.discoverable : false; onCambia: v => h.radio.discoverable = v }
            FilaTexto { id: apodo; property var cual: null; visible: cual !== null; dice: "Nuevo nombre"; texto: cual ? cual.name : ""; largo: 40; onEditaChanged: if (!edita) Qt.callLater(() => apodo.cual = null); onGuarda: t => { if (cual) cual.name = t } }
            Repeater { model: h.bt ? BluezQt.Manager.devices.filter(d => d.paired) : []
                Fila { required property var modelData; dice: modelData.name; flecha: true
                    valor: !modelData.connected ? "Desconectado" : modelData.battery ? "Conectado, " + modelData.battery.percentage + " %" : "Conectado"
                    onToque: ventana.despliega(this, [{ id: "va", dice: modelData.connected ? "Desconectar" : "Conectar" }, { id: "nombre", dice: "Cambiar el nombre" }, { id: "olvida", dice: "Olvidar" }], "", v => { const d = modelData
                        if (v === "va") d.connected ? d.disconnectFromDevice() : d.connectToDevice()
                        else if (v === "olvida") d.adapter.removeDevice(d)
                        else { apodo.cual = d; apodo.empieza() } }) } }
            Fila { visible: h.bt; dice: "Conectar algo nuevo"; abajo: "Audífonos, control, teclado…"; Boton { dice: "Buscar"; fuerte: true; onToque: ventana.enlaza("bt") } } },
        Tarjeta { titulo: "Más opciones"
            FilaSi { dice: "Modo avión"; puesto: !radios.wirelessEnabled && !h.bt; onCambia: v => manejo.enableAirplaneMode(v) }
            Fila { id: fd; property string dns: "auto"; readonly property var nombres: ({ auto: "El de tu internet", rapido: "Rápido", seguro: "Contra páginas falsas", familia: "Para la familia", otro: "Uno propio" }); dice: "Quién busca las páginas"; property string falla: ""; property bool pone: false; abajo: falla || "DNS de la red en la que estás"; valor: pone ? "Cambiando…" : nombres[dns] || ""; flecha: true
                function pon(q) { pone = !!q; falla = ""; sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/herramientas.py", "dns"].concat(q ? [q] : []), t => { pone = false; try { const r = JSON.parse(t.trim().split("\n").pop()); if (r.dns) dns = r.dns; else if (q) falla = r.error || "No se pudo cambiar" } catch (e) { if (q) falla = "No se pudo cambiar" } }) }
                Component.onCompleted: pon(""); onToque: ventana.despliega(this, [{ id: "auto", dice: "El de tu internet" }, { id: "rapido", dice: "Rápido, de Cloudflare" }, { id: "seguro", dice: "Bloquea páginas falsas, de Quad9" }, { id: "familia", dice: "Bloquea páginas para adultos, de Cloudflare" }], dns, v => pon(v)) }
            Fila { dice: "VPN"; valor: "Agregar o conectar"; flecha: true; onToque: ventana.pagina = "vpn" }
            Fila { dice: "Proxy"; flecha: true; onToque: ventana.pagina = "vpn" } }
    ]
}
