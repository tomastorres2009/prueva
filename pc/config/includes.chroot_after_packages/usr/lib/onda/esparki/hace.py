"""Lo que Esparki sabe hacer. Cada accion es una funcion fija: ni la voz ni un modelo de IA pueden correr ordenes sueltas.

Todas reciben datos ya revisados y devuelven la frase que se dice. Se llaman desde un hilo, nunca desde el ciclo principal.
"""
import ast, configparser, datetime, difflib, glob, json, operator, os, re, shutil, subprocess, time, urllib.parse, urllib.request
from entiende import plano
from recado import Fallo, pide

CASA = os.path.expanduser("~")
DELICADAS = {"tocar", "instalar", "desinstalar", "papelera", "energia"}
# Apps que no vienen en Onda, por el nombre con que la gente las pide.
TIENDA = {"spotify": "com.spotify.Client", "discord": "com.discordapp.Discord", "telegram": "org.telegram.desktop", "obs": "com.obsproject.Studio", "blender": "org.blender.Blender", "gimp": "org.gimp.GIMP", "zoom": "us.zoom.Zoom", "vlc": "org.videolan.VLC", "inkscape": "org.inkscape.Inkscape", "krita": "org.kde.krita", "audacity": "org.audacityteam.Audacity", "minecraft": "com.mojang.Minecraft", "heroic": "com.heroicgameslauncher.hgl", "kdenlive": "org.kde.kdenlive", "obsidian": "md.obsidian.Obsidian", "postman": "com.getpostman.Postman", "slack": "com.slack.Slack", "signal": "org.signal.Signal", "firefox": "org.mozilla.firefox", "brave": "com.brave.Browser", "edge": "com.microsoft.Edge", "opera": "com.opera.Opera", "bottles": "com.usebottles.bottles", "handbrake": "fr.handbrake.ghb", "retroarch": "org.libretro.RetroArch", "android studio": "com.google.AndroidStudio", "godot": "org.godotengine.Godot"}
BUSCAR = {"google": "https://www.google.com/search?q=", "imagenes": "https://www.google.com/search?tbm=isch&q=", "youtube": "https://www.youtube.com/results?search_query=", "maps": "https://www.google.com/maps/search/", "wikipedia": "https://es.wikipedia.org/w/index.php?search=", "drive": "https://drive.google.com/drive/search?q=", "github": "https://github.com/search?q=", "tiktok": "https://www.tiktok.com/search?q=", "mercadolibre": "https://listado.mercadolibre.com.co/", "steam": "https://store.steampowered.com/search/?term=", "spotify": "https://open.spotify.com/search/"}
FONDOS = {"atardecer": "file:///usr/share/wallpapers/Onda-Videos/atardecer.mp4", "aurora": "file:///usr/share/wallpapers/Onda-Videos/aurora.mp4", "neon": "file:///usr/share/wallpapers/Onda-Videos/neon.mp4", "lago": "file:///usr/share/wallpapers/Onda-Lago/contents/images/2560x1440.jpg"}


class NoPude(Exception):
    """Fallo explicado para la persona."""


def corre(*o, espera=20, entrada=None):
    try:
        return subprocess.run(o, input=entrada, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=espera)
    except FileNotFoundError:
        raise NoPude("Falta una pieza del sistema para hacer eso") from None
    except subprocess.TimeoutExpired:
        raise NoPude("Tardó demasiado y lo dejé") from None


def suelta(*o):
    subprocess.Popen(o, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)


def llama(serv, ruta, inter, met, *args, sistema=False):
    try:
        return pide(serv, ruta, inter, met, *args, sistema=sistema)
    except Fallo as e:
        print("llama", serv, met, e, flush=True)
        raise NoPude("Esa parte del sistema no respondió") from None


def abre_web(u): suelta("xdg-open", u); return u


# --- apps instaladas ---
def apps():
    """Las apps del cajon: id, nombre y palabras. Las de mas prioridad (usuario) tapan a las otras."""
    vistas = {}
    for base in [f"{CASA}/.local/share", f"{CASA}/.local/share/flatpak/exports/share", "/usr/local/share", "/var/lib/flatpak/exports/share", "/usr/share"]:
        for f in glob.glob(f"{base}/applications/**/*.desktop", recursive=True):
            idd = os.path.relpath(f, f"{base}/applications").replace("/", "-")[:-8]
            if idd in vistas:
                continue
            c = configparser.RawConfigParser(strict=False, interpolation=None, delimiters=("=",)); c.optionxform = str
            try:
                c.read(f, encoding="utf-8"); d = c["Desktop Entry"]
            except (configparser.Error, KeyError, UnicodeDecodeError, OSError):
                continue
            vistas[idd] = None if d.get("NoDisplay", "").lower() == "true" or d.get("Hidden", "").lower() == "true" or d.get("Type", "Application") != "Application" else \
                {"id": idd, "nombre": d.get("Name[es]", d.get("Name", idd)), "otros": [d.get("Name", ""), d.get("GenericName[es]", ""), *d.get("Keywords", "").split(";"), *d.get("Keywords[es]", "").split(";")], "clase": d.get("StartupWMClass", ""), "ruta": f}
    return [a for a in vistas.values() if a]


APODOS = {"navegador": "chrome", "internet": "chrome", "google": "chrome", "code": "vs code", "visual studio code": "vs code", "visual studio": "vs code", "calculadora": "calculadora", "consola": "terminal", "explorador": "archivos", "explorador de archivos": "archivos", "administrador de archivos": "archivos", "administrador de tareas": "rendimiento", "word": "writer", "excel": "calc", "powerpoint": "impress", "antivirus": "defensa", "wasap": "whatsapp", "guasap": "whatsapp", "insta": "instagram", "face": "facebook", "claude": "claude", "bloc de notas": "notas", "fotos": "fotos", "camara": "camara"}


def busca_app(dicho, minimo=0.78):
    d = re.sub(r"^(?:el|la|los|las|mi|de) ", "", plano(dicho)); d = APODOS.get(d, d); mejor, nota = None, 0
    for a in apps():
        n = plano(a["nombre"])
        s = 1 if n == d else 0.95 if n.startswith(d + " ") or n.replace(" ", "") == d.replace(" ", "") else 0.9 if len(d) > 2 and re.search(rf"\b{re.escape(d)}\b", n) else difflib.SequenceMatcher(None, n, d).ratio()
        if s < 0.88 and any(plano(o) == d for o in a["otros"] if o):
            s = 0.88
        if s > nota:
            mejor, nota = a, s
    return mejor if nota >= minimo else None


