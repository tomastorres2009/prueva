"""Modelos de IA para lo que no es una orden conocida. La persona elige proveedor y pone su propia clave.

Las claves viven en la billetera de KDE, nunca en un archivo. Lo que responde el modelo se trata como texto
desconfiable: solo sirve si pide acciones de la lista de hace.FORMA, y las delicadas igual preguntan.
"""
import datetime, json, os, re, sys, urllib.error, urllib.request
from hace import FORMA, NoPude, esquema
from recado import I64, Fallo, pide

LUGARES = {
    "frecuencia": {"nombre": "Frecuencia", "base": "", "claves": ""},
    "claude": {"nombre": "Claude", "base": "https://api.anthropic.com/v1", "claves": "https://platform.claude.com/settings/keys"},
    "openai": {"nombre": "ChatGPT", "base": "https://api.openai.com/v1", "claves": "https://platform.openai.com/api-keys"},
    "gemini": {"nombre": "Gemini", "base": "https://generativelanguage.googleapis.com/v1beta/openai", "claves": "https://aistudio.google.com/apikey"},
    "groq": {"nombre": "Groq", "base": "https://api.groq.com/openai/v1", "claves": "https://console.groq.com/keys"},
    "openrouter": {"nombre": "OpenRouter", "base": "https://openrouter.ai/api/v1", "claves": "https://openrouter.ai/keys"},
    "ollama": {"nombre": "En tu PC", "base": "http://127.0.0.1:11434/v1", "claves": ""},
}
CARPETA = "Esparki"
GUIA = """Eres Esparki, el asistente de voz de Onda, un sistema operativo de escritorio. Hablas español cercano y breve: una a tres frases, sin listas ni formato, porque se leen en voz alta.
Responde SIEMPRE con un solo objeto JSON: {"decir": "lo que dices", "acciones": [{"accion": "nombre", ...datos}]}. "acciones" va vacía si solo hay que conversar o explicar.
Acciones posibles y sus datos (los que terminan en ? son opcionales):
%s
Valores: interruptor.que = wifi, bluetooth, avion, luz nocturna, no molestar, vidrio, luces del teclado; modo.cual = power-saver, balanced, performance; medios.que = Play, Pause, Next, Previous, cual; dato.que = hora, fecha, bateria, espacio, temperatura, estado; buscar.sitio = google, imagenes, youtube, maps, wikipedia, archivos, tienda; carpeta.cual = descargas, documentos, imagenes, videos, musica, escritorio, papelera; energia.que = bloquear, suspender, apagar, reiniciar, salir; ventana.que = cerrar, minimizar, maximizar, escritorio, todas, izquierda, derecha; fondo.cual = atardecer, aurora, lago. En volumen y brillo usa solo uno: "a" (0 a 100) o "mas" (sube o baja).
Para usar una página o app abierta: "tocar" pulsa un botón por el nombre que se ve, y "escribir" pone texto en una caja; van en orden, uno por paso. Nunca claves ni pagos.
Si piden algo que no está en la lista, dilo con honestidad y ofrece lo más cercano. No inventes que hiciste algo. No sabes noticias ni datos del día: para eso usa buscar.""" % "\n".join(f"- {k}: {', '.join(v) or 'sin datos'}" for k, v in FORMA.items())


