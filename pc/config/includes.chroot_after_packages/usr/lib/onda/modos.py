#!/usr/bin/python3
"""Modos de Onda: un nombre que cambia juntos el aspecto, la barra, la potencia y los avisos.

modos.py lista | cual | pon ID | vuelve | guarda NOMBRE | borra ID          (todo contesta en JSON)

La primera vez que se sale del modo Dia a dia se guarda como estaba cada cosa. Un modo solo dice lo que cambia;
lo demas sale de ahi. Lo que la persona ajuste estando en un modo queda como parte de ese modo.
"""
import datetime, fcntl, json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "esparki"))
import juego
from recado import Fallo, pide
CASA = os.path.expanduser("~/.config/onda-modos.json")
VIDEO = "luisbocanegra.smart.video.wallpaper.reborn"
V = "file:///usr/share/wallpapers/Onda-Videos/"
def apps(*a): return ["applications:" + x + ".desktop" for x in a]

DE_FABRICA = {
    "dia": {"nombre": "Día a día", "dice": "Tu escritorio, como lo dejaste", "glifo": "casa", "tono": "#2f73c4", "cambia": {}},
    "gaming": {"nombre": "Gaming", "dice": "Neón, turbo y tus juegos a la vista", "glifo": "juego", "tono": "#d02a78", "cambia": {
        "fondo": V + "neon.mp4", "color": "#d02a78", "tarjeta": "org.onda.juegos", "turbo": True, "luces": 100, "ancho": 1060, "alto": 72,
        "fijas": apps("onda-gaming", "steam", "com.heroicgameslauncher.hgl", "net.lutris.Lutris", "org.libretro.RetroArch", "com.discordapp.Discord", "com.obsproject.Studio", "com.spotify.Client", "google-chrome", "onda-ajustes")}},
    "programar": {"nombre": "Programar", "dice": "Código, terminal y Claude a mano", "glifo": "term", "tono": "#6b45a8", "cambia": {
        "fondo": V + "aurora.mp4", "color": "#7a55c0", "ancho": 1060,
        "fijas": apps("com.microsoft.VSCode", "org.kde.konsole", "com.anthropic.Claude", "google-chrome", "onda-archivos", "org.kde.kate", "onda-ajustes")}},
    "infraestructura": {"nombre": "Infraestructura", "dice": "Terminal, red y servicios primero", "glifo": "equipo", "tono": "#1787a8", "cambia": {
        "fondo": "file:///usr/share/wallpapers/Onda-Lago/contents/images/2560x1440.jpg", "color": "#2f83c4",
        "fijas": apps("org.kde.konsole", "onda-internet", "onda-defensa", "onda-tareas", "com.microsoft.VSCode", "google-chrome", "onda-archivos", "onda-ajustes")}},
    "seguridad": {"nombre": "Máxima seguridad", "dice": "Se bloquea rápido y apaga lo que no usas", "glifo": "escudo", "tono": "#1f8a66", "cambia": {
        "fondo": "file:///usr/share/wallpapers/Onda-Aurora/contents/images/2560x1440.jpg", "color": "#2b8570", "bloqueo": 2, "bluetooth": False, "llamado": False,
        "fijas": apps("onda-defensa", "google-chrome", "onda-archivos", "org.kde.konsole", "onda-ajustes")}},
}


class NoContesta(Exception): pass


def corre(*o, espera=20):
    try: return subprocess.run(o, capture_output=True, text=True, timeout=espera)
    except (OSError, subprocess.TimeoutExpired) as e: return subprocess.CompletedProcess(o, 1, "", str(e))
def lee(f, g, k, d=""): return corre("kreadconfig6", "--file", f, *sum((["--group", x] for x in g.split(">")), []), "--key", k, "--default", d).stdout.strip()
def pon(f, g, k, v): corre("kwriteconfig6", "--notify", "--file", f, *sum((["--group", x] for x in g.split(">")), []), "--key", k, *(["--type", "bool", str(v).lower()] if isinstance(v, bool) else [str(v)]))


def plasma(guion):
    for _ in range(50):      # si el escritorio se esta cerrando y volviendo (barra.py), se espera
        try:
            if pide("org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus", "NameHasOwner", "org.kde.plasmashell"): break
        except Fallo: break
        time.sleep(.5)
    try: return str(pide("org.kde.plasmashell", "/PlasmaShell", "org.kde.PlasmaShell", "evaluateScript", guion, espera=30) or "").strip()
    except Fallo as e: print(e, file=sys.stderr); raise NoContesta from None


