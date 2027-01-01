#!/usr/bin/python3 -I
"""Claro u oscuro en todo a la vez: apps de Onda, barra, menus, programas de KDE, GTK y los navegadores.

aspecto.py estado | claro | oscuro | solo si|no | horas HH:MM HH:MM | fondo no|hora|clima | color si|no | revisa      (JSON)
«solo» cambia con el dia: claro desde la primera hora, oscuro desde la segunda. Lo revisa un reloj cada pocos minutos.
"""
import datetime, fcntl, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modos
CASA = os.path.expanduser("~/.config/onda-aspecto.json")


def mio():
    try:
        with open(CASA) as f: d = json.load(f)
    except (OSError, ValueError): d = {}
    return {"solo": False, "de": "06:30", "a": "18:00", "fondo": "no", "color": False, **{k: v for k, v in d.items() if k in ("solo", "de", "a", "mano", "fondo", "color", "puesto")}}
def guarda(d):
    with open(CASA + ".n", "w") as f: json.dump(d, f)
    os.replace(CASA + ".n", CASA)
def es_claro(): return modos.lee("kdeglobals", "General", "ColorScheme", "Onda") == "OndaClaro"
def toca(d):
    h = datetime.datetime.now().strftime("%H:%M"); a, b = d["de"], d["a"]
    return a <= h < b if a <= b else not (b <= h < a)


def pone(claro):
    vidrio = modos.lee("kwinrc", "Plugins", "forceblurEnabled", "true") == "true"
    c = [int(x) for x in (modos.lee("kdeglobals", "Colors:Window", "DecorationFocus") or "226,80,58").split(",")[:3]]
    # Kvantum lee su propio archivo; al cambiar el estilo las apps abiertas se repintan
    k = os.path.expanduser("~/.config/Kvantum/kvantum.kvconfig"); os.makedirs(os.path.dirname(k), exist_ok=True)
    with open(k, "w") as f: f.write("[General]\ntheme=" + ("OndaClaro" if claro else "Onda") + "\n")
    modos.pon("plasmarc", "Theme", "name", ("onda" if vidrio else "onda-solido") + ("-claro" if claro else ""))
    modos.corre("plasma-apply-colorscheme", "OndaClaro" if claro else "Onda"); modos.corre("plasma-apply-colorscheme", "--accent-color", "#%02x%02x%02x" % tuple(c))
    modos.pon("kdeglobals", "Icons", "Theme", __import__("estilo").para(modos.lee("kdeglobals", "Icons", "Theme", "Onda"), claro))   # los que la persona eligio, en su version clara u oscura
    # A los seis grupos: con uno solo, los de la barra (microfono, flecha) se quedaban con el color de antes.
    for i in range(6): modos.corre("dbus-send", "--session", "--type=signal", "/KIconLoader", "org.kde.KIconLoader.iconChanged", f"int32:{i}")
    modos.corre("dbus-send", "--session", "--type=signal", "/KGlobalSettings", "org.kde.KGlobalSettings.notifyChange", "int32:2", "int32:0")
    modos.corre("gsettings", "set", "org.gnome.desktop.interface", "color-scheme", "prefer-light" if claro else "prefer-dark")
    modos.corre("dbus-send", "--session", "--type=signal", "/org/onda/Ajustes", "org.onda.Ajustes.cambio")


W = "file:///usr/share/wallpapers/"; FIJO = "/contents/images/2560x1440.jpg"
CIELOS = {"lago": W + "Onda-Lago" + FIJO, "atardecer": modos.V + "atardecer.mp4", "aurora": modos.V + "aurora.mp4", "neon": modos.V + "neon.mp4"}


def cielo(que):
    """El fondo que toca ahora. Con el clima: lluvia, nubes o despejado; de noche, la aurora."""
    h = datetime.datetime.now().hour
    if h >= 20 or h < 6: return "aurora"
    if que == "clima":
        r = modos.corre("/usr/bin/python3", "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "clima.py"), "trae", espera=40)
        try: k = json.loads(r.stdout)["ahora"]["weather_code"]
        except (ValueError, KeyError, TypeError): k = None
        if k is not None: return "neon" if k >= 51 else "lago" if k >= 2 else "atardecer"
    return "atardecer" if h >= 16 or h < 8 else "lago"


def foto_de(u):
    from urllib.parse import unquote
    r = unquote(u.removeprefix("file://"))
    if os.path.isdir(r): r += FIJO
    if re.search(r"\.(mp4|webm|mkv|mov)$", r, re.I):
        f = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "onda-fondo.jpg"); modos.corre("ffmpeg", "-y", "-loglevel", "error", "-ss", "1", "-i", r, "-frames:v", "1", "-vf", "scale=320:-2", f); r = f
    return r