# Los modelos que caben en una PC se pierden con la guia larga y dicen que hacen las cosas sin hacerlas. Para ellos va una corta,
# con ejemplos de verdad, y la accion se escribe antes que la frase: asi primero deciden y despues hablan.
PROPIA = """Eres Esparki, el asistente de una computadora con Onda. Contestas en español, cercano y breve, de una a tres frases.
Escribes un objeto JSON con "acciones" y "decir". Si la persona quiere que la PC haga algo, pon la acción que lo hace. Si solo pregunta o conversa, "acciones" va vacía y contestas en "decir".
Lo que puedes hacer:
abrir o cerrar una app (app) · instalar (app) · volumen y brillo (a: de 0 a 100, o mas: cuánto sube o baja, como 15 o -15)
interruptor (que: wifi, bluetooth, avion, luz nocturna, no molestar; si: true prende, false apaga)
poner música o un video para oírlo ya (que, sitio) · medios (Play, Pause, Next, Previous) · buscar en internet o en los archivos (que, sitio)
carpeta (cual) · nota: apuntar algo (texto) · recuerda: avisar dentro de unos minutos (que, min) · temporizador (min) · alarma (h, m) · agendar en el calendario (que, dia, hora)
luego: apagar, suspender o reiniciar dentro de un rato (que, min) · energia: hacerlo ya (que) · dato: hora, fecha, bateria, espacio · clima (cuando)
captura (que: pantalla, ventana, elegir) · grabapantalla (que: empieza, para, pausa) · grabar la voz · fondo (cual) · modo de energía (cual) · ajustes (pagina) · limpia: liberar espacio · traduce (texto, a)
No inventes que hiciste algo si no pusiste la acción. No sabes noticias ni precios de hoy: para eso usa buscar."""
EJEMPLOS = [
    ("súbele un poquito al volumen", [{"accion": "volumen", "mas": 10}], "Listo, un poco más alto."),
    ("¿cuántos huesos tiene el cuerpo humano?", [], "Un adulto tiene 206 huesos. Un bebé nace con más, porque varios se unen al crecer."),
    ("quiero ver fotos de mi carpeta", [{"accion": "carpeta", "cual": "fotos"}], "Aquí están tus fotos."),
    ("ponme reguetón", [{"accion": "poner", "que": "reguetón", "sitio": "youtube"}], "Va reguetón."),
    ("avísame en diez minutos que saque el arroz", [{"accion": "recuerda", "que": "sacar el arroz", "min": 10}], "Te aviso en diez minutos."),
    ("anótame que le debo cinco mil a Juan", [{"accion": "nota", "texto": "Le debo cinco mil a Juan"}], "Anotado."),
    ("apaga el wifi y abre los documentos", [{"accion": "interruptor", "que": "wifi", "si": False}, {"accion": "carpeta", "cual": "documentos"}], "Apagué el wifi y abrí tus documentos."),
    ("estoy cansado hoy", [], "Descansa un rato. Si quieres, te pongo algo suave o bajo el brillo."),
    ("que se suspenda en media hora", [{"accion": "luego", "que": "suspende", "min": 30}], "Se suspende en media hora."),
    ("muéstrame en el mapa la terminal de buses", [{"accion": "buscar", "que": "terminal de buses", "sitio": "maps"}], "Te la muestro en el mapa."),
    ("la pantalla está muy oscura", [{"accion": "brillo", "mas": 25}], "Le subí el brillo."),
    ("me voy a concentrar, silencia los avisos", [{"accion": "interruptor", "que": "no molestar", "si": True}], "Sin avisos. A darle."),
]


def propio(modelo, charla):
    """Lo que se le manda a un modelo de esta misma PC."""
    d = "lunes martes miércoles jueves viernes sábado domingo".split(); h = datetime.datetime.now(); v = [{"role": "system", "content": PROPIA}]
    for t, a, dice in EJEMPLOS: v += [{"role": "user", "content": t}, {"role": "assistant", "content": json.dumps({"acciones": a, "decir": dice}, ensure_ascii=False)}]
    # La hora va al final: lo de antes no cambia nunca, y el motor no lo vuelve a leer en cada pregunta
    v += [{"role": "system", "content": f"Hoy es {d[h.weekday()]} {h:%Y-%m-%d} y son las {h:%H:%M}."}, *charla[-8:]]
    return {"model": modelo, "messages": v, "response_format": {"type": "json_schema", "json_schema": {"name": "esparki", "strict": True, "schema": esquema()}}, "reasoning_effort": "none", "temperature": 0.2, "max_tokens": 600}


# --- billetera ---
def _w(met, *a, espera=8): return pide("org.kde.kwalletd6", "/modules/kwalletd6", "org.kde.KWallet", met, *a, espera=espera)