def esconde_lo_que_abra(segundos=15):
    """Minimiza las ventanas nuevas durante un rato: asi una app pedida «por debajo» no tapa nada."""
    f = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "esparki-debajo.js")
    with open(f, "w") as x:
        x.write("const hasta = Date.now() + %d; const antes = workspace.activeWindow; workspace.windowAdded.connect(w => { if (Date.now() < hasta && w.normalWindow && !w.transient) { w.minimized = true; if (antes && !antes.deleted) workspace.activeWindow = antes } })" % (segundos * 1000))
    s = ("org.kde.KWin", "/Scripting", "org.kde.kwin.Scripting"); llama(*s, "unloadScript", "esparki-debajo"); llama(*s, "loadScript", f, "esparki-debajo"); llama(*s, "start")


def pagina(app, como):
    """Una pagina de Ajustes o una herramienta, tambien por su nombre de Windows: «abre el panel de control»."""
    r = corre("/usr/bin/python3", "-I", "/usr/lib/onda/busca.py", como, app)
    try: return f"Abriendo {json.loads(r.stdout)['abre']}" if r.returncode == 0 else ""
    except (ValueError, KeyError): return ""
def abrir(app):
    a = busca_app(app)
    if not a or plano(a["nombre"]) != plano(app):
        if d := pagina(app, "exacto"): return d
    if a:
        suelta("gtk-launch", a["id"]) if shutil.which("gtk-launch") else suelta("kioclient", "exec", a["ruta"])
        return f"Abriendo {a['nombre']}"
    if plano(app) in ("youtube", "gmail", "netflix", "drive", "maps"):
        abre_web({"gmail": "https://mail.google.com", "drive": "https://drive.google.com", "maps": "https://maps.google.com"}.get(plano(app), f"https://www.{plano(app)}.com")); return f"Abriendo {app}"
    if d := pagina(app, "abre"): return d
    raise NoPude(f"No encontré {app} en tu PC. Di «instala {app}» y la busco")


# --- tienda ---
def en_tienda(dicho):
    """(id, nombre) en Flathub, o None. Primero la lista conocida y luego la busqueda, solo con un parecido claro."""
    p = plano(dicho)
    if p in TIENDA:
        return TIENDA[p], dicho
    r = corre("flatpak", "search", "--columns=application,name,remotes", dicho.lstrip("-"), espera=60)
    for l in r.stdout.splitlines():
        c = l.split("\t")
        if len(c) >= 2 and re.fullmatch(r"[A-Za-z0-9_.-]+", c[0]) and "." in c[0] and difflib.SequenceMatcher(None, plano(c[1]), p).ratio() >= 0.8:
            return c[0], c[1]


def pregunta(que, d):
    """Texto de confirmacion para lo delicado, y los datos ya resueltos. None: no hace falta preguntar."""
    if que == "tocar":
        p = plano(d["que"])
        if re.search(r"\b(?:pagar|paga|comprar|compra|realizar pedido|confirmar pedido|transferir|suscribir\w*)\b", p): raise NoPude("Los pagos y las compras los haces tú")
        return f"¿Toco «{d['que']}»?" if re.search(r"\b(?:enviar|envia|publicar|publica|eliminar|elimina|borrar|borra|aceptar|acepto|formatear|firmar|cerrar sesion|desinstalar)\b", p) else None
    if que == "instalar":
        a = busca_app(d["app"], 0.9)
        if a:
            raise NoPude(f"{a['nombre']} ya está instalada. Di «abre {a['nombre']}»")
        t = en_tienda(d["app"])
        if not t:
            suelta("plasma-discover", "--search", d["app"])
            raise NoPude(f"No estoy seguro de cuál es {d['app']}. Te abrí la tienda para que la elijas")
        d["id"], d["nombre"] = t
        return f"¿Instalo {t[1]}?"
    if que == "desinstalar":
        a = busca_app(d["app"], 0.9)
        if not a:
            raise NoPude(f"No encontré {d['app']} instalada")
        if "flatpak" not in a["ruta"]:
            raise NoPude(f"{a['nombre']} viene con el sistema. Se quita desde la tienda")
        d["id"], d["nombre"] = a["id"], a["nombre"]
        return f"¿Quito {a['nombre']} de tu PC?"
    if que == "responde": return f"¿Contesto «{d['texto']}»?"
    if que == "papelera":
        return "¿Vacío la papelera? Lo que hay ahí se borra para siempre"
    if que == "energia" and d["que"] in ("apagar", "reiniciar", "salir"):
        return {"apagar": "¿Apago la PC?", "reiniciar": "¿Reinicio la PC?", "salir": "¿Cierro tu sesión?"}[d["que"]]


def instalar(app, id=None, nombre=None):
    if not id:
        raise NoPude("Primero tengo que preguntarte")
    r = corre("flatpak", "install", "--noninteractive", "-y", "flathub", id, espera=1800)
    if r.returncode:
        print("flatpak:", r.stderr[-400:], flush=True)
        raise NoPude(f"No pude instalar {nombre}. Revisa que haya internet")
    return f"{nombre} quedó instalada"


def desinstalar(app, id=None, nombre=None):
    if not id or corre("flatpak", "uninstall", "--noninteractive", "-y", id, espera=300).returncode:
        raise NoPude(f"No pude quitar {nombre or app}")
    return f"Quité {nombre}"


# --- sonido, pantalla, conexiones ---
def volumen(a=None, mas=None, mudo=None):
    s = "@DEFAULT_AUDIO_SINK@"
    if mudo is not None:
        r = corre("wpctl", "set-mute", s, "1" if mudo else "0"); dice = "Sin sonido" if mudo else "Sonido de vuelta"
    else:
        corre("wpctl", "set-mute", s, "0")
        r = corre("wpctl", "set-volume", "-l", "1.0", s, f"{a}%" if a is not None else f"{abs(mas)}%{'+' if mas > 0 else '-'}")
        v = re.search(r"[\d.]+", corre("wpctl", "get-volume", s).stdout); dice = f"Volumen al {round(float(v[0]) * 100)} por ciento" if v else "Listo"
    if r.returncode:
        raise NoPude("No encontré una salida de sonido")
    return dice


