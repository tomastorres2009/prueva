#!/usr/bin/python3 -I
"""El buscador del menu de inicio: las paginas de Ajustes, las herramientas y las acciones, tambien por el nombre que tenian en Windows.

busca.py TEXTO        lo que encontraria, un renglon por cosa
busca.py abre|exacto TEXTO   abre lo mas parecido, o solo lo que se llama asi
busca.py servicio     lo que pregunta KRunner (org.kde.krunner1). Se cierra solo si nadie busca en un rato, para no ocupar memoria
Las paginas salen de /usr/share/onda/busca.json, que se arma desde las mismas apps.
"""
import json, os, subprocess, sys, unicodedata
def llana(s): return " ".join("".join(c if c.isalnum() or c == "+" else " " for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn").split())
APAGAR = ["/usr/bin/qdbus6", "org.kde.LogoutPrompt", "/LogoutPrompt"]
# id de la pagina -> como se llamaba en Windows
VIEJOS = {
    "ajustes:general": "panel de control;configuracion;settings;control panel;opciones;restablecer;restablecer este equipo;restaurar de fabrica", "ajustes:apariencia": "personalizacion;personalizar;fondo de pantalla;papel tapiz;pantalla de bloqueo", "ajustes:temas": "temas",
    "ajustes:dock": "barra de tareas;taskbar", "ajustes:estilo": "fuentes;letras;tipos de letra;cursores", "ajustes:red": "wifi;internet;redes;centro de redes;escritorio remoto;anydesk;teamviewer;adaptador de red;modo avion;conexiones de red;ncpa.cpl;datos usados", "ajustes:vpn": "vpn;proxy;dns;ip fija;ipconfig;red oculta", "ajustes:atajos": "atajos de teclado;teclas rapidas;combinaciones de teclas", "ajustes:instaladas": "desinstalar un programa;agregar o quitar programas", "ajustes:celular": "enlace movil;tu telefono;phone link",
    "ajustes:puntero": "mouse;raton;propiedades del mouse;main.cpl;puntero del mouse;color del puntero;velocidad del mouse;doble clic", "ajustes:encendido": "pantalla de inicio;boot logo;logo de arranque;bienvenida al encender",
    "ajustes:bloqueo": "pin;patron;windows hello;opciones de inicio de sesion;desbloquear con pin",
    "ajustes:cuenta": "usuarios;cuentas de usuario;cambiar contrasena;administrador", "ajustes:familia": "control parental;family safety", "ajustes:avisos": "notificaciones;centro de actividades;asistente de concentracion",
    "ajustes:pantalla": "resolucion;luz nocturna;microfono;parlantes;segunda pantalla;proyectar;volumen;mezclador de volumen;brillo;configuracion de pantalla;tasa de refresco", "ajustes:bateria": "energia;opciones de energia;powercfg.cpl;plan de energia",
    "ajustes:apps": "agregar o quitar programas;programas y caracteristicas;desinstalar programas;aplicaciones predeterminadas;programas de inicio;appwiz.cpl;msconfig", "ajustes:teclado": "mouse;raton;touchpad;teclado en pantalla;idioma del teclado",
    "ajustes:acceso": "lupa;narrador;centro de accesibilidad;alto contraste;teclas especiales", "ajustes:actualizar": "windows update;actualizar;actualizaciones;buscar actualizaciones", "ajustes:acerca": "este equipo;informacion del sistema;msinfo32;propiedades del sistema;winver;dxdiag",
    "ajustes:espacio": "administracion de discos;desfragmentar;optimizar unidades;disco c;sensor de almacenamiento", "ajustes:nube": "onedrive;google drive;dropbox", "ajustes:fecha": "fecha y hora;zona horaria;cambiar la hora;region", "ajustes:rendimiento": "fps;medidor de fps;modo de juego;turbo", "ajustes:impresoras": "dispositivos e impresoras;agregar impresora",
    "centro:pc": "armoury crate;myasus;mi asus", "centro:ventiladores": "ventilador;fan", "centro:luces": "aura;aura sync;rgb;luces del teclado", "centro:sonido": "dts;dolby;ecualizador;realtek audio;sonic studio", "centro:potencia": "nvidia;panel de control de nvidia;geforce experience",
    "herramientas:arregla": "solucionador de problemas;solucionar problemas;no funciona;no hay internet;no suena", "herramientas:usb": "formatear;rufus;crear usb;grabar imagen;expulsar", "herramientas:escaner": "fax y escaner;escaner de windows",
    "herramientas:red": "carpetas compartidas;grupo hogar;unidad de red", "herramientas:color": "cuentagotas;selector de color;powertoys", "herramientas:luego": "apagado automatico;shutdown",
    "defensa:antivirus": "windows defender;microsoft defender;seguridad de windows;virus;malware", "defensa:red": "firewall de windows;firewall", "defensa:volver": "restaurar sistema;punto de restauracion;restauracion del sistema;sistema como antes",
    "defensa:copias": "copia de seguridad;historial de archivos;respaldo;backup", "defensa:privada": "almacen personal;personal vault;bitlocker;carpeta con clave", "defensa:historial": "visor de eventos;eventvwr",
    "bienvenida:equipo": "administrador de dispositivos;devmgmt.msc;hardware", "bienvenida:nucleo": "drivers;controladores;driver booster", "bienvenida:limpieza": "liberador de espacio;ccleaner;limpiar la pc;cleanmgr", "bienvenida:privacidad": "privacidad de windows;telemetria", "bienvenida:corre": "puedo correr;requisitos;juegos compatibles",
    "estudio:pizarra": "paint;paint 3d;dibujar;pintar;dibujo;mspaint;whiteboard", "estudio:tarjetas": "anki;flashcards", "estudio:concentra": "pomodoro;sesiones de concentracion",
}
# acceso.desktop -> como se llamaba. Solo sale si ese programa esta puesto
PROGRAMAS = {
    "onda-tareas": "administrador de tareas;task manager;taskmgr;monitor de recursos", "onda-archivos": "explorador de archivos;explorador;este equipo;mi pc;explorer;mis documentos;winrar;7zip;zip;descomprimir", "onda-notas": "bloc de notas;notas rapidas;sticky notes;onenote",
    "org.kde.kate": "notepad;notepad++;bloc de notas", "org.kde.konsole": "cmd;simbolo del sistema;powershell;linea de comandos;consola;windows terminal", "onda-gaming": "xbox;game bar;barra de juego;epic games", "onda-grabadora": "grabadora de voz;grabar audio", "onda-video": "editor de video;clipchamp;movie maker;capcut;recortar video",
    "onda-esparki": "cortana;copilot;siri;asistente", "onda-maps": "mapas;google maps", "onda-gmail": "correo;outlook;email", "onda-pdf": "adobe reader;acrobat;leer pdf;firmar pdf", "onda-galeria": "visor de fotos;ver fotos;photoshop;editar foto;quitar fondo;lightroom", "onda-fotos": "copia de fotos", "onda-musica": "groove;windows media player;reproductor;itunes",
    "onda-claves": "administrador de contrasenas;contrasenas guardadas;autenticador", "onda-portapapeles": "historial del portapapeles;emojis;simbolos", "onda-alarmas": "reloj;cronometro;temporizador;hora mundial", "onda-celular": "airdroid;pasar archivos al celular", "org.kde.discover": "microsoft store;play store;tienda de aplicaciones;descargar programas",
    "firefox-esr": "edge;internet explorer;microsoft edge", "libreoffice-writer": "word;wordpad;microsoft word;documento de texto", "libreoffice-calc": "excel;microsoft excel;hoja de calculo", "libreoffice-impress": "powerpoint;power point;diapositivas;presentacion", "org.kde.partitionmanager": "diskpart;particiones;crear particion", "vlc": "vlc", "org.kde.haruna": "vlc;reproductor de video;peliculas y tv",
}
# lo que se hace, en vez de abrirse
HACE = [
    ("apagar", "Apagar", "system-shutdown", [*APAGAR, "promptShutDown"], "apagar;apagar la pc;apagar equipo;turn off"), ("reiniciar", "Reiniciar", "system-reboot", [*APAGAR, "promptReboot"], "reiniciar;reiniciar la pc;restart"),
    ("salir", "Cerrar sesión", "system-log-out", [*APAGAR, "promptLogout"], "cerrar sesion;salir;cambiar de usuario"), ("dormir", "Dormir", "system-suspend", ["/usr/bin/systemctl", "suspend"], "suspender;dormir;hibernar"), ("bloquear", "Bloquear", "system-lock-screen", ["/usr/bin/loginctl", "lock-session"], "bloquear;bloquear la pc"),
    ("captura", "Tomar una captura", "onda-camara", ["/usr/bin/onda", "captura", "elige"], "recortes;herramienta de recortes;captura;captura de pantalla;pantallazo;screenshot;snipping tool"), ("graba", "Grabar la pantalla", "onda-grabadora", ["/usr/bin/onda", "captura", "graba"], "grabar pantalla;grabar la pantalla;obs"),
    ("lee", "Copiar el texto de la pantalla", "onda-portapapeles", ["/usr/bin/onda", "portapapeles", "texto"], "copiar texto de imagen;ocr;extraer texto"), ("claro", "Cambiar entre claro y oscuro", "onda-ajustes", ["/usr/bin/python3", "-I", "/usr/lib/onda/busca.py", "aspecto"], "modo oscuro;modo claro;tema oscuro;dark mode"),
]


ANTES = {"k": "centro", "d": "defensa", "z": "herramientas", "b": "bienvenida"}      # partes de Ajustes que tenian su ventana: sus nombres viejos siguen sirviendo
def viejos(i):
    p, _, h = i.partition(":"); return VIEJOS.get(i, "") + (";" + VIEJOS.get(f"{ANTES.get(h[0], '')}:{h[2:]}", "") if h[1:2] == "-" else "")
def cosas():
    """(id, lo que se lee, icono, de donde es, orden, nombres enteros, palabras sueltas, lo que KDE ya encuentra solo)"""
    r = []
    try:
        with open("/usr/share/onda/busca.json", encoding="utf-8") as f: paginas = json.load(f)
    except (OSError, ValueError): paginas = []
    for p in paginas:
        if p["id"] == "ajustes:solo" and not os.path.isdir("/boot/efi/EFI/Microsoft"): continue
        r.append((p["id"], "Ajustes" if p["id"] == "ajustes:general" else p["dice"], p["icono"], p["de"], p["orden"], [llana(p["dice"])] + [llana(x) for x in viejos(p["id"]).split(";") if x], set(llana(p["busca"] + " " + p["sub"]).split()), ""))
    for i, dice, icono, orden, n in HACE:
        if i == "dormir" and os.path.exists("/etc/systemd/sleep.conf.d/onda-no-duerme.conf"): continue   # en esta PC no despierta bien
        r.append((i, dice, icono, "Onda", orden, [llana(x) for x in n.split(";")], set(), ""))
    from gi.repository import Gio
    for d, n in PROGRAMAS.items():
        try: a = Gio.DesktopAppInfo.new(d + ".desktop")
        except TypeError: a = None   # no esta puesto
        if a: r.append((d + ".desktop", a.get_name(), (a.get_icon() or "onda") and (a.get_icon().to_string() if a.get_icon() else "onda"), "Apps", None, [llana(x) for x in n.split(";")], set(), llana(" ".join([a.get_name(), a.get_generic_name() or "", a.get_description() or "", *a.get_keywords()]))))
    return r
def busca(texto, lista, tope=5):
    q = llana(texto); t = q.split(); r = []
    if len(q) < 2: return r
    for c in lista:
        nombres, sueltas = c[5], c[6]; v = 0
        for n in nombres:
            if n == q: v = 1.0; break
            if n.startswith(q): v = max(v, .9 if len(q) > 2 else .5)
            elif len(q) > 2 and all(any(p.startswith(x) for p in n.split()) for x in t): v = max(v, .75)
        if not v and len(q) > 3 and all(any(p.startswith(x) for p in sueltas) for x in t): v = .5
        if v: r.append((v, c))
    r.sort(key=lambda x: -x[0]); firmes = [x for x in r if x[0] > .7]; return (firmes or r[:3])[:tope]   # lo que solo se parece estorba si ya hay algo claro
def hace(i, lista):
    c = next((c for c in lista if c[0] == i), None)
    if not c: return
    if c[4] is None:
        from gi.repository import Gio
        Gio.DesktopAppInfo.new(i).launch([], None)
    else: subprocess.Popen(["systemd-run", "--user", "--collect", "--quiet", *c[4]], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
def abre(texto, piso=.75):
    """Para la terminal y Esparki: abre lo mas parecido y dice que fue."""
    l = cosas(); r = [x for x in busca(texto, l) if x[0] >= piso]
    if not r: print(json.dumps({"error": f"No encontré nada con «{texto}»"}, ensure_ascii=False)); return 1
    hace(r[0][1][0], l); print(json.dumps({"abre": r[0][1][1], "de": r[0][1][3]}, ensure_ascii=False)); return 0
def aspecto():
    with open(os.path.expanduser("~/.config/kdeglobals"), encoding="utf-8", errors="replace") as f: claro = "ColorScheme=OndaClaro" in f.read()
    subprocess.run(["/usr/bin/onda", "aspecto", "oscuro" if claro else "claro"])
def nuevas(texto, lista):
    """Para el menu: sin lo que KDE ya muestra por su cuenta, que saldria dos veces."""
    t = llana(texto).split(); return [(v, c) for v, c in busca(texto, lista) if not (c[7] and all(x in c[7] for x in t))]
def servicio():
    import dbus, dbus.service
    from dbus.mainloop.glib import DBusGMainLoop
    from gi.repository import GLib
    DBusGMainLoop(set_as_default=True); lazo = GLib.MainLoop(); lista = cosas(); reloj = [0]
    def vivo():
        if reloj[0]: GLib.source_remove(reloj[0])
        reloj[0] = GLib.timeout_add_seconds(180, lazo.quit)
    nombre = None
    class Busca(dbus.service.Object):
        """Dos buscadores con la misma lista: /exacto, lo que se llama asi (va de primero en el menu), y /busca, lo que se parece (va despues de las apps)."""
        def __init__(self, ruta): self.exacto = ruta == "/exacto"; super().__init__(nombre, ruta)
        @dbus.service.method("org.kde.krunner1", in_signature="s", out_signature="a(sssida{sv})")
        def Match(self, texto):
            vivo(); l = [(c[0], c[1], c[2], 100 if v == 1 else 70 if v > .7 else 30, float(v), {"subtext": c[3]}) for v, c in nuevas(str(texto)[:80], lista) if (v == 1) == self.exacto]
            return dbus.Array(l, signature="(sssida{sv})")
        @dbus.service.method("org.kde.krunner1", out_signature="a(sss)")
        def Actions(self): return dbus.Array([], signature="(sss)")
        @dbus.service.method("org.kde.krunner1", in_signature="ss")
        def Run(self, i, accion): vivo(); hace(str(i), lista)
        @dbus.service.method("org.kde.krunner1")
        def Teardown(self): pass
    try: nombre = dbus.service.BusName("org.onda.Busca", dbus.SessionBus(), do_not_queue=True)
    except dbus.exceptions.NameExistsException: return
    puestos = [Busca("/exacto"), Busca("/busca")]   # noqa: F841 - mientras esten aqui, contestan
    vivo(); lazo.run()


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["servicio"]: servicio()
    elif a == ["aspecto"]: aspecto()
    elif a[:1] == ["abre"] and a[1:]: sys.exit(abre(" ".join(a[1:])))
    elif a[:1] == ["exacto"] and a[1:]: sys.exit(abre(" ".join(a[1:]), 1))
    elif a: [print(f"{v:.2f}", c[1], "|", c[3]) for v, c in busca(" ".join(a), cosas())]
    else: sys.exit(__doc__)
