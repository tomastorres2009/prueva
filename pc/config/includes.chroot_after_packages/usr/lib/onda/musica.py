#!/usr/bin/python3
"""La biblioteca de Musica. Todo sale de los archivos de la persona; nada se busca en internet.

musica.py lista                  JSON con lo que hay en la carpeta Musica
musica.py archivos RUTA...       lo mismo, para lo que se abre desde Archivos
musica.py ondas RUTA             JSON: 120 alturas de 0 a 1, para dibujar la onda
musica.py letra RUTA             JSON: la letra que venga al lado (.lrc) o dentro del archivo
musica.py gusta RUTA si|no
"""
import array, base64, hashlib, json, os, re, subprocess, sys
C = os.path.expanduser("~/.cache/onda/musica"); MIO = os.path.expanduser("~/.config/onda-musica.json")
TIPOS = (".mp3", ".m4a", ".flac", ".ogg", ".opus", ".wav", ".aac", ".wma", ".aiff")


def lee(r, d):
    try:
        with open(r, encoding="utf-8") as f: v = json.load(f)
        return v if type(v) is type(d) else d
    except (OSError, ValueError): return d
def guarda(r, v):
    os.makedirs(os.path.dirname(r), exist_ok=True)
    with open(r + ".n", "w", encoding="utf-8") as f: json.dump(v, f, ensure_ascii=False)
    os.replace(r + ".n", r)


def abre(r):
    import mutagen
    try: return mutagen.File(r)
    except Exception: return None      # un archivo roto no puede tumbar la lista entera


def dato(m, *claves):
    for k in claves:
        try: v = m.tags[k] if m is not None and m.tags is not None else None
        except (KeyError, ValueError, TypeError): v = None
        if v:
            v = getattr(v, "text", v); v = v[0] if isinstance(v, (list, tuple)) and v else v
            return str(v[0] if isinstance(v, tuple) else v).strip()
    return ""


def caratula(m, r):
    b = None
    try:
        if getattr(m, "pictures", None): b = m.pictures[0].data
        elif m is not None and m.tags is not None:
            t = m.tags
            if hasattr(t, "getall") and t.getall("APIC"): b = t.getall("APIC")[0].data
            elif "covr" in t: b = bytes(t["covr"][0])
            elif "metadata_block_picture" in t:
                from mutagen.flac import Picture
                b = Picture(base64.b64decode(t["metadata_block_picture"][0])).data
    except Exception: b = None
    if b:
        f = f"{C}/caratulas/{hashlib.sha1(b).hexdigest()[:20]}"
        if not os.path.exists(f):
            os.makedirs(os.path.dirname(f), exist_ok=True)
            with open(f + ".n", "wb") as x: x.write(b)
            os.replace(f + ".n", f)
        return f
    d = os.path.dirname(r)
    return next((f"{d}/{n}" for n in ("cover.jpg", "Cover.jpg", "folder.jpg", "Folder.jpg", "cover.png", "front.jpg", "caratula.jpg") if os.path.exists(f"{d}/{n}")), "")


def ficha(r):
    m = abre(r); n = os.path.splitext(os.path.basename(r))[0]; n = re.sub(r"^\d{1,3}[\s._-]+", "", n).replace("_", " ").strip() or n
    a = dato(m, "TPE1", "\xa9ART", "artist", "TPE2", "aART"); t = dato(m, "TIT2", "\xa9nam", "title")
    if not t and not a and " - " in n: a, t = (x.strip() for x in n.split(" - ", 1))    # «Artista - Titulo.mp3»
    p = re.match(r"\d+", dato(m, "TRCK", "trkn", "tracknumber"))
    return {"ruta": r, "titulo": t or n, "artista": a, "album": dato(m, "TALB", "\xa9alb", "album"), "pista": int(p[0]) if p else 0, "dura": round(getattr(getattr(m, "info", None), "length", 0) or 0), "foto": caratula(m, r)}


def fichas(rutas):
    vieja = lee(f"{C}/lista.json", {}); nueva = {}; v = []; fav = set(lee(MIO, {}).get("gusta", []))
    for r in rutas:
        try: s = os.stat(r)
        except OSError: continue
        k = f"{s.st_mtime_ns}:{s.st_size}"; x = vieja.get(r)
        if not x or x.get("k") != k or (x["f"]["foto"] and not os.path.exists(x["f"]["foto"])): x = {"k": k, "f": ficha(r)}
        nueva[r] = x; v.append({**x["f"], "gusta": r in fav, "llego": int(s.st_mtime)})
    return v, nueva