def brillo(a=None, mas=None):
    s = ("org.kde.Solid.PowerManagement", "/org/kde/Solid/PowerManagement/Actions/BrightnessControl", "org.kde.Solid.PowerManagement.Actions.BrightnessControl")
    tope = int(llama(*s, "brightnessMax"))
    if tope <= 0:
        raise NoPude("Esta pantalla no deja cambiar el brillo")
    v = a if a is not None else round(int(llama(*s, "brightness")) * 100 / tope) + mas
    v = max(5, min(100, v)); llama(*s, "setBrightness", int(tope * v // 100))
    return f"Brillo al {v} por ciento"


def interruptor(que, si):
    dice = f"{ {'wifi': 'Wifi', 'bluetooth': 'Bluetooth', 'avion': 'Modo avión', 'luz nocturna': 'Luz nocturna', 'no molestar': 'No molestar', 'vidrio': 'Vidrio', 'luces del teclado': 'Luces del teclado'}[que] } " + ("activado" if si else "apagado")
    e = "on" if si else "off"
    if que == "wifi":
        if corre("nmcli", "radio", "wifi", e).returncode: raise NoPude("No pude cambiar el wifi")
    elif que == "bluetooth":
        if corre("bluetoothctl", "power", e).returncode: raise NoPude("No encontré bluetooth en esta PC")
    elif que == "avion":
        n = "off" if si else "on"; corre("nmcli", "radio", "all", n); corre("bluetoothctl", "power", n)
    elif que == "luz nocturna":
        corre("kwriteconfig6", "--file", "kwinrc", "--group", "NightColor", "--key", "Active", "--type", "bool", str(si).lower())
        if si: corre("kwriteconfig6", "--file", "kwinrc", "--group", "NightColor", "--key", "Mode", "Constant")
        llama("org.kde.KWin", "/KWin", "org.kde.KWin", "reconfigure")
    elif que == "no molestar":
        t = datetime.datetime.now() + datetime.timedelta(days=365 if si else -1)
        corre("kwriteconfig6", "--notify", "--file", "plasmanotifyrc", "--group", "DoNotDisturb", "--key", "Until", t.strftime("%Y,%-m,%-d,%-H,%-M,%-S"))
    elif que == "vidrio":
        corre("/usr/lib/onda/vidrio.sh", "si" if si else "no")
    elif que == "luces del teclado":
        s = ("org.freedesktop.UPower", "/org/freedesktop/UPower/KbdBacklight", "org.freedesktop.UPower.KbdBacklight")
        try:
            llama(*s, "SetBrightness", int(int(llama(*s, "GetMaxBrightness", sistema=True)) if si else 0), sistema=True)
        except NoPude:
            raise NoPude("No encontré las luces del teclado") from None
    return dice


def estilo(cual):
    r = corre("python3", "-I", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "modos.py"), "pon", cual, espera=90)
    try: d = json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError): raise NoPude("No pude cambiar de modo") from None
    if d.get("error"): raise NoPude(d["error"])
    return "Modo " + d["nombre"]


def modo(cual):
    if corre("powerprofilesctl", "set", cual).returncode:
        raise NoPude("Esta PC no tiene ese modo")
    return {"power-saver": "Modo silencio", "balanced": "Modo equilibrado", "performance": "Modo turbo"}[cual]


def medios(que):
    R, J = "/org/mpris/MediaPlayer2", "org.mpris.MediaPlayer2.Player"
    lee = lambda n, c: pide(n, R, "org.freedesktop.DBus.Properties", "Get", J, c, espera=3)
    def estado(n):
        try: return lee(n, "PlaybackStatus")
        except Fallo: return ""
    try:
        quien = [n for n in pide("org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus", "ListNames") if n.startswith("org.mpris.MediaPlayer2.") and not n.endswith("playerctld")]
        if not quien:
            raise NoPude("No hay nada sonando")
        n = next((x for x in quien if estado(x) == "Playing"), quien[0])
        if que != "Play" and estado(n) not in ("Playing", "Paused"): raise NoPude("No hay nada sonando")
        if que == "cual":
            m = lee(n, "Metadata")
            a = ", ".join(m.get("xesam:artist", []))
            return f"Suena {m.get('xesam:title') or 'algo sin nombre'}" + (f", de {a}" if a else "")
        pide(n, R, J, que, espera=5)
        return {"Pause": "En pausa", "Play": "Dale", "Next": "Siguiente", "Previous": "Anterior"}[que]
    except Fallo:
        raise NoPude("El reproductor no respondió") from None


# --- datos ---
DIAS, MESES = "lunes martes miércoles jueves viernes sábado domingo".split(), "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()


