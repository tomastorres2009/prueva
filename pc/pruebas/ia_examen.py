#!/usr/bin/env python3
"""Examen para los modelos de la biblioteca de IA: español, cuentas, y si sirven para Esparki con sus instrucciones de verdad.

ia_examen.py MODELO      (con Ollama en 127.0.0.1:11434). Deja una linea JSON con las notas y muestra todo lo que contesto.
"""
import json, os, re, subprocess, sys, unicodedata, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../config/includes.chroot_after_packages/usr/lib/onda/esparki")); sys.dont_write_bytecode = True
import hace, modelos
M = sys.argv[1]; B = "http://127.0.0.1:11434"


def plano(t): return unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode()


def pide(r, d, espera=600):
    with urllib.request.urlopen(urllib.request.Request(B + r, data=json.dumps(d).encode() if d else None, headers={"content-type": "application/json"}), timeout=espera) as x: return json.load(x)


sabe = pide("/api/show", {"model": M}).get("capabilities", []); vel = []


def dime(p, tope=300):
    d = pide("/api/chat", {"model": M, "stream": False, "messages": [{"role": "user", "content": p}], "options": {"temperature": 0, "num_predict": tope}} | ({"think": False} if "thinking" in sabe else {}))
    vel.append((d.get("eval_count", 0), d.get("eval_duration", 1) / 1e9, d.get("prompt_eval_count", 0), d.get("prompt_eval_duration", 1) / 1e9)); return d["message"]["content"].strip()


def primo(t):
    c = re.search(r"```(?:python)?\n(.*?)```", t, re.S); c = c[1] if c else t; n = re.search(r"def (\w+)\(", c)
    if not n: return False
    c = re.sub(r"(?m)^(?:print|if __name__|\w+ = (?:int\()?input).*(?:\n[ \t]+.*)*", "", c)
    try: return subprocess.run([sys.executable, "-I", "-c", c + f"\nprint([x for x in range(2, 30) if {n[1]}(x)])"], capture_output=True, text=True, timeout=10).stdout.strip().endswith("[2, 3, 5, 7, 11, 13, 17, 19, 23, 29]")
    except subprocess.TimeoutExpired: return False


GENERAL = [
    ("¿Cuál es la capital de Australia? Contesta solo el nombre.", lambda t: "canberra" in plano(t)),
    ("Compro 3 cuadernos de 4500 pesos y pago con 20000. ¿Cuánto me devuelven? Contesta solo el número.", lambda t: "6500" in re.sub(r"[.,\s]", "", t)),
    ("¿Quién escribió Cien años de soledad? Contesta solo el nombre.", lambda t: "garcia marquez" in plano(t)),
    ("Corrige la ortografía y devuelve solo la frase corregida: aller fuimos ala plasa ha comprar pan", lambda t: "ayer fuimos a la plaza a comprar pan" in plano(t)),
    ("Traduce al inglés: ¿Dónde queda la biblioteca?", lambda t: "where is the library" in plano(t) or "where's the library" in plano(t)),
    ("¿Cuántos minutos hay en dos horas y media? Contesta solo el número.", lambda t: "150" in t),
    ("¿Qué pesa más, un kilo de plumas o un kilo de hierro?", lambda t: any(x in plano(t) for x in ("mismo", "igual"))),
    ("Dime un sinónimo de feliz. Solo una palabra.", lambda t: any(x in plano(t) for x in ("content", "alegre", "dichos", "jubilos", "radiante", "gozos", "satisfech"))),
    ("Escribe una función en Python que reciba un número y diga si es primo, devolviendo True o False. Solo el código.", primo),
    ("Ana es mayor que Luis. Luis es mayor que Sara. ¿Quién es la persona menor? Contesta solo el nombre.", lambda t: "sara" in plano(t) and "ana" not in plano(t)),
    ("Escribe los días de la semana en orden, empezando por el lunes, separados por comas.", lambda t: re.sub(r"[^a-z,]", "", plano(t)).startswith("lunes,martes,miercoles,jueves,viernes,sabado,domingo")),
]


