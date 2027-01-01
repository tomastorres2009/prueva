#!/usr/bin/python3 -I
"""El encendido a tu gusto: color del logo, fondo y un titulo abajo. Sale en el menu, al cargar, al entrar y al apagar o reiniciar.

encendido.py estado | letras          (JSON)
encendido.py pon                      recibe {"logo": "#rrggbb", "fondo": "ciruela|negro|logo", "texto": "...", "letra": "Onest", "color": "#rrggbb", "tam": 34}; pide permiso
encendido.py menu si|no               que el menu de encendido salga siempre, o solo con Esc; pide permiso
encendido.py windows                  reinicia directo en Windows, sin pasar por el menu (asi BitLocker no se extraña)
encendido.py defecto | rehace         como de fabrica | vuelve a dibujar lo elegido (lo llama cada actualizacion)
"""
import hashlib, json, os, re, subprocess, sys, unicodedata
RAIZ = os.environ.get("ONDA_RAIZ", ""); CFG = RAIZ + "/etc/onda/encendido.json"
G = RAIZ + "/usr/share/grub/themes/onda"; P = RAIZ + "/usr/share/plymouth/themes/onda"; S = RAIZ + "/usr/share/plasma/look-and-feel/org.onda.desktop/contents/splash"
FABRICA = {"logo": "#d9432f", "fondo": "ciruela", "texto": "", "letra": "Onest", "color": "#fff3e6", "tam": 34}
FONDOS = {"ciruela": ((23, 10, 26), (43, 15, 36)), "negro": ((0, 0, 0), (0, 0, 0))}
class Mal(Exception): pass


def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def mezcla(a, b, k): return tuple(round(x + (y - x) * k) for x, y in zip(a, b))
def fondo(d): return FONDOS.get(d["fondo"]) or (mezcla(rgb(d["logo"]), (8, 4, 12), .9), mezcla(rgb(d["logo"]), (8, 4, 12), .74))


def lee():
    try:
        with open(CFG, encoding="utf-8") as f: d = json.load(f)
        return revisa(d)
    except (OSError, ValueError, Mal): return dict(FABRICA)


def familias():
    """Las letras de toda la PC (las de una sola persona no se ven antes de entrar)."""
    v = {}
    for l in subprocess.run(["fc-list", ":", "family", "file", "style"], capture_output=True, text=True, timeout=20).stdout.splitlines():
        m = re.match(r"(/usr/(?:local/)?share/fonts/[^:]+\.(?:ttf|otf|ttc)): ([^:,]+)[^:]*:style=(.*)", l, re.I)
        if not m or re.search(r"Italic|Oblique|Cursiva", m[3]): continue
        k = v.setdefault(m[2].strip(), {}); p = 0 if re.search(r"Semi ?Bold|DemiBold|Medium", m[3]) else 1 if re.search(r"Bold", m[3]) else 2 if re.search(r"Regular|Book|Normal", m[3]) else 3
        k.setdefault(p, m[1])
    return {f: a[min(a)] for f, a in v.items()}


