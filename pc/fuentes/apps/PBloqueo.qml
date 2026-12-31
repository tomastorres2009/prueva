import QtQuick
import QtQuick.Layouts
Hoja {
    id: h
    property bool muro: false; property string cifrado: "…"
    function leeMuro() { h.muro = /^ENABLED=yes/m.test(sis.archivo("/etc/ufw/ufw.conf")) }
    property var cel: ({ equipos: [] }); property string notaC: ""
    function celular(a) { notaC = ""; sis.ejecuta(["/usr/bin/python3", "-I", "/usr/lib/onda/desbloquea.py"].concat(a), t => { try { const o = JSON.parse(t.trim().split("\n").pop()); if (o.error) { notaC = o.error; celular(["estado"]) } else cel = o } catch (e) { } }) }
    Component.onCompleted: { celular(["estado"]); entrega(["estado"]); leeMuro(); sis.corre("lsblk -no TYPE | grep -q crypt && echo si || echo no", t => h.cifrado = t === "si" ? "Activado" : "Sin cifrar") }
    // Con que se desbloquea. Lo comprueba y lo guarda el sistema (pin.py): aca solo se escribe, y va por la entrada del programa, nunca en la orden.
    property string modo: ""; property string poniendo: ""; property string notaP: ""; property bool bienP: false; property string primero: ""; property bool yendoP: false
    readonly property var forma: [{ id: "", dice: "Contraseña" }, { id: "pin", dice: "PIN" }, { id: "patron", dice: "Patrón" }]
    function entrega(args, dato) { notaP = ""; yendoP = true; sis.entrega("pin", ["/usr/bin/python3", "-I", "/usr/lib/onda/pin.py"].concat(args), JSON.stringify(dato || {})) }
    function empieza(m) { notaP = ""; primero = ""; repetido = false; pa.text = ""; pn.text = ""; pr.text = ""; if (pt.item) pt.item.limpia(); poniendo = m; if (m) pa.enfoca() }
    function guardaPin() { const c = poniendo === "pin" ? pn.text : poniendo === "patron" ? primero : ""; entrega(poniendo === "nada" ? ["quita"] : ["pon", poniendo], { contrasena: pa.text, clave: c }) }
    readonly property bool sirveP: !yendoP && pa.text !== "" && (poniendo === "nada" || poniendo === "pin" && /^[0-9]{4,12}$/.test(pn.text) && pn.text === pr.text || poniendo === "patron" && primero !== "" && repetido)
    property bool repetido: false
    Connections { target: sis; function onLinea(id, t) { if (id !== "pin") return; let r; try { r = JSON.parse(t) } catch (e) { return } h.yendoP = false; if (r.error) { h.bienP = false; h.notaP = r.error; return } h.modo = r.tipo; if (h.poniendo) { const n = h.poniendo; h.empieza(""); h.bienP = true; h.notaP = n === "nada" ? "Listo: se desbloquea con tu contraseña" : n === "pin" ? "Listo: ya puedes desbloquear con tu PIN" : "Listo: ya puedes desbloquear con tu patrón" } } }
    izquierda: [
        Tarjeta { titulo: "Entrar"
            FilaMenu { linea: false; dice: "Desbloquear con"; opciones: h.forma; elegida: h.modo; onElige: v => { if (v !== h.modo || v) h.empieza(v || "nada") } }
            Pliegue { abierto: h.poniendo !== ""
                Campo { id: pa; Layout.fillWidth: true; Layout.topMargin: 6; Layout.bottomMargin: 8; implicitHeight: 40; tapado: true; pista: "Tu contraseña de siempre"; onAcepta: h.poniendo === "pin" ? pn.enfoca() : h.sirveP && h.guardaPin() }
                Campo { id: pn; visible: h.poniendo === "pin"; Layout.fillWidth: true; Layout.bottomMargin: 8; implicitHeight: 40; tapado: true; pista: "PIN nuevo, de 4 a 12 números"; onAcepta: pr.enfoca() }
                Campo { id: pr; visible: h.poniendo === "pin"; Layout.fillWidth: true; Layout.bottomMargin: 8; implicitHeight: 40; tapado: true; pista: "El PIN otra vez"; onAcepta: if (h.sirveP) h.guardaPin() }
                Letra { visible: h.poniendo === "patron"; Layout.fillWidth: true; Layout.topMargin: 4; horizontalAlignment: Text.AlignHCenter; font.pixelSize: 15; text: !h.primero ? "Dibuja tu patrón" : h.repetido ? "Muy bien. Ahora guárdalo" : "Dibújalo otra vez" }
                Loader { id: pt; active: h.poniendo === "patron"; visible: active; Layout.alignment: Qt.AlignHCenter; Layout.preferredWidth: 216; Layout.preferredHeight: active ? 216 : 0; source: "file:///usr/share/onda/bloqueo/Patron.qml"
                    Connections { target: pt.item
                        function onEmpieza() { h.notaP = ""; if (h.repetido) { h.primero = ""; h.repetido = false } }
                        function onListo(c) { if (c.length < 5) { pt.item.mal = true; h.bienP = false; h.notaP = "Une al menos 4 puntos" } else if (!h.primero) { h.primero = c; pt.item.limpia() } else if (c === h.primero) h.repetido = true; else { pt.item.mal = true; h.primero = ""; h.bienP = false; h.notaP = "No son iguales. Empieza de nuevo" } } } }
                RowLayout { Layout.fillWidth: true; Layout.topMargin: 4; Layout.bottomMargin: 10; spacing: 8
                    Letra { Layout.fillWidth: true; font.pixelSize: 13; opacity: 0.94; text: h.poniendo === "pin" && pr.text !== "" && pn.text !== pr.text ? "Los dos PIN no son iguales" : "" }
                    Boton { dice: "Cancelar"; onToque: h.empieza("") }
                    Boton { dice: h.yendoP ? "Guardando…" : h.poniendo === "nada" ? "Volver a la contraseña" : "Guardar"; fuerte: true; enabled: h.sirveP; onToque: h.guardaPin() } } }
            Letra { visible: h.notaP !== ""; Layout.fillWidth: true; Layout.bottomMargin: 8; wrapMode: Text.Wrap; font.pixelSize: 14; color: h.bienP ? "#a8efb8" : "#ffb4a8"; text: h.notaP; Accessible.role: Accessible.AlertMessage }
            Letra { visible: h.modo !== "" && h.notaP === "" && !h.poniendo; Layout.fillWidth: true; Layout.bottomMargin: 8; wrapMode: Text.Wrap; font.pixelSize: 14; font.weight: Font.Normal; opacity: 0.94; text: "Tu contraseña sigue sirviendo, y es la que se pide al encender la PC. A los 5 errores hay que esperar cada vez más." }
            Fila { dice: "Contraseña"; valor: "Usuario y contraseña"; flecha: true; onToque: ventana.pagina = "cuenta" }
            FilaMenu { id: solo; dice: "Bloquear sola"; property bool auto: String(sis.lee("kscreenlockerrc", "Daemon", "Autolock", true)) === "true"
                opciones: [{ id: "1", dice: "Al minuto" }, { id: "5", dice: "A los 5 minutos" }, { id: "10", dice: "A los 10 minutos" }, { id: "30", dice: "A los 30 minutos" }, { id: "0", dice: "Nunca" }]
                elegida: auto ? String(sis.lee("kscreenlockerrc", "Daemon", "Timeout", 5)) : "0"
                onElige: v => { elegida = v; sis.pon("kscreenlockerrc", "Daemon", "Autolock", v !== "0"); if (v !== "0") sis.pon("kscreenlockerrc", "Daemon", "Timeout", Number(v)); h.avisaBloqueo() } }
            FilaMenu { dice: "Pedir la clave"; opciones: [{ id: "0", dice: "Al momento" }, { id: "5", dice: "Después de 5 segundos" }, { id: "60", dice: "Después de 1 minuto" }, { id: "300", dice: "Después de 5 minutos" }]; elegida: String(sis.lee("kscreenlockerrc", "Daemon", "LockGrace", 5)); onElige: v => { elegida = v; sis.pon("kscreenlockerrc", "Daemon", "LockGrace", Number(v)); h.avisaBloqueo() } }
            FilaSi { dice: "Pedir clave al despertar"; archivo: "kscreenlockerrc"; grupo: "Daemon"; clave: "LockOnResume"; defecto: true; onCambia: h.avisaBloqueo() } },
        Tarjeta { titulo: "Desbloquear con el celular"
            Repeater { model: h.cel.equipos; FilaSi { required property var modelData; required property int index; linea: index > 0; dice: modelData.nombre; puesto: modelData.si; onCambia: v => { puesto = v; h.celular(["pon", modelData.id, v ? "si" : "no"]) } } }
            Fila { visible: !h.cel.equipos.length; linea: false; dice: "Empareja tu celular"; abajo: "En Red y Bluetooth, con KDE Connect"; flecha: true; onToque: ventana.pagina = "red" }
            Letra { Layout.fillWidth: true; Layout.bottomMargin: 10; wrapMode: Text.Wrap; font.pixelSize: 14; font.weight: Font.Normal; opacity: 0.94; text: h.notaC || "En KDE Connect toca «Ejecutar orden» y «Desbloquear la PC». Quien tenga tu celular abierto podrá hacerlo. Al encender, y una vez al día, se pide tu contraseña." } },
        Tarjeta { titulo: "Pantalla de bloqueo"
            Fila { dice: "Fondo"; valor: "En Apariencia"; flecha: true; onToque: ventana.pagina = "apariencia" }
            FilaTexto { dice: "Mensaje"; abajo: "Un teléfono, por si la pierdes"; texto: String(sis.lee(sis.casa() + "/.config/ondarc", "Bloqueo", "mensaje", "")); largo: 90; vacio: true; pista: "Si la encuentras, llama al…"; onGuarda: t => { texto = t; sis.ponOnda("Bloqueo", "mensaje", t) } }
            FilaSi { dice: "Música y batería"; puesto: String(sis.lee("ondarc", "Bloqueo", "tarjetas", true)) === "true"; onCambia: v => { puesto = v; sis.ponOnda("Bloqueo", "tarjetas", v) } }
            Fila { dice: "Probarla ahora"; Boton { dice: "Bloquear"; onToque: sis.abre(["loginctl", "lock-session"]) } } }
    ]
    // Widgets de las apps: quien los pidio y a quien se le dijo que si.
    property var widgets: []; property string notaW: ""
    function leeWidgets() { sis.sigue("widgets", ["/usr/bin/python3", "-I", "/usr/lib/onda/tarjetas.py", "lista"]) }
    function widget(que, app) { notaW = ""; sis.sigue("widget", ["/usr/bin/python3", "-I", "/usr/lib/onda/tarjetas.py", que].concat(app ? [app] : [])) }
    Connections { target: sis
        function onLinea(id, t) { if (id !== "widgets" && id !== "widget") return; let r; try { r = JSON.parse(t) } catch (e) { return } if (id === "widgets") h.widgets = r; else if (r.error) h.notaW = r.error }
        function onTermino(id, c) { if (id === "widget") h.leeWidgets() } }
    Timer { interval: 4000; running: h.visible; repeat: true; triggeredOnStart: true; onTriggered: h.leeWidgets() }
    function avisaBloqueo() { sis.llama("org.freedesktop.ScreenSaver", "/ScreenSaver", "org.kde.screensaver", "configure") }
    derecha: [
        Tarjeta { titulo: "Claude"
            Fila { linea: false; dice: "Control de Claude"; abajo: "Que vea y maneje tu PC, cuando tú quieras"; flecha: true; onToque: ventana.pagina = "claude" } },
        Tarjeta { titulo: "Widgets de tus apps"
            FilaSi { dice: "Mostrarlos al bloquear"; puesto: String(sis.lee("ondarc", "Bloqueo", "apps", true)) === "true"; onCambia: v => { puesto = v; sis.ponOnda("Bloqueo", "apps", v) } }
            Repeater { model: h.widgets
                FilaSi { required property var modelData; dice: modelData.nombre; abajo: modelData.permiso === null ? "Pide permiso" : modelData.widgets.map(w => w.titulo).join(", ") || "Sin widgets ahora"; puesto: modelData.permiso === true; onCambia: v => { puesto = v; h.widget(v ? "permite" : "niega", modelData.app) } } }
            Letra { visible: !h.widgets.length; Layout.fillWidth: true; Layout.bottomMargin: 8; wrapMode: Text.Wrap; font.pixelSize: 14; font.weight: Font.Normal; opacity: 0.94; text: "Cuando una app ofrezca un widget, te pregunta primero y queda aquí. Los ve cualquiera que mire tu PC bloqueada." }
            Fila { id: ej; readonly property bool esta: h.widgets.some(w => w.app === "onda-ajustes"); dice: "Widget de ejemplo"; Boton { dice: ej.esta ? "Quitar" : "Poner"; onToque: h.widget(ej.esta ? "olvida" : "ejemplo", ej.esta ? "onda-ajustes" : "") } }
            Letra { visible: h.notaW !== ""; Layout.fillWidth: true; Layout.bottomMargin: 8; wrapMode: Text.Wrap; text: h.notaW; font.pixelSize: 14 } },
        Tarjeta { titulo: "Permisos de las apps"
            Fila { dice: "Cámara, micrófono y archivos"; abajo: "De las apps instaladas desde la Tienda"; valor: "Ver"; flecha: true; onToque: sis.abre(["systemsettings", "kcm_app-permissions"]) } },
        Tarjeta { titulo: "Protección"
            Fila { dice: "Cifrado del disco"; valor: h.cifrado }
            Fila { dice: "Cortafuegos"; valor: h.muro ? "Activado" : "Apagado" }
            Fila { dice: "Antivirus y cortafuegos"; valor: "Defensa"; flecha: true; onToque: sis.abre(["onda-defensa"]) } }
    ]
}
