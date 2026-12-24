#!/usr/bin/python3
"""Las fotos y videos de la persona. Nada sale de la PC y el original no se toca: editar guarda una copia.

galeria.py lista | archivos RUTA...      JSON
galeria.py minis                         hace las miniaturas que falten; una linea por cada una lista
galeria.py prueba RUTA CAMBIOS           foto chica con los cambios, para verla antes de guardar
galeria.py guarda RUTA CAMBIOS           copia con los cambios, al lado
galeria.py texto RUTA                    lo que dice la foto
galeria.py gusta RUTA si|no | bota RUTA
CAMBIOS es JSON: auto, luz, contraste, color, calor (-100 a 100), gira (0 90 180 270), nivela (-15 a 15), espejo, corta [x, y, ancho, alto] de 0 a 1
"""
import datetime, hashlib, json, os, re, subprocess, sys
C = os.path.expanduser("~/.cache/onda/galeria"); MIO = os.path.expanduser("~/.config/onda-galeria.json")
FOTO = (".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif", ".avif", ".gif", ".bmp", ".tif", ".tiff"); VIDEO = (".mp4", ".mkv", ".webm", ".mov", ".avi", ".m4v", ".3gp")
FUERA = {"node_modules", "Caratulas", "__pycache__"}


def lee(r, d):
    try:
        with open(r, encoding="utf-8") as f: v = json.load(f)
        return v if type(v) is type(d) else d
    except (OSError, ValueError): return d
def guarda_json(r, v):
    os.makedirs(os.path.dirname(r), exist_ok=True)
    with open(r + ".n", "w", encoding="utf-8") as f: json.dump(v, f, ensure_ascii=False)
    os.replace(r + ".n", r)
def xdg(q, d):
    try: b = subprocess.run(["xdg-user-dir", q], capture_output=True, text=True, timeout=5).stdout.strip()
    except (OSError, subprocess.TimeoutExpired): b = ""
    return b if b and os.path.realpath(b) != os.path.realpath(os.path.expanduser("~")) else os.path.expanduser("~/" + d)


def mini(r, s): return f"{C}/minis/{hashlib.sha1(f'{r}:{s.st_mtime_ns}'.encode()).hexdigest()[:24]}.jpg"


def abre(r):
    from PIL import Image, ImageFile, ImageOps
    ImageFile.LOAD_TRUNCATED_IMAGES = True
    try: return ImageOps.exif_transpose(Image.open(r))
    except Exception:
        # HEIC y otras que Pillow no conoce: ffmpeg las abre.
        import io
        b = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", "file:" + r, "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=60).stdout
        if not b: raise OSError("no es una foto que pueda abrir")
        return Image.open(io.BytesIO(b))


def ficha(r, s):
    v = r.lower().endswith(VIDEO); x = {"ruta": r, "que": "video" if v else "foto", "cuando": int(s.st_mtime), "an": 4, "al": 3, "dura": 0}
    try:
        if v:
            d = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation:format=duration:format_tags=creation_time", "-of", "json", "file:" + r], capture_output=True, text=True, timeout=20).stdout or "{}")
            t = (d.get("streams") or [{}])[0]; a, b = t.get("width") or 16, t.get("height") or 9
            if any(abs(int(z.get("rotation", 0))) in (90, 270) for z in t.get("side_data_list", [])): a, b = b, a
            x.update(an=a, al=b, dura=round(float(d.get("format", {}).get("duration") or 0))); f = d.get("format", {}).get("tags", {}).get("creation_time", "")
            if f[:4] > "1990": x["cuando"] = int(datetime.datetime.fromisoformat(f.replace("Z", "+00:00")).timestamp())
        else:
            from PIL import Image
            with Image.open(r) as i:
                e = i.getexif(); a, b = i.size; x.update(an=a, al=b)
                if e.get(0x112) in (5, 6, 7, 8): x.update(an=b, al=a)
                f = e.get_ifd(0x8769).get(0x9003) or e.get(0x132) or ""
                if m := re.match(r"(\d{4}):(\d\d):(\d\d) (\d\d):(\d\d):(\d\d)", str(f)):
                    if m[1] > "1990": x["cuando"] = int(datetime.datetime(*map(int, m.groups())).timestamp())
    except Exception: pass     # sin datos igual se muestra
    return x


