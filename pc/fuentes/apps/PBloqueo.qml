import QtQuick
import QtQuick.Layouts
Hoja {
    id: h
    property bool muro: false; property string cifrado: "…"
    function leeMuro() { h.muro = /^ENABLED=yes/m.test(sis.archivo("/etc/ufw/ufw.conf")) }
    Component.onCompleted: { leeMuro(); sis.corre("lsblk -no TYPE | grep -q crypt && echo si || echo no", t => h.cifrado = t === "si" ? "Activado" : "Sin cifrar") }
    izquierda: [
        Tarjeta { titulo: "Entrar"
            Fila { dice: "Cambiar contraseña"; flecha: true; onToque: ventana.abreKde("kcm_users") }
            FilaMenu { id: solo; dice: "Bloquear sola"; property bool auto: String(sis.lee("kscreenlockerrc", "Daemon", "Autolock", true)) === "true"
                opciones: [{ id: "1", dice: "Al minuto" }, { id: "5", dice: "A los 5 minutos" }, { id: "10", dice: "A los 10 minutos" }, { id: "30", dice: "A los 30 minutos" }, { id: "0", dice: "Nunca" }]
                elegida: auto ? String(sis.lee("kscreenlockerrc", "Daemon", "Timeout", 5)) : "0"
                onElige: v => { elegida = v; sis.pon("kscreenlockerrc", "Daemon", "Autolock", v !== "0"); if (v !== "0") sis.pon("kscreenlockerrc", "Daemon", "Timeout", Number(v)); h.avisaBloqueo() } }
            FilaSi { dice: "Pedir clave al despertar"; archivo: "kscreenlockerrc"; grupo: "Daemon"; clave: "LockOnResume"; defecto: true; onCambia: h.avisaBloqueo() } },
        Tarjeta { titulo: "Pantalla de bloqueo"
            Fila { dice: "Fondo"; valor: "En Apariencia"; flecha: true; onToque: ventana.pagina = "apariencia" }
            FilaSi { dice: "Música y batería"; puesto: String(sis.lee("ondarc", "Bloqueo", "tarjetas", true)) === "true"; onCambia: v => { puesto = v; sis.ponOnda("Bloqueo", "tarjetas", v) } }
            Fila { dice: "Probarla ahora"; Boton { dice: "Bloquear"; onToque: sis.abre(["loginctl", "lock-session"]) } } }
    ]
    function avisaBloqueo() { sis.llama("org.freedesktop.ScreenSaver", "/ScreenSaver", "org.kde.screensaver", "configure") }
    derecha: [
        Tarjeta { titulo: "Permisos de las apps"
            Fila { dice: "Cámara, micrófono y archivos"; abajo: "De las apps instaladas desde la Tienda"; valor: "Ver"; flecha: true; onToque: sis.abre(["systemsettings", "kcm_app-permissions"]) } },
        Tarjeta { titulo: "Protección"
            FilaSi { dice: "Cortafuegos"; abajo: "Pide tu contraseña para cambiarlo"; puesto: h.muro; onCambia: v => sis.corre(v ? "pkexec /usr/sbin/ufw --force enable" : "pkexec /usr/sbin/ufw disable", () => h.leeMuro()) }
            Fila { dice: "Reglas del cortafuegos"; flecha: true; onToque: ventana.abreKde("kcm_firewall") }
            Fila { dice: "Disco cifrado"; valor: h.cifrado } }
    ]
}
