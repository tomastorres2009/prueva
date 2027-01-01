#!/usr/bin/python3 -I
"""Lo que en Windows vive repartido: arreglar problemas, preparar memorias USB, escanear, sacar colores, apagar luego y el DNS.

herramientas.py arregla internet|sonido|bluetooth|impresora|escritorio|programas|brillo      una linea JSON por paso
herramientas.py usb | formatea ID todo|fat|linux NOMBRE | graba ID IMAGEN | monta IMAGEN
herramientas.py escaner | escanea APARATO color|gris 150|300|600 | guarda pdf|jpg HOJA...
herramientas.py color | colores
herramientas.py luego [apaga|suspende|reinicia MINUTOS | nada] | despierta [MINUTOS|siempre|no]
herramientas.py dns [auto|rapido|seguro|familia]
herramientas.py red [comparte CARPETA | quita NOMBRE]      (la clave de la red entra por la entrada estandar)
"""
import glob, hashlib, json, os, re, shutil, signal, subprocess, sys, time
sys.dont_write_bytecode = True; sys.path.insert(0, "/usr/lib/onda")
C = os.path.expanduser("~"); RUN = os.environ.get("XDG_RUNTIME_DIR") or "/tmp"; HOJAS = C + "/.cache/onda/escaneo"
class Mal(Exception): pass
def dice(**d): print(json.dumps(d, ensure_ascii=False), flush=True)
def corre(*o, espera=20, entra=None):
    """(codigo, lo que dijo). Nunca se cae: si el programa falta o tarda, el codigo no es 0."""
    try: r = subprocess.run(o, capture_output=True, text=True, timeout=espera, input=entra, env={**os.environ, "LC_ALL": "C.UTF-8"}); return r.returncode, (r.stdout if o[0] in ("pactl", "pw-dump") else r.stdout + r.stderr).strip()   # pactl se queja de las tildes por el otro lado y daña el JSON
    except FileNotFoundError: return 127, ""
    except subprocess.TimeoutExpired: return 124, ""
def xdg(q, d): return corre("xdg-user-dir", q)[1] or f"{C}/{d}"
def libre(r):
    b, x = os.path.splitext(r); k = 1
    while os.path.exists(f := f"{b}{'' if k == 1 else f' {k}'}{x}"): k += 1
    return f


# ---------------------------------------------------------------- arreglar problemas
def paso(t): dice(paso=t)
def bien(t): dice(bien=t)
def hice(t): dice(hice=t)
def falta(t, a="", va=""): dice(falta=t, abajo=a, va=va)
def permiso(*o, espera=600):
    c, t = corre("pkexec", "/usr/lib/onda/raiz.py", *o, espera=espera)
    if c in (126, 127): raise Mal("Sin tu clave no puedo arreglar esto")
    return c == 0
def servicio(n):
    """True si quedo andando. Reiniciar uno del sistema pide la clave."""
    if corre("systemctl", "is-active", n)[0] == 0: return True
    return permiso("servicio", n) and corre("systemctl", "is-active", n)[0] == 0


