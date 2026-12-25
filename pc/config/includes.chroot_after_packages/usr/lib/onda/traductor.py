#!/usr/bin/python3 -I
"""Traduce dentro de la PC: el texto no sale a internet.

traductor.py traduce DE A        el texto entra por la entrada. DE puede ser «solo» (lo adivina)
traductor.py oye                 escucha una frase por el microfono y la escribe
traductor.py pantalla            marca una zona de la pantalla y lee su texto
traductor.py dice                lee en voz alta lo que entra (español)
"""
import json, os, re, subprocess, sys
sys.dont_write_bytecode = True; M = "/usr/share/onda/traductor"; YO = os.path.dirname(os.path.abspath(__file__))
class Mal(Exception): pass
ES = set("el la los las de que y en un una es por con no se para como pero su al lo más mas yo tú tu mi me te le si sí ya qué está este esta muy hola gracias cuando donde porque son del hay ser fue".split())
EN = set("the of and to in is that it for you was with on are this be have not at but by from they we your my can what will hello thanks when where because there been has i a an do does".split())
def adivina(t):
    p = re.findall(r"[^\W\d_]+", t.lower()); e = sum(x in ES for x in p) + 2 * bool(re.search("[ñáéíóú¿¡]", t.lower())); i = sum(x in EN for x in p)
    return "en" if i > e else "es"
def trozos(t):
    """Frase por frase y renglon por renglon: el modelo entiende mejor asi, y lo largo no se corta."""
    r = []
    for l in t.split("\n"):
        f = [x for x in re.split(r"(?<=[.!?…])[\"»”)]*\s+(?=[\"«“(¿¡A-ZÁÉÍÓÚÑ0-9])", l) if x.strip()]; g = []
        for x in f:
            while len(x) > 380: c = max(x.rfind(", ", 0, 380), x.rfind("; ", 0, 380)); c = c + 1 if c > 120 else (x.rfind(" ", 0, 380) if x.rfind(" ", 0, 380) > 0 else 380); g.append(x[:c]); x = x[c:].strip()
            g.append(x)
        r.append(g)
    return r
MOTORES = {}
def motor(de, a):
    """El modelo se carga una vez; los subtitulos lo usan sin parar."""
    if (de, a) in MOTORES: return MOTORES[de, a]
    d = f"{M}/{de}_{a}"
    if not re.fullmatch("[a-z]{2}", de) or not re.fullmatch("[a-z]{2}", a) or not os.path.exists(d + "/model.bin"): raise Mal("Ese idioma no está en esta PC")
    if "/usr/lib/onda/traductor" not in sys.path: sys.path.append("/usr/lib/onda/traductor")
    try: import ctranslate2, sentencepiece
    except ImportError: raise Mal("El traductor no está instalado") from None
    MOTORES[de, a] = sentencepiece.SentencePieceProcessor(d + "/palabras.model"), ctranslate2.Translator(d, device="cpu", inter_threads=1, intra_threads=max(1, min(4, (os.cpu_count() or 2) // 2))); return MOTORES[de, a]
def traduce(de, a, t):
    if de == "solo": de = adivina(t); a = "es" if de == "en" else "en"
    if not t.strip(): return {"de": de, "a": a, "t": ""}
    if de == a: return {"de": de, "a": a, "t": t}
    s, m = motor(de, a)
    l = trozos(t[:20000]); todo = [x for g in l for x in g]; q = [x for x in todo if re.search(r"[^\W\d_]", x)]
    h = iter(m.translate_batch([s.encode(x, out_type=str) for x in q], beam_size=4, replace_unknowns=True, max_batch_size=16, repetition_penalty=1.1)) if q else iter(())
    def uno(x):
        if not re.search(r"[^\W\d_]", x): return x      # numeros y signos pasan igual
        y = s.decode(next(h).hypotheses[0]).strip(); b, e = re.match(r"\s*([-•*–]\s+)?", x)[0], x.rstrip()[-1:]
        if e not in ".!?…" and y.endswith("."): y = y[:-1]
        return b + (y if not b else re.sub(r"^[-•*–]\s*", "", y))
    return {"de": de, "a": a, "t": "\n".join(" ".join(uno(x) for x in g) for g in l)}
def voz():
    sys.path.insert(0, f"{YO}/esparki"); import voz as v
    if not v.hay(): raise Mal("La voz de Esparki no está instalada en esta PC")
    return v
def oye():
    import signal, time
    v = voz(); fin = [False]; signal.signal(signal.SIGTERM, lambda *_: fin.__setitem__(0, True)); o = v.Oido(); o.calienta(); print(json.dumps({"listo": True}), flush=True); t0 = time.time()
    for m in o.frases(lambda: fin[0] or time.time() - t0 > 40, silencio=1.1, tope=20):
        t = o.texto(m)
        if t: return {"t": t}
    raise Mal("No te oí")
def pantalla():
    r = subprocess.run(["/usr/bin/python3", "-I", f"{YO}/portapapeles.py", "recoge", "callado"], capture_output=True, text=True, timeout=260)
    try: return json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError): return {}
def main(a):
    if len(a) == 3 and a[0] == "traduce": return traduce(a[1], a[2], sys.stdin.read(200000))
    if a == ["oye"]: return oye()
    if a == ["pantalla"]: return pantalla()
    if a == ["dice"]: voz().Boca().dice(sys.stdin.read(4000)); return {"si": True}
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False), flush=True)
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
