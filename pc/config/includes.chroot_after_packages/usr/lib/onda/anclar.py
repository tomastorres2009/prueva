#!/usr/bin/python3
"""Pone o quita una app de la pantalla de inicio o de la barra: anclar.py poner|quitar inicio|barra ID

Lo usan el cajon (clic derecho) y Esparki. Dice «ok», «ya» si no habia nada que cambiar, o sale con error.
"""
import json, os, re, subprocess, sys

BASES = [os.path.expanduser("~/.local/share"), os.path.expanduser("~/.local/share/flatpak/exports/share"), "/usr/local/share", "/var/lib/flatpak/exports/share", "/usr/share"]


def archivo(idd):
    for b in BASES:
        f = f"{b}/applications/{idd}.desktop"
        if os.path.isfile(f): return f


def inicio(poner, idd):
    d = subprocess.run(["xdg-user-dir", "DESKTOP"], capture_output=True, text=True).stdout.strip()
    if not d or d == os.path.expanduser("~"): d = os.path.expanduser("~/Escritorio")
    f = f"{d}/{idd}.desktop"
    if not poner:
        if not os.path.lexists(f): return "ya"
        os.unlink(f); return "ok"   # es un enlace: la app sigue instalada
    if os.path.lexists(f): return "ya"
    os.makedirs(d, exist_ok=True); os.symlink(archivo(idd), f); return "ok"


GUION = """var u = %s, pon = %s, r = "nada";
panels().forEach(function (p) { p.widgets("org.kde.plasma.icontasks").forEach(function (t) {
  t.currentConfigGroup = ["General"]; var l = String(t.readConfig("launchers", "")).split(",").filter(function (x) { return x; });
  var i = l.indexOf(u); if ((i >= 0) === pon) { r = "ya"; return; }
  if (pon) l.push(u); else l.splice(i, 1);
  t.writeConfig("launchers", l); t.reloadConfig(); r = "ok"; }) }); print(r)"""


def barra(poner, idd):
    import dbus
    o = dbus.SessionBus().get_object("org.kde.plasmashell", "/PlasmaShell", introspect=False)
    return str(o.evaluateScript(GUION % (json.dumps(f"applications:{idd}.desktop"), "true" if poner else "false"), dbus_interface="org.kde.PlasmaShell")).strip()


def main(a):
    if len(a) != 3 or a[0] not in ("poner", "quitar") or a[1] not in ("inicio", "barra"): return 2
    idd = a[2].removeprefix("applications:").removesuffix(".desktop")
    if not re.fullmatch(r"[\w.+-]+", idd) or (a[0] == "poner" and not archivo(idd)): return 1
    r = (inicio if a[1] == "inicio" else barra)(a[0] == "poner", idd); print(r)
    return 0 if r in ("ok", "ya") else 1


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
