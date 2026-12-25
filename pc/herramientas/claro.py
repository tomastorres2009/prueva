#!/usr/bin/env python3
"""Saca del tema oscuro su par claro: colores de KDE, marcos de Plasma, ventanas (Kvantum) e iconos. Uso: claro.py RAIZ_INCLUDES"""
import gzip, json, os, re, shutil, sys
R = sys.argv[1]; sys.path.insert(0, R + "/usr/lib/onda"); sys.dont_write_bytecode = True
from colores_claro import claro
hexa = re.compile(r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6})(?![0-9a-fA-F])")
par = lambda h: claro(h)
# KDE
T = {"Window": ("244,238,243", "236,228,235"), "View": ("252,249,251", "244,238,243"), "Button": ("235,226,234", "226,215,226"), "Tooltip": ("252,249,251", "244,238,243"), "Header": ("240,233,239", "232,223,231"), "Complementary": ("244,238,243", "236,228,235")}
def esquema(t):
    v = []; g = ""
    for l in t.split("\n"):
        if m := re.match(r"\[Colors:(\w+)\]", l): g = m[1]
        elif l.startswith("["): g = ""
        k, _, x = l.partition("=")
        if g in T and k in ("BackgroundNormal", "BackgroundAlternate"): l = f"{k}={T[g][k != 'BackgroundNormal']}"
        elif g and g != "Selection" and k.startswith("Foreground"):
            l = k + "=" + {"ForegroundNormal": "42,22,52", "ForegroundInactive": "110,92,116", "ForegroundActive": "178,62,20", "ForegroundLink": "18,96,168", "ForegroundNegative": "178,32,32", "ForegroundNeutral": "146,92,0", "ForegroundPositive": "24,116,60", "ForegroundVisited": "108,62,176"}.get(k, x)
        elif k in ("ColorScheme", "Name") and x == "Onda": l = k + "=OndaClaro"
        elif k == "activeBackground": l = "activeBackground=240,233,239,150"
        elif k == "inactiveBackground": l = "inactiveBackground=236,228,235,170"
        elif k == "activeForeground": l = "activeForeground=42,22,52"
        elif k == "inactiveForeground": l = "inactiveForeground=110,92,116"
        v.append(l)
    return "\n".join(v)
c = R + "/usr/share/color-schemes/"; t = esquema(open(c + "Onda.colors").read()); open(c + "OndaClaro.colors", "w").write(t)
# Plasma
for n in ("onda", "onda-solido"):
    a, b = (f"{R}/usr/share/plasma/desktoptheme/{x}" for x in (n, n + "-claro")); shutil.rmtree(b, True); shutil.copytree(a, b)
    for d, _, fs in os.walk(b):
        for f in fs:
            p = os.path.join(d, f)
            if f.endswith(".svgz"):
                s = gzip.open(p, "rt").read()
                # el tinte ciruela pasa a casi blanco y mas lleno; los velos blancos de las tareas, a tinta suave
                s = s.replace("#3a1545", "#f8f3f7"); s = re.sub(r'fill="#f8f3f7" fill-opacity="([\d.]+)"', lambda m: f'fill="#f8f3f7" fill-opacity="{min(1, float(m[1]) + .3):.2f}"', s)
                if f in ("tasks.svgz", "viewitem.svgz"): s = re.sub(r'fill="#(?:ffffff|fff)" fill-opacity="([\d.]+)"', lambda m: f'fill="#2a1634" fill-opacity="{float(m[1]) * .55:.3f}"', s)
                with gzip.GzipFile(p, "wb", mtime=0) as z: z.write(s.encode())
            elif f == "colors": s = esquema(open(p).read()); open(p, "w").write(s)
            elif f == "metadata.json": j = json.load(open(p)); j["KPlugin"]["Id"] += "-claro"; j["KPlugin"]["Name"] += " claro"; json.dump(j, open(p, "w"), ensure_ascii=False)
# Kvantum: «OndaClaro» con vidrio y «OndaClaroDark» solido, como los oscuros
a, b = R + "/usr/share/Kvantum/Onda", R + "/usr/share/Kvantum/OndaClaro"; shutil.rmtree(b, True); os.makedirs(b)
for v in ("", "Dark"):
    for e in ("svg", "kvconfig"):
        s = open(f"{a}/Onda{v}.{e}").read(); s = hexa.sub(lambda m: par(m[0]), s)
        if e == "kvconfig": s = s.replace("highlight.text.color=#2a1634", "highlight.text.color=#ffffff").replace("reduce_window_opacity=52", "reduce_window_opacity=34").replace("reduce_menu_opacity=40", "reduce_menu_opacity=22")
        if e == "kvconfig":
            sec = ""; o = []
            for l in s.split("\n"):
                if l.startswith("["): sec = l.strip("[]")
                k = l.partition("=")[0]
                if k.startswith("text.") and k.endswith("color") or k in ("disabled.text.color", "tooltip.text.color", "progress.indicator.text.color"):
                    vidrio = sec in ("MenuItem", "MenuBarItem", "ItemView", "Menu", "MenuBar", "Tab", "HeaderSection", "Toolbar", "TitleBar", "Dock")
                    l = k + "=" + ("#2a163480" if "disabled" in k else "#2a1634" if vidrio or not re.search("press|toggle", k) else "#ffffff")
                o.append(l)
            s = "\n".join(o)
        open(f"{b}/OndaClaro{v}.{e}", "w").write(s)
# Iconos: los mismos, con los de la bandeja en tinta oscura
p = R + "/usr/share/icons/OndaClaro"; os.makedirs(p, exist_ok=True)
open(p + "/index.theme", "w").write(open(R + "/usr/share/icons/Onda/index.theme").read().replace("Name=Onda", "Name=Onda claro").replace("Papirus-Dark,breeze-dark", "Papirus-Light,breeze"))
if not os.path.islink(p + "/scalable"): os.symlink("../Onda/scalable", p + "/scalable")