def fichas(rutas):
    vieja = lee(f"{C}/lista.json", {}); nueva = {}; v = []; fav = set(lee(MIO, {}).get("gusta", []))
    for r in rutas:
        try: s = os.stat(r)
        except OSError: continue
        if not s.st_size: continue
        k = f"{s.st_mtime_ns}:{s.st_size}"; x = vieja.get(r)
        if not x or x.get("k") != k: x = {"k": k, "f": ficha(r, s)}
        nueva[r] = x; m = mini(r, s); d = r.lower()
        v.append({**x["f"], "mini": m, "hay": os.path.exists(m), "gusta": r in fav, "captura": "/capturas/" in d or "screenshot" in d or "captura" in os.path.basename(d), "celular": "/dcim/" in d or "/celular/" in d or "/camera/" in d})
    return sorted(v, key=lambda x: -x["cuando"]), nueva


def lista():
    rutas = []
    for d in dict.fromkeys((xdg("PICTURES", "Imágenes"), xdg("VIDEOS", "Videos"), os.path.expanduser("~/DCIM"))):
        for b, ds, fs in os.walk(d):
            ds[:] = sorted(x for x in ds if not x.startswith(".") and x not in FUERA); rutas += [f"{b}/{f}" for f in fs if f.lower().endswith(FOTO + VIDEO) and not f.startswith(".")]
    v, n = fichas(dict.fromkeys(rutas)); guarda_json(f"{C}/lista.json", n); return {"fotos": v, "carpeta": xdg("PICTURES", "Imágenes")}


def minis():
    os.makedirs(f"{C}/minis", exist_ok=True); buenas = set(); os.nice(10)
    for r, x in sorted(lee(f"{C}/lista.json", {}).items(), key=lambda x: -x[1]["f"]["cuando"]):
        try: m = mini(r, os.stat(r))
        except OSError: continue
        buenas.add(os.path.basename(m))
        if os.path.exists(m): continue
        try:
            if x["f"]["que"] == "video":
                subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", str(min(3, x["f"]["dura"] / 3)), "-i", "file:" + r, "-frames:v", "1", "-vf", "scale=-2:'min(420,ih)'", "-f", "image2", "-c:v", "mjpeg", m + ".n"], timeout=40, stderr=subprocess.DEVNULL)
            else: i = abre(r); i.thumbnail((900, 420)); plana(i).save(m + ".n", "JPEG", quality=84)
            os.replace(m + ".n", m); print(json.dumps({"ruta": r}, ensure_ascii=False), flush=True)
        except Exception: continue
    # Lo que ya no corresponde a ninguna foto no ocupa lugar.
    for f in os.listdir(f"{C}/minis"):
        if f not in buenas: os.unlink(f"{C}/minis/{f}")


def plana(i):
    from PIL import Image
    if i.mode in ("RGBA", "LA", "P"):
        i = i.convert("RGBA"); f = Image.new("RGB", i.size, (42, 22, 52)); f.paste(i, mask=i.getchannel("A")); return f
    return i.convert("RGB")


def cambia(i, c):
    from PIL import Image, ImageEnhance, ImageOps
    a = i.convert("RGBA").getchannel("A") if i.mode in ("RGBA", "LA", "P") else None; i = i.convert("RGB")
    if a: i.putalpha(a)
    n = lambda k, t=100: max(-t, min(t, float(c.get(k) or 0)))
    if g := int(c.get("gira") or 0) % 360: i = i.transpose({90: Image.Transpose.ROTATE_270, 180: Image.Transpose.ROTATE_180, 270: Image.Transpose.ROTATE_90}[g])
    if c.get("espejo"): i = ImageOps.mirror(i)
    if g := n("nivela", 15):
        # Al nivelar quedan esquinas vacias: se agranda justo lo necesario para taparlas.
        import math
        w, h = i.size; r = math.radians(abs(g)); k = math.cos(r) + math.sin(r) * max(w / h, h / w); j = i.rotate(-g, Image.Resampling.BICUBIC, expand=False); cw, ch = w / k, h / k
        i = j.crop((round((w - cw) / 2), round((h - ch) / 2), round((w + cw) / 2), round((h + ch) / 2)))
    if q := c.get("corta"):
        x, y, w, h = (max(0, min(1, float(z))) for z in q); W, H = i.size; i = i.crop((round(x * W), round(y * H), max(round(x * W) + 1, round(min(1, x + w) * W)), max(round(y * H) + 1, round(min(1, y + h) * H))))
    a = i.getchannel("A") if i.mode == "RGBA" else None; j = i.convert("RGB")
    if c.get("auto"):
        j = Image.blend(j, ImageOps.autocontrast(j, cutoff=(.4, .4), preserve_tone=True), .8); m = sum(v * k for v, k in enumerate(j.convert("L").histogram())) / (j.width * j.height)
        g = max(.75, min(1.3, 1 + (118 - m) / 330)); j = j.point([round(255 * (v / 255) ** (1 / g)) for v in range(256)] * 3); j = ImageEnhance.Color(j).enhance(1.1)
    if g := n("luz"): e = 2 ** (-g / 100 * .9); j = j.point([round(255 * (v / 255) ** e) for v in range(256)] * 3)
    if g := n("contraste"): j = ImageEnhance.Contrast(j).enhance(1 + g / 160)
    if g := n("color"): j = ImageEnhance.Color(j).enhance(1 + g / 100)
    if g := n("calor"): t = g / 100 * .22; j = j.point([min(255, round(v * (1 + t))) for v in range(256)] + list(range(256)) + [min(255, round(v * (1 - t))) for v in range(256)])
    if a: j.putalpha(a)
    return j


