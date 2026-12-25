#!/usr/bin/python3
"""Cuanto se mueve Onda.  animaciones.py cual | pon todo|medio|poco|nada"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import modos
NOMBRE = {"todo": "completas", "medio": "equilibradas", "poco": "ligeras", "nada": "ninguna"}
DOCK = "panels().forEach(function(p) { p.widgets('org.kde.plasma.icontasks').forEach(function(t) { t.currentConfigGroup = ['General']; "


def si(g, k, d): return modos.lee("kwinrc", g, k, d).lower() == "true"
def efecto(n, v): modos.pon("kwinrc", "Plugins", n + "Enabled", bool(v)); modos.avisa("org.kde.KWin", "/Effects", "org.kde.kwin.Effects", "loadEffect" if v else "unloadEffect", n)
def cual():
    if float(modos.lee("kdeglobals", "KDE", "AnimationDurationFactor", "1") or 1) == 0: return "nada"
    v, g, r = si("Plugins", "forceblurEnabled", "true"), si("Plugins", "wobblywindowsEnabled", "true"), modos.plasma(DOCK + "print(String(t.readConfig('ondaRebota', true))) }) })") != "false"
    return {(True, True, True): "todo", (True, False, False): "medio", (False, False, False): "poco"}.get((v, g, r), "")


def pon(n):
    modos.pon("kdeglobals", "KDE", "AnimationDurationFactor", 0 if n == "nada" else 1)
    efecto("wobblywindows", n == "todo"); efecto("magiclamp", n in ("todo", "medio")); efecto("squash", n == "poco")
    try: modos.plasma(DOCK + f"t.writeConfig('ondaRebota', {'true' if n == 'todo' else 'false'}); t.reloadConfig() }}) }})")
    except modos.NoContesta: pass
    v = n in ("todo", "medio")
    if v != si("Plugins", "forceblurEnabled", "true"): modos.corre("/usr/lib/onda/vidrio.sh", "si" if v else "no")
    modos.corre("dbus-send", "--session", "--type=signal", "/KGlobalSettings", "org.kde.KGlobalSettings.notifyChange", "int32:3", "int32:0"); modos.avisa("org.kde.KWin", "/KWin", "org.kde.KWin", "reconfigure")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["cual"]: r = {"nivel": cual()}
    elif len(a) == 2 and a[0] == "pon" and a[1] in NOMBRE: pon(a[1]); r = {"nivel": a[1]}
    else: print(__doc__); sys.exit(2)
    r["nombre"] = NOMBRE.get(r["nivel"], "a tu gusto"); print(json.dumps(r, ensure_ascii=False))
