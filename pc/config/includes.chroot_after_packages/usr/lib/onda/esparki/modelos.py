"""Modelos de IA para lo que no es una orden conocida. La persona elige proveedor y pone su propia clave.

Las claves viven en la billetera de KDE, nunca en un archivo. Lo que responde el modelo se trata como texto
desconfiable: solo sirve si pide acciones de la lista de hace.FORMA, y las delicadas igual preguntan.
"""
import json, urllib.error, urllib.request
from hace import FORMA, NoPude
from recado import I64, Fallo, pide

LUGARES = {
    "claude": {"nombre": "Claude", "base": "https://api.anthropic.com/v1", "claves": "https://platform.claude.com/settings/keys"},
    "openai": {"nombre": "ChatGPT", "base": "https://api.openai.com/v1", "claves": "https://platform.openai.com/api-keys"},
    "gemini": {"nombre": "Gemini", "base": "https://generativelanguage.googleapis.com/v1beta/openai", "claves": "https://aistudio.google.com/apikey"},
    "groq": {"nombre": "Groq", "base": "https://api.groq.com/openai/v1", "claves": "https://console.groq.com/keys"},
    "openrouter": {"nombre": "OpenRouter", "base": "https://openrouter.ai/api/v1", "claves": "https://openrouter.ai/keys"},
    "ollama": {"nombre": "En tu PC (Ollama)", "base": "http://127.0.0.1:11434/v1", "claves": ""},
}
CARPETA = "Esparki"
GUIA = """Eres Esparki, el asistente de voz de Onda, un sistema operativo de escritorio. Hablas español cercano y breve: una a tres frases, sin listas ni formato, porque se leen en voz alta.
Responde SIEMPRE con un solo objeto JSON: {"decir": "lo que dices", "acciones": [{"accion": "nombre", ...datos}]}. "acciones" va vacía si solo hay que conversar o explicar.
Acciones posibles y sus datos (los que terminan en ? son opcionales):
%s
Valores: interruptor.que = wifi, bluetooth, avion, luz nocturna, no molestar, vidrio, luces del teclado; modo.cual = power-saver, balanced, performance; medios.que = Play, Pause, Next, Previous, cual; dato.que = hora, fecha, bateria, espacio, temperatura, estado; buscar.sitio = google, imagenes, youtube, maps, wikipedia, archivos, tienda; carpeta.cual = descargas, documentos, imagenes, videos, musica, escritorio, papelera; energia.que = bloquear, suspender, apagar, reiniciar, salir; ventana.que = cerrar, minimizar, maximizar, escritorio, todas, izquierda, derecha; fondo.cual = atardecer, aurora, lago. En volumen y brillo usa solo uno: "a" (0 a 100) o "mas" (sube o baja).
Para usar una página o app abierta: "tocar" pulsa un botón por el nombre que se ve, y "escribir" pone texto en una caja; van en orden, uno por paso. Nunca claves ni pagos.
Si piden algo que no está en la lista, dilo con honestidad y ofrece lo más cercano. No inventes que hiciste algo. No sabes noticias ni datos del día: para eso usa buscar.""" % "\n".join(f"- {k}: {', '.join(v) or 'sin datos'}" for k, v in FORMA.items())


# --- billetera ---
def _w(met, *a, espera=8): return pide("org.kde.kwalletd6", "/modules/kwalletd6", "org.kde.KWallet", met, *a, espera=espera)


def clave(lugar, nueva=None):
    """Lee la clave de un proveedor; con «nueva» la guarda, y con texto vacio la borra."""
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
        raise NoPude("Ollama no está andando en esta PC" if lugar == "ollama" else f"No pude llegar a {n}. Revisa el internet") from None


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


def piensa(lugar, modelo, charla):
    """charla: [{'role': 'user'|'assistant', 'content': texto}]. Devuelve (frase, [(que, datos)]) sin revisar."""
    k = clave(lugar)
    if not k and lugar != "ollama":
        raise NoPude(f"Falta tu clave de {LUGARES[lugar]['nombre']}. Ponla en mi app")
    if lugar == "claude":
        r = _pide(lugar, "/messages", k, {"model": modelo, "max_tokens": 1500, "system": GUIA, "messages": charla})
        t = "".join(x.get("text", "") for x in r.get("content", []) if x.get("type") == "text")
    else:
        r = _pide(lugar, "/chat/completions", k, {"model": modelo, "messages": [{"role": "system", "content": GUIA}, *charla]})
        t = ((r.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
    if not t.strip():
        raise NoPude("El modelo no contestó nada. Prueba otra vez")
    d = saca_json(t)
    ac = [(a["accion"], a) for a in d.get("acciones") or [] if isinstance(a, dict) and isinstance(a.get("accion"), str)]
    return str(d.get("decir") or "")[:1200], ac[:6]
