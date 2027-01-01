"""Entiende ordenes en español sin internet. Devuelve una lista de (accion, datos); vacia si no sabe."""
import datetime, difflib, re, unicodedata

NUM = {n: i for i, n in enumerate("cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis diecisiete dieciocho diecinueve veinte".split())}
NUM.update({"un": 1, "una": 1, "veinticinco": 25, "treinta": 30, "cuarenta": 40, "cuarenta y cinco": 45, "cincuenta": 50, "sesenta": 60, "setenta": 70, "ochenta": 80, "noventa": 90, "cien": 100, "media": 50, "mitad": 50, "maximo": 100, "tope": 100, "minimo": 5})
SITIOS = {"youtube": "youtube", "google": "google", "imagenes": "imagenes", "maps": "maps", "mapa": "maps", "wikipedia": "wikipedia", "mis archivos": "archivos", "archivos": "archivos", "la pc": "archivos", "mi pc": "archivos", "drive": "drive", "github": "github", "tiktok": "tiktok", "mercado libre": "mercadolibre", "steam": "steam", "tienda": "tienda"}


def plano(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn" or c == "\u0303")
    t = unicodedata.normalize("NFC", t).replace("ñ", "ñ")
    return re.sub(r"\s+", " ", re.sub(r"[¿?¡!.,;:\"«»]+", " ", t)).strip()


def numero(t):
    m = re.search(r"\d+", t)
    if m:
        return int(m[0])
    for n in sorted(NUM, key=len, reverse=True):
        if re.search(rf"\b{n}\b", t):
            return NUM[n]


LLAMADA = r"^(?:(?:oye|olle|oie|o ye|che|hey|ey|ok|okey|hola|oiga)\s+)?(?:esparki|esparqui|esparky|sparky|sparki|esparquin|esparqui|es parque|sparqui|es parki|es parqui)\b\s*"
CORTESIA = r"^(?:por favor|porfa|me puedes|puedes|podrias|me podrias|quiero que|necesito que|quisiera que)\s+|\s+(?:por favor|porfa|gracias|parce|ya|ahora mismo|ahorita)$"


def nombre(p):
    """El oido escribe «Esparki» de mil formas. Tras un «oye» basta con que la palabra siguiente suene parecido."""
    m = re.match(r"^(?:oye|olle|oie|che|hey|ey|ok|okey|hola)\s+(\S+)(?:\s+(\S+))?", p)
    if re.match(LLAMADA, p): return p
    # Dicho solo, «Oye Esparki» sale como «Yes, Paki» u «Ode spaky»: en frases asi de cortas se compara el sonido entero
    if len(p.split()) <= 3:
        o = lambda w: re.sub(r"(.)\1", r"\1", re.sub(r"[^a-z]", "", w.replace("qu", "k").replace("c", "k").replace("ge", "ki").replace("gi", "ki").replace("gy", "ki").replace("y", "i").replace("h", "").replace("ll", "i")))
        if max(difflib.SequenceMatcher(None, o(p), x, False).ratio() for x in ("oiesparki", "olaesparki", "eiesparki")) >= 0.8: return "oye esparki"
    if not m: return p
    k = lambda w: re.sub(r"^e(?=s)", "", w).replace("qu", "k").replace("c", "k").replace("y", "i")
    for w in filter(None, (m[1], m[1] + (m[2] or ""))):
        if k(w).startswith(("sp", "st")) and difflib.SequenceMatcher(None, k(w), "sparki").ratio() >= 0.7:
            return "oye esparki " + p[m.end(1) if w == m[1] else m.end(2):].strip()
    return p


def sin_llamada(t):
    p = nombre(plano(t))
    for _ in range(3):
        p = re.sub(r"^y ", "", re.sub(CORTESIA, "", re.sub(LLAMADA, "", p)).strip())
    return p


# Lo que el oido confunde al empezar una orden, porque la primera letra viene pegada a «Esparki». Solo para lo hablado.
CORRIGE = [(r"^\W*(?:con|on|un|don|por) m[uú]sica\b", "Pon música"), (r"^\W*(?:y )?qu[eé] \w{0,3}ora (es|son)\b", r"Qué hora \1"), (r"^\W*(?:y |va |pa)?[ao][pb]re\b", "Abre"), (r"^\W*(?:y |t|k|qui)?ube (?=el|la|a)", "Sube "), (r"^\W*(?:y |va)?[jg]a (?=el|la)", "Baja "), (r"\b(brillo|volumen) (?:da|va|ha) (?=\d)", r"\1 a ")]
def corrige(t):
    for a, b in CORRIGE: t = re.sub(a, b, t, flags=re.I)
    return t


def llama(t):
    return bool(re.match(LLAMADA, nombre(plano(t))))


def original(frase, trozo):
    if trozo in ("spotify", "youtube", "chrome"): return trozo.capitalize().replace("tube", "Tube")
    """Recupera el trozo con sus mayusculas y tildes, para buscar o anotar tal como se dijo."""
    pal = trozo.split()
    todo = re.findall(r"\S+", frase)
    ll = [plano(x) for x in todo]
    for i in range(len(todo) - len(pal) + 1):
        if ll[i:i + len(pal)] == pal:
            return " ".join(todo[i:i + len(pal)]).strip(" ¿?¡!.,;:")
    return trozo


# «hazlo por debajo», «no me lo muestres en pantalla»: se hace sin tapar lo que la persona esta mirando.
DEBAJO = r"[,.]?\s*\b(?:pero |y |y que |que )?(?:(?:hazlo|h[aá]galo|haz eso|ponlo|[aá]brelo|trabaja)\s+)?(?:por debajo|por detr[aá]s|en segundo plano|en silencio|calladit[ao]|sin (?:que se vea|que yo lo vea|mostr[aá]rmelo|mostrarme(?: nada)?|molestarme|estorbarme|estorbar|abrir(?:me)? (?:nada|ventanas))|no me (?:lo )?(?:muestres?|estorbes?|molestes?)(?: nada)?|que no se vea)(?: en (?:la )?pantalla)?(?: (?:para|as[ií]) (?:que )?no (?:me )?(?:estorb\w*|molest\w*))?\b[,.]?"
SIEMPRE = r"\b(?:siempre|desde ahora|de ahora en adelante|a partir de ahora|todo)\b"


def debajo(t):
    """(texto limpio, si va por debajo, si es para siempre)"""
    if not re.search(DEBAJO, t, re.I): return t, False, False
    limpio = re.sub(r"\s+", " ", re.sub(DEBAJO, " ", t, flags=re.I)).strip(" ,.")
    return limpio, True, bool(re.search(SIEMPRE, plano(t))) and len(sin_llamada(re.sub(SIEMPRE, " ", limpio, flags=re.I)).split()) <= 2


ABRIR = r"(?:abre|abreme|abrir|abra|inicia|iniciame|lanza|ejecuta|entra a|entra en|muestrame|ve a|pon(?:me)? la app(?: de)?)"
REGLAS = []


def regla(patron):
    def d(f):
        REGLAS.append((re.compile(patron), f)); return f
    return d


# --- lo del escritorio: widgets, division, repisa y animaciones. Va antes que «pon X en Y», que es mas general ---
WID = {"musica": "musica", "pendientes": "pendientes", "tareas pendientes": "pendientes", "interruptores": "interruptores", "clima": "clima", "tiempo": "clima", "calendario": "calendario", "fotos": "fotos", "temporizador": "tiempo", "cronometro": "tiempo", "bateria": "bateria", "notas": "notas", "equipo": "equipo", "pc": "equipo", "reloj": "equipo", "hora": "equipo"}
_W = "(" + "|".join(sorted(WID, key=len, reverse=True)) + ")"
@regla(r"^(?:añade|agrega|agregame|pon|ponme|quiero|coloca)(?: en el escritorio)? (?:el |un |mi )?widget (?:de |del |de la |de las |de los |de mi |de mis )?" + _W + r"(?: en (?:el |mi )?escritorio)?$")
def _(m, f): return [("widget", {"que": WID[m[1]], "si": True})]
@regla(r"^(?:quita|quitame|saca|borra|elimina) (?:el |mi )?widget (?:de |del |de la |de las |de los |de mi |de mis )?" + _W + r"(?: del (?:escritorio|mi escritorio))?$")
def _(m, f): return [("widget", {"que": WID[m[1]], "si": False})]
@regla(r"^(?:pon|ponme|deja|coloca|abre) (.+?) (?:al lado de|junto a|junto con|y a su lado) (.+)$|^(?:divide|reparte|parte) la pantalla (?:entre|con) (.+?) (?:y|e) (.+)$")
def _(m, f): return [("juntar", {"app": m[1] or m[3], "otra": m[2] or m[4]})]
@regla(r"^(?:divide|parte|reparte|dividir|partir)(?:me)? (?:la pantalla|las ventanas|la pantalla en ventanas)(?: en (dos|2|tres|3|cuatro|4|una y dos|una grande))?$|^(?:acomoda|organiza|ordena|reparte)(?:me)? (?:las|mis|todas las) ventanas$|^pantalla dividida$|^(?:pon )?(?:las )?ventanas en paralelo$")
def _(m, f):
    n = m[1]; return [("ventana", {"que": {"2": "dos", "3": "tres", "4": "cuatro"}.get(n, n) if n else "dos" if m[0] == "pantalla dividida" or "paralelo" in m[0] else "repartir"})]
@regla(r"^(?:vacia|limpia|borra) (?:la )?repisa$")
def _(m, f): return [("repisa", {"que": "vacia"})]
@regla(r"^(?:pon|quiero|usa|cambia a|deja)?\s*(?:las )?animaciones (?:a |en )?(completas|equilibradas|ligeras|suaves|minimas)$|^(quita|apaga|sin|desactiva) (?:las )?animaciones$|^(?:activa|prende|pon|enciende) (?:las )?animaciones$")
def _(m, f): return [("animaciones", {"cual": "nada" if m[2] else {"completas": "todo", "equilibradas": "medio"}.get(m[1], "poco") if m[1] else "todo"})]
@regla(r"^(?:pon|ponme|reproduce|abre y pon) (?:mi|mis) (?:musica|canciones)$")
def _(m, f): return [("mimusica", {})]
@regla(r"^(?:que|cual)(?: app| programa)? (?:es la que |es el que )?(?:esta )?(?:gasta(?:ndo)?|consume|consumiendo|usa(?:ndo)?)(?: mas)?(?: (?:memoria|bateria|ram|recursos|procesador))?(?: mas)?$|^por que (?:esta|va) (?:tan )?lenta?(?: la pc| mi pc)?$")
def _(m, f): return [("gasto", {})]

@regla(r"^(?:que|quien) (?:esta )?(?:ocupa(?:ndo)?|llena(?:ndo)?) (?:mas |tanto )?(?:el |mi )?(?:espacio|disco)(?: en (?:mi|el|la) (?:pc|disco))?$|^(?:busca|encuentra|quita|borra) (?:los |mis )?(?:archivos |fotos )?(?:repetid[oa]s|duplicad[oa]s)$|^(?:libera|liberame|haz|hazme) espacio(?: en (?:el|mi) disco)?$")
def _(m, f): return [("espacio", {})]

@regla(r"^(?:pon|usa|cambia|activa|prende|enciende)?\s*(?:el )?(?:sonido|ecualizador)(?: envolvente)? (?:a |en |de |para |modo )?(musica|cine|peliculas|juegos|jugar|voz|voces|normal|automatico)$|^(?:pon|activa|prende|enciende|(quita|apaga|desactiva)) (?:el )?(?:sonido )?envolvente$")
def _(m, f): return [("sonido", {"cual": "normal" if m[2] else {"peliculas": "cine", "jugar": "juegos", "voces": "voz", "automatico": "auto"}.get(m[1], m[1]) if m[1] else "auto"})]

# --- pantalla de inicio y barra ---
DONDE = r"(?:en |a |al |de |del |desde )?(?:la |el |mi )?(pantalla de inicio|pantalla principal|pantalla|inicio|escritorio|barra de tareas|barra)"
def _donde(t): return "barra" if "barra" in t else "inicio"
@regla(r"^(?:pon|agrega|quiero)(?:me)? (?:la carpeta (?:de )?|mis |las )?(descargas|documentos|fotos|imagenes) en (?:la barra|el dock)$")
def _(m, f): return [("barra", {"que": "carpeta", "cual": m[1]})]
@regla(r"^(?:añade|añademe|agrega|agregame|pon|ponme|fija|ancla|suma|mete|deja|coloca|lleva)(?: a)? (?:la app |el programa |el icono de |la aplicacion )?(?:de )?(.+?) " + DONDE + r"$")
def _(m, f): return [("anclar", {"app": m[1], "donde": _donde(m[2])})]
@regla(r"^(?:añade|agrega|pon|fija|ancla|coloca) (?:en|a) (?:la |el |mi )?(pantalla de inicio|pantalla principal|pantalla|inicio|escritorio|barra de tareas|barra) (?:a |la app |la aplicacion |el icono de |el programa )?(?:de )?(.+)$")
def _(m, f): return [("anclar", {"app": m[2], "donde": _donde(m[1])})]
@regla(r"^(?:quita|quitame|saca|elimina|borra|desancla)(?: a)? (?:la app |el icono de |la aplicacion )?(?:de )?(.+?) (?:de|del) (?:la |el |mi )?(pantalla de inicio|pantalla principal|pantalla|inicio|escritorio|barra de tareas|barra)$")
def _(m, f): return [("desanclar", {"app": m[1], "donde": _donde(m[2])})]

# --- pantalla, sonido y conexiones ---
def cuanto(t, paso, signo):
    """«baja el brillo a 40» lo deja en 40; «bájalo 10» le quita 10; «un poco» es un poco."""
    m = re.search(r"\b(?:a|al|hasta|en)\s+(?:el |la |un |lo )?(\S+(?: y \S+)?)(?: por ciento)?$", t); n = numero(m[1]) if m else None
    if n is not None: return {"a": max(0, min(100, n))}
    if re.search(r"\bun poc\w+|\bun poquit\w+|\bpoquit\w+", t): return {"mas": signo * max(5, paso // 2)}
    if re.search(r"\b(?:mucho|harto|bastante)\b", t): return {"mas": signo * 30}
    return {"mas": signo * (numero(t) or paso)}
@regla(r"\b(?:volumen|sonido|musica)\b.*\b(?:a|al|en)\b\s+(?:el\s+)?(.+)$")
def _(m, f):
    n = numero(m[1])
    if n is not None: return [("volumen", {"a": min(100, n)})]
@regla(r"^(?:sube|subele|subir|aumenta|mas)\b.*\b(?:volumen|sonido|musica|audio)?$|^mas (?:fuerte|duro)$")
def _(m, f):
    if "brillo" in m[0]: return [("brillo", cuanto(m[0], 15, 1))]
    if re.search(r"volumen|sonido|musica|audio|subele|fuerte|duro", m[0]): return [("volumen", cuanto(m[0], 10, 1))]
@regla(r"^(?:baja|bajale|bajar|disminuye|menos)\b.*\b(?:volumen|sonido|musica|audio)?$|^mas (?:bajo|suave|pasito)$")
def _(m, f):
    if "brillo" in m[0]: return [("brillo", cuanto(m[0], 15, -1))]
    if re.search(r"volumen|sonido|musica|audio|bajale|bajo|suave|pasito", m[0]): return [("volumen", cuanto(m[0], 10, -1))]
@regla(r"^(?:silencia|silencio|mutea|mudo|quita el (?:sonido|volumen)|callate)$|^silencia (?:la pc|todo|el sonido)")
def _(m, f): return [("calla", {})] if m[0] == "callate" else [("volumen", {"mudo": True})]
@regla(r"^(?:activa|pon|devuelve|vuelve a poner|prende) el (?:sonido|audio|volumen)$")
def _(m, f): return [("volumen", {"mudo": False})]
@regla(r"\bbrillo\b.*\b(?:a|al|en)\b\s+(?:el\s+)?(.+)$")
def _(m, f):
    n = numero(m[1])
    if n is not None: return [("brillo", {"a": min(100, n)})]
@regla(r"^(prende|enciende|activa|conecta|pon|apaga|desactiva|quita|desconecta)\s+(?:el |la |los |las )?(?:modo )?(wifi|wi-fi|internet|bluetooth|avion|luz nocturna|luz calida|no molestar|vidrio|luces del teclado|luces)\b")
def _(m, f):
    q = {"wi-fi": "wifi", "internet": "wifi", "luz calida": "luz nocturna", "luces": "luces del teclado"}.get(m[2], m[2])
    return [("interruptor", {"que": q, "si": m[1] in ("prende", "enciende", "activa", "conecta", "pon")})]
@regla(r"\bmodo (silencioso|ahorro|ahorro de energia|equilibrado|normal|turbo|rendimiento|juego)\b")
def _(m, f): return [("modo", {"cual": {"silencioso": "power-saver", "ahorro": "power-saver", "ahorro de energia": "power-saver", "equilibrado": "balanced", "normal": "balanced"}.get(m[1], "performance")})]

# --- musica ---
@regla(r"^(?:pausa|pausar|para|deten|frena)(?: la| el)?(?: musica| cancion| video)?$")
def _(m, f): return [("medios", {"que": "Pause"})]
@regla(r"^(?:reproduce|continua|sigue|dale play|play|pon|ponle play)(?: la| a la)?(?: musica| cancion)?$")
def _(m, f): return [("medios", {"que": "Play"})]
@regla(r"^(?:siguiente|pasa|pasala|salta|proxima)(?: la| de)?(?: cancion| tema)?$|^cambia (?:la|de) cancion$")
def _(m, f): return [("medios", {"que": "Next"})]
@regla(r"^(?:anterior|devuelve|devuelvete|atras)(?: la| de| a la)?(?: cancion| tema)?(?: anterior)?$|^cancion anterior$")
def _(m, f): return [("medios", {"que": "Previous"})]
@regla(r"^(?:que cancion (?:es|suena|esta sonando)(?: esta)?|que suena|que esta sonando)$")
def _(m, f): return [("medios", {"que": "cual"})]

# --- tiempo ---
DIAS = {"lunes": 0, "martes": 1, "miercoles": 2, "jueves": 3, "viernes": 4, "sabado": 5, "sabados": 5, "domingo": 6, "domingos": 6}
def hora_dicha(t, temprano):
    """«6 y media de la mañana», «7 15», «una menos cuarto» → (h, m). Sin mañana ni tarde: la que venga primero."""
    m = re.match(r"(\d{1,2}|\w+)(?: (?:y )?(media|cuarto|\d{1,2}|(?:treinta|cuarenta|cincuenta) y \w+|\w+)(?= |$)| (menos) (cuarto|\w+))?", t)
    h = numero(m[1]) if m else None
    if h is None or not 0 <= h < 24: return None
    x = m[2] or m[4]; n = 0 if not x else 30 if x == "media" else 15 if x == "cuarto" else int(x) if x.isdigit() else sum(numero(p) or 0 for p in x.split(" y ")) if any(numero(p) is not None for p in x.split(" y ")) else 0
    if not 0 <= n < 60: return None
    if m[3]: h, n = (h - 1) % 24, 60 - n
    if re.search(r"\b(?:tarde|noche|pm|p m)\b", t): h = h + 12 if h < 12 else 0 if h == 12 and "noche" in t else h
    elif re.search(r"\b(?:mañana|madrugada|am|a m)\b", t): h = h % 12 if h == 12 else h
    elif 0 < h <= 12 and not (temprano and 4 <= h < 12):
        ya = datetime.datetime.now(); ya = ya.hour * 60 + ya.minute; h = min((h % 12, h % 12 + 12), key=lambda k: (k * 60 + n - ya - 1) % 1440)
    return h, n
@regla(r"^(?:apaga|apagame|apagate|suspende|duerme|reinicia)(?:la|te)?(?: (?:la|el|mi) (?:pc|compu|computador|computadora|equipo))? (?:en|dentro de) (.+?) ?(minutos?|horas?)?$")
def _(m, f):
    n = 30 if "media hora" in m[0] else numero(m[1]) if m[2] else None
    if n: return [("luego", {"que": "reinicia" if m[0].startswith("reinicia") else "apaga" if m[0].startswith("apag") else "suspende", "min": n * 60 if (m[2] or "").startswith("hora") and "media" not in m[0] else n})]
@regla(r"^(?:cancela|quita|no) (?:el )?(?:apagado|apagues|apagar)\b.*$")
def _(m, f): return [("luego", {"que": "nada", "min": 0})]
@regla(r"^(?:mantente|mantenla|mantén la pc|manten la pc|quedate) (?:despierta|prendida|encendida)(?: (?:por|durante) (.+?) (minutos?|horas?))?$|^no te (?:duermas|apagues)$")
def _(m, f): n = numero(m[1]) if m[1] else 0; return [("despierta", {"min": n * 60 if m[2] and m[2].startswith("hora") else n})]
@regla(r"^(?:(?:es que|hoy|ahora|ya) )?(?:arregla(?:me)?|repara(?:me)?|revisa(?:me)?|no (?:tengo|hay|me (?:funciona|sirve|carga|anda)|funciona|sirve|carga|anda)|sin|falla)(?: (?:el|la|mi|los))? (internet|wifi|sonido|audio|bluetooth|impresora|isla|barra|brillo)\b|^el (brillo) no \w+$|\bno se (?:escucha|oye)(?: nada)?\b|\bno (?:me )?imprime\b")
def _(m, f): return [("arregla", {"que": {"wifi": "internet", "audio": "sonido", "isla": "escritorio", "barra": "escritorio"}.get(m[1], m[1]) or m[2] or ("impresora" if "imprime" in m[0] else "sonido")})]
@regla(r"^(?:usa|pon|ponme|cambia a|deja|quiero)(?: (?:la|solo la|solo|el modo de))*? (?:grafica |tarjeta )?(?:(mixta|hibrida)|(?:de )?(nvidia)|(integrada|amd|radeon))$|^(apaga|apagame) la (?:grafica )?nvidia$")
def _(m, f): return [("grafica", {"que": "mixta" if m[1] else "nvidia" if m[2] else "integrada"})]
@regla(r"^(?:formatea|formatear|borra)(?:me)? (?:la |una |mi )?(?:usb|memoria|memoria usb|pendrive)$")
def _(m, f): return [("herramienta", {"que": "usb"})]
@regla(r"^(?:escanea|escanear|escaneame)(?: (?:esto|una hoja|un documento|un papel|la hoja))?$")
def _(m, f): return [("herramienta", {"que": "escaner"})]
@regla(r"^(?:saca|copia|toma|que color es|dime que color es)(?: (?:un|el|este|ese|esto|eso))?(?: color)?(?: (?:de la pantalla|este|ese|esto|eso))?$")
def _(m, f): return [("color", {})] if "color" in m[0] else None
@regla(r"^(?:abre|muestra|muestrame|pon)?(?: (?:los|un))? ?(?:emojis?|emoticones|caritas)$")
def _(m, f): return [("emojis", {})]
@regla(r"\b(alarma|despertador|despiertame|levantame)\b(.*?)\b(?:a|para|de) las? (.+)$")
def _(m, f):
    if re.search(r"\b(?:quita|borra|elimina|cancela|apaga)\b", m.string): return [("alarmas", {})]
    t = f"{m[2]} {m[3]}"; dias = list(range(7)) if re.search(r"\b(?:todos los dias|cada dia|diario|a diario)\b", t) else [0, 1, 2, 3, 4] if re.search(r"\b(?:de )?lunes a viernes\b|\bentre semana\b", t) else [5, 6] if re.search(r"\bfin(?:es)? de semana\b", t) else sorted({DIAS[d] for d in re.findall(r"\w+", t) if d in DIAS})
    h = hora_dicha(m[3], bool(dias) or m[1] != "alarma" or "mañana" in m[2])
    if h: return [("alarma", {"h": h[0], "m": h[1], **({"dias": dias} if dias else {})})]
@regla(r"^(?:(?:abre|muestra|muestrame|ver|quita|borra|cancela|que) )?(?:las |mis |la |mi )?alarmas?(?: tengo)?$")
def _(m, f): return [("alarmas", {})]
@regla(r"\b(?:temporizador|cronometro|alarma|avisame|cuenta)\b.*?\b(?:en|de|dentro de|por)?\s*(.+?) (segundos?|minutos?|horas?)\b")
def _(m, f):
    n = numero(m[1])
    if "media hora" in m[0]: return [("temporizador", {"min": 30})]
    if n: return [("temporizador", {"min": n * 60 if m[2].startswith("hora") else n / 60 if m[2].startswith("seg") else n})]
@regla(r"^(?:recuerdame|avisame|acuerdame)\b(?: que)?(.*?)\b(?:en|dentro de) (.+?) (minutos?|horas?)$")
def _(m, f):
    n = numero(m[2])
    if n: return [("recuerda", {"que": original(f, m[1].strip()) or "Tu recordatorio", "min": n * 60 if m[3].startswith("hora") else n})]
@regla(r"^(?:recuerdame|avisame|acuerdame)\b (?:en|dentro de) (.+?) (minutos?|horas?)(?: que| de)? (.+)$")
def _(m, f):
    n = numero(m[1])
    if n: return [("recuerda", {"que": original(f, m[3]), "min": n * 60 if m[2].startswith("hora") else n})]
@regla(r"^(?:que hora es|la hora|dime la hora|que horas son)$")
def _(m, f): return [("dato", {"que": "hora"})]
@regla(r"^(?:que (?:dia|fecha) es(?: hoy)?|la fecha)$")
def _(m, f): return [("dato", {"que": "fecha"})]
@regla(r"\b(?:cuanta|como (?:va|esta)|nivel de)\b.*\bbateria\b")
def _(m, f): return [("dato", {"que": "bateria"})]
@regla(r"\b(?:cuanto|cuanta) espacio\b|\bespacio (?:libre|queda|disponible)\b")
def _(m, f): return [("dato", {"que": "espacio"})]
@regla(r"\b(?:que tan caliente|temperatura|esta caliente|como estan los ventiladores)\b(?!.*(?:ciudad|afuera|mañana|hoy|en ))")
def _(m, f): return [("dato", {"que": "temperatura"})]
@regla(r"\b(?:cuanta (?:ram|memoria)|uso de (?:ram|memoria)|como va la pc|como esta la pc|esta lenta|va lenta)\b")
def _(m, f): return [("dato", {"que": "estado"})]
@regla(r"^traduce(?:me)?(?: (?:la pantalla|esto|lo de la pantalla|lo que dice(?: ahi| aqui)?))$")
def _(m, f): return [("traducir_pantalla", {})]
@regla(r"^(?:como se dice|como digo|que significa|que quiere decir|traduce(?:me)?) (.+?)(?: (?:en|al|a) (ingles|español))?$")
def _(m, f):
    sig = m.string.startswith("que ")
    if not m[2] and not sig and not m.string.startswith("traduc"): return None
    return [("traduce", {"texto": original(f, m[1]), "a": "es" if m[2] == "español" or (sig and not m[2]) else "en"})]
@regla(r"^(?:pon|activa|ponme|usa|cambia a|prende|quiero)?(?: el)? ?(?:modo|tema) (claro|oscuro)$")
def _(m, f): return [("aspecto", {"cual": m[1]})]
@regla(r"^(?:quita|apaga|desactiva)(?: el)? (?:modo|tema) (claro|oscuro)$")
def _(m, f): return [("aspecto", {"cual": "claro" if m[1] == "oscuro" else "oscuro"})]
@regla(r"^(?:pon|activa)?(?: el)? ?(?:modo )?claro (?:u|y|o) oscuro (?:segun|con|por) la hora$")
def _(m, f): return [("aspecto", {"cual": "hora"})]
@regla(r"^(?:quiero |ayudame a )?(firma|firmar|llena|llenar|rellena|rellenar)(?: (?:un|el|este|mi))? (?:pdf|contrato|formulario|documento)$")
def _(m, f): return [("abrir_en", {"app": "firmar"})]
@regla(r"^(?:quiero |ayudame a )?(?:edita|editar|recorta|recortar|junta|juntar|corta|cortar)(?: (?:un|el|mi|este|unos|mis|los))? videos?$")
def _(m, f): return [("abrir_en", {"app": "video"})]
@regla(r"^(?:busca|muestrame|ensename|encuentra)(?:me)?(?: (?:las|mis|una|unas|la))? (?:fotos?|imagen(?:es)?) (?:de|con|donde (?:sale|hay|estoy)|en) (.+)$")
def _(m, f): return [("fotos", {"que": original(f, m[1])})]
@regla(r"^(?:usa|pon|prende|activa)(?: (?:el|mi))? celular (?:como|de) (camara|microfono|webcam)$")
def _(m, f): return [("celular", {"como": "micro" if m[1] == "microfono" else "camara"})]
@regla(r"^(?:(?:responde|contesta)(?: (?:al|ese|este|el) (?:ultimo )?mensaje)? (?:que|con)|(?:respondele|contestale)(?: que| con)?) (.+)$")
def _(m, f): return [("responde", {"texto": original(f, m[1])})]
@regla(r"^(?:pon|quita|activa|prende|apaga)(?: la| una)? mira(?: en (?:la pantalla|el centro|el juego))?$")
def _(m, f): return [("mira", {})]
@regla(r"^(?:ordena|organiza|acomoda)(?:me)? (?:el |mi |la |mis |las )?(escritorio|descargas)$")
def _(m, f): return [("ordena", {"cual": m[1]})]
@regla(r"^(?:limpia|limpiame)(?: (?:la|mi))? pc$|^haz(?:me)? (?:una )?limpieza$|^libera espacio$")
def _(m, f): return [("limpia", {})]
@regla(r"^(?:revisa|chequea)(?: (?:mi|el|la))? (?:equipo|pc|computador|notebook)$")
def _(m, f): return [("abrir_en", {"app": "equipo"})]
@regla(r"^(?:puedo|se puede|voy a poder) jugar (?:el juego )?(?:el |al |a )?(.+?)(?: (?:en|aqui en) (?:onda|esta pc|mi pc|linux)| aqui)?$|^(?:corre|funciona|anda|sirve|jala) (?:el juego )?(?:el )?(.+?) (?:(?:en|aqui en) (?:onda|esta pc|mi pc|linux)|aqui)$")
def _(m, f): return [("corre_juego", {"juego": original(f, m[1] or m[2])})]
@regla(r"^(resume|resumeme|corrige|corrigeme)(?: (?:esto|este texto|lo marcado|lo que marque|la pagina|este parrafo))?$")
def _(m, f): return [("pensar", {"que": "resume" if m[1].startswith("resume") else "corrige"})]
@regla(r"^(?:que significa (?:esto|esta palabra)|busca (?:esto|esta palabra) en el diccionario|diccionario)$")
def _(m, f): return [("pensar", {"que": "significa"})]
@regla(r"^(?:busca en el diccionario|definicion de|define) (.+)$")
def _(m, f): return [("pensar", {"que": "significa", "dato": original(f, m[1])})]
@regla(r"^(?:mira la pantalla|que (?:hay|dice|ves|veo) en (?:la|mi) pantalla|ayudame con (?:esto|la pantalla|lo que (?:hay|tengo) en la pantalla)|explicame (?:esto|la pantalla|lo que (?:hay|tengo) en la pantalla))(?: y (.+))?$")
def _(m, f): return [("pensar", {"que": "pantalla", **({"dato": original(f, m[1])} if m[1] else {})})]
@regla(r"^(?:pregunta(?:le)? a|busca en|que dicen) mis (?:archivos|documentos|apuntes)(?: (?:sobre|de|por))? (.+)$")
def _(m, f): return [("pensar", {"que": "pregunta", "dato": original(f, m[1])})]
@regla(r"^(?:lee|leeme)(?: en voz alta)? (?:esto|lo marcado|lo que marque|el texto|este texto)$")
def _(m, f): return [("leer", {})]
@regla(r"^(?:dicta|dictado|voy a dictar|escribe lo que (?:diga|digo)|quiero dictar)$")
def _(m, f): return [("dictar", {})]
@regla(r"^(?:guarda|guardame) (?:mi |este |el )?(?:trabajo|escritorio|sesion)(?: (?:como|con el nombre(?: de)?) (.+))$")
def _(m, f): return [("trabajo", {"que": "guarda", "nombre": original(f, m[1])})]
@regla(r"^(?:abre|vuelve a|trae) (?:mi |el )?trabajo (?:de )?(.+)$")
def _(m, f): return [("trabajo", {"que": "abre", "nombre": original(f, m[1])})]
@regla(r"^(?:esconde|guarda|minimiza|oculta) (?:las ventanas de(?:l)? |el trabajo |mi trabajo )(?:trabajo )?(?:de )?(.+)$")
def _(m, f): return [("trabajo", {"que": "esconde", "nombre": original(f, m[1])})]
@regla(r"^(?:pon|muestra|quiero) (?:la )?barra en (?:todas las|las dos|ambas|las otras|la otra) pantallas?$")
def _(m, f): return [("barra", {"que": "pantallas"})]
@regla(r"^(?:quiero |voy a |vamos a )?(?:concentrarme|concentrarnos|estudiar|modo estudio|modo concentracion|pomodoro)$")
def _(m, f): return [("estudiar", {"si": True})]
@regla(r"^(?:para|termina|deja|quita|apaga) (?:de estudiar|el estudio|la concentracion|el modo estudio|el pomodoro|el modo concentracion)$")
def _(m, f): return [("estudiar", {"si": False})]
@regla(r"^(?:abre |mira |cual es )?mi horario(?: de clases)?$")
def _(m, f): return [("abrir_en", {"app": "horario"})]
@regla(r"^(?:abre |quiero |ponme )?(?:la |una )?pizarra$")
def _(m, f): return [("abrir_en", {"app": "pizarra"})]
@regla(r"^escanea(?:r|me)? (?:un |una |el |la |esta |este )?(?:documento|hoja|papel|tarea|recibo)$")
def _(m, f): return [("abrir_en", {"app": "escanear"})]
@regla(r"^(?:apaga|cierra|duerme) (?:el )?android$")
def _(m, f): return [("android", {"que": "apaga"})]
@regla(r"^(?:abre|prende|pon|enciende) (?:el )?android(?: completo| en pantalla completa)$")
def _(m, f): return [("android", {"que": "completo"})]
@regla(r"^(?:lee|leeme|escanea|escaneame)(?: (?:el|un|este))? codigo(?: qr| de barras)?$")
def _(m, f): return [("leer_qr", {})]
@regla(r"^(?:muestra|pon|manda|pasa|deja ver)(?:me)? (?:la pantalla|esta pc|la pc|el escritorio) (?:en|a|desde) (?:el|mi) (?:celular|telefono|cel)$|^(prende|activa|abre) (?:el )?(?:escritorio|acceso) remoto$|^(apaga|quita|desactiva|cierra) (?:el )?(?:escritorio|acceso) remoto$")
def _(m, f): return [("remoto", {"si": not m[2]})]
@regla(r"^(?:para|parar|apaga|quita|quitale|desactiva|frena|deten)(?: el control)?(?: a| de| la pc a)? claude$|^(prende|activa|pon|deja)(?: el control)?(?: de| que| a)? claude(?: maneje| controle| use)?(?: mi pc| la pc| esta pc)?$")
def _(m, f): return [("claude", {"si": bool(m[1])})]
@regla(r"^(pon|ponle|prende|activa|muestra|quita|apaga|desactiva)(?:me)? (?:los )?subtitulos(?: en vivo)?$")
def _(m, f): return [("subtitulos", {"si": m[1] in ("pon", "ponle", "prende", "activa", "muestra")})]
MES = {n: i + 1 for i, n in enumerate("enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split())}
CUANDO = r"pasado mañana|mañana|hoy|(?:el |este |proximo |el proximo )?(?:lunes|martes|miercoles|jueves|viernes|sabado|domingo)|(?:el )?\d{1,2} de (?:" + "|".join(MES) + r")|el \d{1,2}\b"
def fecha_dicha(t):
    h = datetime.date.today(); u = lambda n: h + datetime.timedelta(days=n)
    if "pasado" in t: return u(2)
    if "mañana" in t: return u(1)
    if "hoy" in t: return h
    for d, n in DIAS.items():
        if re.search(rf"\b{d}\b", t): return u((n - h.weekday() - 1) % 7 + 1)
    m = re.search(r"(\d{1,2})(?: de (\w+))?", t)
    try:
        if m[2]: x = h.replace(month=MES[m[2]], day=int(m[1])); return x if x >= h else x.replace(year=h.year + 1)
        x = h.replace(day=int(m[1])); return x if x >= h else (h.replace(day=1) + datetime.timedelta(days=32)).replace(day=int(m[1]))
    except ValueError: return None
@regla(r"^(?:agenda|agendame|agrega|anota|pon|ponme|apunta|recuerdame)(?: (?:al|en el|en mi) calendario| en la agenda| en mi agenda)? (.+)$")
def _(m, f):
    cal = re.search(r"\bcalendario\b|\bagenda", m.string); d = re.search(rf"\b({CUANDO})\b", m[1])
    if not d or not (cal or m.string.startswith("recuerdame")): return None
    r = m[1][:d.start()] + " " + m[1][d.end():]; hm = re.search(r"\ba las? (.+)$", r); h = hora_dicha(hm[1], False) if hm else None; dia = fecha_dicha(d[1])
    if h and not re.search(r"mañana|tarde|noche|\b[ap] ?m\b", hm[1]) and 1 <= h[0] % 12 <= 6: h = (h[0] % 12 + 12, h[1])   # una cita «a las 3» es de la tarde
    if hm: r = r[:hm.start()]
    r = re.sub(r"^(?:que|de que)\b|\b(?:para|el|en|al|a)\s*$|(?:al|en el|en mi|en la) (?:calendario|agenda)", "", re.sub(r"\s+", " ", r).strip()).strip(); r = re.sub(r"\s*\b(?:para|el|en|al|a)$", "", r)
    if dia and r: return [("agendar", {"que": original(f, r), "dia": dia.isoformat(), **({"hora": f"{h[0]:02}:{h[1]:02}"} if h else {})})]
@regla(r"^(?:que tengo(?: que hacer)?|que hay|tengo algo|mi agenda)(?: para| en la agenda)? ?(hoy|mañana)?(?: en (?:el|mi) (?:calendario|agenda))?$")
def _(m, f): return [("agenda", {"cuando": m[1] or "viene"})]
@regla(r"^(?:que viene|que es lo que viene)$")
def _(m, f): return [("agenda", {"cuando": "viene"})]
@regla(r"^cuando (?:es|cae) el (?:proximo|siguiente) (?:dia )?(?:festivo|puente|feriado)$")
def _(m, f): return [("agenda", {"cuando": "festivo"})]
@regla(r"^(?:como (?:esta|va a estar|estara) el (?:clima|tiempo)|que (?:clima|tiempo) (?:hace|hara|va a hacer|hay)|(?:va a|ira a) llover|llueve|llovera|el clima|clima|dime el clima|hace frio|que temperatura hace)(?: (?:para |de )?(hoy|mañana))?(?: afuera)?$")
def _(m, f): return [("clima", {"cuando": m[1] or "hoy"})]
@regla(r"^(?:graba|grabame|empieza a grabar)(?: (?:la |una )?(?:voz|audio|nota de voz|clase|reunion|esto))?$")
def _(m, f): return [("grabar", {})]
DINERO = {"dolar": "USD", "euro": "EUR", "peso colombiano": "COP", "peso mexicano": "MXN", "peso argentino": "ARS", "peso chileno": "CLP", "peso": "COP", "sol": "PEN", "real": "BRL", "bolivar": "VES", "libra esterlina": "GBP"}
def dinero(t): return next((v for k, v in DINERO.items() if re.fullmatch(" ".join(p + "(?:e?s)?" for p in k.split()), t.strip())), None)
def monto(t):
    t = re.sub(r"(?<=\d) (?=\d{3}\b)", "", t.strip()); t = re.sub(r"(\d) (\d{1,2})\b", r"\1.\2", t); m = re.match(r"\d+(?:\.\d+)?|\w+", t)
    n = None if not m else float(m[0]) if m[0][0].isdigit() else 1000 if m[0] == "mil" else numero(m[0])
    return n and n * (1000 if re.search(r"\bmil\b", t) and m[0] != "mil" else 1) * (1e6 if re.search(r"\bmillon(?:es)?\b", t) else 1)
@regla(r"^(?:cuanto (?:es|son|vale|valen|cuesta|cuestan)|convierte|pasa|cambia)?(?: a cuanto)? ?(.+?)(?: de)? (dolar\w*|euros?|pesos?(?: \w+[oa]s?)?|soles|sol|reale?s?|bolivar\w*|libras? esterlinas?) (?:en|a) (dolar\w*|euros?|pesos?(?: \w+[oa]s?)?|soles|sol|reales|bolivares|libras? esterlinas?)$")
def _(m, f):
    n, de, a = monto(m[1]), dinero(m[2]), dinero(m[3])
    if n and de and a and de != a: return [("moneda", {"n": n, "de": de, "a": a})]
@regla(r"^(?:a (?:como|cuanto) (?:esta|amanecio)|cuanto (?:esta|vale|cuesta)|precio del?) (?:el |la )?(dolar|euro)(?: hoy)?$")
def _(m, f): return [("moneda", {"n": 1, "de": dinero(m[1]), "a": "COP"})]
@regla(r"^cuanto es (.+)$")
def _(m, f): return [("cuenta", {"que": m[1]})]

# --- sistema ---
@regla(r"^(?:toma|haz|saca)(?: una| un)? (?:captura|pantallazo|foto) (?:de|a)(?: la| esta| mi)? ventana$|^captura(?: la| esta)? ventana$")
def _(m, f): return [("captura", {"que": "ventana"})]
@regla(r"^(?:recorta|captura|toma una captura de|toma captura de|captura de)(?: un| una| solo un| solo una)? (?:pedazo|parte|trozo|zona|pedacito)(?: de(?: la)? pantalla)?$|^recorta(?: la)? pantalla$|^(?:quiero )?elegir que capturar$")
def _(m, f): return [("captura", {"que": "elegir"})]
@regla(r"^(?:graba|grabame|grabar|empieza a grabar|comienza a grabar)(?: la| mi)? pantalla$")
def _(m, f): return [("grabapantalla", {"que": "empieza"})]
@regla(r"^(?:para|deten|termina|acaba|corta)(?: de)? (?:grabar|la grabacion)(?: (?:de )?(?:la )?pantalla)?$|^deja de grabar(?: la pantalla)?$")
def _(m, f): return [("grabapantalla", {"que": "para"})]
@regla(r"^(?:pausa|sigue|continua|reanuda)(?: con)? (?:la grabacion|grabando)(?: (?:de )?(?:la )?pantalla)?$")
def _(m, f): return [("grabapantalla", {"que": "pausa"})]
@regla(r"^(?:toma|haz|saca)(?: una| un)? (?:captura|pantallazo|foto de la pantalla|screenshot)|^captura(?: la)? pantalla$")
def _(m, f): return [("captura", {})]
@regla(r"^bloquea(?:r)?(?: la| el| mi)?(?: pc| pantalla| computador| compu| equipo)?$")
def _(m, f): return [("energia", {"que": "bloquear"})]
@regla(r"^(apaga|apagar|reinicia|reiniciar|suspende|suspender|duerme|cierra sesion)(?: la| el| mi)?(?: pc| computador| compu| equipo| notebook| portatil)?$")
def _(m, f): return [("energia", {"que": "apagar" if m[1].startswith("apag") else "reiniciar" if m[1].startswith("reini") else "salir" if "sesion" in m[1] else "suspender"})]
@regla(r"\b(?:analiza|escanea|revisa|busca)\b.*\b(?:virus|amenazas|descargas|antivirus)\b")
def _(m, f): return [("virus", {"donde": "descargas" if "descarga" in m[0] else "rapido"})]
@regla(r"^(?:actualiza|busca actualizaciones|actualizar)(?: la pc| el sistema| todo| onda)?$")
def _(m, f): return [("actualiza", {})]
@regla(r"^(?:vacia|limpia) la papelera$")
def _(m, f): return [("papelera", {})]
@regla(r"\b(?:cambia|pon)\b.*\bfondo\b(?:.*\b(atardecer|aurora|lago)\b)?")
def _(m, f): return [("fondo", {"cual": m[1]})] if m[1] else [("ajustes", {"pagina": "apariencia"})]

# --- ventanas ---
@regla(r"^(?:(?:pon|achica|haz|deja|usa|quiero|encoge)(?:la|lo|me)? )?(?:(?:esto|esta ventana|la ventana|esta app|esta|ventana) )?(?:con|para|a) una (?:sola )?mano$|^(?:achica|encoge|haz (?:mas )?pequeña|haz flotar|flota) (?:esto|esta ventana|la ventana|esta app|esta)$|^(?:ventana flotante|modo una mano)$")
def _(m, f): return [("ventana", {"que": "mano"})]
@regla(r"^(?:cierra|cerrar) (?:esto|esta ventana|la ventana|esta app|esta)$")
def _(m, f): return [("ventana", {"que": "cerrar"})]
@regla(r"^(?:minimiza|esconde|oculta) (?:esto|esta ventana|la ventana|esta)$")
def _(m, f): return [("ventana", {"que": "minimizar"})]
@regla(r"^(?:maximiza|agranda) (?:esto|esta ventana|la ventana|esta)$")
def _(m, f): return [("ventana", {"que": "maximizar"})]
@regla(r"^(?:muestra(?:me)?|ve al?|ver) (?:el )?escritorio$|^minimiza todo$")
def _(m, f): return [("ventana", {"que": "escritorio"})]
@regla(r"^(?:muestra(?:me)?|ver) (?:todas )?(?:las|mis) ventanas$")
def _(m, f): return [("ventana", {"que": "todas"})]
@regla(r"^(?:pon|manda|mueve) (?:esto|esta ventana|la ventana) a la (izquierda|derecha)$")
def _(m, f): return [("ventana", {"que": m[1]})]
@regla(r"^(?:cierra|cierrame|cerrar|quita) (?:la app |el programa )?(?:de )?(.+)$")
def _(m, f): return [("cerrar", {"app": m[1]})]

@regla(r"^(?:abre|muestra|muestrame|enseñame|ver) (?:el )?(?:portapapeles|lo (?:que )?(?:he )?copi(?:ado|e))$|^que (?:he copiado|copie|tengo copiado)$")
def _(m, f): return [("copiado", {"que": "abre"})]
@regla(r"^(?:vacia|limpia|borra) (?:el portapapeles|lo (?:que )?(?:he )?copi(?:ado|e))$")
def _(m, f): return [("copiado", {"que": "vacia"})]
@regla(r"^(?:copia|copiame|recoge|saca|lee|agarra) (?:el )?texto (?:de|en) (?:la |mi |esta )?(?:pantalla|foto|imagen)$")
def _(m, f): return [("copiado", {"que": "recoge"})]
# --- apps ---
@regla(r"^(?:instala|instalame|instalar|descarga|descargame|bajame|baja) (?:la app |el programa |el juego |la aplicacion )?(?:de )?(.+)$")
def _(m, f): return [("instalar", {"app": original(f, m[1])})]
@regla(r"^(?:desinstala|desinstalar|borra la app|elimina la app|quita la app) (?:de )?(.+)$")
def _(m, f): return [("desinstalar", {"app": original(f, m[1])})]
@regla(r"^" + ABRIR + r" (?:los |mis )?(?:ajustes|configuracion)(?: (?:de|del|de la) (.+))?$")
def _(m, f):
    p = m[1] or ""
    for clave, pag in (("widget", "widgets"), ("animacion", "animaciones"), ("frecuencia", "frecuencia"), ("dock", "dock"), ("barra", "dock"), ("tema", "temas"), ("wifi", "red"), ("red", "red"), ("bluetooth", "red"), ("fondo", "apariencia"), ("apariencia", "apariencia"), ("isla", "isla"), ("bloqueo", "bloqueo"), ("aviso", "avisos"), ("notifica", "avisos"), ("pantalla", "pantalla"), ("sonido", "pantalla"), ("bateria", "bateria"), ("juego", "rendimiento"), ("rendimiento", "rendimiento"), ("teclado", "teclado"), ("gesto", "gestos"), ("cuenta", "cuenta"), ("contrasena", "cuenta"), ("usuario", "cuenta"), ("actualiza", "actualizar"), ("idioma", "fecha"), ("hora", "fecha"), ("espacio", "espacio"), ("almacenamiento", "espacio"), ("impresora", "impresoras"), ("general", "general")):
        if clave in p: return [("ajustes", {"pagina": pag})]
    return [("ajustes", {"pagina": ""})]
@regla(r"^" + ABRIR + r" (?:la carpeta (?:de )?|mis |las |los )?(descargas|documentos|imagenes|fotos|videos|musica|escritorio|papelera)$")
def _(m, f): return [("carpeta", {"cual": m[1]})]
@regla(r"^" + ABRIR + r" (?:la pagina (?:de )?|el sitio (?:de )?)?((?:[\w-]+(?: punto |\.))+[a-z]{2,})$")
def _(m, f): return [("web", {"url": m[1].replace(" punto ", ".")})]

# --- modos ---
@regla(r"^(?:(?:pon|activa|pasa|cambia|entra|prende|usa|quiero|ponme)(?:te|me)? (?:a |al |en |el )*)?(?:modo |modo de |estilo )(gaming|gamer|juegos?|jugar|programar|programacion|programador|infraestructura|servidores|seguridad|maxima seguridad|seguro|normal|dia a dia|diario|trabajo)$|^(?:sal|salir|quita|apaga|desactiva)(?: del?| el)? modo (?:gaming|gamer|juegos?|programar|infraestructura|seguridad)$|^(?:vamos a|quiero) jugar$")
def _(m, f):
    if "jugar" in m[0] and not m[1]: return [("estilo", {"cual": "gaming"})]
    g = m[1] or "normal"; return [("estilo", {"cual": "gaming" if g[:2] in ("ga", "ju") else "programar" if g.startswith("prog") else "infraestructura" if g[:3] in ("inf", "ser") else "seguridad" if g.startswith(("seg", "max")) else "dia"})]

# --- manos ---
@regla(r"^(?:toca|tocale|haz clic|haz click|dale clic|clic|click|dale|presiona|oprime|pulsa|selecciona|elige|marca)(?: a| en| al)? (?:el boton |la opcion |la pestaña |el enlace |la casilla )?(?:de |que dice )?(?:el |la |los |las )?(.+)$")
def _(m, f): return [("tocar", {"que": original(f, m[1])})]
@regla(r"^(?:escribe|digita|teclea) (.+?) (?:en|donde dice) (?:la caja |el campo |el cuadro )?(?:de )?(?:la |el )?(.+)$")
def _(m, f): return [("escribir", {"texto": original(f, m[1]), "donde": original(f, m[2])})]
@regla(r"^(?:escribe|digita|teclea) (.+)$")
def _(m, f): return [("escribir", {"texto": original(f, m[1])})]

# --- buscar ---
@regla(r"^(?:busca|buscame|buscar|encuentra|encuentrame|googlea)\b (.+)$")
def _(m, f):
    t = m[1]
    x = re.match(r"^en (.+?) (.+)$", t)
    for s in sorted(SITIOS, key=len, reverse=True):
        a = re.match(rf"^en {s} (?:a |el |la )?(.+)$", t); b = re.match(rf"^(.+) en {s}$", t)
        if a or b:
            return [("buscar", {"que": original(f, (a or b)[1]), "sitio": SITIOS[s]})]
    if re.match(r"^(?:el |la |los |las |mi |mis )?(?:archivo|carpeta|documento|foto)s?\b", t):
        return [("buscar", {"que": original(f, re.sub(r"^(?:el |la |los |las |mi |mis )?(?:archivo|carpeta|documento|foto)s?(?: de| que se llama| llamado)?\s*", "", t) or t), "sitio": "archivos"})]
    return [("buscar", {"que": original(f, t), "sitio": "google"})]
@regla(r"^(?:pon|ponme|reproduce|reproduceme|quiero (?:oir|escuchar|ver)|toca) (?:la cancion |el video |musica |algo |una cancion )?(?:de )?(.+?)(?: en (youtube|spotify))?$")
def _(m, f): return [("poner", {"que": original(f, m[1]), "sitio": m[2] or "youtube"})]
@regla(r"^(?:anota|apunta|toma nota)(?: que| de que)? (.+)$")
def _(m, f): return [("nota", {"texto": original(f, m[1])})]
@regla(r"^" + ABRIR + r" (?:la app (?:de )?|el programa |el juego |la aplicacion (?:de )?|la |el |los |las |mi )?(.+)$")
def _(m, f): return [("abrir", {"app": m[1]})]
@regla(r"^(?:ayuda|que puedes hacer|que sabes hacer|para que sirves)$")
def _(m, f): return [("ayuda", {})]


# El oido a veces cambia el final del verbo («cierrad», «recuerdan»): se busca el mas parecido.
# El nombre de la aplicacion a secas: por voz la primera palabra se pierde a veces («la calculadora»).
@regla(r"^(?:musica|(?:con|un poco de|algo de) musica)$")
def _(m, f): return entiende("pon musica")
@regla(r"^(?:de |a )?(?:(?:la|el|los|mis?) )?(calculadora|chrome|whatsapp|spotify|steam|archivos|ajustes|tienda|camara|terminal|visual studio code|vs code|youtube|netflix|frecuencia)$")
def _(m, f): return entiende("abre " + m[1])

VERBOS = ["divide", "reparte", "acomoda", "vacia", "achica", "encoge", "añade", "agrega", "fija", "ancla", "abre", "abreme", "cierra", "cierrame", "sube", "subele", "baja", "bajale", "pon", "ponme", "busca", "buscame", "instala", "instalame", "desinstala", "prende", "apaga", "enciende", "activa", "desactiva", "bloquea", "toma", "recuerdame", "avisame", "reproduce", "pausa", "analiza", "escanea", "anota", "apunta", "quita", "muestrame", "maximiza", "minimiza", "silencia", "reinicia", "suspende", "actualiza", "vacia", "cambia", "siguiente", "anterior", "modo", "brillo", "volumen"]
OIDO = [(r"^pone(me)?\b", r"pon\1"), (r"^abri\b", "abre"), (r"^subi\b", "sube"), (r"^prende(me)\b", "prende"), (r"^que (?:lora|l ora|ora|oras?|hora) es$", "que hora es"), (r"\bwi fi\b", "wifi"), (r"\bblu ?tooth?\b|\bblutu\b", "bluetooth"), (r"\bpo[dt]ify\b|\bspoti ?fay\b|\bespotifai\b", "spotify"), (r"\byu ?tub\w*\b|\byou tube\b", "youtube"), (r"\bcrom[eo]?\b|\bgoogle chrome\b", "chrome")]


def una(p, frase):
    for de, a in OIDO:
        p = re.sub(de, a, p)
    r = _una(p, frase)
    if not r:
        w, _, resto = p.partition(" ")
        c = difflib.get_close_matches(w, VERBOS, 1, 0.75)
        if c and c[0] != w: r = _una(f"{c[0]} {resto}".strip(), frase)
    return r


def _una(p, frase):
    for r, f in REGLAS:
        m = r.search(p)
        if m:
            x = f(m, frase)
            if x: return x
    return []


VERBO = r"divide|reparte|acomoda|vacia|achica|encoge|toca|escribe|elige|presiona|añade|agrega|fija|abre|cierra|sube|baja|pon|busca|instala|prende|apaga|enciende|activa|desactiva|bloquea|toma|recuerdame|reproduce|pausa|analiza|anota|quita|muestra|maximiza|minimiza"
def entiende(frase):
    p = sin_llamada(frase)
    if not p: return []
    # «abre chrome y sube el volumen» son dos ordenes; «busca pan y queso» es una.
    partes = re.split(rf"\s+(?:y luego|y despues|luego|despues|y)\s+(?=(?:{VERBO})\w*\b)", p)
    r = []
    for x in partes:
        a = una(x.strip(), frase)
        if not a: return []
        r += a
    return r
