#!/usr/bin/python3 -I
"""Lo que sabe la Tienda: el catalogo de Flathub, en español y a la mano sin internet.

  tienda.py lista              {"l": [{i, n, s, c, d, k, o}], "iconos": carpeta, "hay": [instaladas], "propias": {id: orden}, "vieja": si conviene traerlo otra vez}
  tienda.py trae               trae el catalogo nuevo y lo mas instalado del mes
  tienda.py ficha ID           lo que cuenta la pagina de un programa | pesa ID
  tienda.py traduce ID...      resumen en español de los que solo lo tienen en ingles; un renglon por cada uno
"""
import gzip, html, json, os, re, shutil, subprocess, sys, time, urllib.request
import xml.etree.ElementTree as ET
B = "/var/lib/flatpak/appstream/flathub/x86_64/active"; C = (os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache")) + "/onda"
ID = r"[A-Za-z_][\w-]*(\.[\w-]+){1,8}"; L = "{http://www.w3.org/XML/1998/namespace}lang"
# El primero que tenga un programa dice en que parte de la Tienda va
PARTES = [("juegos", {"Game", "Emulator"}), ("programar", {"Development", "IDE", "WebDevelopment"}), ("oficina", {"Office", "Finance", "WordProcessor", "Spreadsheet"}), ("estudio", {"Education", "Science", "Math"}), ("crear", {"Graphics", "AudioVideoEditing", "Photography", "3DGraphics", "Sequencer", "Midi"}), ("musica", {"AudioVideo", "Audio", "Video", "Music", "Player"}), ("internet", {"Network", "InstantMessaging", "WebBrowser", "Chat", "P2P"})]
# Los que Onda trae o instala de otra forma: no se ofrece ponerlos dos veces
PROPIAS = {"com.valvesoftware.Steam": "steam", "com.google.Chrome": "google-chrome-stable", "com.visualstudio.code": "code", "net.lutris.Lutris": "lutris", "org.libreoffice.LibreOffice": "libreoffice", "org.mozilla.firefox": "firefox-esr", "com.obsproject.Studio": "obs", "org.videolan.VLC": "vlc", "org.gimp.GIMP": "gimp"}


class Mal(Exception): pass
def corre(*o, t=60):
    try: return subprocess.run(o, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=t, env={**os.environ, "LC_ALL": "C.UTF-8"})
    except (OSError, subprocess.TimeoutExpired): return subprocess.CompletedProcess(o, 1, "", "")
def lee(f):
    try:
        with open(f, encoding="utf-8") as x: return json.load(x)
    except (OSError, ValueError): return None
def pone(f, d):
    os.makedirs(os.path.dirname(f), exist_ok=True); n = f"{f}.{os.getpid()}"
    with open(n, "w", encoding="utf-8") as x: json.dump(d, x, ensure_ascii=False, separators=(",", ":"))
    os.replace(n, f)
def xml():
    for f in (f"{B}/appstream.xml.gz", f"{B}/appstream.xml"):
        if os.path.exists(f): return f
    return ""
def abre(f): return gzip.open(f) if f.endswith(".gz") else open(f, "rb")
def dice(x, q):
    """(texto, si es español)"""
    a = b = ""
    for e in x.findall(q):
        l = e.get(L, ""); t = " ".join("".join(e.itertext()).split())
        if l in ("es", "es_ES", "es-ES", "es_419") and (not a or l == "es"): a = t
        elif not l and not b: b = t
    return (a, True) if a else (b, False)
def es(): return {**(lee("/usr/share/onda/tienda-es.json") or {}), **(lee(f"{C}/tienda-es.json") or {})}


def indice():
    f = xml()
    if not f: return None
    k = f"{os.stat(f).st_mtime_ns}-3"; d = lee(f"{C}/tienda.json")
    if d and d.get("k") == k: return d
    l = []
    for _, x in ET.iterparse(abre(f)):
        if x.tag != "component": continue
        i = x.findtext("id", "").removesuffix(".desktop")
        if x.get("type") in ("desktop-application", "desktop") and re.fullmatch(ID, i):
            n = dice(x, "name")[0] if i.startswith(("org.gnome.", "org.kde.")) else next((y.text for y in x.findall("name") if not y.get(L)), i); (s, e) = dice(x, "summary"); cs = {c.text for c in x.findall("categories/category")}
            kw = " ".join(dict.fromkeys(w.text.strip().lower() for w in x.findall("keywords/keyword") if w.text and w.get(L, "es")[:2] == "es"))[:160]
            l.append({"i": i, "n": n, "s": html.unescape(s), "e": e, "c": next((p for p, q in PARTES if cs & q), "utiles"), "d": dice(x, "developer/name")[0] or dice(x, "developer_name")[0], "k": kw})
        x.clear()
    d = {"k": k, "l": l}; pone(f"{C}/tienda.json", d); return d


def lista():
    d = indice()
    if not d: return {"l": [], "falta": True}
    t = es(); p = lee(f"{C}/tienda-populares.json") or lee("/usr/share/onda/tienda-populares.json") or []; o = {i: n for n, i in enumerate(p)}
    for x in d["l"]:
        e = x.pop("e")
        if x["i"] in t: x["s"] = t[x["i"]]      # lo nuestro manda: dice para que sirve
        elif not e: x["f"] = 1      # falta en español
        x["o"] = o.get(x["i"], 99999)
    try: vieja = time.time() - os.stat(f"{C}/tienda-populares.json").st_mtime > 86400
    except OSError: vieja = True
    d["l"].sort(key=lambda x: (x["o"], x["n"].lower()))
    return {"l": d["l"], "iconos": f"{B}/icons/128x128", "hay": hay(), "propias": {i: r for i, e in PROPIAS.items() if (r := shutil.which(e, path="/usr/bin:/usr/games:/usr/local/bin"))}, "vieja": vieja}
def hay(): return corre("flatpak", "list", "--app", "--columns=application").stdout.split()


def trae():
    r = corre("flatpak", "update", "--appstream", "--system", "--noninteractive", "flathub", t=300); l = []
    try:
        for n in (1, 2, 3):
            with urllib.request.urlopen(urllib.request.Request(f"https://flathub.org/api/v2/collection/popular?page={n}&per_page=250", headers={"user-agent": "Onda"}), timeout=20) as x: l += [h["app_id"] for h in json.load(x)["hits"] if re.fullmatch(ID, h.get("app_id", ""))]
    except (OSError, ValueError, KeyError): pass
    if len(l) > 100: pone(f"{C}/tienda-populares.json", l)
    if not xml(): raise Mal("No pude traer el catálogo. Revisa el internet")
    return {"si": True, "nuevo": r.returncode == 0}


def texto(x):
    """La descripcion, parrafo por parrafo, en español si lo hay y si no en ingles. El idioma viene en cada parrafo o en la descripcion entera: un programa puede traer una por idioma."""
    a, b = [], []
    for d in x.findall("description"):
        for e in d.iter():
            if e.tag not in ("p", "li"): continue
            t = " ".join("".join(e.itertext()).split()); l = (e.get(L) or d.get(L) or "").replace("_", "-").lower()
            if t and l in ("", "c", "en", "es"): (a if l == "es" else b).append(("• " if e.tag == "li" else "") + t)
    return ("\n".join(a), True) if len(a) * 2 > len(b) else ("\n".join(b), False)
def al_espanol(t):
    sys.path.insert(0, "/usr/lib/onda"); sys.dont_write_bytecode = True
    import traductor
    try: return traductor.traduce("en", "es", t)["t"]
    except traductor.Mal: return t
def ficha(i):
    if not re.fullmatch(ID, i): raise Mal("Ese programa no")
    f = xml()
    if not f: raise Mal("Todavía no tengo el catálogo")
    for _, x in ET.iterparse(abre(f)):
        if x.tag != "component": continue
        if x.findtext("id", "").removesuffix(".desktop") != i: x.clear(); continue
        t, e = texto(x); g = f"{C}/tienda-fichas/{i}.json"; v = next((r for r in x.findall("releases/release")), None); ya = lee(g) or {}
        if t and not e:
            if ya.get("de") != t[:200]: ya = {"de": t[:200], "t": al_espanol(t[:4000])}; pone(g, ya)
            t = ya["t"]
        fotos = []
        for s in x.findall("screenshots/screenshot"):
            im = sorted(((int(m.get("width") or 0), m.text) for m in s.findall("image") if m.text and m.text.startswith("https://") and m.get("type") == "thumbnail"), key=lambda q: abs(q[0] - 752))
            if im: fotos.append(im[0][1])
        u = {y.get("type"): y.text for y in x.findall("url")}; lic = x.findtext("project_license", "")
        return {"i": i, "t": t, "fotos": fotos[:8], "version": v.get("version", "") if v is not None else "", "fecha": int(v.get("timestamp") or 0) if v is not None else 0, "web": next((u[k] for k in ("homepage", "vcs-browser") if u.get(k, "").startswith("https://")), ""), "libre": not re.search("proprietary|LicenseRef", lic, re.I)}
    raise Mal("Ese programa no está en la Tienda")
def pesa(i):
    if not re.fullmatch(ID, i): raise Mal("Ese programa no")
    t = corre("flatpak", "remote-info", "--system", "flathub", i, t=40).stdout; r = {}
    for k, q in (("baja", "Download"), ("ocupa", "Installed")):
        m = re.search(rf"{q}(?: Size)?: *([\d.,]+)\s*(\w+)", t.replace("\xa0", " "))
        if m: r[k] = m[1].replace(".", ",") + " " + m[2].replace("bytes", "B")
    return r


def traduce(l):
    d = {x["i"]: x["s"] for x in (indice() or {"l": []})["l"]}; t = es(); m = lee(f"{C}/tienda-es.json") or {}
    for n, i in enumerate(l):
        if i not in d or i in t: continue
        s = html.unescape(al_espanol(d[i].rstrip("."))); m[i] = s[:1].upper() + s[1:]; print(json.dumps({"i": i, "s": m[i]}, ensure_ascii=False), flush=True)
        if n % 20 == 19: pone(f"{C}/tienda-es.json", m)
    pone(f"{C}/tienda-es.json", m)


if __name__ == "__main__":
    a = sys.argv[1:]
    try:
        if a[:1] == ["traduce"]: os.nice(10); traduce(a[1:][:400])
        else: print(json.dumps(lista() if a == ["lista"] else trae() if a == ["trae"] else ficha(a[1]) if len(a) == 2 and a[0] == "ficha" else pesa(a[1]) if len(a) == 2 and a[0] == "pesa" else {"hay": hay()} if a == ["hay"] else {"error": "Eso no"}, ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