def carpeta():
    try: b = subprocess.run(["xdg-user-dir", "MUSIC"], capture_output=True, text=True, timeout=5).stdout.strip()
    except (OSError, subprocess.TimeoutExpired): b = ""
    # Sin carpeta propia, xdg contesta la carpeta personal: revisarla entera seria leer todo el disco.
    return b if b and os.path.realpath(b) != os.path.realpath(os.path.expanduser("~")) else os.path.expanduser("~/Música")


def lista():
    d = carpeta(); rutas = []
    for b, ds, fs in os.walk(d):
        ds[:] = sorted(x for x in ds if not x.startswith(".")); rutas += [f"{b}/{f}" for f in fs if f.lower().endswith(TIPOS) and not f.startswith(".")]
    v, nueva = fichas(rutas); guarda(f"{C}/lista.json", nueva); o = lambda x: x.lower()
    return {"carpeta": d, "temas": sorted(v, key=lambda x: (o(x["artista"]) or "\uffff", o(x["album"]), x["pista"], o(x["titulo"])))}


def ondas(r, n=120):
    s = os.stat(r); f = f"{C}/ondas/{hashlib.sha1(f'{r}:{s.st_mtime_ns}'.encode()).hexdigest()[:20]}.json"
    if v := lee(f, []): return v
    p = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", "file:" + r, "-ac", "1", "-ar", "2000", "-t", "7200", "-f", "s16le", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=120).stdout
    a = array.array("h", p[:len(p) // 2 * 2]); c = max(1, len(a) // n)
    v = [(sum(x * x for x in a[i * c:(i + 1) * c:3]) / max(1, len(a[i * c:(i + 1) * c:3]))) ** .5 for i in range(n)] if a else []
    t = max(v, default=0); v = [round((x / t) ** .8, 3) for x in v] if t else []
    if v: guarda(f, v)
    return v


def letra(r):
    b = os.path.splitext(r)[0]; t = ""
    for f in (b + ".lrc", b + ".LRC", b + ".txt"):
        try:
            with open(f, "rb") as x: c = x.read(200000)
        except OSError: continue
        try: t = c.decode("utf-8-sig")
        except UnicodeDecodeError: t = c.decode("cp1252", "replace")
        break
    if not t:
        m = abre(r)
        try:
            g = m.tags.getall("USLT") if m is not None and hasattr(m.tags, "getall") else []
            t = g[0].text if g else dato(m, "\xa9lyr", "lyrics", "unsyncedlyrics")
        except Exception: t = ""
    corre = re.search(r"^\[offset:\s*([+-]?\d+)\]", t, re.M); corre = int(corre[1]) / 1000 if corre else 0; l = []
    for x in t.splitlines():
        h = re.findall(r"\[(\d+):(\d+(?:[.:]\d+)?)\]", x)
        for a, s in h: l.append([max(0, int(a) * 60 + float(s.replace(":", ".")) - corre), re.sub(r"\[[^\]]*\]|<\d+:[\d.]+>", "", x).strip()])
    if l: return {"ritmo": True, "l": sorted(l)}
    return {"ritmo": False, "l": [[0, x.strip()] for x in t.splitlines() if not re.match(r"^\[\w+:.*\]$", x)][:400] if t.strip() else []}


def main(a):
    if a == ["lista"]: r = lista()
    elif len(a) > 1 and a[0] == "archivos": r = {"temas": fichas([os.path.abspath(x) for x in a[1:] if x.lower().endswith(TIPOS)])[0]}
    elif len(a) == 2 and a[0] == "ondas": r = ondas(a[1])
    elif len(a) == 2 and a[0] == "letra": r = letra(a[1])
    elif len(a) == 3 and a[0] == "gusta" and a[2] in ("si", "no"):
        d = lee(MIO, {}); g = [x for x in d.get("gusta", []) if x != a[1]]; d["gusta"] = g + [a[1]] if a[2] == "si" else g; guarda(MIO, d); r = {"bien": True}
    else: return 2
    print(json.dumps(r, ensure_ascii=False)); return 0


if __name__ == "__main__":
    try: sys.exit(main(sys.argv[1:]))
    except (OSError, subprocess.TimeoutExpired) as e: print(json.dumps({"error": str(e)})); sys.exit(1)