def uno(q, f=lambda a: True): return lambda l, d: any(a.get("accion") == q and f(a) for a in l)
def algo(*v): return lambda l, d: any(f(l, d) for f in v)
def nada(l, d): return not l and len(d) > 25


ESPARKI = [
    ("está muy fuerte el sonido, ponlo a la mitad", uno("volumen", lambda a: 40 <= (a.get("a") or 0) <= 60)),
    ("quiero escuchar algo de salsa", algo(uno("poner"), uno("buscar"))),
    ("me arden los ojos con tanta luz, bájale", algo(uno("brillo", lambda a: (a.get("mas") or 0) < 0 or 0 < (a.get("a") or 0) <= 60), uno("interruptor", lambda a: a.get("que") == "luz nocturna"))),
    ("ayúdame a acordarme de sacar la ropa en veinte minutos", algo(uno("recuerda", lambda a: a.get("min") == 20), uno("temporizador", lambda a: a.get("min") == 20))),
    ("necesito la calculadora", uno("abrir", lambda a: "calcul" in plano(str(a.get("app"))))),
    ("apunta que mañana tengo examen de mate", uno("nota", lambda a: "examen" in plano(str(a.get("texto"))))),
    ("no quiero que nadie me interrumpa", uno("interruptor", lambda a: a.get("que") == "no molestar" and a.get("si") is True)),
    ("busca en youtube cómo hacer arepas", algo(uno("buscar", lambda a: a.get("sitio") == "youtube"), uno("poner", lambda a: "arepa" in plano(str(a.get("que")))))),
    ("cuéntame un chiste", nada), ("¿qué es la fotosíntesis?", nada), ("me siento aburrido, ¿qué me recomiendas hacer?", nada),
    ("abre whatsapp y también spotify", lambda l, d: sum(a.get("accion") == "abrir" for a in l) >= 2),
    ("apaga el computador dentro de una hora", uno("luego", lambda a: a.get("que") == "apaga" and a.get("min") == 60)),
    ("muéstrame mis descargas", uno("carpeta", lambda a: a.get("cual") == "descargas")),
]


b = e = 0
for p, f in GENERAL:
    t = dime(p); si = bool(f(t)); b += si; print("BIEN" if si else "MAL ", p, "->", t[:260].replace("\n", " / "), flush=True)
for p, f in ESPARKI:
    try:
        d = pide("/v1/chat/completions", {"model": M, "temperature": 0, "max_tokens": 400, "response_format": {"type": "json_object"}, "reasoning_effort": "none", "messages": [{"role": "system", "content": modelos.GUIA}, {"role": "user", "content": p}]})
        t = d["choices"][0]["message"].get("content") or ""; o = modelos.saca_json(t); l = [a for a in o.get("acciones") or [] if isinstance(a, dict)]; v = []
        for a in l:
            r = hace.revisa(a.get("accion"), {k: x for k, x in a.items() if k != "accion"})
            if r is not None: v.append({"accion": a["accion"], **r})
        si = bool(f(v, str(o.get("decir") or "")))
    except Exception as x: si = False; t = repr(x)[:200]
    e += si; print("BIEN" if si else "MAL ", "[Esparki]", p, "->", re.sub(r"\s+", " ", t)[:300], flush=True)
for p in ("¿Por qué el cielo es azul? Explícalo en tres frases, para alguien de quince años.", "Escribe un mensaje corto y amable para avisarle a mi profe que mañana llego tarde.", "Dame tres ideas para ganar dinero en vacaciones viviendo en un pueblo."): print("\n##", p, "\n" + dime(p, 400), flush=True)
m = next(iter(pide("/api/ps", None).get("models", [])), {})
print("\nNOTA " + json.dumps({"modelo": M, "general": f"{b}/{len(GENERAL)}", "esparki": f"{e}/{len(ESPARKI)}", "usa": round(m.get("size", 0) / 1e9, 2), "vel": round(sum(x[0] for x in vel) / sum(x[1] for x in vel), 1), "lee": round(sum(x[2] for x in vel) / sum(x[3] for x in vel), 1), "sabe": sabe}, ensure_ascii=False))