def avisa(*a):
    try: pide(*a)
    except Fallo: pass


# Plasma puede tener escritorios de otra actividad o de una pantalla que ya no esta: solo cuenta el que se ve.
VISTO = "(desktops().filter(function(d) { return d.screen >= 0 })[0] || desktops()[0])"
BARRA = "var P = panels().filter(function(p) { return p.widgets('org.kde.plasma.icontasks').length })[0]; "
LEE = BARRA + "var d = " + VISTO + """, T = P ? P.widgets('org.kde.plasma.icontasks')[0] : null, o = {};
d.currentConfigGroup = ['Wallpaper', d.wallpaperPlugin, 'General'];
o.fondo = d.wallpaperPlugin === '%s' ? (function() { try { return JSON.parse(String(d.readConfig('VideoUrls', '[]')))[0].filename } catch (e) { return '' } })() : String(d.readConfig('Image', ''));
o.tarjeta = ['org.onda.equipo', 'org.onda.juegos'].filter(function(t) { return d.widgets(t).length })[0] || '';
if (P) { o.ancho = P.lengthMode === 'custom' ? P.maximumLength : P.lengthMode === 'fit' ? 'fit' : 'fill'; o.alto = P.height; o.flota = !!P.floating; o.oculta = String(P.hiding) }
if (T) { T.currentConfigGroup = ['General']; o.fijas = String(T.readConfig('launchers', '')) }
print(encodeURIComponent(JSON.stringify(o)));""" % VIDEO


def ahora():
    from urllib.parse import unquote
    o = json.loads(unquote(plasma(LEE)))
    if "fijas" in o: o["fijas"] = [x for x in o["fijas"].split(",") if x]
    c = [int(x) for x in (lee("kdeglobals", "Colors:Window", "DecorationFocus") or "226,80,58").split(",")[:3]]
    o["color"] = "#%02x%02x%02x" % tuple(c)
    o["turbo"] = os.path.exists(juego.ANTES)
    o["bloqueo"] = int(lee("kscreenlockerrc", "Daemon", "Timeout", "5") or 5)
    b = re.search(r"Powered: (yes|no)", corre("bluetoothctl", "show", espera=5).stdout)
    if b: o["bluetooth"] = b[1] == "yes"
    try:
        with open(os.path.expanduser("~/.config/esparki.json")) as f: o["llamado"] = bool(json.load(f).get("llamado", True))
    except (OSError, ValueError): o["llamado"] = True
    k = luz("GetBrightness"); t = luz("GetMaxBrightness")
    if k is not None and t: o["luces"] = round(k * 100 / t)
    return o


def luz(met, *a):
    r = corre("gdbus", "call", "--system", "-d", "org.freedesktop.UPower", "-o", "/org/freedesktop/UPower/KbdBacklight", "-m", "org.freedesktop.UPower.KbdBacklight." + met, *map(str, a), espera=5)
    m = re.search(r"-?\d+(?=,?\)$)", r.stdout.strip()); return int(m[0]) if m else None


def instaladas(l):
    """De las apps que propone un modo, solo las que estan."""
    donde = [os.path.expanduser("~/.local/share"), "/var/lib/flatpak/exports/share", os.path.expanduser("~/.local/share/flatpak/exports/share"), "/usr/local/share", "/usr/share"]
    otros = {"com.microsoft.VSCode": "code", "steam": "steam", "google-chrome": "com.google.Chrome"}
    v = []
    for x in l:
        n = x.removeprefix("applications:").removesuffix(".desktop")
        for c in (n, otros.get(n)):
            if c and any(os.path.exists(f"{d}/applications/{c}.desktop") for d in donde): v.append(f"applications:{c}.desktop"); break
    return v