def clave(lugar, nueva=None):
    """Lee la clave de un proveedor; con «nueva» la guarda, y con texto vacio la borra."""
    if lugar == "ollama": return ""   # corre en esta PC: no hay clave que pedir
    try:
        h = _w("open", _w("networkWallet"), I64(0), "Esparki", espera=120)
        if h < 0: return ""
        if nueva is None: return _w("readPassword", h, CARPETA, lugar, "Esparki")
        if nueva == "": _w("removeEntry", h, CARPETA, lugar, "Esparki"); return ""
        if _w("writePassword", h, CARPETA, lugar, nueva, "Esparki") != 0: raise NoPude("No pude guardar la clave en la billetera")
        return nueva
    except Fallo:
        if nueva: raise NoPude("La billetera de claves no respondió") from None
        return ""


def _pide(lugar, ruta, k, cuerpo=None, espera=40):
    c = {"content-type": "application/json", "user-agent": "Esparki/0.7"}
    if lugar == "claude": c |= {"x-api-key": k, "anthropic-version": "2023-06-01"}
    elif k: c["authorization"] = "Bearer " + k
    p = urllib.request.Request(LUGARES[lugar]["base"] + ruta, headers=c, data=json.dumps(cuerpo).encode() if cuerpo else None)
    n = LUGARES[lugar]["nombre"]
    try:
        with urllib.request.urlopen(p, timeout=espera) as r:
            return json.loads(r.read(4_000_000))
    except urllib.error.HTTPError as e:
        print("modelo:", lugar, e.code, flush=True)
        raise NoPude({401: f"La clave de {n} no sirve. Revísala en mi app", 403: f"{n} no dejó usar esa clave", 402: f"Se acabó el saldo en {n}", 404: "Ese modelo ya no existe. Elige otro en mi app", 429: f"{n} pide esperar un momento o ya no hay cupo"}.get(e.code, f"{n} tuvo un problema. Prueba otra vez")) from None
    except (OSError, ValueError):
        raise NoPude("El modelo de tu PC no contesta. Míralo en la Biblioteca de IA" if lugar == "ollama" else f"No pude llegar a {n}. Revisa el internet") from None


def lista(lugar, k=None):
    """Modelos que esa clave puede usar, preguntados al proveedor para no quedarse con nombres viejos."""
    k = clave(lugar) if k is None else k
    d = _pide(lugar, "/models" + ("?limit=100" if lugar == "claude" else ""), k, espera=15).get("data", [])
    no = ("embed", "whisper", "tts", "image", "audio", "realtime", "moderation", "dall-e", "sora", "transcribe", "guard", "veo", "imagen", "aqa", "davinci", "babbage")
    return [m["id"].removeprefix("models/") for m in d if isinstance(m.get("id"), str) and not any(x in m["id"].lower() for x in no)][:200]


def saca_json(t):
    """El primer objeto JSON del texto, aunque venga rodeado de otras cosas."""
    for i in (i for i, c in enumerate(t) if c == "{"):
        try:
            d, _ = json.JSONDecoder().raw_decode(t[i:])
        except ValueError:
            continue
        if isinstance(d, dict) and ("decir" in d or "acciones" in d):
            return d
    return {"decir": t.strip(), "acciones": []}


# --- Frecuencia: el Esparki de la cuenta. No hay clave ni ajuste: con la sesion abierta esta, y al cerrarla deja de estar.
EN_LA_PC = """Ahora no estás dentro de la app Frecuencia: estás en la computadora de la persona, que usa Onda, y te oyen en voz alta. Contesta en español cercano, de una a tres frases, sin listas, sin enlaces ni formato.
La persona entró con su cuenta de Frecuencia%s. Las acciones de la lista son de la PC y sí puedes pedirlas, con la etiqueta <accion> al final y los argumentos tal como se llaman ahí (los que terminan en ? son opcionales).
Valores: interruptor.que = wifi, bluetooth, avion, luz nocturna, no molestar; modo.cual = power-saver, balanced, performance; buscar.sitio = google, imagenes, youtube, maps, wikipedia, archivos; carpeta.cual = descargas, documentos, imagenes, videos, musica; energia.que = bloquear, suspender, apagar, reiniciar; volumen y brillo: a (0 a 100) o mas (sube o baja).
No digas que hiciste algo si no pusiste la acción."""
def _cuenta():
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import conector, cuenta; return conector, cuenta
def con_frecuencia():
    """Si entro con su cuenta en Ajustes. Mira la ficha, no el llavero: esto se pregunta a cada rato y el llavero cerrado abriria una ventana."""
    try:
        with open(os.path.expanduser("~/.config/onda-cuenta.json")) as f: return bool((json.load(f).get("perfil") or {}).get("usuario"))
    except (OSError, ValueError, AttributeError): return False