def calor():
    m = 0
    for h in glob.glob("/sys/class/hwmon/hwmon*"):
        try:
            if open(f"{h}/name").read().strip() in ("k10temp", "coretemp", "zenpower"):
                m = max(m, int(open(f"{h}/temp1_input").read()) // 1000)
        except (OSError, ValueError):
            pass
    return m


def dato(que):
    n = datetime.datetime.now()
    if que == "hora":
        h = n.hour % 12 or 12; return f"{'Es la' if h == 1 else 'Son las'} {h}:{n:%M} {'de la madrugada' if n.hour < 5 else 'de la mañana' if n.hour < 12 else 'de la tarde' if n.hour < 19 else 'de la noche'}"
    if que == "fecha":
        return f"Hoy es {DIAS[n.weekday()]} {n.day} de {MESES[n.month - 1]}"
    if que == "bateria":
        for b in glob.glob("/sys/class/power_supply/BAT*"):
            return f"Tienes {open(b + '/capacity').read().strip()} por ciento de batería" + (", y está cargando" if open(b + "/status").read().strip() == "Charging" else "")
        return "Esta PC no tiene batería"
    if que == "espacio":
        d = shutil.disk_usage(CASA); return f"Te quedan {d.free // 10**9} gigas libres de {d.total // 10**9}"
    if que == "temperatura":
        c = calor(); return f"El procesador está a {c} grados" + (", es bastante" if c >= 90 else ", va bien") if c else "Esta PC no me deja leer la temperatura"
    m = {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo")}; usa = 100 - m["MemAvailable"] * 100 // m["MemTotal"]
    carga = min(100, round(os.getloadavg()[0] * 100 / (os.cpu_count() or 1)))
    return f"Memoria al {usa} por ciento y procesador al {carga}" + (f", a {calor()} grados" if calor() else "")


OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.USub: operator.neg}


def cuenta(que):
    t = re.sub(r"(?<=\d)[.,](?=\d)", "PUNTO", que); t = plano(t).replace("punto", ".")
    for de, a in ((r"(\d+(?:\.\d+)?) ?(?:%|por ciento) de", r"\1/100*"), (r"dividido (?:por|entre|en)\b|\bentre\b|÷", "/"), (r"multiplicado por\b|\bpor\b|\bx\b|×", "*"), (r"\bmas\b", "+"), (r"\bmenos\b", "-")):
        t = re.sub(de, a, t)
    def v(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)): return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in OPS: return OPS[type(n.op)](v(n.left), v(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in OPS: return OPS[type(n.op)](v(n.operand))
        raise ValueError
    try:
        r = v(ast.parse(t[:80].strip(), mode="eval").body)
    except ZeroDivisionError:
        raise NoPude("Eso no se puede dividir entre cero") from None
    except (ValueError, SyntaxError):
        raise NoPude("No entendí la cuenta") from None
    n = f"{r:,.4f}".rstrip("0").rstrip(".") if abs(r) < 1e15 else f"{r:.3e}"
    return "Da " + n.translate(str.maketrans(",.", ".,"))


# --- buscar, abrir y anotar ---
def buscar(que, sitio="google"):
    if sitio == "archivos":
        suelta("onda-archivos", "busca", que); return f"Buscando {que} en tus archivos"
    if sitio == "tienda":
        suelta("plasma-discover", "--search", que); return f"Buscando {que} en la tienda"
    abre_web(BUSCAR.get(sitio, BUSCAR["google"]) + urllib.parse.quote(que)); return f"Buscando {que}" + ("" if sitio == "google" else f" en {sitio.capitalize()}")


def poner(que, sitio="youtube"):
    if sitio == "spotify":
        return buscar(que, "spotify")
    try:  # el primer video del resultado, para que suene de una
        p = urllib.request.Request(BUSCAR["youtube"] + urllib.parse.quote(que), headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "es"})
        with urllib.request.urlopen(p, timeout=8) as r:
            m = re.search(r'"videoId":"([\w-]{11})"', r.read(3_000_000).decode(errors="replace"))
    except OSError:
        m = None
    abre_web(f"https://www.youtube.com/watch?v={m[1]}" if m else BUSCAR["youtube"] + urllib.parse.quote(que)); return f"Poniendo {que}"


def web(url):
    if not re.fullmatch(r"(?:https?://)?[\w-]+(?:\.[\w-]+)+(?:/[^\s]*)?", url):
        raise NoPude("Esa dirección no se ve bien")
    abre_web(url if url.startswith("http") else "https://" + url); return f"Abriendo {url}"


def lugar(n):
    return corre("xdg-user-dir", n).stdout.strip() or CASA


def carpeta(cual):
    n = {"descargas": "DOWNLOAD", "documentos": "DOCUMENTS", "imagenes": "PICTURES", "fotos": "PICTURES", "videos": "VIDEOS", "musica": "MUSIC", "escritorio": "DESKTOP"}.get(cual)
    suelta("xdg-open", lugar(n) if n else "trash:/"); return f"Abriendo {cual}"


def nota(texto):
    _pieza("notas.py", "agrega", texto); return "Anotado. Está en Notas"


def alarma(h, m, dias=()):
    r = _pieza("alarmas.py", "pon", json.dumps({"h": h, "m": m, "dias": list(dias)})); n = r["falta"]
    d = "" if not dias else ", todos los días" if len(dias) == 7 else ", de lunes a viernes" if list(dias) == [0, 1, 2, 3, 4] else ", los " + " y ".join(("lunes", "martes", "miércoles", "jueves", "viernes", "sábados", "domingos")[x] for x in dias)
    return f"Alarma a la{'s' * (h % 12 != 1)} {(h - 1) % 12 + 1}:{m:02} {'de la mañana' if h < 12 else 'de la tarde' if h < 19 else 'de la noche'}{d}. Suena en {f'{n // 60} h y {n % 60} min' if n >= 60 else f'{n} min'}"


def luego(que, min=0):
    d = _pieza("herramientas.py", "luego", *(["nada"] if que == "nada" else [que, str(int(min))]))
    if not d["luego"]: return "Listo, ya no se apaga"
    return f"{ {'apaga': 'La apago', 'suspende': 'La duermo', 'reinicia': 'La reinicio'}[que]} en {f'{int(min)} minutos' if min % 60 else f'{int(min // 60)} hora' + 's' * (min > 60)}. Te aviso un minuto antes"
def grafica(que):
    r = subprocess.run(["pkexec", "/usr/lib/onda/notebook.py", "grafica", que], capture_output=True, text=True, timeout=60)
    if r.returncode: return json.loads(r.stdout or "{}").get("error") or "Tu PC no deja cambiar de gráfica"
    return {"mixta": "Listo, mixta", "nvidia": "Listo, solo la NVIDIA", "integrada": "Listo, la NVIDIA se apaga"}[que] + ". Cambia cuando reinicies"
def despierta(min=0): _pieza("herramientas.py", "despierta", str(int(min)) if min else "siempre"); return f"Me quedo despierta {int(min)} minutos" if min else "Me quedo despierta hasta que lo quites en Herramientas"
def arregla(que): suelta("onda-herramientas", "arregla:" + que); return "Voy a revisarlo. Mira la pantalla"
def herramienta(que): suelta("onda-herramientas", que); return "Conecta la memoria y elígela" if que == "usb" else "Pon la hoja en el escáner"
def color(): suelta("/usr/bin/onda", "color"); return "Toca el color que quieras"
def emojis(): suelta("onda-portapapeles", "emojis"); return "Aquí están"


def alarmas():
    suelta("onda-alarmas"); return "Estas son tus alarmas"


def clima(cuando="hoy"):
    d = _pieza("clima.py", "trae")
    if d.get("sin"): suelta("onda-clima"); return "Dime primero tu ciudad, en Clima"
    c = lambda n: "despejado" if n == 0 else "con algo de nubes" if n <= 2 else "nublado" if n == 3 else "con neblina" if n <= 48 else "con llovizna" if n <= 57 else "con lluvia" if n <= 67 or 80 <= n <= 82 else "con nieve" if n <= 86 else "con tormenta"
    x, i = d["dias"], int(cuando != "hoy"); ll = x["precipitation_probability_max"][i] or 0
    t = f"Mañana en {d['ciudad']} estará {c(x['weather_code'][1])}" if i else f"En {d['ciudad']} hay {round(d['ahora']['temperature_2m'])} grados y está {c(d['ahora']['weather_code'])}"
    return f"{t}, entre {round(x['temperature_2m_min'][i])} y {round(x['temperature_2m_max'][i])} grados. " + (f"Hay {ll} por ciento de probabilidad de lluvia" if ll >= 20 else "No se espera lluvia")


def _dice_hora(t): h = int(t[:2]); return f"a la{'s' * (h % 12 != 1)} {(h - 1) % 12 + 1}" + (f":{t[3:]}" if t[3:] != "00" else "") + (" de la mañana" if h < 12 else " de la tarde" if h < 19 else " de la noche")
def agenda(cuando="viene"):
    h = datetime.date.today(); d = {"hoy": 0, "mañana": 1}.get(cuando)
    if cuando == "festivo":
        e = next((e for e in _pieza("calendario.py", "viene", "90")["l"] if e.get("festivo") and e["cae"] > h.isoformat()), None)
        if not e: return "No veo festivos en los próximos dos meses"
        c = datetime.date.fromisoformat(e["cae"]); return f"El {'lunes martes miércoles jueves viernes sábado domingo'.split()[c.weekday()]} {c.day} de {MESES[c.month - 1]}, {e['que']}"
    l = _pieza("calendario.py", "viene", "3")["l"] if d is None else _pieza("calendario.py", "entre", *[(h + datetime.timedelta(days=d)).isoformat()] * 2)["l"]
    if not l: return {"hoy": "Hoy no tienes nada", "mañana": "Mañana no tienes nada"}.get(cuando, "No tienes nada en los próximos días")
    def f(e):
        c = datetime.date.fromisoformat(e["cae"]); n = (c - h).days
        return ("" if d is not None else "hoy " if n == 0 else "mañana " if n == 1 else f"el {c.day} de {MESES[c.month - 1]} ") + ("es festivo, " if e.get("festivo") else "") + e["que"] + (" " + _dice_hora(e["hora"]) if e["hora"] else "")
    t = "; ".join(map(f, l)); return (cuando.capitalize() + ": " if d is not None else "Lo que viene: ") + t
MESES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
def agendar(que, dia, hora=""):
    _pieza("calendario.py", "pon", json.dumps({"que": que[:1].upper() + que[1:], "dia": dia, "hora": hora, "avisa": 60 if hora else 0})); c = datetime.date.fromisoformat(dia)
    return f"Listo, {que}, el {'lunes martes miércoles jueves viernes sábado domingo'.split()[c.weekday()]} {c.day} de {MESES[c.month - 1]}" + (" " + _dice_hora(hora) + ". Te aviso una hora antes" if hora else "")
def traduce(texto, a="en"):
    r = subprocess.run(["python3", "-I", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "traductor.py"), "traduce", "es" if a == "en" else "en", a], input=texto, capture_output=True, text=True, timeout=60)
    try: d = json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError): raise NoPude("El traductor no contestó") from None
    if d.get("error"): raise NoPude(d["error"])
    suelta("onda-traductor", texto); return d["t"]
