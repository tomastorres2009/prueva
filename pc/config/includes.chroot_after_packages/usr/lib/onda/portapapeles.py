#!/usr/bin/python3 -I
"""Lo copiado, para volver a pegarlo (Windows + V), y el texto que se recoge de la pantalla (Windows + Mayús + T).

portapapeles.py llego                 lo llama wl-paste --watch cada vez que cambia
portapapeles.py lista                 JSON {guarda, l: [...]}, lo mas nuevo primero
portapapeles.py pon ID | borra ID | fija ID si|no | vacia | guarda si|no
portapapeles.py recoge [ARCHIVO]      marcas una zona y copia lo que dice

Lo copiado vive en memoria y se va al apagar, como en Windows. Solo lo fijado queda en el disco.
"""
import fcntl, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time
sys.dont_write_bytecode = True
RUN = os.environ.get("XDG_RUNTIME_DIR") or "/tmp"; D = f"{RUN}/onda-portapapeles"
FIJO = os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share"), "onda/portapapeles")
TOPE, TEXTO, IMAGEN = 60, 400_000, 12_000_000
for d in (D, FIJO): os.makedirs(d, mode=0o700, exist_ok=True)
class Mal(Exception): pass


def corre(*o, entra=None, espera=8):
    try: r = subprocess.run(o, input=entra, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=espera)
    except (OSError, subprocess.TimeoutExpired): return b"", 1
    return r.stdout, r.returncode
def lee(d):
    try:
        with open(f"{d}/lista.json", encoding="utf-8") as f: v = json.load(f)
        return v if isinstance(v, list) else []
    except (OSError, ValueError): return []
def escribe(d, v):
    f = f"{d}/lista.json"
    with open(f + ".n", "w", encoding="utf-8", opener=lambda p, m: os.open(p, m, 0o600)) as x: json.dump(v, x, ensure_ascii=False)
    os.replace(f + ".n", f)
def apagado(): return os.path.exists(f"{FIJO}/apagado")


class Todo:
    """La lista entera, con candado: dos copias seguidas no se pisan."""
    def __enter__(self):
        self.k = open(f"{D}/candado", "w"); fcntl.flock(self.k, fcntl.LOCK_EX); self.l = sorted([{**x, "fijo": True} for x in lee(FIJO)] + lee(D), key=lambda x: -x["en"]); return self
    def __exit__(self, mal, *_):
        if not mal:
            suelto = [x for x in self.l if not x.get("fijo")][:TOPE]; escribe(D, suelto); escribe(FIJO, [x for x in self.l if x.get("fijo")]); usa = {x["f"] for x in self.l if x.get("f") and (x.get("fijo") or x in suelto)}
            for d in (D, FIJO):
                for f in os.listdir(d):
                    if f.endswith(".png") and f"{d}/{f}" not in usa: os.unlink(f"{d}/{f}")
        self.k.close()
    def busca(self, i): return next((x for x in self.l if x["id"] == i), None) or falla("Eso ya no está")
def falla(t): raise Mal(t)


def clase(t):
    s = t.strip()
    if re.fullmatch(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})", s): return "color"
    if re.fullmatch(r"(?:https?://|www\.)\S+", s) or re.fullmatch(r"(?:[a-z0-9-]+\.)+(?:com|org|net|co|io|dev|app|es|gov|edu|info|me|tv)(?:/\S*)?", s, re.I): return "enlace"
    if "\n" in s and (re.search(r"[{};]\s*$", s, re.M) or re.search(r"^\s*(?:def|import|function|const|let|class|<\w+|#include|SELECT)\b", s, re.M)): return "codigo"
    return "texto"
def agrega(que, **mas):
    """Lo mismo copiado dos veces sube, no se repite."""
    if apagado(): return ""
    i = hashlib.sha256((mas.get("t") or mas.get("h") or "").encode()).hexdigest()[:16]
    with Todo() as x:
        ya = next((y for y in x.l if y["id"] == i), None)
        if ya: ya["en"] = time.time(); ya["que"] = "pantalla" if que == "pantalla" else ya["que"]; x.l.sort(key=lambda y: -y["en"])
        else: x.l.insert(0, {"id": i, "que": que, "en": time.time(), **{k: v for k, v in mas.items() if k != "h"}})
    return i


def queda(tipo, b):
    with open(f"{D}/ultimo.n", "wb", opener=lambda p, m: os.open(p, m, 0o600)) as f: f.write(tipo.encode() + b"\n" + b)
    os.replace(f"{D}/ultimo.n", f"{D}/ultimo")
