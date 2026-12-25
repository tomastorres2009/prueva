#!/usr/bin/python3 -I
"""Temas de Onda para compartir. temas_comparte.py guarda RUTA | pon RUTA | vuelve | comunidad | baja ID
Un .ondatema es un zip con tema.json y, si acaso, el fondo. Solo trae datos: nada de lo que traiga se ejecuta, y cada valor se revisa contra lo que Onda permite."""
import json, os, re, shutil, subprocess, sys, tempfile, time, urllib.request, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import estilo, modos, temas  # noqa: E402
C = os.path.expanduser("~"); D = C + "/.local/share/onda/temas"; ANTES = D + "/antes.ondatema"; WEB = "https://raw.githubusercontent.com/tomastorres2009/prueva/main/temas/"
SI = lambda v: isinstance(v, bool); ENTRE = lambda a, b: lambda v: type(v) is int and a <= v <= b; UNO = lambda *u: lambda v: v in u
VALE = {**{k: SI for k in ("vidrio", "flota", "tarjeta", "gota", "lampara", "encoge")}, "desenfoque": ENTRE(1, 15), "radio": ENTRE(0, 32), "alto": ENTRE(36, 110), "ancho": lambda v: v in ("fill", "fit") or ENTRE(400, 4000)(v), "oculta": UNO("none", "autohide", "dodgewindows", "windowsgobelow")}; TIPOS = (".jpg", ".jpeg", ".png", ".webp", ".avif", ".mp4", ".webm")
class Mal(Exception): pass
def corre(*a): return subprocess.run(a, capture_output=True, text=True, timeout=40).stdout.strip()
def plasma(g):
    r = subprocess.run(["gdbus", "call", "--session", "-d", "org.kde.plasmashell", "-o", "/PlasmaShell", "-m", "org.kde.PlasmaShell.evaluateScript", g], capture_output=True, text=True, timeout=20).stdout
    m = re.search(r"\('(.*)',\)|\(\"(.*)\",\)", r, re.S); return ((m[1] or m[2] or "") if m else "").replace("\\n", "").replace('\\"', '"').strip()
def fondo():
    t = plasma("var d = desktops()[0]; d.currentConfigGroup = ['Wallpaper', d.wallpaperPlugin, 'General']; print(d.wallpaperPlugin === 'org.kde.image' ? String(d.readConfig('Image', '')) : String(d.readConfig('VideoUrls', '')))")
    m = re.search(r"file://[^\"\\]+", t); u = m[0] if m else t
    return urllib.request.url2pathname(u[7:]) if u.startswith("file://") else u
def ponfondo(r):
    u = "file://" + urllib.request.pathname2url(r); v = r.lower().endswith((".mp4", ".webm")); p = "luisbocanegra.smart.video.wallpaper.reborn" if v else "org.kde.image"
    x = json.dumps([{"filename": u, "enabled": True, "duration": 0, "customDuration": 0, "playbackRate": 0, "alternativePlaybackRate": 0, "loop": True}]) if v else u
    plasma(f"desktops().forEach(function(d) {{ d.wallpaperPlugin = {json.dumps(p)}; d.currentConfigGroup = ['Wallpaper', d.wallpaperPlugin, 'General']; d.writeConfig({json.dumps('VideoUrls' if v else 'Image')}, {json.dumps(x)}); d.reloadConfig() }})")
def guarda(r):
    if not r.endswith(".ondatema"): r += ".ondatema"
    e = estilo.estado(); f = fondo(); n = os.path.splitext(os.path.basename(r))[0][:40]
    d = {"onda": 1, "nombre": n, "claro": estilo.claro(), "color": modos.lee("kdeglobals", "General", "AccentColor", ""), "iconos": e["iconos"], "puntero": e["puntero"], "sonidos": e["sonidos"], "pone": {k: v for k, v in temas.ahora()[0].items() if k in VALE and VALE[k](v)}}
    ext = os.path.splitext(f)[1].lower(); mio = os.path.isfile(f) and ext in TIPOS and os.path.getsize(f) < 60e6
    if mio and f.startswith("/usr/share/wallpapers/"): d["fondo"] = f; mio = False
    os.makedirs(os.path.dirname(r) or ".", exist_ok=True)
    with zipfile.ZipFile(r + ".n", "w", zipfile.ZIP_DEFLATED) as z:
        if mio: d["fondo"] = "fondo" + ext; z.write(f, d["fondo"], zipfile.ZIP_STORED)
        z.writestr("tema.json", json.dumps(d, ensure_ascii=False, indent=1))
    os.replace(r + ".n", r); return {"si": True, "carpeta": os.path.dirname(os.path.abspath(r))}