def aplica(meta, antes):
    """Cambia solo lo que es distinto. El escritorio se toca una sola vez, para que no parpadee."""
    g = ""; q = lambda x: json.dumps(x)
    dif = {k: v for k, v in meta.items() if antes.get(k) != v}
    if dif.get("fondo"):
        u = dif["fondo"]; v = bool(re.search(r"\.(mp4|webm|mkv|mov)$", u, re.I))
        lista = json.dumps([{"filename": u, "enabled": True, "duration": 0, "customDuration": 0, "playbackRate": 0, "alternativePlaybackRate": 0, "loop": True}])
        g += f"desktops().forEach(function(d) {{ d.wallpaperPlugin = {q(VIDEO if v else 'org.kde.image')}; d.currentConfigGroup = ['Wallpaper', d.wallpaperPlugin, 'General']; d.writeConfig({q('VideoUrls' if v else 'Image')}, {q(lista if v else u)}); d.reloadConfig() }}); "
    if "tarjeta" in dif:
        w = dif["tarjeta"]; g += "var D = " + VISTO + "; ['org.onda.equipo', 'org.onda.juegos'].forEach(function(t) { D.widgets(t).forEach(function(w) { w.remove() }) }); "
        # En la primera sesion Plasma no guarda donde quedo la tarjeta: se deja escrito, para esta pantalla y para cualquier otra.
        g += ("var S = screenGeometry(D.screen); function pone(t, an, al) { var w = D.addWidget(t, 36, 78, an, al); D.currentConfigGroup = []; "
              "['ItemGeometriesHorizontal', 'ItemGeometries-' + S.width + 'x' + S.height].forEach(function(k) { D.writeConfig(k, 'Applet-' + w.id + ':36,78,' + an + ',' + al + ',0;') }) } ")
        if w == "org.onda.juegos": g += "pone('org.onda.juegos', Math.min(1480, S.width - 176), Math.min(560, S.height - 190)); "
        elif w: g += "pone('org.onda.equipo', 250, 344); "
    if {"ancho", "alto", "fijas", "flota", "oculta"} & dif.keys():
        g += BARRA + "if (P) { "
        if "ancho" in dif: g += f"P.lengthMode = '{dif['ancho']}'; P.alignment = 'center'; " if dif["ancho"] in ("fill", "fit") else f"P.lengthMode = 'custom'; P.alignment = 'center'; P.minimumLength = P.maximumLength = Math.min({int(dif['ancho'])}, screenGeometry(P.screen).width); "
        if "alto" in dif: g += f"P.height = {int(dif['alto'])}; "
        if "flota" in dif: g += f"P.floating = {json.dumps(bool(dif['flota']))}; "
        if dif.get("oculta") in ("none", "autohide", "dodgewindows", "windowsgobelow"): g += f"P.hiding = '{dif['oculta']}'; "
        if "fijas" in dif: g += f"P.widgets('org.kde.plasma.icontasks').forEach(function(T) {{ T.currentConfigGroup = ['General']; T.writeConfig('launchers', {q(dif['fijas'])}); T.reloadConfig() }}); "
        g += "} "
    if g: plasma(g)
    if "color" in dif: corre("plasma-apply-colorscheme", "--accent-color", dif["color"])
    if "turbo" in dif: juego.acelera(dif["turbo"])
    if "bloqueo" in dif: pon("kscreenlockerrc", "Daemon", "Autolock", dif["bloqueo"] > 0); pon("kscreenlockerrc", "Daemon", "Timeout", dif["bloqueo"]); avisa("org.freedesktop.ScreenSaver", "/ScreenSaver", "org.kde.screensaver", "configure")
    if "bluetooth" in dif: corre("bluetoothctl", "power", "on" if dif["bluetooth"] else "off", espera=8)
    if "llamado" in dif: avisa("org.onda.Esparki", "/org/onda/Esparki", "org.onda.Esparki", "Opcion", "llamado", json.dumps(dif["llamado"]))
    if "luces" in dif and (t := luz("GetMaxBrightness")): luz("SetBrightness", round(t * dif["luces"] / 100))


def lee_casa():
    try:
        with open(CASA) as f: c = json.load(f)
    except (OSError, ValueError): c = {}
    return {"modo": "dia", "base": None, "gusto": {}, "propios": {}, **c}
def guarda_casa(c):
    with open(CASA + ".n", "w") as f: json.dump(c, f, ensure_ascii=False)
    os.replace(CASA + ".n", CASA)
def todos(c): return {**DE_FABRICA, **c["propios"]}