def brillo(otra=False):
    """Cada notebook maneja la luz a su modo, y a veces el sistema elige uno que no hace nada. Se prueba, y si no cambia se pasa al siguiente."""
    if otra:
        paso("Pongo otra forma de manejar la luz"); c, t = corre("pkexec", "/usr/lib/onda/cambia.sh", "brillo-otro", espera=240)
        if c in (126, 127): raise Mal("Sin tu clave no puedo arreglar esto")
        if m := re.search(r"^listo: (.+)$", t, re.M): return falta(m[1], "Al volver, toca otra vez «El brillo no cambia»", "reinicia")
        return falta((re.search(r"^error: (.+)$", t, re.M) or ["", "No pude cambiarlo"])[1])
    import dbus
    paso("Bajo y subo la luz: mira la pantalla"); l = os.listdir("/sys/class/backlight") if os.path.isdir("/sys/class/backlight") else []
    try:
        i = dbus.Interface(dbus.SessionBus().get_object("org.kde.Solid.PowerManagement", "/org/kde/Solid/PowerManagement/Actions/BrightnessControl"), "org.kde.Solid.PowerManagement.Actions.BrightnessControl"); tope, hoy = int(i.brightnessMax()), int(i.brightness())
        if l and tope > 0:
            for v, s in ((tope // 8 or 1, 1.8), (tope, 1.4), (hoy, .2)): i.setBrightness(v); time.sleep(s)
            return falta("¿La luz bajó y volvió a subir?", "Si la viste cambiar, todo está bien. Si no, pruebo otra forma", "brillo-otro")
    except dbus.DBusException: pass
    falta("La pantalla no deja cambiar su luz", "Es un monitor aparte, o tu notebook necesita otra forma de manejarla", "brillo-otro")
def internet():
    paso("Miro si la red está encendida")
    if not servicio("NetworkManager"): return falta("El programa que maneja la red no enciende", "Reinicia la PC. Si sigue igual, vuelve a un punto anterior en Defensa")
    if "disabled" in corre("nmcli", "networking")[1]: corre("nmcli", "networking", "on"); hice("Encendí la red, que estaba apagada")
    if "disabled" in corre("nmcli", "radio", "wifi")[1]: corre("rfkill", "unblock", "wifi"); corre("nmcli", "radio", "wifi", "on"); time.sleep(4); hice("Encendí el wifi, que estaba apagado")
    if re.search(r"Wireless LAN[\s\S]*?Hard blocked: yes", corre("rfkill", "list")[1]): return falta("El wifi está apagado con una tecla de la PC", "Busca la tecla del avión en el teclado y apriétala")
    def lista(): return [l.split(":") for l in corre("nmcli", "-t", "-f", "DEVICE,TYPE,STATE", "device")[1].splitlines() if l.count(":") >= 2]
    red = [x for x in lista() if x[1] in ("wifi", "ethernet")]
    if not red: return falta("No encuentro la tarjeta de red", "Reinicia la PC. Si es un adaptador USB, cámbialo de puerto")
    bien("La tarjeta de red funciona"); paso("Miro si estás conectado")
    if not any(x[2].startswith("connected") for x in red):
        for x in red: corre("nmcli", "device", "connect", x[0], espera=30)
        if not any(x[2].startswith("connected") for x in lista()): return falta("No estás conectado a ninguna red", "Elige tu wifi y revisa la clave", "red")
        hice("Volví a conectarte a tu red")
    else: bien("Estás conectado a una red")
    paso("Miro si el router contesta")
    p = re.search(r"via (\S+)", corre("ip", "route", "show", "default")[1])
    if not p: corre("nmcli", "networking", "off"); time.sleep(2); corre("nmcli", "networking", "on"); time.sleep(8); p = re.search(r"via (\S+)", corre("ip", "route", "show", "default")[1]); hice("Reinicié la conexión")
    if not p: return falta("El router no te dio una dirección", "Apágalo, espera 30 segundos y préndelo otra vez")
    router = corre("ping", "-c2", "-W2", p[1])[0] == 0
    if router: bien("El router contesta")
    paso("Miro si hay internet")
    def sale(): return any(corre("curl", "-s", "-o", "/dev/null", "-m", "6", "--connect-timeout", "5", u)[0] == 0 for u in ("https://1.1.1.1", "https://9.9.9.9"))
    def nombres(): return corre("getent", "ahosts", "debian.org", espera=12)[0] == 0
    n = nombres()
    if not n and not sale(): return falta("El router no tiene internet", "Reinícialo. Si sigue igual, llama a tu empresa de internet: tu PC está bien" if router else "Acércate al router o reinícialo")
    if not n:
        dns("rapido", True); time.sleep(3)
        if not nombres(): return falta("Hay internet, pero no se encuentran las páginas", "Reinicia la PC y el router")
        hice("Cambié quien busca las direcciones de las páginas (DNS): el de tu internet no contestaba")
    if "captive" in (k := corre("nmcli", "networking", "connectivity", "check")[1]) or "portal" in k: return falta("Esta red pide entrar con una página", "Abre el navegador y acepta los términos")
    if "NTPSynchronized=no" in corre("timedatectl", "show")[1] and corre("curl", "-sI", "-o", "/dev/null", "-m", "8", "https://www.debian.org")[0] in (60, 35): permiso("hora", "si"); hice("Puse la hora automática: con la hora mal, las páginas seguras no abren")
    bien("Tienes internet")


def nombre(x):
    d = (x.get("description") or "").strip()
    return d if d and d != "(null)" else de_verdad().get(x["name"], "tus parlantes")
def de_verdad():
    """pactl daña los nombres con tildes; PipeWire los dice bien."""
    try: return {q["node.name"]: q["node.description"] for y in json.loads(corre("pw-dump", "-N")[1]) if (q := (y.get("info") or {}).get("props") or {}).get("media.class") == "Audio/Sink" and q.get("node.description")}
    except (ValueError, KeyError, TypeError): return {}
def sonido():
    paso("Miro el programa del sonido")
    def salidas():
        try: return [x for x in json.loads(corre("pactl", "-f", "json", "list", "sinks")[1]) if x["name"] not in ("auto_null", "@DEFAULT_SINK@")]
        except (ValueError, KeyError): return []
    s = salidas()
    if not s:
        corre("systemctl", "--user", "restart", "wireplumber", "pipewire", "pipewire-pulse", espera=40); time.sleep(4); s = salidas(); hice("Reinicié el sonido")
    if not s: return falta("No encuentro parlantes ni audífonos", "Reinicia la PC. Si usas audífonos USB, cámbialos de puerto")
    bien("Encontré " + nombre(s[0]) + (f" y {len(s) - 1} más" if len(s) > 1 else ""))
    paso("Miro el volumen"); d = corre("pactl", "get-default-sink")[1]
    if d not in [x["name"] for x in s]: d = s[0]["name"]; corre("pactl", "set-default-sink", d); hice("Elegí por dónde suena, porque no había nada elegido")
    x = next(y for y in s if y["name"] == d); v = max([int(z["value_percent"].strip(" %")) for z in x.get("volume", {}).values()] or [100])
    if x.get("mute"): corre("pactl", "set-sink-mute", d, "0"); hice("Quité el silencio")
    if v < 15: corre("pactl", "set-sink-volume", d, "45%"); hice(f"Subí el volumen, que estaba en {v} %")
    if not x.get("mute") and v >= 15: bien(f"El volumen está en {v} %")
    try:
        for a in json.loads(corre("pactl", "-f", "json", "list", "sink-inputs")[1]):
            if a.get("mute"): corre("pactl", "set-sink-input-mute", str(a["index"]), "0"); hice("Le quité el silencio a " + (a.get("properties", {}).get("application.name") or "un programa"))
    except (ValueError, KeyError): pass
    paso("Pongo un sonido de prueba")
    f = next((g for p in ("/usr/share/sounds/onda/stereo/*.oga", "/usr/share/sounds/*/stereo/bell*.oga", "/usr/share/sounds/freedesktop/stereo/*.oga", "/usr/share/sounds/**/*.oga") for g in sorted(glob.glob(p, recursive=True))), "")
    if f and corre("pw-play", f, espera=15)[0] == 0: falta("¿Escuchaste un sonido?", "Si no, quizás está saliendo por otro aparato. Elígelo en Sonido", "sonido")
    else: bien("El sonido responde")


def bluetooth():
    paso("Miro el Bluetooth")
    if not glob.glob("/sys/class/bluetooth/hci*"):
        if "Bluetooth" in corre("rfkill", "list")[1]: corre("rfkill", "unblock", "bluetooth"); time.sleep(3)
        if not glob.glob("/sys/class/bluetooth/hci*"): return falta("Esta PC no muestra su Bluetooth", "Apágala del todo, espera 10 segundos y préndela. Reiniciar no siempre basta")
    if not servicio("bluetooth"): return falta("El Bluetooth no enciende", "Reinicia la PC")
    t = corre("rfkill", "list", "bluetooth")[1]
    if "Hard blocked: yes" in t: return falta("El Bluetooth está apagado con una tecla de la PC", "Busca la tecla del avión en el teclado y apriétala")
    if "Soft blocked: yes" in t: corre("rfkill", "unblock", "bluetooth"); time.sleep(2); hice("Desbloqueé el Bluetooth")
    if "Powered: yes" not in corre("bluetoothctl", "show")[1]:
        corre("bluetoothctl", "power", "on"); time.sleep(2)
        if "Powered: yes" not in corre("bluetoothctl", "show")[1]: return falta("El Bluetooth no quiere encender", "Apaga la PC del todo y préndela")
        hice("Encendí el Bluetooth")
    else: bien("El Bluetooth está encendido")
    paso("Llamo a tus aparatos")
    ap = [l.split(" ", 2) for l in corre("bluetoothctl", "devices", "Paired")[1].splitlines() if l.startswith("Device ")]
    if not ap: return falta("Todavía no has conectado nada", "Pon el aparato en modo de emparejar y búscalo", "red")
    for _, m, n in ap[:6]:
        if "Connected: yes" in corre("bluetoothctl", "info", m)[1]: bien(f"{n} está conectado")
        elif corre("bluetoothctl", "--timeout", "8", "connect", m, espera=14)[0] == 0 and "Connected: yes" in corre("bluetoothctl", "info", m)[1]: hice(f"Conecté {n}")
        else: falta(f"{n} no contesta", "Préndelo y acércalo. Si sigue igual, olvídalo y vuelve a emparejarlo", "red")


def impresora():
    paso("Miro el servicio de impresión")
    if not servicio("cups"): return falta("El servicio de impresión no enciende", "Reinicia la PC")
    bien("El servicio funciona"); paso("Busco tus impresoras"); t = corre("lpstat", "-p")[1]
    n = re.findall(r"^printer (\S+) (.*)", t, re.M)
    if not n: return falta("No tienes impresoras agregadas", "Conéctala por USB o al mismo wifi, y agrégala", "impresoras")
    for i, e in n:
        if "disabled" in e:
            if corre("cupsenable", i)[0] == 0: hice(f"{i} estaba en pausa: la activé")
            else: falta(f"{i} está en pausa", "Actívala en Impresoras", "impresoras")
        else: bien(f"{i} está lista")
        if "not accepting" in corre("lpstat", "-a", i)[1]: corre("cupsaccept", i)
    c = corre("lpstat", "-o")[1].splitlines()
    if c: falta(f"Hay {len(c)} documento{'s' * (len(c) > 1)} esperando", "Si se quedaron pegados, cancélalos en Impresoras y manda a imprimir otra vez", "impresoras")


def escritorio():
    paso("Reinicio la barra y los widgets"); corre("systemctl", "--user", "restart", "plasma-plasmashell", espera=60); time.sleep(5)
    if corre("pgrep", "-x", "plasmashell")[0]: lanza("plasmashell"); time.sleep(5)
    (hice if corre("pgrep", "-x", "plasmashell")[0] == 0 else falta)("La barra y los widgets volvieron a empezar" if corre("pgrep", "-x", "plasmashell")[0] == 0 else "La barra no quiso volver. Cierra sesión y entra otra vez")
    paso("Reinicio la isla"); corre("pkill", "-x", "onda-isla"); time.sleep(1)
    if corre("pgrep", "-x", "onda-isla")[0]: lanza("onda-isla"); time.sleep(2)
    hice("La isla volvió a empezar") if corre("pgrep", "-x", "onda-isla")[0] == 0 else falta("La isla no quiso volver", "Cierra sesión y entra otra vez")
    corre("dbus-send", "--session", "--dest=org.kde.KWin", "/KWin", "org.kde.KWin.reconfigure"); bien("Tus ventanas abiertas no se tocaron")


def programas():
    paso("Miro el espacio"); s = shutil.disk_usage("/")
    if s.free < 2e9: return falta("Casi no queda espacio en el disco", "Libera al menos 5 GB y vuelve a probar", "espacio")
    bien(f"Quedan {round(s.free / 1e9)} GB libres"); paso("Miro si alguna instalación quedó a medias")
    c, t = corre("dpkg", "--audit"); a = corre("apt-get", "-s", "check", espera=60)
    if not t and a[0] == 0: return bien("Ningún programa quedó a medias")
    paso("Termino lo que quedó a medias. Puede tardar unos minutos")
    if permiso("completa", "paquetes", espera=1800): hice("Terminé de instalar lo que había quedado a medias")
    else: falta("No pude terminarlo solo", "Vuelve a un punto anterior en Defensa, Volver atrás")


# ---------------------------------------------------------------- memorias USB
def discos():
    # NAME va de primero a proposito: sin el, lsblk no dice que particiones son de cada disco y no se sabria cual esta en uso
    """Solo lo que se puede sacar de la PC, y nunca el disco donde esta Onda o Windows."""
    try: l = json.loads(corre("lsblk", "-J", "-b", "-o", "NAME,PATH,SIZE,MODEL,SERIAL,RM,HOTPLUG,TRAN,TYPE,RO,MOUNTPOINTS,LABEL,FSTYPE")[1])["blockdevices"]
    except (ValueError, KeyError): return []
    v = []
    for x in l:
        todos = [x] + [z for y in x.get("children") or [] for z in [y] + (y.get("children") or [])]; m = [p for y in todos for p in y.get("mountpoints") or [] if p]
        if x["type"] != "disk" or not x.get("size") or not (x.get("tran") == "usb" or x.get("rm") or x.get("hotplug")): continue
        if not all(isinstance(y.get("path"), str) for y in todos) or any(not p.startswith(("/media/", "/run/media/", "/mnt/")) for p in m): continue
        n = (x.get("model") or "").strip() or "Memoria USB"
        v.append({"id": hashlib.sha256(f"{n}|{x.get('serial')}|{x['size']}|{x['path']}".encode()).hexdigest()[:12], "nodo": x["path"], "modelo": n, "tam": x["size"], "candado": bool(x.get("ro")), "nombres": [y["label"] for y in todos if y.get("label")], "montado": m, "partes": [y["path"] for y in todos if any(y.get("mountpoints") or [])]})
    return v
def cual(i):
    d = next((x for x in discos() if x["id"] == i), None)
    if not d: raise Mal("Esa memoria ya no está. Vuelve a conectarla")
    if d["candado"]: raise Mal("Esa memoria está protegida. Muévele la pestaña del costado, o prueba otra")
    return d
def udisks():
    import dbus
    b = dbus.SystemBus(); return dbus, b, lambda nodo, inter: dbus.Interface(b.get_object("org.freedesktop.UDisks2", "/org/freedesktop/UDisks2/block_devices/" + "".join(c if c.isascii() and c.isalnum() else f"_{ord(c):02x}" for c in nodo[5:])), "org.freedesktop.UDisks2." + inter)
def suelta(d):
    for p in d["partes"]:
        c, t = corre("udisksctl", "unmount", "-b", p, espera=120)
        if c and "NotMounted" not in t: raise Mal("Hay algo abierto en esa memoria. Ciérralo y vuelve a probar")
def porque(e):
    t = str(e); print(t, file=sys.stderr, flush=True)
    return "Hace falta tu clave" if "NotAuthorized" in t else "La memoria está ocupada. Sácala y vuelve a conectarla" if re.search("busy|DeviceBusy", t, re.I) else "La memoria no contestó. Puede estar dañada: prueba otra"
def terca(f, veces=8):
    """Recien cerrada, a la memoria todavia la puede tener un segundo el antivirus o el explorador: se insiste."""
    for q in range(veces):
        try: return f()
        except Exception as e:
            if q == veces - 1 or not re.search("busy|in use", str(e), re.I): raise
            time.sleep(1.5)
CLASES = {"todo": ("exfat", "0x07", 11), "fat": ("vfat", "0x0c", 11), "linux": ("ext4", "0x83", 16)}
def formatea(i, como, nombre=""):
    if como not in CLASES: raise Mal("Ese formato no existe")
    d = cual(i); tipo, codigo, largo = CLASES[como]
    if como == "fat" and d["tam"] > 2.2e12: raise Mal("Es muy grande para ese formato. Elige «Para todo»")
    n = re.sub(r'[\x00-\x1f"*/:<>?\\|.,;=+\[\]]', "", nombre).strip()[:largo] or "ONDA"
    def pelado(x): return "".join(c for c in __import__("unicodedata").normalize("NFD", x) if c.isascii())[:largo] or "ONDA"
    if como == "fat": n = "".join(c for c in __import__("unicodedata").normalize("NFD", n.upper()) if c.isascii())[:largo] or "ONDA"
    dice(paso="Cerrando la memoria", parte=0.1); suelta(d); dbus, b, k = udisks()
    nada, mbr = dbus.Dictionary({}, signature="sv"), d["tam"] < 2.2e12
    try:
        dice(paso="Borrando lo que tenía", parte=0.3); terca(lambda: k(d["nodo"], "Block").Format("dos" if mbr else "gpt", nada, timeout=300)); time.sleep(1.5); corre("udevadm", "settle", "-t", "10")
        dice(paso="Preparándola", parte=0.6)
        r = str(k(d["nodo"], "PartitionTable").CreatePartition(dbus.UInt64(0), dbus.UInt64(0), codigo if mbr else "", "", nada, timeout=300)); nodo = "/dev/" + r.rsplit("/", 1)[1]; corre("udevadm", "settle", "-t", "10")
        def arma(x):
            o = {"label": x, "update-partition-type": True}
            if tipo == "ext4": o["take-ownership"] = True
            terca(lambda: k(nodo, "Block").Format(tipo, dbus.Dictionary(o, signature="sv"), timeout=900))
        try: arma(n)
        except dbus.DBusException:
            # Hay programas de formato que no aceptan tildes en el nombre
            if n.isascii(): raise
            n = pelado(n); arma(n)
    except dbus.DBusException as e: raise Mal(porque(e)) from None
    dice(paso="Abriéndola", parte=0.9); time.sleep(1); m = re.search(r" at (/.+?)\.?$", corre("udisksctl", "mount", "-b", nodo, espera=60)[1], re.M)
    dice(listo=True, nombre=n, ruta=m[1] if m else "")


def graba(i, imagen):
    """Copia la imagen tal cual y la vuelve a leer para comprobar que quedo igual."""
    d = cual(i)
    try: f = open(imagen, "rb"); total = f.seek(0, 2); f.seek(0)
    except OSError: raise Mal("No pude abrir esa imagen") from None
    if total < 1 << 20: raise Mal("Ese archivo no es una imagen de disco")
    if f.read(4) == b"PK\x03\x04": raise Mal("Está comprimida. Extrae primero el archivo .iso")
    f.seek(510)
    if f.read(2) != b"\x55\xaa": raise Mal("Esa imagen no enciende desde una USB así. Las de Windows se preparan con el programa de Microsoft")
    f.seek(0)
    if total > d["tam"]: raise Mal("La imagen no cabe en esa memoria")
    dice(paso="Cerrando la memoria", parte=0); suelta(d); dbus, b, k = udisks(); h = hashlib.sha256(); va = 0; antes = 0
    def abre(modo):
        try: return terca(lambda: k(d["nodo"], "Block").OpenDevice(modo, dbus.Dictionary({"flags": dbus.Int32(os.O_EXCL)}, signature="sv"), timeout=120)).take()
        except dbus.DBusException as e: raise Mal(porque(e)) from None
    s = abre("rw")
    try:
        while t := f.read(4 << 20):
            h.update(t); q = memoryview(t)
            while q: q = q[os.write(s, q):]
            va += len(t)
            if va - antes >= 32 << 20 or va == total: os.fsync(s); antes = va; dice(paso="Grabando", parte=round(va / total * 0.75, 4))
        os.fsync(s); os.posix_fadvise(s, 0, 0, os.POSIX_FADV_DONTNEED)
    except OSError: raise Mal("La memoria falló mientras grababa. Puede estar dañada: prueba otra") from None
    finally: os.close(s)
    s = abre("r"); g = hashlib.sha256(); va = antes = 0
    try:
        os.posix_fadvise(s, 0, 0, os.POSIX_FADV_DONTNEED)
        while va < total:
            t = os.read(s, min(4 << 20, total - va))
            if not t: break
            g.update(t); va += len(t)
            if va - antes >= 64 << 20 or va == total: antes = va; dice(paso="Comprobando", parte=round(0.75 + va / total * 0.25, 4))
    except OSError: pass
    finally: os.close(s)
    if g.digest() != h.digest(): raise Mal("Quedó distinta al original. La memoria puede estar dañada: prueba otra")
    corre("udisksctl", "power-off", "-b", d["nodo"], espera=60); dice(listo=True)


def monta(r):
    """Abre una imagen de disco como si fuera un CD. Solo lectura."""
    c, t = corre("udisksctl", "loop-setup", "-r", "-f", os.path.abspath(r), espera=60); m = re.search(r"(/dev/loop\d+)", t)
    if c or not m: raise Mal("No pude abrir esa imagen")
    time.sleep(1.2); partes = [m[1]] + sorted(glob.glob(m[1] + "p*"))
    for p in partes:
        c, t = corre("udisksctl", "mount", "-b", p, espera=60)
        if q := re.search(r" at [`']?(/.+?)'?\.?$", t, re.M): return dice(listo=True, ruta=q[1])
    corre("udisksctl", "loop-delete", "-b", m[1]); raise Mal("Esa imagen no tiene archivos que se puedan ver")


# ---------------------------------------------------------------- escaner
def escaner():
    v = []
    for l in corre("scanimage", "-f", "%d|%v|%m%n", espera=60)[1].splitlines():
        p = l.split("|")
        if len(p) == 3 and ":" in p[0]: v.append({"id": p[0], "nombre": re.sub(r"\s+", " ", f"{p[1]} {p[2]}".replace("_", " ")).strip()})
    # El mismo aparato sale dos veces, por USB y por la red: queda uno
    u = {}
    for x in v: u.setdefault(re.sub(r"\W|series|escl|wsd", "", x["nombre"].lower()), x)
    dice(l=list(u.values()))
def escanea(aparato, tinta, puntos):
    if puntos not in ("150", "300", "600"): raise Mal("Calidad no válida")
    os.makedirs(HOJAS, mode=0o700, exist_ok=True); dice(paso="Encendiendo el escáner", parte=0)
    modos = re.search(r"--mode ([^\[\n]+)", corre("scanimage", "-d", aparato, "--help", espera=60)[1]); modos = (modos[1].strip() if modos else "").split("|")
    q = next((m for m in modos if re.match("colou?r|24bit" if tinta == "color" else "gr[ae]y", m, re.I)), "")
    f = f"{HOJAS}/{time.strftime("%Y%m%d-%H%M%S")}.jpg"
    with open(f + ".n", "wb") as s:
        p = subprocess.Popen(["scanimage", "-d", aparato, *(["--mode", q] if q else []), "--resolution", puntos, "--format=jpeg", "-p"], stdout=s, stderr=subprocess.PIPE); b = b""; dijo = b""; u = -1
        while t := p.stderr.read1(256):
            dijo = (dijo + t)[-3000:]; b = re.split(rb"[\r\n]", b + t)
            for z in b:
                if (m := re.search(rb"([\d.]+)%", z)) and (n := int(float(m[1]))) != u: u = n; dice(paso="Escaneando", parte=n / 100)
            b = b[-1]
        p.wait()
    if p.returncode or os.path.getsize(f + ".n") < 200:
        os.unlink(f + ".n"); t = dijo.decode(errors="replace").lower()
        raise Mal("El escáner está ocupado. Espera un momento y vuelve a probar" if "busy" in t else "La tapa está abierta" if "cover" in t else "El escáner se quedó sin papel" if "out of documents" in t else "El escáner no contestó. Revisa que esté prendido")
    os.replace(f + ".n", f); dice(listo=True, hoja=f)
def guarda(como, hojas):
    from PIL import Image
    v = [h for h in hojas if os.path.realpath(h).startswith(os.path.realpath(HOJAS) + "/") and os.path.isfile(h)]
    if not v: raise Mal("No hay hojas para guardar")
    n = "Escaneo " + time.strftime("%Y-%m-%d %H.%M"); s = []
    if como == "pdf":
        r = libre(f"{xdg('DOCUMENTS', 'Documentos')}/{n}.pdf"); os.makedirs(os.path.dirname(r), exist_ok=True); im = [Image.open(h) for h in v]; p = float(im[0].info.get("dpi", (300,))[0]) or 300
        im = [i.convert("RGB") for i in im]; im[0].save(r, save_all=True, append_images=im[1:], resolution=p, quality=88); s = [r]
    else:
        for h in v: r = libre(f"{xdg('PICTURES', 'Imágenes')}/{n}.jpg"); os.makedirs(os.path.dirname(r), exist_ok=True); shutil.copyfile(h, r); s.append(r)
    for h in v: os.unlink(h)
    dice(listo=True, hecho=s)


# ---------------------------------------------------------------- colores
COL = C + "/.config/onda/colores.json"
def lee_colores():
    try: v = json.load(open(COL)); return [x for x in v if re.fullmatch(r"#[0-9A-F]{6}", x)][:24]
    except (OSError, ValueError, TypeError): return []
def color():
    import dbus
    try: v = dbus.SessionBus().get_object("org.kde.KWin", "/ColorPicker").pick(dbus_interface="org.kde.kwin.ColorPicker", timeout=120)
    except dbus.DBusException as e: print(e, file=sys.stderr); return dice(nada=True)
    v = int(v[0] if isinstance(v, tuple) else v)
    c = f"#{v & 0xFFFFFF:06X}"; l = [c] + [x for x in lee_colores() if x != c]; os.makedirs(os.path.dirname(COL), exist_ok=True)
    with open(COL + ".n", "w") as f: json.dump(l[:24], f)
    os.replace(COL + ".n", COL); lanza("wl-copy", "-f", c); isla(c, "Copiado, pégalo con Ctrl + V", "bien"); dice(listo=True, color=c, l=l[:24])


# ---------------------------------------------------------------- apagar luego, no dormirse
LUEGO, DESP = RUN + "/onda-luego.json", RUN + "/onda-despierta.json"
def ficha(r):
    try:
        d = json.load(open(r)); os.kill(d["pid"], 0)
        return d if b"herramientas.py" in open(f"/proc/{d['pid']}/cmdline", "rb").read() else None
    except (OSError, ValueError, KeyError): return None
def para(r):
    if d := ficha(r): os.kill(d["pid"], signal.SIGTERM)
    if os.path.exists(r): os.unlink(r)
def lanza(*o):
    """Que siga andando aunque se cierre quien lo abrio: lo cuida la sesion, no este programa."""
    return corre("systemd-run", "--user", "--collect", "--quiet", "--", *o)[0] == 0
def suelto(*o): return lanza("/usr/bin/python3", "-I", __file__, *o)
def anota(r, **d):
    with open(r + ".n", "w") as f: json.dump({"pid": os.getpid(), **d}, f)
    os.replace(r + ".n", r)
QUE = {"apaga": ("La PC se apaga", "poweroff"), "suspende": ("La PC se duerme", "suspend"), "reinicia": ("La PC se reinicia", "reboot")}
def isla(t, a, tipo="peligro"):
    if corre("busctl", "--user", "call", "org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Alerta", "s", json.dumps({"tipo": tipo, "titulo": t, "texto": a}, ensure_ascii=False))[0]: corre("notify-send", "-a", "Onda", "-i", "onda-herramientas", "-u", "critical", t, a)
def espera_luego(que, minutos):
    fin = time.time() + float(minutos) * 60; anota(LUEGO, que=que, fin=fin); aviso = False
    while (q := fin - time.time()) > 0:
        if q <= 62 and not aviso: aviso = True; isla(QUE[que][0] + " en un minuto", "Guarda tu trabajo. Se cancela en Herramientas")
        time.sleep(min(q, 1 if aviso else 5))
    os.unlink(LUEGO); corre("/usr/bin/python3", "-I", "/usr/lib/onda/duerme.py", "ya", "callado", espera=90) if que == "suspende" else corre("systemctl", QUE[que][1], espera=60)
def luego(a):
    if a and a[0] == "nada": para(LUEGO)
    elif len(a) == 2 and a[0] in QUE:
        if not re.fullmatch(r"\d{1,4}", a[1]) or not 1 <= int(a[1]) <= 1440: raise Mal("Va de 1 minuto a 24 horas")
        para(LUEGO); suelto("_luego", *a); time.sleep(0.8)
    elif a: raise Mal("Va: apaga 30, suspende 30, reinicia 30 o nada")
    d, e = ficha(LUEGO), ficha(DESP); dice(luego={"que": d["que"], "fin": d["fin"], "falta": max(1, round((d["fin"] - time.time()) / 60))} if d else None, despierta={"fin": e["fin"]} if e else None)
def espera_despierta(m):
    import dbus
    b = dbus.SessionBus(); fin = 0 if m == "siempre" else time.time() + int(m) * 60
    # La sesion lo suelta sola si este programa se muere: nunca queda la pantalla prendida por error.
    dbus.Interface(b.get_object("org.freedesktop.ScreenSaver", "/ScreenSaver"), "org.freedesktop.ScreenSaver").Inhibit("Onda", "Pediste mantenerla despierta"); anota(DESP, fin=fin)
    while not fin or time.time() < fin: time.sleep(20)
    os.unlink(DESP)
def despierta(a):
    if a and a[0] != "no" and a[0] != "siempre" and (not re.fullmatch(r"\d{1,4}", a[0]) or not 1 <= int(a[0]) <= 1440): raise Mal("Va: minutos, siempre o no")
    if a: para(DESP)
    if a and a[0] != "no": suelto("_despierta", a[0]); time.sleep(1.2)
    luego([])


# ---------------------------------------------------------------- carpetas en la red
def red(a):
    if a and a[0] in ("comparte", "quita") and len(a) == 2:
        k = sys.stdin.read(200).strip("\n") if a[0] == "comparte" and not sys.stdin.isatty() else ""
        c, t = corre("pkexec", "/usr/lib/onda/raiz.py", "comparte" if a[0] == "comparte" else "nocomparte", a[1], espera=240, entra=k + "\n")
        if c: raise Mal("Sin tu clave no puedo hacerlo" if c in (126, 127) else "Elige una clave para la red, de 6 letras o más" if "falta clave" in t or "clave corta" in t else "Solo se comparten carpetas tuyas, de tu carpeta personal" if "carpeta" in t else "No se pudo. Prueba otra vez")
    elif a: raise Mal("Va: red comparte CARPETA, o red quita NOMBRE")
    try: t = open("/etc/samba/onda.conf").read()
    except OSError: t = ""
    ip = next((m[1] for l in corre("ip", "-4", "-o", "addr", "show", "scope", "global")[1].splitlines() if not re.search(r"docker|virbr|waydroid|br-", l) and (m := re.search(r"inet ([\d.]+)", l))), "")
    yo = __import__("pwd").getpwuid(os.getuid()).pw_name
    dice(l=[{"nombre": m[1], "ruta": m[2]} for m in re.finditer(r"(?m)^\[(.+)\]\n   path = (.+)\n   valid users = (.+)$", t) if m[3] == yo], pc=os.uname().nodename, ip=ip, usuario=yo, hay=bool(shutil.which("smbpasswd") or os.path.exists("/usr/sbin/smbd")))


# ---------------------------------------------------------------- DNS
DNS = {"rapido": ("1.1.1.1,1.0.0.1", "2606:4700:4700::1111,2606:4700:4700::1001"), "seguro": ("9.9.9.9,149.112.112.112", "2620:fe::fe,2620:fe::9"), "familia": ("1.1.1.3,1.0.0.3", "2606:4700:4700::1113,2606:4700:4700::1003")}
def dns(que="", callado=False):
    act = [l.split(":") for l in corre("nmcli", "-t", "-f", "UUID,TYPE,DEVICE", "connection", "show", "--active")[1].splitlines()]; act = [x for x in act if len(x) == 3 and ("wireless" in x[1] or "ethernet" in x[1])]
    if not act: raise Mal("Conéctate primero a una red")
    if que:
        if que != "auto" and que not in DNS: raise Mal("Va: auto, rapido, seguro o familia")
        a, b = DNS.get(que, ("", "")); si = "no" if que == "auto" else "yes"
        for u, _, d in act:
            c, t = corre("nmcli", "connection", "modify", u, "ipv4.dns", a, "ipv4.ignore-auto-dns", si, "ipv6.dns", b, "ipv6.ignore-auto-dns", si, espera=60)
            if c: raise Mal("No pude cambiarlo en esta red")
            if corre("nmcli", "device", "reapply", d)[0]: corre("nmcli", "connection", "up", u, espera=40)
    t = re.split(r"[\s,|]+", corre("nmcli", "-g", "ipv4.dns", "connection", "show", act[0][0])[1])[0]
    r = next((k for k, v in DNS.items() if v[0].split(",")[0] == t), "otro" if t else "auto")
    if not callado: dice(dns=r)


def main():
    a = sys.argv[1:]; q = a[0] if a else ""; r = a[1:]
    if q == "arregla" and r and r[0] in ("internet", "sonido", "bluetooth", "impresora", "escritorio", "programas", "brillo"): globals()[r[0]](); dice(fin=True)
    elif q == "arregla" and r == ["brillo-otro"]: brillo(True); dice(fin=True)
    elif q == "usb": dice(l=[{k: v for k, v in x.items() if k != "partes"} for x in discos()])
    elif q == "formatea" and len(r) >= 2: formatea(r[0], r[1], " ".join(r[2:]))
    elif q == "graba" and len(r) == 2: graba(*r)
    elif q == "monta" and len(r) == 1: monta(r[0])
    elif q == "escaner": escaner()
    elif q == "escanea" and len(r) == 3: escanea(*r)
    elif q == "guarda" and len(r) >= 2: guarda(r[0], r[1:])
    elif q == "color": color()
    elif q == "colores": dice(l=lee_colores())
    elif q == "luego": luego(r)
    elif q == "despierta": despierta(r)
    elif q == "dns": dns(*r[:1])
    elif q == "red": red(r)
    elif q == "_luego": espera_luego(*r)
    elif q == "_despierta": espera_despierta(*r)
    else: print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: main()
    except Mal as e: dice(error=str(e)); sys.exit(1)