def olvida():
    if os.path.exists(f"{D}/ultimo"): os.unlink(f"{D}/ultimo")
def llego():
    e = os.environ.get("CLIPBOARD_STATE", "data")
    if e == "nil" and os.path.exists(f"{D}/ultimo"):                              # se cerro la app de donde se copio: lo copiado no se pierde
        with open(f"{D}/ultimo", "rb") as f: tipo, _, b = f.read().partition(b"\n")
        return al_portapapeles(b, tipo.decode())
    if e != "data": return olvida()                                               # borrado a proposito, o una clave
    tipos = corre("wl-paste", "--list-types")[0].decode(errors="replace").split("\n")
    if any("passwordmanagerhint" in t.lower() for t in tipos): return olvida()    # los programas de claves avisan asi
    if "text/uri-list" in tipos:
        from urllib.parse import unquote, urlparse
        r = [unquote(urlparse(u).path) for u in corre("wl-paste", "-n", "-t", "text/uri-list")[0].decode(errors="replace").split() if u.startswith("file://")]
        if r: queda("text/uri-list", corre("wl-paste", "-n", "-t", "text/uri-list")[0]); agrega("archivos", t="\n".join(r)); return
    texto = next((t for t in ("text/plain;charset=utf-8", "UTF8_STRING", "text/plain") if t in tipos), None)
    if texto:
        t = corre("wl-paste", "-n", "-t", texto)[0]
        if t.strip() and len(t) <= TEXTO: queda("text/plain;charset=utf-8", t); t = t.decode(errors="replace"); agrega(clase(t), t=t)
    elif "image/png" in tipos:
        b = corre("wl-paste", "-t", "image/png")[0]
        if b[:8] == b"\x89PNG\r\n\x1a\n" and len(b) <= IMAGEN:
            queda("image/png", b)
            if apagado(): return
            h = hashlib.sha256(b).hexdigest(); f = f"{D}/{h[:16]}.png"
            with open(f, "wb", opener=lambda p, m: os.open(p, m, 0o600)) as x: x.write(b)
            agrega("imagen", h=h, f=f, an=int.from_bytes(b[16:20], "big"), al=int.from_bytes(b[20:24], "big"))


