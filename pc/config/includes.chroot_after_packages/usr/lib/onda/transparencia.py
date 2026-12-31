#!/usr/bin/python3 -I
"""Cuanto se ve a traves del vidrio: ventanas, barra, menus y programas, con un solo numero.

transparencia.py pon N | rehace | lee      N de 0 (casi solido) a 100 (casi invisible); 50 es el de fabrica
La barra y los menus toman su tinte del tema: el que elige la persona es una copia con otro tinte en su carpeta, que gana a la del sistema.
"""
import gzip, os, re, shutil, subprocess, sys, time
CASA = os.path.expanduser("~"); TEMAS = CASA + "/.local/share/plasma/desktoptheme"; KV = CASA + "/.config/Kvantum"; DE = "/usr/share/plasma/desktoptheme"; KDE = "/usr/share/Kvantum"
def corre(*a): return subprocess.run(a, capture_output=True, text=True, timeout=20).stdout.strip()
def lee(archivo, grupo, clave, si_no=""): return corre("kreadconfig6", "--file", archivo, "--group", grupo, "--key", clave, "--default", si_no)
def pon(archivo, grupo, clave, v, *mas): corre("kwriteconfig6", *mas, "--file", archivo, "--group", grupo, "--key", clave, str(v))


def entre(n, solido, medio, claro):
    """Tres puntos: 0, 50 y 100. En 50 queda lo de fabrica, exacto."""
    return solido + (medio - solido) * n / 50 if n <= 50 else medio + (claro - medio) * (n - 50) / 50


def cual():
    try: return max(0, min(100, round(float(lee("ondarc", "Vidrio", "transparencia", "50")))))
    except ValueError: return 50


def tema(n):
    for t in ("onda", "onda-claro"):
        d = f"{TEMAS}/{t}"; shutil.rmtree(d, ignore_errors=True)
        if n == 50: continue
        shutil.copytree(f"{DE}/{t}", d)
        for b, _, fs in os.walk(d):
            if os.path.relpath(b, d).split("/")[0] in ("solid", "opaque"): continue      # los que piden ser solidos lo siguen siendo
            for f in fs:
                if f not in ("background.svgz", "panel-background.svgz", "tooltip.svgz", "translucentbackground.svgz"): continue
                with gzip.open(f"{b}/{f}", "rt", encoding="utf-8") as g: s = g.read()
                # Solo el tinte: tiene color propio. El borde (blanco) y las guias (negro, invisibles) quedan igual.
                def otra(m):
                    a = float(re.search(r'fill-opacity="([\d.]+)"', m[0])[1])
                    if a == 0 or re.search(r'fill="#(fff|000|f0f|0ff)"', m[0]): return m[0]
                    return re.sub(r'fill-opacity="[\d.]+"', 'fill-opacity="%.3f"' % entre(n, .95, a, a * (.7 if t == "onda-claro" else .12)), m[0])   # en claro el texto es oscuro: con menos fondo no se lee
                s = re.sub(r"<[^>]*fill-opacity=[^>]*>", otra, s)
                with gzip.open(f"{b}/{f}", "wt", encoding="utf-8") as g: g.write(s)
        # Plasma guarda los temas ya dibujados y los reconoce por su version.
        with open(d + "/metadata.json", encoding="utf-8") as g: s = g.read()
        with open(d + "/metadata.json", "w", encoding="utf-8") as g: g.write(re.sub(r'("Version": *"[^"]*)"', r'\g<1>.%d"' % n, s))
    for t in ("Onda", "OndaClaro"):
        d = f"{KV}/{t}"; shutil.rmtree(d, ignore_errors=True)
        if n == 50 or not os.path.isdir(f"{KDE}/{t}"): continue
        os.makedirs(KV, exist_ok=True); shutil.copytree(f"{KDE}/{t}", d); f = f"{d}/{t}.kvconfig"
        with open(f, encoding="utf-8") as g: s = g.read()
        for k, claro in (("reduce_window_opacity", 74 if t == "Onda" else 60), ("reduce_menu_opacity", 64 if t == "Onda" else 50)):
            s = re.sub(rf"(?m)^{k}=(\d+)", lambda m: f"{k}={round(entre(n, 4, int(m[1]), claro))}", s)
        with open(f, "w", encoding="utf-8") as g: g.write(s)


def reglas(n):
    for k, solido, medio, claro in (("opacityactive", 100, 88, 70), ("opacityinactive", 100, 84, 64)): pon("kwinrulesrc", "onda-vidrio", k, round(entre(n, solido, medio, claro)))


def avisa():
    """Que lo que ya esta abierto se vuelva a pintar."""
    corre("dbus-send", "--session", "--type=method_call", "--dest=org.kde.KWin", "/KWin", "org.kde.KWin.reconfigure")
    t = lee("plasmarc", "Theme", "name", "onda")
    if t in ("onda", "onda-claro"):          # solo se da por enterada si el nombre cambia: pasa un momento por una copia igual, asi no parpadea
        paso = f"{TEMAS}/onda-paso"; shutil.rmtree(paso, ignore_errors=True); shutil.copytree(f"{TEMAS}/{t}" if os.path.isdir(f"{TEMAS}/{t}") else f"{DE}/{t}", paso)
        with open(paso + "/metadata.json", encoding="utf-8") as g: s = g.read()
        with open(paso + "/metadata.json", "w", encoding="utf-8") as g: g.write(re.sub(r'("Id": *)"[^"]*"', r'\1"onda-paso"', s, count=1))
        try: pon("plasmarc", "Theme", "name", "onda-paso", "--notify"); time.sleep(1.2)
        finally: pon("plasmarc", "Theme", "name", t, "--notify")
        time.sleep(1.2); shutil.rmtree(paso, ignore_errors=True)
    corre("dbus-send", "--session", "--type=signal", "/KGlobalSettings", "org.kde.KGlobalSettings.notifyChange", "int32:2", "int32:0")
    corre("dbus-send", "--session", "--type=signal", "/org/onda/Ajustes", "org.onda.Ajustes.cambio")


def main(a):
    if a == ["lee"]: print(cual())
    elif a == ["rehace"]:                     # al entrar: si Onda se actualizo, la copia sale del tema nuevo
        if cual() != 50: tema(cual())
    elif len(a) == 2 and a[0] == "pon" and a[1].isdigit() and int(a[1]) <= 100:
        n = int(a[1]); pon("ondarc", "Vidrio", "transparencia", n); tema(n)
        if lee("kwinrc", "Plugins", "forceblurEnabled", "true") == "true": reglas(n)
        avisa()
    else: return 2
    return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