def color_de(u):
    """El color con mas caracter del fondo, llevado a un tono en el que se lee bien el blanco encima."""
    import colorsys
    from PIL import Image
    try:
        with Image.open(foto_de(u)) as i: i = i.convert("RGB"); i.thumbnail((160, 160)); i = i.quantize(24).convert("RGB"); l = i.getcolors(25600)
    except OSError: return None
    m = None
    for n, (r, g, b) in l:
        H, l_, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255); p = n ** .45 * s ** 1.6 * (1 - abs(l_ - .5) * 1.5)
        if m is None or p > m[0]: m = (p, H, s)
    if m is None or m[2] < .12: return None
    return "#%02x%02x%02x" % tuple(round(v * 255) for v in colorsys.hls_to_rgb(m[1], .47, max(.5, min(.72, m[2]))))


def cielo_y_color(d):
    try: _cielo_y_color(d)
    except modos.NoContesta: pass      # el escritorio esta volviendo: el reloj lo intenta otra vez
def _cielo_y_color(d):
    n = {}
    if d["fondo"] != "no" and d.get("puesto") != (c := cielo(d["fondo"])): n["fondo"] = CIELOS[c]; d["puesto"] = c; guarda(d)
    if n: modos.aplica(n, {})
    if d["color"]:
        h = modos.ahora(); c = color_de(h.get("fondo") or "")
        if c and c != h["color"]: modos.corre("plasma-apply-colorscheme", "--accent-color", c); modos.corre("dbus-send", "--session", "--type=signal", "/org/onda/Ajustes", "org.onda.Ajustes.cambio")


def reloj(d): modos.corre("systemctl", "--user", "enable" if d["solo"] or d["fondo"] != "no" or d["color"] else "disable", "--now", "onda-aspecto.timer")


def main(a):
    d = mio()
    if a == ["estado"]: pass
    elif a in (["claro"], ["oscuro"]):
        q = a[0] == "claro"
        if es_claro() != q: pone(q)
        if d["solo"]: d["mano"] = toca(d); guarda(d)      # lo elegido a mano vale hasta el siguiente cambio de hora
    elif len(a) == 2 and a[0] == "solo" and a[1] in ("si", "no"):
        d["solo"] = a[1] == "si"; d.pop("mano", None); guarda(d); reloj(d)
        if d["solo"] and es_claro() != toca(d): pone(toca(d))
    elif len(a) == 3 and a[0] == "horas" and all(re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", x) for x in a[1:]) and a[1] != a[2]:
        d["de"], d["a"] = a[1:]; d.pop("mano", None); guarda(d)
        if d["solo"] and es_claro() != toca(d): pone(toca(d))
    elif len(a) == 2 and a[0] == "fondo" and a[1] in ("no", "hora", "clima"): d["fondo"] = a[1]; d.pop("puesto", None); guarda(d); reloj(d); cielo_y_color(d)
    elif len(a) == 2 and a[0] == "color" and a[1] in ("si", "no"): d["color"] = a[1] == "si"; guarda(d); reloj(d); cielo_y_color(d)
    elif a == ["revisa"]:
        cielo_y_color(d)
        if d["solo"]:
            t = toca(d)
            if "mano" in d and d["mano"] != t: d.pop("mano"); guarda(d)
            if "mano" not in d and es_claro() != t: pone(t)
    else: return 2
    print(json.dumps({"claro": es_claro(), "solo": d["solo"], "de": d["de"], "a": d["a"], "fondo": d["fondo"], "color": d["color"]})); return 0


if __name__ == "__main__":
    os.makedirs(os.path.dirname(CASA), exist_ok=True)
    with open(CASA + ".llave", "w") as l: fcntl.flock(l, fcntl.LOCK_EX); sys.exit(main(sys.argv[1:]))