def de_frecuencia(charla):
    import fcntl
    con, q = _cuenta(); d = q.lee(); n = re.sub(r"[^\w .'-]", "", str((d.get("perfil") or {}).get("nombre") or ""))[:40]
    with open((os.environ.get("XDG_RUNTIME_DIR") or "/tmp") + "/onda-cuenta.turno", "w") as turno:      # el pase se renueva una sola vez: dos a la vez cerrarian la sesion
        fcntl.flock(turno, fcntl.LOCK_EX); c = con.Conector(q.sesion())
        try:
            if not c.s.get("acceso"): raise con.Cerrada("Tu sesión de Frecuencia se cerró. Entra otra vez en Ajustes")
            c._fresca()
        except con.Cerrada as e: d.pop("perfil", None); q.deja(d); raise NoPude(str(e)) from None
        except con.Falla as e: raise NoPude(str(e)) from None
        finally:
            if c.cambio: q.pon_sesion(c.s)
    limpia = []
    for m in charla[-10:]:
        t = m["content"]
        if m["role"] == "assistant":
            try: x = json.loads(t); t = x.get("decir") or "Hecho"
            except ValueError: pass
        limpia.append({"role": m["role"], "content": t[:1500]})
    try: r = c.esparki({"mensajes": limpia, "pregunta": limpia[-1]["content"], "modo": "soporte", "contexto": EN_LA_PC % (f" y se llama {n}" if n else ""), "acciones": [{"nombre": k, "argumentos": list(v)} for k, v in FORMA.items()]})
    except con.NoConectada: raise NoPude("Esta Onda no se conecta con Frecuencia") from None
    except con.Falla as e: raise NoPude(str(e)) from None
    except ImportError: raise NoPude("A esta PC le falta una pieza para hablar con Frecuencia") from None
    t = str(r.get("respuesta") or ""); ac = []
    for m in re.finditer(r"<accion>\s*(\{.*?\})\s*</accion>", t, re.S):
        try: a = json.loads(m[1])
        except ValueError: continue
        k = a.get("nombre") or a.get("accion"); v = a.get("argumentos") if isinstance(a.get("argumentos"), dict) else {}
        if isinstance(k, str): ac.append((k, {**v, "accion": k}))
    t = re.sub(r"<accion>.*?(</accion>|$)", "", t, flags=re.S); t = re.sub(r"[*_`#]+|\[([^\]]*)\]\([^)]*\)", r"\1", t); return " ".join(t.split())[:1200], ac[:4]


def piensa(lugar, modelo, charla):
    """charla: [{'role': 'user'|'assistant', 'content': texto}]. Devuelve (frase, [(que, datos)]) sin revisar."""
    if lugar == "frecuencia": return de_frecuencia(charla)
    k = clave(lugar)
    if not k and lugar != "ollama":
        raise NoPude(f"Falta tu clave de {LUGARES[lugar]['nombre']}. Ponla en mi app")
    if lugar == "claude":
        r = _pide(lugar, "/messages", k, {"model": modelo, "max_tokens": 1500, "system": GUIA, "messages": charla})
        t = "".join(x.get("text", "") for x in r.get("content", []) if x.get("type") == "text")
    else:
        r = _pide(lugar, "/chat/completions", k, propio(modelo, charla), espera=180) if lugar == "ollama" else _pide(lugar, "/chat/completions", k, {"model": modelo, "messages": [{"role": "system", "content": GUIA}, *charla]})
        t = ((r.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
    if not t.strip():
        raise NoPude("El modelo no contestó nada. Prueba otra vez")
    d = saca_json(t)
    ac = [(a["accion"], a) for a in d.get("acciones") or [] if isinstance(a, dict) and isinstance(a.get("accion"), str)]
    return str(d.get("decir") or "")[:1200], ac[:6]
