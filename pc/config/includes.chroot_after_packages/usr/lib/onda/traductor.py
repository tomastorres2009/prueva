#!/usr/bin/python3 -I
"""Traduce dentro de la PC: el texto no sale a internet.

traductor.py traduce DE A        el texto entra por la entrada. DE puede ser «solo» (lo adivina)
traductor.py idiomas | baja ID    otros idiomas: frances, portugues, italiano y aleman, pasando por el ingles
traductor.py oye                 escucha una frase por el microfono y la escribe
traductor.py pantalla            marca una zona de la pantalla y lee su texto
traductor.py dice                lee en voz alta lo que entra (español)
"""
import json, os, re, subprocess, sys
sys.dont_write_bytecode = True; M = "/usr/share/onda/traductor"; YO = os.path.dirname(os.path.abspath(__file__))
class Mal(Exception): pass
ES = set("el la los las de que y en un una es por con no se para como pero su al lo más mas yo tú tu mi me te le si sí ya qué está este esta muy hola gracias cuando donde porque son del hay ser fue".split())
EN = set("the of and to in is that it for you was with on are this be have not at but by from they we your my can what will hello thanks when where because there been has i a an do does".split())
MIO = os.path.expanduser("~/.local/share/onda/traductor"); NOMBRES = {"es": "Español", "en": "Inglés", "fr": "Francés", "pt": "Portugués", "it": "Italiano", "de": "Alemán"}
MAS = {"en_fr": ("1_9", "3a65ed83364f4e7b06e30f9dd823db1934899ed3ce839e63f46dc7b09dc797b4"), "fr_en": ("1_9", "3b3052fee6bb1e8e8e632a26a723eb2a2c7710dfe73ba61ffd9b83e85d4f14c1"),
       "en_pt": ("1_9", "0c5350a2fa5b923de1346edc0d42e08e38bab2e33cede3a0b9a48eb4281ad8a9"), "pt_en": ("1_9", "ae76df6f650895c16f2b582065014fab496755ca846ecb19fae81d51f332a38e"),
       "en_it": ("1_0", "dde2180001a47904ecbbd688a41e35db8a040e4fd5b52e4f29b4bb499516ab32"), "it_en": ("1_0", "d2dd23b8b702f612b8127f07c7a0391f5f2a8b93344e6ddc9dd93c81824e85cb"),
       "en_de": ("1_3", "6cd847f0c06c9c66013e6b0932e07fd54a6d90894659c02bf6c5247b72fb25b1"), "de_en": ("1_3", "becc2b0011f8249fcb89be9ecb75ba0d876b1fab93c28ee6ff0420936897d637")}
def sitio(p): return next((d for d in (f"{M}/{p}", f"{MIO}/{p}") if os.path.exists(d + "/model.bin")), "")
def idiomas(): return {"l": [{"id": k, "dice": v, "esta": k in ("es", "en") or bool(sitio(f"en_{k}") and sitio(f"{k}_en"))} for k, v in NOMBRES.items()]}
def baja(i):
    import hashlib, shutil, tempfile, time, urllib.request, zipfile
    if f"en_{i}" not in MAS: raise Mal("Ese idioma no lo tengo")
    os.makedirs(MIO, exist_ok=True); u = 0
    for k, p in enumerate((f"en_{i}", f"{i}_en")):
        if sitio(p): continue
        with tempfile.TemporaryDirectory(dir=MIO) as t:
            h = hashlib.sha256(); va = 0
            try:
                with urllib.request.urlopen(urllib.request.Request(f"https://argos-net.com/v1/translate-{p}-{MAS[p][0]}.argosmodel", headers={"user-agent": "Onda"}), timeout=30) as r, open(t + "/m", "wb") as f:
                    n = int(r.headers.get("content-length") or 1e8)
                    while b := r.read(1 << 18):
                        f.write(b); h.update(b); va += len(b)
                        if time.time() - u > .4: u = time.time(); print(json.dumps({"va": (k + min(1, va / n)) / 2}), flush=True)
            except OSError: raise Mal("Se cortó el internet") from None
            if h.hexdigest() != MAS[p][1]: raise Mal("Lo que bajó no es lo que esperaba. No lo guardé")
            os.mkdir(t + "/x")
            with zipfile.ZipFile(t + "/m") as z:
                for x in z.namelist():
                    q = {"sentencepiece.model": "palabras.model", "model/model.bin": "model.bin", "model/config.json": "config.json", "model/shared_vocabulary.json": "shared_vocabulary.json", "model/shared_vocabulary.txt": "shared_vocabulary.txt", "README.md": "README.md"}.get(x.split("/", 1)[-1])
                    if q:
                        with z.open(x) as a, open(f"{t}/x/{q}", "wb") as b: shutil.copyfileobj(a, b)
            os.rename(t + "/x", f"{MIO}/{p}")
    return idiomas()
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
    d = sitio(f"{de}_{a}") if de in NOMBRES and a in NOMBRES else ""
    if not d: raise Mal("Ese idioma no está en esta PC")
    if "/usr/lib/onda/traductor" not in sys.path: sys.path.append("/usr/lib/onda/traductor")
    try: import ctranslate2, sentencepiece
    except ImportError: raise Mal("El traductor no está instalado") from None
    MOTORES[de, a] = sentencepiece.SentencePieceProcessor(d + "/palabras.model"), ctranslate2.Translator(d, device="cpu", inter_threads=1, intra_threads=max(1, min(4, (os.cpu_count() or 2) // 2))); return MOTORES[de, a]
def traduce(de, a, t):
    if de == "solo": de = adivina(t); a = ("es" if de == "en" else "en") if a in ("es", "en") else a
    if not t.strip(): return {"de": de, "a": a, "t": ""}
    if de == a: return {"de": de, "a": a, "t": t}
    if "en" not in (de, a): return {"de": de, "a": a, "t": traduce("en", a, traduce(de, "en", t)["t"])["t"]}
    s, m = motor(de, a)
    l = trozos(t[:20000]); todo = [x for g in l for x in g]; q = [x for x in todo if re.search(r"[^\W\d_]", x)]
    h = iter(m.translate_batch([s.encode(x, out_type=str) for x in q], beam_size=4, replace_unknowns=True, max_batch_size=16, repetition_penalty=1.1)) if q else iter(())
    def uno(x):
        if not re.search(r"[^\W\d_]", x): return x      # numeros y signos pasan igual
        y = "".join(next(h).hypotheses[0]).replace("\u2581", " ").strip(); b, e = re.match(r"\s*([-•*–]\s+)?", x)[0], x.rstrip()[-1:]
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
    if a == ["idiomas"]: return idiomas()
    if len(a) == 2 and a[0] == "baja": return baja(a[1])
    if a == ["oye"]: return oye()
    if a == ["pantalla"]: return pantalla()
    if a == ["dice"]: voz().Boca().dice(sys.stdin.read(4000)); return {"si": True}
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False), flush=True)
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
