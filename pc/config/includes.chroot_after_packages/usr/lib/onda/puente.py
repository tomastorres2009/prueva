#!/usr/bin/python3 -I
"""Cuando un programa de afuera quiere abrir los ajustes de KDE, aqui se cambia por la pagina de Ajustes que hace lo mismo.
Llega por /usr/local/bin/systemsettings y kcmshell6 (que van antes que los de verdad) y por las direcciones systemsettings://."""
import os, re, subprocess, sys
PAGINA = {
    "about-distro": "acerca", "energyinfo": "bateria", "updates": "actualizar", "access": "acceso", "activities": "dock", "kwin_virtualdesktops": "gestos", "autostart": "n-inicio", "bluetooth": "z-red", "bolt": "z-usb", "disks": "espacio", "kup": "d-copias",
    "clock": "fecha", "regionandlang": "fecha", "colors": "apariencia", "lookandfeel": "apariencia", "desktoptheme": "apariencia", "style": "apariencia", "breezedecoration": "estilo", "kwindecoration": "estilo", "fonts": "apariencia", "fontinst": "apariencia", "icons": "temas", "wallpaper": "apariencia",
    "cursortheme": "puntero", "mouse": "puntero", "touchpad": "puntero", "tablet": "puntero", "touchscreen": "gestos", "kwin_effects": "animaciones", "workspace": "animaciones", "plymouth": "encendido", "splashscreen": "encendido", "sddm": "bloqueo", "smserver": "encendido",
    "screenlocker": "bloqueo", "kwallet": "cuenta", "kwalletconfig": "cuenta", "users": "cuenta", "feedback": "b-privacidad", "recentFiles": "b-privacidad", "baloofile": "b-privacidad", "plasmasearch": "b-privacidad", "krunnersettings": "b-privacidad", "trash": "b-limpieza",
    "componentchooser": "apps", "filetypes": "apps", "webshortcuts": "apps", "firewall": "d-red", "proxy": "red", "netpref": "red", "networkmanagement": "red", "kdeconnect": "celular", "keyboard": "teclado", "virtualkeyboard": "teclado", "spellchecking": "teclado", "keys": "atajos",
    "kwinoptions": "teclado", "kwintabbox": "teclado", "kwin_scripts": "teclado", "kwinrules": "teclado", "kscreen": "pantalla", "kgamma": "pantalla", "nightlight": "pantalla", "kwinxwayland": "pantalla", "notifications": "avisos", "powerdevilprofilesconfig": "bateria", "mobile_power": "bateria",
    "printer_manager": "impresoras", "pulseaudio": "k-sonido", "soundtheme": "k-sonido", "gamecontroller": "mando" }


def pagina(l):
    """La primera palabra que nombre un modulo de KDE manda; si no se conoce, el comienzo de Ajustes."""
    for a in l:
        m = re.search(r"kcm[_.]?([A-Za-z_-]+)", a)
        if m and m[1] in PAGINA: return PAGINA[m[1]]
    return ""


def atajo(l):
    """Una app pidio un atajo para toda la PC: ya quedo puesto, no hace falta una ventana. Solo se cuenta."""
    m = next((m for m in (re.match(r"systemsettings:/*kcm_keys/(.+)$", a) for a in l) if m), None)
    if not m: return False
    n = re.sub(r"[^\w .-]", "", m[1])[:80]
    sys.path.insert(0, "/usr/lib/onda")
    for d in (os.path.expanduser("~/.local/share/applications"), "/var/lib/flatpak/exports/share/applications", "/usr/share/applications"):
        try: t = open(os.path.join(d, n.removesuffix(".desktop") + ".desktop"), encoding="utf-8").read().split("\n[Desktop Action")[0]
        except OSError: continue
        x = re.search(r"^Name\[es\]=(.+)$", t, re.M) or re.search(r"^Name=(.+)$", t, re.M)
        if x: n = x[1]
        break
    subprocess.run(["notify-send", "-a", "Ajustes", "-i", "preferences-system", "--", f"{n} puso un atajo de teclado", "Lo cambias o lo quitas en Ajustes, Atajos"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
    return True


if __name__ == "__main__":
    l = sys.argv[1:]
    if "--list" in l or "--version" in l or "--help" in l: os.execv("/usr/bin/" + os.environ.get("ONDA_PUENTE", "systemsettings"), ["systemsettings", *l])
    if not atajo(l): os.execv("/usr/bin/onda-ajustes", ["onda-ajustes", *filter(None, [pagina(l)])])