def prueba(r, c):
    i = abre(r); i.thumbnail((1500, 1000)); i = cambia(i, c); d = f"{C}/prueba"; os.makedirs(d, exist_ok=True)
    f = f"{d}/{hashlib.sha1((r + json.dumps(c, sort_keys=True)).encode()).hexdigest()[:16]}.jpg"; plana(i).save(f + ".n", "JPEG", quality=88); os.replace(f + ".n", f)
    for x in sorted((f"{d}/{x}" for x in os.listdir(d)), key=os.path.getmtime)[:-6]: os.unlink(x)
    return {"foto": f, "an": i.width, "al": i.height}


def guarda(r, c):
    i = abre(r); e = i.info.get("icc_profile"); i = cambia(i, c); b, x = os.path.splitext(r); x = x.lower() if x.lower() in (".png", ".webp") else ".jpg"; b = re.sub(r" editada( \d+)?$", "", b)
    d = next(f for f in (f"{b} editada{'' if k == 1 else f' {k}'}{x}" for k in range(1, 9999)) if not os.path.exists(f)); o = {"icc_profile": e} if e else {}
    if x == ".jpg": plana(i).save(d, "JPEG", quality=94, subsampling=0, **o)
    else: i.save(d, **({"quality": 94} if x == ".webp" else {}), **o)
    s = os.stat(r); os.utime(d, (s.st_mtime + 1, s.st_mtime + 1)); return {"ruta": d}


def texto(r):
    from PIL import ImageOps
    i = plana(abre(r)); k = min(3, max(1, 2000 / max(i.size))); i = ImageOps.autocontrast(i.convert("L").resize((round(i.width * k), round(i.height * k)))); f = f"{C}/leer.png"; os.makedirs(C, exist_ok=True); i.save(f)
    try: t = subprocess.run(["tesseract", f, "-", "-l", "spa+eng", "--psm", "3"], capture_output=True, text=True, timeout=90)
    except FileNotFoundError: return {"error": "Falta el lector de texto"}
    finally: os.unlink(f)
    return {"texto": re.sub(r"\n{3,}", "\n\n", t.stdout).strip()}


def main(a):
    if a == ["lista"]: r = lista()
    elif a == ["minis"]: minis(); return 0
    elif len(a) > 1 and a[0] == "archivos": v, _ = fichas([os.path.abspath(x) for x in a[1:] if x.lower().endswith(FOTO + VIDEO)]); r = {"fotos": v}
    elif len(a) == 3 and a[0] in ("prueba", "guarda"): r = (prueba if a[0] == "prueba" else guarda)(a[1], json.loads(a[2]))
    elif len(a) == 2 and a[0] == "texto": r = texto(a[1])
    elif len(a) == 2 and a[0] == "bota": p = subprocess.run(["gio", "trash", "--", a[1]], capture_output=True, text=True); r = {"bien": True} if p.returncode == 0 else {"error": "No pude mandarla a la papelera"}
    elif len(a) == 3 and a[0] == "gusta" and a[2] in ("si", "no"): d = lee(MIO, {}); g = [x for x in d.get("gusta", []) if x != a[1]]; d["gusta"] = g + [a[1]] if a[2] == "si" else g; guarda_json(MIO, d); r = {"bien": True}
    else: return 2
    print(json.dumps(r, ensure_ascii=False)); return 0


if __name__ == "__main__":
    try: sys.exit(main(sys.argv[1:]))
    except Exception as e: print(json.dumps({"error": str(e)[:200]}, ensure_ascii=False)); sys.exit(1)