def revisa(d):
    r = {**FABRICA, **{k: d[k] for k in FABRICA if k in d}}
    for k in ("logo", "color"):
        if not isinstance(r[k], str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", r[k]): raise Mal("Ese color no lo entiendo")
    if r["fondo"] not in (*FONDOS, "logo"): raise Mal("Ese fondo no lo tengo")
    t = "".join(c for c in str(r["texto"]) if unicodedata.category(c)[0] != "C").strip()
    if len(t) > 60: raise Mal("El título va hasta 60 letras")
    r["texto"] = t
    try: r["tam"] = max(18, min(90, int(r["tam"])))
    except (TypeError, ValueError): raise Mal("Ese tamaño no lo entiendo") from None
    if not isinstance(r["letra"], str) or not re.fullmatch(r"[\w .&+'-]{1,60}", r["letra"]): raise Mal("Esa letra no la conozco")
    return r


# --- dibujos ---
def logo(lado, color, aire=0):
    """El de siempre (onda.svg), del color que sea: la ola es el mismo color, mas hondo. A cuatro veces y reducido, para que los bordes queden limpios."""
    try: import cairo
    except ImportError: import cairocffi as cairo
    import math
    from PIL import Image, ImageFilter
    n = lado * 4; s = cairo.ImageSurface(cairo.FORMAT_ARGB32, n, n); c = cairo.Context(s); c.scale(n / 48, n / 48); a = rgb(color); u = lambda t: [x / 255 for x in t]
    c.new_path(); [c.arc(x, y, 13, g * math.pi / 2, (g + 1) * math.pi / 2) for x, y, g in ((35, 35, 0), (13, 35, 1), (13, 13, 2), (35, 13, 3))]; c.close_path(); c.set_source_rgb(*u(a)); c.fill()
    c.move_to(0, 30); c.curve_to(8, 17, 16, 17, 24, 30); c.curve_to(32, 43, 40, 43, 48, 30); c.line_to(48, 35); c.arc(35, 35, 13, 0, math.pi / 2); c.line_to(13, 48); c.arc(13, 35, 13, math.pi / 2, math.pi); c.close_path(); c.set_source_rgb(*u(mezcla(a, (0x21, 5, 0x51), .5))); c.fill()
    claro = sum(k * x for k, x in zip((.299, .587, .114), a)) > 205      # sobre un logo casi blanco, la raya clara no se veria
    c.move_to(7.5, 25); c.curve_to(13.5, 12, 18.5, 12, 24, 25); c.curve_to(30, 38, 34.5, 38, 40.5, 25); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*u((0x3a, 0x1a, 0x3c) if claro else (0xff, 0xf3, 0xe6))); c.stroke(); s.flush()
    i = Image.frombuffer("RGBa", (n, n), bytes(s.get_data()), "raw", "BGRa", s.get_stride(), 1).resize((lado, lado), Image.LANCZOS).convert("RGBA")
    if not aire: return i
    m = lado + 2 * aire; luz = Image.new("RGBA", (m, m), mezcla(a, (255, 255, 255), .12) + (0,)); k = Image.new("L", (m, m), 0); k.paste(i.getchannel("A").point(lambda v: v * 92 // 255), (aire, aire)); luz.putalpha(k.filter(ImageFilter.GaussianBlur(aire * .42))); luz.alpha_composite(i, (aire, aire)); return luz


def pastilla(w, h, color):
    from PIL import Image, ImageDraw
    g = Image.new("RGBA", (w * 4, h * 4), color[:3] + (0,)); ImageDraw.Draw(g).rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), h * 2, fill=color); return g.convert("RGBa").resize((w, h), Image.LANCZOS).convert("RGBA")


def barra(w, h, color):
    """De fabrica va del naranja al rosado; con otro logo, de su color claro a su color"""
    from PIL import Image
    a, b = ((255, 178, 92), (226, 80, 120)) if color.lower() == FABRICA["logo"] else (mezcla(rgb(color), (255, 255, 255), .55), mezcla(rgb(color), (255, 255, 255), .12)); g = Image.new("RGBA", (w, h))
    for x in range(w): g.paste(mezcla(a, b, x / (w - 1)) + (255,), (x, 0, x + 1, h))
    g.putalpha(pastilla(w, h, (255, 255, 255, 255)).getchannel("A")); return g


def degradado(d, w=1, h=1080):
    from PIL import Image
    a, b = fondo(d); g = Image.new("RGB", (1, h)); [g.putpixel((0, y), mezcla(a, b, y / (h - 1))) for y in range(h)]; return g.resize((w, h))