def traducir_pantalla(): suelta("onda-traductor", "pantalla"); return "Marca lo que quieres traducir"
def leer_qr(): suelta("onda-camara", "qr"); return "Muéstrame el código"
def remoto(si):
    # Prenderlo deja ver toda la pantalla: por voz solo se abre la pagina, y lo prende la persona. Apagarlo si se puede de una.
    if si: suelta("onda-ajustes", "red"); return "Préndelo en esta página y lee el código con el celular"
    _pieza("ventanal.py", "apaga"); return "Ya nadie puede ver tu pantalla"
def claude(si):
    if si: suelta("onda-ajustes", "claude"); return "Préndelo en esta página. Te pide tu clave"      # por voz nadie le entrega la PC
    _pieza("claude.py", "apaga"); return "Listo, Claude ya no maneja tu PC"
def subtitulos(si): _pieza("subtitulos.py", "prende" if si else "apaga"); return "Subtítulos puestos" if si else "Subtítulos quitados"
def aspecto(cual):
    if cual != "hora": _pieza("aspecto.py", "solo", "no")
    _pieza("aspecto.py", *(["solo", "si"] if cual == "hora" else [cual])); return {"claro": "Modo claro", "oscuro": "Modo oscuro"}.get(cual, "Claro de día y oscuro de noche")
def corre_juego(juego):
    d = _pieza("corre.py", juego)["l"]
    if not d: raise NoPude("No encontré ese juego")
    return d[0]["nombre"] + ". " + d[0]["dice"]
def pensar(que, dato=""):
    o = [que] + ([dato, os.path.expanduser("~/Documentos")] if que == "pregunta" else [dato] if dato else [])
    suelta("onda-portapapeles", "piensa:" + "\n".join(o)); return {"resume": "Lo leo y te lo resumo", "corrige": "Lo reviso", "significa": "Lo busco", "pantalla": "Déjame ver", "pregunta": "Busco en tus documentos"}[que]
def leer(): suelta("/usr/bin/python3", "-I", "/usr/lib/onda/lector.py", "lee"); return ""
def dictar(): suelta("/usr/bin/python3", "-I", "/usr/lib/onda/lector.py", "dicta"); return ""
def trabajo(que, nombre):
    r = _pieza("ventanas.py", que, nombre, espera=60); return f"Guardé {r['cuantas']} ventanas como {r['nombre']}" if que == "guarda" else f"Escondí {r['nombre']}" if que == "esconde" else f"Listo, {r['nombre']}"
def estudiar(si): _pieza("estudio.py", "concentra" if si else "para"); return "Veinticinco minutos sin avisos. Dale" if si else "Descansa"
def abrir_en(app): suelta(*{"horario": ("onda-estudio", "horario"), "pizarra": ("onda-estudio", "pizarra"), "escanear": ("onda-camara", "hoja"), "firmar": ("onda-pdf",), "video": ("onda-video",), "equipo": ("onda-bienvenida", "equipo")}[app]); return {"firmar": "Elige el PDF", "video": "Elige los videos", "equipo": "Ya lo miro", "horario": "Tu horario", "pizarra": "Pizarra lista", "escanear": "Muéstrame la hoja"}[app]
def fotos(que): suelta("onda-galeria", "busca:" + que); return "Busco en tus fotos"
def celular(como): _pieza("celcam.py", "micro") if como == "micro" else _pieza("celcam.py", "camara", "frente"); return "Listo. En la llamada elige " + ("«Micrófono del celular»" if como == "micro" else "«Cámara del celular»")
def responde(texto):
    q = pide("org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Contesta", texto)
    if not q: raise NoPude("No tengo un mensaje reciente para contestar")
    return f"Listo, le contesté a {q}"
def mira(): pide("org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Mira"); return ""
def barra(que, cual=""):
    if que == "pantallas": _pieza("barra.py", "todas", "si"); return "Listo, la barra sale en todas las pantallas"
    d = subprocess.run(["xdg-user-dir", {"descargas": "DOWNLOAD", "documentos": "DOCUMENTS", "fotos": "PICTURES", "imagenes": "PICTURES"}[cual]], capture_output=True, text=True).stdout.strip()
    suelta("/usr/bin/python3", "-I", "/usr/lib/onda/barra.py", "carpeta", d, "si"); return f"Pongo {cual} en la barra. Parpadea un momento"
def ordena(cual):
    d = subprocess.run(["xdg-user-dir", {"escritorio": "DESKTOP", "descargas": "DOWNLOAD"}[cual]], capture_output=True, text=True).stdout.strip(); r = _pieza("archivos.py", "ordena", d)
    return f"Junté {r['hechos']} archivos en carpetas por tipo. Si no te gusta, di deshacer en Archivos" if r["hechos"] else "Ya estaba en orden"
def limpia(): t = _pieza("limpia.py", "ahora")["total"]; return "Ya estaba limpia" if t < 5e6 else f"Listo, liberé {t / 1e9:.1f} gigas".replace(".", ",") if t > 1e8 else "Listo, limpié un poco"
def android(que):
    if que == "apaga": _pieza("android.py", "apaga"); return "Android apagado"
    suelta("/usr/bin/python3", "-I", "/usr/lib/onda/android.py", "completo"); return "Despertando Android"
def grabar(): suelta("onda-grabadora", "graba"); return "Grabando"


