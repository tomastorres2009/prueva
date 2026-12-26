#!/usr/bin/python3
"""Ajustes como recien instalados, sin tocar archivos, apps ni cuentas. Los de antes se guardan y se puede volver a ellos.

estreno.py estado | pide | vuelve | nada
estreno.py hace      lo corre la sesion al entrar, antes de que KDE lea nada (plasma-workspace/env/00-onda-estreno.sh)
"""
import glob, json, os, shutil, sys, time
CASA = os.path.expanduser("~"); MARCA = f"{CASA}/.config/onda/estreno"; ANTES = f"{CASA}/.local/share/onda/ajustes-antes"
# Como se ve y se maneja el escritorio. Lo que la persona creo (temas, modos, rutinas, notas, claves, cuentas) no esta en la lista.
QUE = [".config/" + x for x in ("plasma*", "kwin*", "kdeglobals", "kdedefaults", "kglobalshortcutsrc", "onda/atajos", "ondarc", "onda-aspecto.json", "onda/sonido.json", "onda/sonido.conf", "onda/hz", "kscreenlockerrc", "ksmserverrc", "kcminputrc", "kxkbrc",
       "konsolerc", "dolphinrc", "krunnerrc", "klipperrc", "kaccessrc", "powerdevilrc", "powermanagementprofilesrc", "breezerc", "gtk-3.0", "gtk-4.0", "gtkrc", "gtkrc-2.0", "xsettingsd", "Kvantum", "kded*rc", "ksplashrc", "Trolltech.conf")] + [".local/share/kscreen", ".local/share/konsole"]


def lista(raiz): return sorted({r for p in QUE for r in glob.glob(os.path.join(glob.escape(raiz), p)) if os.path.lexists(r)})
def guardados(): return sorted(x for x in (os.listdir(ANTES) if os.path.isdir(ANTES) else ()) if os.path.isdir(f"{ANTES}/{x}"))
def pedido():
    try:
        with open(MARCA) as f: return f.read().strip()
    except OSError: return ""
def estado(): g = guardados(); return {"pedido": pedido(), "antes": g[-1] if g else ""}
def pide(que):
    if que == "vuelve" and not guardados(): return {**estado(), "error": "No hay ajustes guardados de antes"}
    os.makedirs(os.path.dirname(MARCA), exist_ok=True)
    with open(MARCA, "w") as f: f.write(que)
    return estado()
def nada():
    if os.path.exists(MARCA): os.unlink(MARCA)
    return estado()


def mueve(l, de, a):
    for r in l:
        d = os.path.join(a, os.path.relpath(r, de)); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.move(r, d)
def hace():
    """Primero se quita el pedido: si algo falla, la proxima vez entra normal."""
    q = pedido(); g = guardados(); nada()
    if q not in ("nuevos", "vuelve") or q == "vuelve" and not g: return estado()
    b = time.strftime("%Y-%m-%d %H.%M.%S"); b += "" if b not in g else " b"; mueve(lista(CASA), CASA, f"{ANTES}/{b}")
    if q == "vuelve": mueve(lista(f"{ANTES}/{g[-1]}"), f"{ANTES}/{g[-1]}", CASA); shutil.rmtree(f"{ANTES}/{g[-1]}")
    else:
        for d, _, fs in os.walk("/etc/skel/.config"):   # lo que trae una cuenta nueva
            for x in fs:
                n = os.path.join(CASA, os.path.relpath(os.path.join(d, x), "/etc/skel"))
                if not os.path.lexists(n): os.makedirs(os.path.dirname(n), exist_ok=True); shutil.copyfile(os.path.join(d, x), n)
    for x in guardados()[:-3]: shutil.rmtree(f"{ANTES}/{x}")   # quedan los tres ultimos
    return estado()


if __name__ == "__main__":
    a = sys.argv[1:]; F = {"estado": estado, "pide": lambda: pide("nuevos"), "vuelve": lambda: pide("vuelve"), "nada": nada, "hace": hace}
    if len(a) != 1 or a[0] not in F: sys.exit(__doc__)
    r = F[a[0]](); print(json.dumps(r, ensure_ascii=False)); sys.exit("error" in r)