def al_portapapeles(b, tipo="text/plain;charset=utf-8"):
    # wl-copy se queda sirviendo lo copiado; sin esto, heredaria la salida y quien nos llamo esperaria para siempre
    if os.environ.get("WAYLAND_DISPLAY"): o = ["wl-copy", "-t", tipo]
    elif shutil.which("xclip"): o = ["xclip", "-selection", "clipboard", "-t", tipo.split(";")[0] if tipo != "text/plain;charset=utf-8" else "UTF8_STRING"]
    else: falla("Falta wl-clipboard")
    p = subprocess.Popen(o, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    try: p.stdin.write(b); p.stdin.close(); p.wait(3)
    except subprocess.TimeoutExpired: pass
    except OSError: falla("No pude copiarlo")
def isla(titulo, texto="", tipo="bien"):
    corre("gdbus", "call", "--session", "-d", "org.onda.Isla", "-o", "/org/onda/Isla", "-m", "org.onda.Isla.Alerta", json.dumps({"tipo": tipo, "titulo": titulo, "texto": texto}, ensure_ascii=False))
def pon(i):
    with Todo() as x: d = dict(x.busca(i))
    if d["que"] == "imagen":
        with open(d["f"], "rb") as f: al_portapapeles(f.read(), "image/png")
    elif d["que"] == "archivos":
        from urllib.parse import quote
        al_portapapeles("".join(f"file://{quote(r)}\r\n" for r in d["t"].split("\n")).encode(), "text/uri-list")
    else: al_portapapeles(d["t"].encode())
    if apagado(): return {"si": True}
    with Todo() as x: x.busca(i)["en"] = time.time()
    return {"si": True}
def fija(i, si):
    with Todo() as x:
        d = x.busca(i); d["fijo"] = si
        if d.get("f"): a = f"{FIJO if si else D}/{i}.png"; (d["f"] != a) and shutil.copyfile(d["f"], a); d["f"] = a; os.chmod(a, 0o600)
    return {"si": True}


# --- texto de la pantalla ---
def ordena(t):
    """Une los renglones cortados de un mismo parrafo y quita lo que el lector inventa en los bordes."""
    l = [re.sub(r"[ \t]+", " ", x).strip() for x in t.replace("\x0c", "").split("\n")]; l = [x for x in l if not x or re.search(r"[\wÀ-ÿ$€%]", x)]
    if l.count("") > 0.4 * len([x for x in l if x]): l = [x for x in l if x]      # renglones muy separados no son parrafos
    return re.sub(r"\n{3,}", "\n\n", "\n".join(l)).strip()
def lee_imagen(f):
    from PIL import Image, ImageOps, ImageStat
    im = Image.open(f).convert("RGB"); g = ImageOps.grayscale(im)
    if ImageStat.Stat(g).median[0] < 128: g = ImageOps.invert(g)                  # letra clara sobre fondo oscuro
    g = ImageOps.autocontrast(g, cutoff=1); k = 3 if g.height < 60 else 2 if max(g.size) < 2400 else 1
    if k > 1: g = g.resize((g.width * k, g.height * k), Image.LANCZOS)
    g = ImageOps.expand(g, 24, 255); a = tempfile.NamedTemporaryFile(dir=RUN, suffix=".png", delete=False).name
    try:
        g.save(a); hay = corre("tesseract", "--list-langs")[0].decode().split(); idioma = "+".join(x for x in ("spa", "eng") if x in hay) or "eng"
        mejor = ""
        for modo in (("6", "7") if im.height < 60 else ("3", "6")):               # si como pagina no sale nada, se lee como un solo bloque
            t = ordena(corre("tesseract", a, "-", "-l", idioma, "--psm", modo, "--dpi", "200", espera=40)[0].decode(errors="replace"))
            if len(t) > len(mejor): mejor = t
            if mejor: break
        return mejor
    finally: os.unlink(a)
def recorta():
    """La persona elige una zona con la captura de Onda, que contesta con la ruta del recorte (o nada, si se arrepintio)."""
    s, c = corre("gdbus", "call", "--session", "--timeout", "240", "-d", "org.onda.Isla", "-o", "/org/onda/Captura", "-m", "org.onda.Captura.Recorta", espera=250)
    if not c: m = re.search(r"\('(.*)',\)", s.decode(errors="replace")); return m[1] if m else ""
    f = tempfile.NamedTemporaryFile(dir=RUN, suffix=".png", delete=False).name; corre("spectacle", "-b", "-n", "-r", "-o", f, espera=180); return f     # sin la isla
def recoge(f=None, luego=""):
    """callado: lo pide otra app y no se abre nada. Con ruta y «texto» o «traduce»: viene de la captura de Onda, y el recorte se borra."""
    callado = f == "callado"; f = None if callado else f; mio = not f or luego in ("texto", "traduce"); f = f or recorta()
    if not f: return {"nada": True}
    try:
        if not os.path.exists(f) or not os.path.getsize(f): return {"nada": True}   # se arrepintio
        t = lee_imagen(f)
    finally:
        if mio and os.path.exists(f): os.unlink(f)
    if not t: isla("No vi texto ahí", "Marca una zona con letras", "cuidado"); return {"t": ""}
    if luego == "traduce": subprocess.Popen(["onda-traductor", t[:3000]], start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); return {"t": t}
    i = agrega("pantalla", t=t); al_portapapeles(t.encode()); isla("Texto copiado", t.split("\n")[0][:60])
    if mio and not callado: subprocess.Popen(["onda-portapapeles", "texto-" + i], start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return {"id": i, "t": t}


def main(a):
    if a == ["llego"]: sys.stdin.buffer.read(); return llego()
    if a == ["lista"]:
        with Todo() as x: return {"guarda": not apagado(), "l": [{**y, "t": y["t"][:4000]} if y.get("t") else y for y in x.l if not y.get("f") or os.path.exists(y["f"])]}
    if a == ["vacia"]:
        with Todo() as x: x.l = [y for y in x.l if y.get("fijo")]
        return {"si": True}
    if len(a) == 2 and a[0] == "guarda" and a[1] in ("si", "no"):
        if a[1] == "si": (apagado() and os.unlink(f"{FIJO}/apagado"))
        else: open(f"{FIJO}/apagado", "w").close(); main(["vacia"])
        return {"si": True}
    if len(a) == 2 and a[0] == "pon": return pon(a[1])
    if len(a) == 2 and a[0] == "borra":
        with Todo() as x: x.l.remove(x.busca(a[1]))
        return {"si": True}
    if len(a) == 3 and a[0] == "fija" and a[2] in ("si", "no"): return fija(a[1], a[2] == "si")
    if a and a[0] == "recoge" and len(a) < 4: return recoge(*a[1:])
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: r = main(sys.argv[1:]); r is None or print(json.dumps(r, ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