MONEDAS = {"USD": ("dólar", "dólares"), "COP": ("peso", "pesos"), "EUR": ("euro", "euros"), "MXN": ("peso mexicano", "pesos mexicanos"), "ARS": ("peso argentino", "pesos argentinos"), "CLP": ("peso chileno", "pesos chilenos"), "PEN": ("sol", "soles"), "BRL": ("real", "reales"), "VES": ("bolívar", "bolívares"), "GBP": ("libra esterlina", "libras esterlinas")}
def moneda(n, de, a):
    t = _pieza("monedas.py")["t"]
    if de not in t or a not in t: raise NoPude("No tengo la tasa de esa moneda")
    r = n * t[a] / t[de]; f = lambda x: f"{x:,.{0 if abs(x) >= 1000 or x == int(x) else 2 if abs(x) >= 1 else 4}f}".translate(str.maketrans(",.", ".,"))
    return f"{f(n)} {MONEDAS[de][n != 1]} {'son' if n != 1 else 'es'} {f(r)} {MONEDAS[a][f(r) != '1']}"


def ajustes(pagina=""):
    suelta("onda-ajustes", *([pagina] if pagina else [])); return "Abriendo Ajustes"


# --- sistema ---
def _isla_captura(modo, luego=0):
    # Con un instante de espera, para que la esfera de Esparki no salga en la foto
    suelta("sh", "-c", f"sleep {luego}; exec gdbus call --session -d org.onda.Isla -o /org/onda/Captura -m org.onda.Captura.Toma {modo}")
def captura(que="pantalla"):
    _isla_captura({"pantalla": "entera", "ventana": "ventana", "elegir": "elige"}[que], 1.6); return "Elige qué capturar" if que == "elegir" else "Listo, queda en Imágenes, Capturas"
def grabapantalla(que="empieza"):
    if que == "empieza": _isla_captura("graba", 1.2); return "Elige qué parte y toca Empezar"
    if corre("gdbus", "call", "--session", "-d", "org.onda.Graba", "-o", "/org/onda/Graba", "-m", f"org.onda.Graba.{'Pausa' if que == 'pausa' else 'Para'}").returncode: raise NoPude("No estoy grabando la pantalla")
    return "En pausa, o sigue si ya lo estaba" if que == "pausa" else "Listo, el video queda en Videos, Capturas"


def energia(que):
    if que == "bloquear": corre("loginctl", "lock-session"); return "Bloqueada"
    if que == "suspender": suelta("systemctl", "suspend"); return "A dormir"
    llama("org.kde.Shutdown", "/Shutdown", "org.kde.Shutdown", {"apagar": "logoutAndShutdown", "reiniciar": "logoutAndReboot", "salir": "logout"}[que]); return "Listo"


def virus(donde="rapido"):
    suelta("onda-defensa", "analiza-" + donde); return "Analizando tu PC" if donde == "rapido" else "Analizando tus descargas"


def actualiza(): suelta("onda-ajustes", "actualizar"); return "Aquí están las actualizaciones"
def papelera(): corre("ktrash6", "--empty", espera=300); return "Papelera vacía"


def fondo(cual):
    u = FONDOS[cual]; v = u.endswith(".mp4"); plug = "luisbocanegra.smart.video.wallpaper.reborn" if v else "org.kde.image"
    val = json.dumps([{"filename": u, "enabled": True, "duration": 0, "customDuration": 0, "playbackRate": 0, "alternativePlaybackRate": 0, "loop": True}]) if v else u
    llama("org.kde.plasmashell", "/PlasmaShell", "org.kde.PlasmaShell", "evaluateScript", f"desktops().forEach(function(d) {{ d.wallpaperPlugin = {json.dumps(plug)}; d.currentConfigGroup = ['Wallpaper', d.wallpaperPlugin, 'General']; d.writeConfig({json.dumps('VideoUrls' if v else 'Image')}, {json.dumps(val)}); d.reloadConfig() }})")
    return f"Fondo {cual} puesto"


ATAJOS = {"cerrar": "Window Close", "minimizar": "Window Minimize", "maximizar": "Window Maximize", "escritorio": "Show Desktop", "todas": "Overview", "izquierda": "Window Quick Tile Left", "derecha": "Window Quick Tile Right", "mano": "Ventana con una mano",
    "repartir": "Repartir ventanas", "dos": "Dividir en dos", "una grande": "Dividir con una grande", "tres": "Dividir en tres", "una y dos": "Dividir en una y dos", "cuatro": "Dividir en cuatro"}


def ventana(que):
    llama("org.kde.kglobalaccel", "/component/kwin", "org.kde.kglobalaccel.Component", "invokeShortcut", ATAJOS[que]); return "Listo"


def cerrar(app):
    """Cierra las ventanas de una app como si se tocara la X: si hay algo sin guardar, la app pregunta."""
    a = busca_app(app)
    if not a:
        raise NoPude(f"No encontré {app}")
    claves = [x.lower() for x in (a["id"], a["clase"], a["id"].split(".")[-1]) if x]
    f = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "esparki-cierra.js")
    with open(f, "w") as x:
        x.write(f"const k = {json.dumps(claves)}; workspace.windowList().filter(w => w.normalWindow && k.some(c => c === String(w.desktopFileName).toLowerCase() || c === String(w.resourceClass).toLowerCase())).forEach(w => w.closeWindow())")
    s = ("org.kde.KWin", "/Scripting", "org.kde.kwin.Scripting"); llama(*s, "unloadScript", "esparki-cierra"); llama(*s, "loadScript", f, "esparki-cierra"); llama(*s, "start")
    return f"Cerrando {a['nombre']}"


def _pieza(n, *a, espera=60):
    r = corre("python3", "-I", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), n), *a, espera=espera)
    try: d = json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError): raise NoPude("Esa parte de Onda no contestó") from None
    if isinstance(d, dict) and d.get("error"): raise NoPude(d["error"])
    return d