def titulo(d, archivo=None):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    if not d["texto"]: return Image.new("RGBA", (2, 2), (0, 0, 0, 0))
    a = archivo or familias().get(d["letra"]) or RAIZ + "/usr/share/fonts/truetype/onda/Onest.ttf"; tam = d["tam"]
    while True:
        f = ImageFont.truetype(a, tam)
        try: f.set_variation_by_axes([600] + [x["default"] for x in f.get_variation_axes()[1:]])
        except OSError: pass
        x0, y0, x1, y1 = f.getbbox(d["texto"])
        if x1 - x0 <= 1500 or tam <= 18: break
        tam -= 2
    w, h = x1 - x0 + 40, y1 - y0 + 40; m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text((20 - x0, 20 - y0), d["texto"], font=f, fill=255)
    s = Image.new("RGBA", (w, h), (0, 0, 0, 0)); s.putalpha(m.filter(ImageFilter.GaussianBlur(5)).point(lambda v: v * 120 // 255)); t = Image.new("RGBA", (w, h), rgb(d["color"]) + (0,)); t.putalpha(m); return Image.alpha_composite(s, t)


def guarda(i, donde, **k): i.save(donde + ".nuevo", "PNG", **k); os.replace(donde + ".nuevo", donde)
def dibuja(d, archivo=None):
    from PIL import Image
    l = logo(176, d["logo"], 72); t = titulo(d, archivo); r = pastilla(320, 8, (255, 255, 255, 46)); b = barra(320, 8, d["logo"])
    for c in (P, S):
        for n, i in (("logo", l), ("riel", r), ("barra", b), ("titulo", t), ("fondo", degradado(d))): guarda(i, f"{c}/{n}.png", optimize=True)
    # Lo que GRUB deja puesto mientras carga el sistema: igual al primer cuadro de la pantalla de carga
    g = degradado(d, 1920).convert("RGBA"); g.alpha_composite(l, (960 - l.width // 2, 480 - l.height // 2)); g.alpha_composite(r, (800, 630)); g.alpha_composite(t, (960 - t.width // 2, 960 - t.height // 2)); guarda(g.convert("RGB"), G + "/carga.png", optimize=True)
    if os.path.exists(G + "/limpio.jpg"):      # el menu: su paisaje, con el logo encima
        f = Image.open(G + "/limpio.jpg").convert("RGBA"); l = logo(150, d["logo"], 60); f.alpha_composite(l, (960 - l.width // 2, 265 - l.height // 2)); guarda(f.convert("RGB"), G + "/fondo.png")


def fase(t): print(json.dumps({"fase": t}, ensure_ascii=False), flush=True)
def mete():
    """La pantalla de carga viaja dentro del arranque: hay que meterla de nuevo."""
    h = hashlib.sha256()
    for n in sorted(os.listdir(P)):
        with open(f"{P}/{n}", "rb") as f: h.update(f.read())
    h = h.hexdigest()[:32]; m = "/var/lib/onda/carga"
    try: igual = open(m).read().strip() == h
    except OSError: igual = False
    if igual or os.path.isdir("/run/live"): return
    if subprocess.run(["update-initramfs", "-u", "-k", "all"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900).returncode: raise Mal("No se pudo guardar en el arranque. Quedó como estaba")
    os.makedirs("/var/lib/onda", exist_ok=True)
    with open(m, "w") as f: f.write(h)


def menu():
    try:
        with open("/etc/onda/menu") as f: return f.read().strip() == "si"
    except OSError: return False
def windows():
    """El numero de Windows en la lista de la placa."""
    try: t = subprocess.run(["efibootmgr"], capture_output=True, text=True, timeout=15).stdout
    except (OSError, subprocess.TimeoutExpired): return ""
    m = re.search(r"^Boot([0-9A-F]{4})\*?\s+Windows Boot Manager", t, re.M | re.I); return m[1] if m else ""


def main(a):
    if a == ["estado"]: return {**lee(), "fabrica": FABRICA, "propio": os.path.exists(CFG), "menu": menu(), "windows": bool(windows())}
    if a in (["menu", "si"], ["menu", "no"]):
        if os.geteuid(): r = subprocess.run(["pkexec", "/usr/lib/onda/encendido.py", *a]); sys.exit(0 if r.returncode in (0, 1) else (print(json.dumps({"error": "No se cambió: faltó autorizarlo con la clave"}, ensure_ascii=False)) or 1))
        os.makedirs("/etc/onda", exist_ok=True)
        with open("/etc/onda/menu", "w") as f: f.write(a[1] + "\n")
        if subprocess.run(["update-grub"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300).returncode: raise Mal("No se pudo cambiar el menú")
        return {"menu": menu()}
    if a == ["windows"]:
        if os.geteuid(): sys.exit(subprocess.run(["pkexec", "/usr/lib/onda/encendido.py", "windows"]).returncode)
        n = windows()
        if not n: raise Mal("No encontré Windows en esta PC")
        if subprocess.run(["efibootmgr", "-q", "-n", n], timeout=20).returncode: raise Mal("La placa no aceptó el cambio")
        subprocess.run(["systemctl", "reboot"]); return {"listo": True}
    if a == ["letras"]: return sorted(familias(), key=str.lower)
    if a == ["rehace"]:
        if os.path.exists(CFG): dibuja(lee())
        return {}
    if a in (["pon"], ["defecto"]):
        d = dict(FABRICA)
        if a == ["pon"]:
            try: d = json.loads(sys.stdin.read(4000))
            except ValueError: raise Mal("No entendí") from None
            if not isinstance(d, dict): raise Mal("No entendí")
            d = revisa(d)
            if d["texto"] and d["letra"] not in familias(): raise Mal("Esa letra no está instalada para toda la PC")
        if os.geteuid():
            r = subprocess.run(["pkexec", "/usr/lib/onda/encendido.py", *a], input=json.dumps(d).encode()); sys.exit(0 if r.returncode in (0, 1) else (print(json.dumps({"error": "No se cambió: faltó autorizarlo con la clave"}, ensure_ascii=False)) or 1))
        antes = lee(); fase("Dibujando"); dibuja(d)
        if d == FABRICA:
            if os.path.exists(CFG): os.unlink(CFG)
        else:
            os.makedirs(os.path.dirname(CFG), exist_ok=True)
            with open(CFG + ".nuevo", "w", encoding="utf-8") as f: json.dump(d, f, ensure_ascii=False)
            os.replace(CFG + ".nuevo", CFG)
        fase("Guardándolo en el arranque. Tarda cerca de un minuto")
        try: mete()
        except Mal: dibuja(antes); raise
        return {**d, "listo": True}
    print(__doc__); sys.exit(2)


if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