def pon(r, recuerda=True):
    try:
        with zipfile.ZipFile(r) as z:
            i = z.getinfo("tema.json")
            if i.file_size > 20000: raise Mal("Ese archivo no es un tema")
            d = json.loads(z.read(i)); fo = str(d.get("fondo") or "")
            if d.get("onda") != 1: raise Mal("Ese archivo no es un tema de Onda")
            if recuerda: guarda(ANTES)
            n = re.sub(r"[^\w .-]", "", str(d.get("nombre") or "Tema"))[:40].strip(" .") or "Tema"; sitio = ""
            if re.fullmatch(r"fondo\.(jpe?g|png|webp|avif|mp4|webm)", fo):
                j = z.getinfo(fo)
                if j.file_size > 80e6: raise Mal("El fondo de ese tema pesa demasiado")
                os.makedirs(D, exist_ok=True); sitio = f"{D}/{time.time():.0f}{os.path.splitext(fo)[1]}"
                with z.open(j) as a, open(sitio, "wb") as b: shutil.copyfileobj(a, b)
            elif re.fullmatch(r"/usr/share/wallpapers/[\w./ -]+", fo) and ".." not in fo and os.path.isfile(fo): sitio = fo
    except (OSError, zipfile.BadZipFile, KeyError, ValueError, AttributeError): raise Mal("Ese archivo no es un tema de Onda, o está dañado") from None
    corre("/usr/bin/python3", "-I", "/usr/lib/onda/aspecto.py", "claro" if d.get("claro") is True else "oscuro")
    p = d.get("pone") if isinstance(d.get("pone"), dict) else {}; temas.pone({k: p[k] for k in VALE if k in p and VALE[k](p[k])})
    for k, t in (("iconos", "iconos"), ("puntero", "punteros"), ("sonidos", "sonidos")):
        if d.get(k) in [x["id"] for x in estilo.temas(t)]: corre("/usr/bin/python3", "-I", "/usr/lib/onda/estilo.py", k, d[k])
    if sitio: ponfondo(sitio)
    c = str(d.get("color") or "")
    if re.fullmatch(r"\d{1,3},\d{1,3},\d{1,3}", c) and all(int(x) < 256 for x in c.split(",")): c = "#%02x%02x%02x" % tuple(int(x) for x in c.split(","))
    if re.fullmatch(r"#[0-9a-fA-F]{6}", c): corre("plasma-apply-colorscheme", "--accent-color", c)
    corre("gdbus", "call", "--session", "-d", "org.kde.KWin", "-o", "/KWin", "-m", "org.kde.KWin.reconfigure"); return {"nombre": n}
def lista():
    try:
        with urllib.request.urlopen(WEB + "lista.json", timeout=10) as r: l = json.loads(r.read(200000))
    except (OSError, ValueError): return []
    return [{"id": x["id"], "nombre": str(x.get("nombre"))[:40], "autor": str(x.get("autor"))[:40], "sha256": str(x.get("sha256"))} for x in l if isinstance(x, dict) and re.fullmatch(r"[a-z0-9-]{1,40}", str(x.get("id")))][:200]
def baja(i):
    import hashlib
    x = next((x for x in lista() if x["id"] == i), None)
    if not x: raise Mal("Ese tema ya no está")
    with tempfile.TemporaryDirectory() as t:
        try:
            with urllib.request.urlopen(f"{WEB}{i}.ondatema", timeout=30) as r: b = r.read(80_000_000)
        except OSError: raise Mal("Se cortó el internet") from None
        if hashlib.sha256(b).hexdigest() != x["sha256"]: raise Mal("Ese tema llegó cambiado. No lo puse")
        with open(t + "/t.ondatema", "wb") as f: f.write(b)
        return pon(t + "/t.ondatema")
def main(a):
    if a == ["comunidad"]: return {"l": lista()}
    if a == ["vuelve"]:
        if not os.path.exists(ANTES): raise Mal("No hay a qué volver")
        r = pon(ANTES, False); os.unlink(ANTES); return r
    if len(a) == 2 and a[0] in ("guarda", "pon", "baja"): return {"guarda": guarda, "pon": pon, "baja": baja}[a[0]](a[1])
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
    except (Mal, subprocess.TimeoutExpired) as e: print(json.dumps({"error": str(e) if isinstance(e, Mal) else "Tardó demasiado"}, ensure_ascii=False)); sys.exit(1)