def juntar(app, otra):
    """Dos apps lado a lado: trae las dos al frente y divide. La que no esta abierta se abre y se espera."""
    v = []
    for x in (otra, app):
        a = busca_app(x)
        if not a: raise NoPude(f"No encontré {x}")
        v.append(a)
    if v[0]["id"] == v[1]["id"]: raise NoPude("Dime dos apps distintas")
    f = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "esparki-junta.js"); claves = [[y.lower() for y in (a["id"], a["clase"], a["id"].split(".")[-1]) if y] for a in v]
    # Primero la segunda y despues la primera: la division pone la activa a la izquierda y la anterior al lado.
    with open(f, "w") as o:
        o.write("""const K = %s, puesta = [null, null]; let hecho = false;
function es(w, k) { return w.normalWindow && !w.transient && k.some(c => c === String(w.desktopFileName).toLowerCase() || c === String(w.resourceClass).toLowerCase()) }
function mira() { if (hecho) return; const l = workspace.windowList(); K.forEach((k, i) => { if (!puesta[i]) puesta[i] = l.find(w => es(w, k)) || null });
    if (!puesta[0] || !puesta[1]) return; hecho = true; for (const w of puesta) { w.minimized = false; workspace.activeWindow = w }
    callDBus("org.kde.kglobalaccel", "/component/kwin", "org.kde.kglobalaccel.Component", "invokeShortcut", "Dividir en dos") }
workspace.windowAdded.connect(mira); mira();""" % json.dumps(claves))
    s = ("org.kde.KWin", "/Scripting", "org.kde.kwin.Scripting"); llama(*s, "unloadScript", "esparki-junta"); llama(*s, "loadScript", f, "esparki-junta"); llama(*s, "start")
    abiertas = {x["id"][2:] for x in _abiertas()}
    for a in v:
        if a["id"] not in abiertas: abrir(a["nombre"])
    return f"{v[1]['nombre']} al lado de {v[0]['nombre']}"


