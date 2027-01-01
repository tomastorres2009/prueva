import QtQuick
import QtQuick.Layouts
Hoja {
    id: h
    property var yo: ({ usuario: "", nombre: "", admin: false, foto: "", cambio: "", solo: false, huella: false }); property var otras: []
    property string nota: ""; property bool bien: false; property string yendo: ""
    property string abierta: ""      // que parte esta desplegada: clave, agrega, foto o el usuario de alguien
    property string segura: ""; property bool guardaArchivos: true
    readonly property var py: ["/usr/bin/python3", "-I", "/usr/lib/onda/persona.py"]
    function lee() { sis.sigue("persona", py.concat(["mira"])) }
    // Lo escrito va por la entrada del programa: una clave en la orden quedaria a la vista de cualquiera.
    function hace(que, args, dato, hecho) { nota = ""; yendo = que; dicho = hecho; sis.entrega("cambia", py.concat(args), JSON.stringify(dato || {})) }
    property string dicho: ""
    // Con la proteccion con codigos puesta, cambiar la contraseña pide un codigo y una hora
    property var cod: ({ si: false, fase: "", falta: 0 }); readonly property bool frena: cod.si && cod.fase !== "listo"
    property string codq: ""; function codigos(q, d) { codq = q; sis.entrega("cod", ["/usr/bin/python3", "-I", "/usr/lib/onda/codigos.py", q], JSON.stringify(d || {})) }
    property bool llavero: false
    Connections { target: sis; function onLinea(id, t) { if (id !== "llavero") return; let r; try { r = JSON.parse(t) } catch (e) { return } if (r.error) { if (h.abierta === "llavero") { h.bien = false; h.nota = r.error } } else { if (h.llavero && !r.cerrado) { h.bien = true; h.nota = "Listo: tus claves abren con tu contraseña de ahora"; h.abierta = "" } h.llavero = r.cerrado } } }
    Timer { interval: 15000; repeat: true; running: h.visible && h.cod.si; onTriggered: h.codigos("estado"); sis.sigue("llavero", ["/usr/bin/python3", "-I", "/usr/lib/onda/cartera.py", "estado"]) }
    Connections { target: sis; function onLinea(id, t) { if (id !== "cod") return; let r; try { r = JSON.parse(t) } catch (e) { return } if (r.error) { if (h.codq !== "estado") { h.bien = false; h.nota = r.error } } else { h.cod = r; if (r.nuevo) { h.nota = ""; qn.enfoca() } } } }
    property string dedo: ""; property bool leyendo: false; property int veces: 0
    Connections { target: sis
        function onLinea(id, t) { if (id !== "huella") return; if (/enroll-stage-passed/.test(t)) { h.veces++; h.dedo = "Bien. Levántalo y ponlo otra vez (" + h.veces + ")" } else if (/enroll-completed/.test(t)) h.dedo = "Listo, ya puedes entrar con ese dedo"; else if (/retry|swipe|centered|remove/.test(t)) h.dedo = "No se leyó bien. Prueba otra vez"; else if (/enroll-(failed|data-full|duplicate|disconnected|unknown)/.test(t)) h.dedo = /duplicate/.test(t) ? "Ese dedo ya está guardado" : "No se pudo guardar" }
        function onTermino(id, c) { if (id === "huella") h.leyendo = false } }
    function sello(f) { if (!f) return ""; const p = f.split("-").map(Number); return "Cambiada el " + new Date(p[0], p[1] - 1, p[2]).toLocaleDateString(Qt.locale(), "d 'de' MMMM 'de' yyyy") }
    function usuarioDe(n) { return ventana.plano(n).replace(/[^a-z0-9]+/g, "").replace(/^[0-9]+/, "").slice(0, 30) }
    // Cuenta largo y variedad; es una guia, no una traba.
    function fuerza(c) { if (c.length < 6) return 0; const t = [/[a-z]/, /[A-Z]/, /[0-9]/, /[^A-Za-z0-9]/].filter(r => r.test(c)).length; return c.length >= 14 || c.length >= 10 && t >= 3 ? 3 : c.length >= 8 && t >= 2 ? 2 : 1 }
    Component.onCompleted: { lee(); codigos("estado") }
    Connections { target: sis
        function onLinea(id, t) {
            if (id !== "persona" && id !== "cambia") return
            let r; try { r = JSON.parse(t) } catch (e) { return }
            if (id === "persona") { if (r.yo) { h.yo = r.yo; h.otras = r.otras } }
            else if (r.error) { h.bien = false; h.nota = r.error }
            else { h.bien = true; h.nota = h.dicho; if (h.yendo === "clave") { cl.limpia(); h.codigos("estado") } else ag.limpia(); h.abierta = "" } }
        function onTermino(id, c) { if (id === "cambia" || id === "entrar") { if (id === "entrar") { h.bien = c === 0; h.nota = c === 0 ? h.dicho : "No se cambió: faltó autorizarlo con la clave" } h.yendo = ""; h.lee() } } }
    Selector { id: elige; title: "Elegir tu foto"; nameFilters: ["Fotos (*.jpg *.jpeg *.png *.webp)"]; onAccepted: h.hace("foto", ["foto", decodeURIComponent(selectedFile.toString().replace(/^file:\/\//, ""))], null, "Foto cambiada") }
    component Escribe: Campo { Layout.fillWidth: true; Layout.bottomMargin: 8; implicitHeight: 40; tapado: true }
    component Fuerza: RowLayout { property int n: 0; property string clave; visible: clave !== ""; Layout.fillWidth: true; Layout.bottomMargin: 10; spacing: 6
        Repeater { model: 3; Rectangle { required property int index; Layout.fillWidth: true; implicitHeight: 5; radius: 2.5; color: index < parent.n ? ["#ff7b6b", "#ffc861", "#6fcf5f"][parent.n - 1] : "#33ffffff"; Behavior on color { ColorAnimation { duration: 160 } } } }
        Letra { text: ["Muy corta", "Débil", "Buena", "Fuerte"][parent.n]; font.pixelSize: 13; Layout.preferredWidth: 72; horizontalAlignment: Text.AlignRight } }

    arriba: [
        Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 112; radius: 22; color: "#1affffff"; border.width: 1; border.color: "#40ffffff"
            Cara { id: cara; x: 20; lado: 78; nombre: h.yo.nombre; foto: h.yo.foto; anchors.verticalCenter: parent.verticalCenter
                Rectangle { anchors.fill: parent; radius: width / 2; color: "#90000000"; opacity: zf.containsMouse || h.yendo === "foto" ? 1 : 0; Behavior on opacity { NumberAnimation { duration: 140 } } Glifo { nombre: "camara"; tam: 26; anchors.centerIn: parent } }
                MouseArea { id: zf; anchors.fill: parent; hoverEnabled: true; onClicked: elige.open(); Accessible.role: Accessible.Button; Accessible.name: "Cambiar foto"; Accessible.onPressAction: elige.open() } }
            Column { anchors { left: cara.right; leftMargin: 18; right: bf.left; rightMargin: 12; verticalCenter: parent.verticalCenter } spacing: 3
                Letra { width: parent.width; text: h.yo.nombre; font.pixelSize: 23; font.weight: Font.DemiBold }
                Letra { width: parent.width; text: (h.yo.admin ? "Administrador" : "Usuario normal") + " · " + h.yo.usuario; font.pixelSize: 14; opacity: 0.94 } }
            Boton { id: bf; anchors { right: parent.right; rightMargin: 20; verticalCenter: parent.verticalCenter } dice: h.yendo === "foto" ? "Cambiando…" : "Cambiar foto"; enabled: !h.yendo; onToque: elige.open() } },
        Pliegue { abierto: h.nota !== ""
        Rectangle { Layout.fillWidth: true; implicitHeight: 40; radius: 14; color: h.bien ? "#4d1f8a66" : "#4dc0392b"; border.width: 1; border.color: "#40ffffff"
            Letra { x: 16; width: parent.width - 32; anchors.verticalCenter: parent.verticalCenter; text: h.nota; font.pixelSize: 14; Accessible.role: Accessible.AlertMessage } } }
    ]
    izquierda: [
        Tarjeta { titulo: "Tú"
            FilaTexto { dice: "Nombre"; texto: h.yo.nombre; ocupado: h.yendo === "nombre"; onGuarda: t => h.hace("nombre", ["nombre"], { nombre: t }, "Nombre cambiado") }
            Fila { dice: "Usuario"; abajo: "El de tus carpetas; no cambia"; valor: h.yo.usuario } },
        Tarjeta { titulo: "Contraseña"
            Fila { dice: "Contraseña de esta PC"; abajo: h.sello(h.yo.cambio); Boton { dice: h.abierta === "clave" ? "Cancelar" : "Cambiar"; enabled: h.yendo !== "clave"; onToque: { cl.limpia(); h.nota = ""; h.abierta = h.abierta === "clave" ? "" : "clave"; if (h.abierta) (h.frena ? qa : ca).enfoca() } } }
            Pliegue { abierto: h.abierta === "clave" && h.frena
            ColumnLayout { Layout.fillWidth: true; Layout.topMargin: 6; spacing: 0
                Letra { Layout.fillWidth: true; Layout.bottomMargin: 10; wrapMode: Text.Wrap; font.pixelSize: 14; text: h.cod.fase === "espera" ? "Podrás cambiarla en " + Math.max(1, Math.ceil(h.cod.falta / 60)) + " minutos. Te aviso." : h.cod.fase === "codigo" ? "El código está en la app Códigos. Cópialo y escríbelo aquí." : "Primero pide un código. Una hora después de ponerlo ya puedes cambiarla." }
                Escribe { id: qa; visible: h.cod.fase === ""; pista: "Tu contraseña de ahora"; onAcepta: qp.toque() }
                Escribe { id: qn; visible: h.cod.fase === "codigo"; tapado: false; pista: "El código de 6 números"; onAcepta: qc.toque() }
                RowLayout { Layout.bottomMargin: 10; spacing: 8
                    Boton { id: qp; visible: h.cod.fase === ""; dice: "Pedir código"; fuerte: true; enabled: qa.text !== ""; onToque: { h.codigos("pide", { contrasena: qa.text, para: "Cambiar la contraseña" }); qa.text = "" } }
                    Boton { id: qc; visible: h.cod.fase === "codigo"; dice: "Confirmar"; fuerte: true; enabled: qn.text.replace(/\D/g, "").length === 6; onToque: { h.codigos("confirma", { codigo: qn.text }); qn.text = "" } }
                    Boton { visible: h.cod.fase === "codigo"; dice: "Abrir Códigos"; onToque: sis.abre(["onda-codigos"]) }
                    Boton { visible: h.cod.fase !== ""; dice: "Cancelar el pedido"; onToque: h.codigos("cancela") } } } }
            Pliegue { abierto: h.abierta === "clave" && !h.frena
            ColumnLayout { id: cl; Layout.fillWidth: true; Layout.topMargin: 6; spacing: 0
                function limpia() { ca.text = ""; cn.text = ""; cr.text = "" }
                readonly property bool sirve: ca.text !== "" && cn.text.length >= 6 && cn.text === cr.text && !h.yendo
                function va() { if (sirve) h.hace("clave", ["clave"], { actual: ca.text, nueva: cn.text }, "Contraseña cambiada. Úsala desde la próxima vez que entres") }
                Escribe { id: ca; pista: "La de ahora"; onAcepta: cn.enfoca() }
                Escribe { id: cn; pista: "La nueva"; onAcepta: cr.enfoca() }
                Fuerza { clave: cn.text; n: h.fuerza(cn.text) }
                Escribe { id: cr; pista: "La nueva otra vez"; onAcepta: cl.va() }
                RowLayout { Layout.fillWidth: true; Layout.bottomMargin: 10
                    Letra { Layout.fillWidth: true; font.pixelSize: 13; opacity: 0.9; text: cr.text !== "" && cn.text !== cr.text ? "Las dos nuevas no son iguales" : "" }
                    Boton { dice: h.yendo === "clave" ? "Cambiando…" : "Guardar contraseña"; fuerte: true; enabled: cl.sirve; onToque: cl.va() } } } }
            FilaSi { dice: "Entrar sin contraseña al encender"; abajo: "Cualquiera que prenda la PC entra a lo tuyo"; puesto: h.yo.solo; onCambia: v => { h.dicho = v ? "Listo: la PC entra sola al encender" : "Listo: la PC pide la contraseña al encender"; h.nota = ""; h.yendo = "entrar"; sis.sigue("entrar", ["pkexec", "/usr/lib/onda/raiz.py", "entrar", v ? h.yo.usuario : "-"]) } }
            Fila { visible: h.yo.huella; dice: "Huella"; abajo: h.dedo; Boton { dice: h.leyendo ? "Cancelar" : "Agregar"; onToque: { if (h.leyendo) { sis.para("huella"); h.leyendo = false; h.dedo = ""; return } h.leyendo = true; h.veces = 0; h.dedo = "Pon el índice derecho en el lector"; sis.sigue("huella", ["fprintd-enroll", "-f", "right-index-finger"]) } } }
            Fila { dice: "Protección con códigos"; abajo: "Un código y una hora de espera para cambiarla"; valor: h.cod.si ? "Puesta" : "Sin poner"; flecha: true; onToque: sis.abre(["onda-codigos"]) }
            Fila { visible: h.llavero; dice: "Tus claves guardadas están cerradas"; abajo: "Abren con una contraseña que tenías antes"; Boton { dice: h.abierta === "llavero" ? "Cancelar" : "Arreglar"; onToque: { h.nota = ""; h.abierta = h.abierta === "llavero" ? "" : "llavero"; if (h.abierta) lv.enfoca() } } }
            Pliegue { abierto: h.llavero && h.abierta === "llavero"
            ColumnLayout { Layout.fillWidth: true; Layout.topMargin: 6; spacing: 0
                Escribe { id: lv; pista: "La contraseña de antes"; onAcepta: la.enfoca() }
                Escribe { id: la; pista: "La de ahora"; onAcepta: lb.toque() }
                Boton { id: lb; Layout.bottomMargin: 10; dice: "Abrirlas con la de ahora"; fuerte: true; enabled: lv.text !== "" && la.text !== ""; onToque: { sis.entrega("llavero", ["/usr/bin/python3", "-I", "/usr/lib/onda/cartera.py", "junta"], JSON.stringify({ vieja: lv.text, actual: la.text })); lv.text = ""; la.text = "" } } } }
            Fila { dice: "Claves guardadas"; abajo: "Las del wifi y las de tus apps"; flecha: true; onToque: sis.abre(["onda-claves"]) }
            Fila { dice: "Al bloquear la PC"; valor: "Bloqueo y entrada"; flecha: true; onToque: ventana.pagina = "bloqueo" } }
    ]
    derecha: [
        Tarjeta { titulo: "Otras personas"
            Letra { visible: !h.otras.length && h.abierta !== "agrega"; Layout.fillWidth: true; Layout.bottomMargin: 10; wrapMode: Text.Wrap; font.pixelSize: 14; font.weight: Font.Normal; opacity: 0.94; text: "Solo tú usas esta PC. Cada persona que agregues tiene sus archivos, su fondo y su contraseña." }
            Repeater { model: h.otras
                ColumnLayout { id: p; required property var modelData; Layout.fillWidth: true; spacing: 0; readonly property bool abre: h.abierta === "u:" + modelData.usuario
                    Item { Layout.fillWidth: true; implicitHeight: 58
                        Cara { id: cp; lado: 40; nombre: p.modelData.nombre; foto: p.modelData.foto; tono: ["#5b4bb5", "#1787a8", "#b8772a", "#1f8a66"][p.modelData.usuario.length % 4]; anchors.verticalCenter: parent.verticalCenter }
                        Column { anchors { left: cp.right; leftMargin: 12; right: bp.left; rightMargin: 10; verticalCenter: parent.verticalCenter }
                            Letra { width: parent.width; text: p.modelData.nombre } Letra { width: parent.width; text: p.modelData.admin ? "Administrador" : "Usuario normal"; font.pixelSize: 13; font.weight: Font.Normal; opacity: 0.94 } }
                        Boton { id: bp; anchors { right: parent.right; verticalCenter: parent.verticalCenter } dice: p.abre ? "Listo" : "Editar"; onToque: { h.segura = ""; h.guardaArchivos = true; h.abierta = p.abre ? "" : "u:" + p.modelData.usuario } } }
                    FilaSi { visible: p.abre; dice: "Administrador"; abajo: "Puede instalar y cambiar toda la PC"; puesto: p.modelData.admin; onCambia: v => h.hace("tipo", ["tipo", p.modelData.usuario, v ? "admin" : "normal"], null, "Listo") }
                    FilaSi { visible: p.abre; dice: "Al borrar, guardar sus archivos"; abajo: "Quedan en su carpeta"; puesto: h.guardaArchivos; onCambia: v => { h.guardaArchivos = v; h.segura = "" } }
                    Fila { visible: p.abre; dice: "Borrar a " + p.modelData.nombre; abajo: h.segura === p.modelData.usuario ? (h.guardaArchivos ? "Se borra la cuenta. Sus archivos quedan" : "Se borran la cuenta y TODOS sus archivos. No se puede deshacer") : ""
                        Boton { dice: h.yendo === "borra" ? "Borrando…" : h.segura === p.modelData.usuario ? "Sí, borrar" : "Borrar"; fuerte: h.segura === p.modelData.usuario; enabled: !h.yendo
                            onToque: { if (h.segura !== p.modelData.usuario) h.segura = p.modelData.usuario; else { h.segura = ""; h.hace("borra", ["borra", p.modelData.usuario, h.guardaArchivos ? "guarda" : "todo"], null, "Se borró a " + p.modelData.nombre) } } } } } }
            Fila { dice: "Agregar una persona"; Boton { dice: h.abierta === "agrega" ? "Cancelar" : "Agregar"; onToque: { ag.limpia(); h.nota = ""; h.abierta = h.abierta === "agrega" ? "" : "agrega"; if (h.abierta) an.enfoca() } } }
            Pliegue { abierto: h.abierta === "agrega"
            ColumnLayout { id: ag; Layout.fillWidth: true; Layout.topMargin: 6; spacing: 0
                property bool jefe: false
                function limpia() { an.text = ""; au.text = ""; ac.text = ""; ar.text = ""; jefe = false }
                readonly property bool sirve: an.text.trim() !== "" && /^[a-z][a-z0-9_-]{0,30}$/.test(au.text) && ac.text.length >= 6 && ac.text === ar.text && !h.yendo
                function va() { if (sirve) h.hace("agrega", ["agrega"], { nombre: an.text.trim(), usuario: au.text, clave: ac.text, admin: jefe }, an.text.trim() + " ya puede entrar") }
                Escribe { id: an; tapado: false; pista: "Nombre"; onTextChanged: if (!au.activo) au.text = h.usuarioDe(text) }
                Escribe { id: au; tapado: false; pista: "Usuario, en minúsculas" }
                Escribe { id: ac; pista: "Contraseña" }
                Fuerza { clave: ac.text; n: h.fuerza(ac.text) }
                Escribe { id: ar; pista: "Contraseña otra vez"; onAcepta: ag.va() }
                FilaSi { dice: "Administrador"; abajo: "Puede instalar y cambiar toda la PC"; puesto: ag.jefe; onCambia: v => ag.jefe = v }
                RowLayout { Layout.fillWidth: true; Layout.topMargin: 4; Layout.bottomMargin: 10
                    Letra { Layout.fillWidth: true; font.pixelSize: 13; opacity: 0.9; text: ar.text !== "" && ac.text !== ar.text ? "Las contraseñas no son iguales" : "" }
                    Boton { dice: h.yendo === "agrega" ? "Creando…" : "Crear cuenta"; fuerte: true; enabled: ag.sirve; onToque: ag.va() } } } } },
        Tarjeta { titulo: "Prestar la PC"
            Fila { linea: false; dice: "Invitado y niños"; abajo: "Una cuenta que se borra sola, y límites de tiempo"; flecha: true; onToque: ventana.pagina = "familia" } },
        Tarjeta { titulo: "Copia de mis archivos"
            Fila { dice: "Copias a un disco externo"; abajo: "Guarda versiones de tus carpetas"; flecha: true; onToque: ventana.irA("d-copias") } }
    ]
}