def meta(c, m, base):
    k = {**todos(c)[m]["cambia"]}
    if "fijas" in k and m in DE_FABRICA: k["fijas"] = instaladas(k["fijas"]) or base.get("fijas", [])
    # Lo que esta PC no tiene (luces, bluetooth) no se pide.
    return {**base, **{a: b for a, b in k.items() if a in base}, **c["gusto"].get(m, {})}


def pon_modo(m):
    c = lee_casa()
    if m not in todos(c): return {"error": f"No hay un modo llamado {m}"}
    hoy = ahora(); viejo = c["modo"]
    if viejo == "dia": c["base"] = hoy
    elif viejo in todos(c) and c["base"]:
        puesto = meta(c, viejo, c["base"]); c["gusto"][viejo] = {**c["gusto"].get(viejo, {}), **{k: v for k, v in hoy.items() if k in puesto and puesto[k] != v and k not in ("tarjeta", "turbo", "bluetooth")}}
    destino = c["base"] if m == "dia" else meta(c, m, c["base"])
    if viejo != m: c["previo"] = viejo
    try: aplica(destino, hoy)
    except NoContesta: return {"error": "El escritorio no contestó. No cambié de modo"}
    c["modo"] = m; guarda_casa(c)
    avisa("org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Alerta", json.dumps({"tipo": "modo", "titulo": "Modo " + todos(c)[m]["nombre"], "texto": todos(c)[m]["dice"]}, ensure_ascii=False))
    corre("dbus-send", "--session", "--type=signal", "/org/onda/Ajustes", "org.onda.Ajustes.cambio")
    return {"modo": m, "nombre": todos(c)[m]["nombre"], "cambio": sorted(k for k, v in destino.items() if hoy.get(k) != v)}


def lista():
    c = lee_casa(); return {"modo": c["modo"], "modos": [{"id": k, "propio": k in c["propios"], "tocado": bool(c["gusto"].get(k)), **{x: v[x] for x in ("nombre", "dice", "glifo", "tono")}} for k, v in todos(c).items()]}


def main(a):
    if a == ["lista"]: r = lista()
    elif a == ["cual"]: c = lee_casa(); r = {"modo": c["modo"], "nombre": todos(c).get(c["modo"], {}).get("nombre", "")}
    elif len(a) == 2 and a[0] == "pon": r = pon_modo(a[1])
    elif a == ["vuelve"]: c = lee_casa(); p = c.get("previo", "dia"); r = pon_modo(p if p in todos(c) else "dia") if c["modo"] == "gaming" else lista()
    elif len(a) == 2 and a[0] == "fabrica" and a[1] in DE_FABRICA: c = lee_casa(); c["gusto"].pop(a[1], None); guarda_casa(c); r = pon_modo(a[1]) if c["modo"] == a[1] else lista()
    elif len(a) == 2 and a[0] == "guarda" and (n := a[1].strip()[:30]):
        import unicodedata
        i = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", n.lower()).encode("ascii", "ignore").decode()).strip("-") or "mio"; c = lee_casa()
        if i in DE_FABRICA: r = {"error": "Ese nombre ya lo usa un modo de Onda"}
        else:
            hoy = ahora()
            if c["modo"] == "dia": c["base"] = hoy
            c["propios"][i] = {"nombre": n, "dice": "Tu modo", "glifo": "estrella", "tono": hoy["color"], "cambia": hoy}; c["modo"] = i; guarda_casa(c); r = {"modo": i, "nombre": n}
    elif len(a) == 2 and a[0] == "borra":
        c = lee_casa()
        if a[1] not in c["propios"]: r = {"error": "Solo se borran los modos que hiciste tú"}
        else:
            if c["modo"] == a[1]: pon_modo("dia"); c = lee_casa()
            c["propios"].pop(a[1]); c["gusto"].pop(a[1], None); guarda_casa(c); r = lista()
    else: return 2
    print(json.dumps(r, ensure_ascii=False)); return 1 if "error" in r else 0


if __name__ == "__main__":
    # Dos cambios a la vez mezclarian los escritorios.
    os.makedirs(os.path.dirname(CASA), exist_ok=True)
    with open(CASA + ".llave", "w") as llave:
        fcntl.flock(llave, fcntl.LOCK_EX)
        try: sys.exit(main(sys.argv[1:]))
        except NoContesta: print(json.dumps({"error": "El escritorio no contestó"}, ensure_ascii=False)); sys.exit(1)