def _abiertas():
    p = subprocess.Popen(["python3", "-I", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tareas.py"), "mira"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    try: return [x for x in json.loads(p.stdout.readline() or "{}").get("l", []) if x["app"]]
    except ValueError: return []
    finally: p.kill(); p.wait()


def gasto():
    l = sorted(_abiertas(), key=lambda x: -x["mem"])
    if not l: return "No tienes apps abiertas"
    c = max(l, key=lambda x: x["cpu"]); m = l[0]; gb = f"{m['mem'] / 1073741824:.1f}".replace(".", ",") + " gigas" if m["mem"] > 1e9 else f"{m['mem'] // 1048576} megas"
    return f"La que más memoria usa es {m['nombre']}, con {gb}" + (f". La que más trabaja es {c['nombre']}, con {round(c['cpu'])} por ciento" if c["cpu"] >= 5 else "")


WIDGETS = {"musica": "Música", "pendientes": "Pendientes", "interruptores": "Interruptores", "clima": "Clima", "calendario": "Calendario", "fotos": "Fotos", "tiempo": "Temporizador", "bateria": "Batería", "notas": "Notas", "equipo": "Tu notebook"}
def widget(que, si=True):
    if si:
        r = _pieza("widgets.py", "pon", que, "mediano")
        if r.get("lleno"): raise NoPude("No queda espacio en el escritorio")
        return f"Puse {WIDGETS[que]} en el escritorio"
    v = [x for x in _pieza("widgets.py", "lista") if x["que"] == que]
    if not v: return f"{WIDGETS[que]} no estaba en el escritorio"
    _pieza("widgets.py", "quita", str(v[-1]["id"])); return f"Quité {WIDGETS[que]} del escritorio"


def sonido(cual):
    _pieza("sonido.py", *(("pon", '{"si": false}') if cual == "normal" else ("perfil", cual))); return "Sonido normal" if cual == "normal" else "Sonido para " + {"auto": "todo", "musica": "música"}.get(cual, cual)
def espacio(): suelta("onda-archivos", "espacio"); return "Mira en qué se va tu disco"
def animaciones(cual): return "Animaciones " + _pieza("animaciones.py", "pon", cual)["nombre"]
def repisa(que="vacia"): llama("org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Repisa", []); return "Repisa vacía"
def copiado(que):
    if que == "abre": suelta("onda-portapapeles"); return "Esto es lo que copiaste"
    if que == "recoge": suelta("/usr/bin/python3", "-I", "/usr/lib/onda/portapapeles.py", "recoge"); return "Marca la zona con el texto"
    _pieza("portapapeles.py", "vacia"); return "Vacié el portapapeles"
def mimusica():
    if not _pieza("musica.py", "lista").get("temas"): suelta("onda-musica"); raise NoPude("Todavía no tienes canciones. Cópialas en tu carpeta Música")
    suelta("onda-musica")
    for _ in range(20):
        time.sleep(0.4)
        if not corre("gdbus", "call", "--session", "-d", "org.mpris.MediaPlayer2.onda_musica", "-o", "/org/mpris/MediaPlayer2", "-m", "org.mpris.MediaPlayer2.Player.Play", espera=4).returncode: return "Poniendo tu música"
    return "Abrí tu música"


def _ancla(que, app, donde):
    a = busca_app(app)
    if not a: raise NoPude(f"No encontré {app}. Di «instala {app}» y la busco")
    r = corre("python3", "-I", "/usr/lib/onda/anclar.py", que, donde, a["id"]); lugar = "la barra" if donde == "barra" else "la pantalla de inicio"
    if r.returncode: raise NoPude(f"No pude cambiar {lugar}")
    ya = r.stdout.strip() == "ya"
    return f"{a['nombre']} {'ya estaba' if ya else 'quedó'} en {lugar}" if que == "poner" else f"{a['nombre']} no estaba en {lugar}" if ya else f"Quité {a['nombre']} de {lugar}"


def anclar(app, donde="inicio"): return _ancla("poner", app, donde)
def desanclar(app, donde="inicio"): return _ancla("quitar", app, donde)


def _manos(*a):
    r = corre("python3", "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "manos.py"), *a, espera=25); t = r.stdout.strip()
    if r.returncode: raise NoPude(t or "No pude usar esa ventana")
    return t


def tocar(que): return _manos("toca", que)
def escribir(texto, donde=""): return _manos("escribe", texto, *([donde] if donde else []))


def ayuda():
    return "Puedo abrir, cerrar e instalar apps, buscar, poner música, cambiar el volumen y el brillo, prender el wifi, tomar capturas, poner temporizadores, dividir la pantalla, poner widgets, copiar el texto de la pantalla, anotar cosas y buscar virus"


# --- revision de lo que llega: nombre -> {dato: comprobacion} ---
def texto(t): return isinstance(t, str) and 0 < len(t.strip()) <= 300 and t.isprintable()
# Cada revision lleva tambien su forma en JSON Schema (.es): a los modelos de esta PC se les obliga a escribir solo lo valido
def entero(a, b):
    f = lambda n: isinstance(n, (int, float)) and not isinstance(n, bool) and a <= n <= b
    f.es = {"type": "integer", "minimum": max(a, 1) if 0 < a < 1 else a, "maximum": int(b)}; return f
def uno(*l):
    f = lambda x: x in l
    f.es = {"enum": list(l)}; return f
def si_no(x): return isinstance(x, bool)
texto.es = {"type": "string"}; si_no.es = {"type": "boolean"}
FORMA = {
    "estilo": {"cual": uno("dia", "gaming", "programar", "infraestructura", "seguridad")}, "tocar": {"que": texto}, "escribir": {"texto": texto, "donde?": texto},
    "anclar": {"app": texto, "donde?": uno("inicio", "barra")}, "desanclar": {"app": texto, "donde?": uno("inicio", "barra")},
    "abrir": {"app": texto}, "cerrar": {"app": texto}, "instalar": {"app": texto}, "desinstalar": {"app": texto},
    "volumen": {"a?": entero(0, 100), "mas?": entero(-100, 100), "mudo?": si_no}, "brillo": {"a?": entero(0, 100), "mas?": entero(-100, 100)},
    "interruptor": {"que": uno("wifi", "bluetooth", "avion", "luz nocturna", "no molestar", "vidrio", "luces del teclado"), "si": si_no},
    "modo": {"cual": uno("power-saver", "balanced", "performance")}, "medios": {"que": uno("Play", "Pause", "Next", "Previous", "cual")},
    "corre_juego": {"juego": texto}, "fotos": {"que": texto}, "celular": {"como": uno("camara", "micro")}, "responde": {"texto": texto}, "mira": {}, "limpia": {}, "ordena": {"cual": uno("escritorio", "descargas")}, "dato": {"que": uno("hora", "fecha", "bateria", "espacio", "temperatura", "estado")}, "cuenta": {"que": texto},
    "buscar": {"que": texto, "sitio?": uno(*BUSCAR, "archivos", "tienda")}, "poner": {"que": texto, "sitio?": uno("youtube", "spotify")}, "web": {"url": texto},
    "carpeta": {"cual": uno("descargas", "documentos", "imagenes", "fotos", "videos", "musica", "escritorio", "papelera")}, "nota": {"texto": texto},
    "ajustes": {"pagina?": uno("", "red", "apariencia", "dock", "temas", "isla", "bloqueo", "avisos", "pantalla", "bateria", "rendimiento", "teclado", "cuenta", "actualizar", "apps", "acceso", "acerca", "general", "espacio", "fecha", "impresoras", "modos", "widgets", "animaciones", "frecuencia", "gestos")},
    "juntar": {"app": texto, "otra": texto}, "widget": {"que": uno(*WIDGETS), "si?": si_no}, "animaciones": {"cual": uno("todo", "medio", "poco", "nada")}, "repisa": {"que?": uno("vacia")}, "mimusica": {}, "copiado": {"que": uno("abre", "vacia", "recoge")}, "espacio": {}, "sonido": {"cual": uno("auto", "musica", "cine", "juegos", "voz", "normal")}, "gasto": {},
    "captura": {"que?": uno("pantalla", "ventana", "elegir")}, "grabapantalla": {"que?": uno("empieza", "para", "pausa")}, "energia": {"que": uno("bloquear", "suspender", "apagar", "reiniciar", "salir")}, "virus": {"donde?": uno("rapido", "descargas")}, "actualiza": {}, "papelera": {},
    "fondo": {"cual": uno(*FONDOS)}, "ventana": {"que": uno(*ATAJOS)}, "ayuda": {},
    "alarma": {"h": entero(0, 23), "m": entero(0, 59), "dias?": lambda x: isinstance(x, list) and len(x) <= 7 and all(isinstance(d, int) and 0 <= d < 7 for d in x)}, "alarmas": {}, "clima": {"cuando?": uno("hoy", "mañana")}, "agenda": {"cuando?": uno("hoy", "mañana", "viene", "festivo")}, "agendar": {"que": texto, "dia": lambda x: isinstance(x, str) and bool(re.fullmatch(r"\d{4}-\d\d-\d\d", x)), "hora?": lambda x: isinstance(x, str) and bool(re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", x))}, "grabar": {}, "pensar": {"que": uno("resume", "corrige", "significa", "pantalla", "pregunta"), "dato?": texto}, "leer": {}, "dictar": {}, "trabajo": {"que": uno("guarda", "abre", "esconde"), "nombre": texto}, "barra": {"que": uno("pantallas", "carpeta"), "cual?": uno("descargas", "documentos", "fotos", "imagenes")}, "estudiar": {"si": si_no}, "abrir_en": {"app": uno("horario", "pizarra", "escanear")}, "aspecto": {"cual": uno("claro", "oscuro", "hora")}, "android": {"que": uno("apaga", "completo")}, "subtitulos": {"si": si_no}, "traduce": {"texto": texto, "a?": uno("en", "es")}, "traducir_pantalla": {}, "leer_qr": {}, "moneda": {"n": entero(0, 1e13), "de": uno(*MONEDAS), "a": uno(*MONEDAS)},
    "temporizador": {"min": entero(0.05, 1440)}, "recuerda": {"que": texto, "min": entero(0.5, 10080)}, "calla": {},
    "luego": {"que": uno("apaga", "suspende", "reinicia", "nada"), "min": entero(0, 1440)}, "despierta": {"min": entero(0, 1440)}, "remoto": {"si": lambda x: isinstance(x, bool)}, "claude": {"si": lambda x: isinstance(x, bool)}, "grafica": {"que": uno("mixta", "nvidia", "integrada")}, "arregla": {"que": uno("internet", "sonido", "bluetooth", "impresora", "escritorio", "programas", "brillo")}, "herramienta": {"que": uno("usb", "escaner")}, "color": {}, "emojis": {},
}


def revisa(que, datos):
    """Deja pasar solo acciones conocidas con datos conocidos. Lo que sobre o no cuadre se rechaza."""
    f = FORMA.get(que)
    if f is None or not isinstance(datos, dict):
        return None
    r = {}
    for k, ok in f.items():
        n = k.rstrip("?")
        if n in datos and datos[n] is not None:
            if not ok(datos[n]): return None
            r[n] = datos[n]
        elif not k.endswith("?"):
            return None
    if que in ("volumen", "brillo") and len(r) != 1:
        return None
    return r


def esquema():
    """La forma exacta de cada accion. Volumen y brillo llevan un solo dato, asi que salen por separado."""
    v = []
    for n, f in FORMA.items():
        fijos = {k: x for k, x in f.items() if not k.endswith("?")}; libres = {k.rstrip("?"): x for k, x in f.items() if k.endswith("?")}
        for grupo in ([{**fijos, k: x} for k, x in libres.items()] if n in ("volumen", "brillo") else [{**fijos, **libres}]):
            p = {k: getattr(x, "es", None) or ({"type": "array", "items": {"type": "integer", "minimum": 0, "maximum": 6}} if k == "dias" else {"type": "boolean"} if n in ("remoto", "claude") else {"type": "string"}) for k, x in grupo.items()}
            v.append({"type": "object", "properties": {"accion": {"const": n}, **p}, "required": ["accion", *(grupo if n in ("volumen", "brillo") else fijos)], "additionalProperties": False})
    return {"type": "object", "properties": {"acciones": {"type": "array", "maxItems": 4, "items": {"anyOf": v}}, "decir": {"type": "string"}}, "required": ["acciones", "decir"], "additionalProperties": False}


def haz(que, d):
    return globals()[que](**d)
