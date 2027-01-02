#!/usr/bin/python3
"""Cuida la sesion. Si el vidrio tumba la pantalla una y otra vez, lo apaga; y cuenta lo que no arranco bien.

No revisa cada rato: el bus avisa cuando KWin se va o vuelve.
"""
import collections, json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "esparki"))
from gi.repository import Gio, GLib
from recado import Fallo, pide
VECES, RATO = 3, 240
EFECTOS = ("forceblur", "kwin4_effect_shapecorners")
caidas = collections.deque(maxlen=VECES); visto = False


def corre(*o):
    try: return subprocess.run(o, capture_output=True, text=True, timeout=15).stdout.strip()
    except (OSError, subprocess.TimeoutExpired): return ""
def dice(tipo, titulo, texto, quedan=6):
    """La isla puede estar abriendo todavia: se insiste un poco."""
    try: pide("org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Alerta", json.dumps({"tipo": tipo, "titulo": titulo, "texto": texto}, ensure_ascii=False), espera=3)
    except Fallo:
        if quedan: GLib.timeout_add_seconds(5, lambda: dice(tipo, titulo, texto, quedan - 1) and False)
        else: corre("notify-send", "-a", "Onda", titulo, texto)


def sin_vidrio():
    for e in EFECTOS: corre("kwriteconfig6", "--file", "kwinrc", "--group", "Plugins", "--key", f"{e}Enabled", "--type", "bool", "false")
    corre("/usr/lib/onda/vidrio.sh", "no")
    corre("kwriteconfig6", "--file", "ondarc", "--group", "Cuida", "--key", "sinVidrio", str(int(time.time())))
    for e in EFECTOS:
        try: pide("org.kde.KWin", "/Effects", "org.kde.kwin.Effects", "unloadEffect", e, espera=5)
        except Fallo: pass
    dice("cuidado", "Apagué el vidrio", "Estaba tumbando la pantalla. Lo prendes en Apariencia")


def kwin(bus, nombre, dueno):
    global visto
    if visto:
        caidas.append(time.monotonic())
        if len(caidas) == VECES and caidas[-1] - caidas[0] < RATO: caidas.clear(); GLib.timeout_add_seconds(3, lambda: sin_vidrio() and False)
    visto = True


escritorio = {"visto": False, "caidas": []}
def plasma(bus, nombre, dueno):
    """El mismo cuidado con el escritorio: lo que Onda le agrega a la barra es lo primero que se apaga."""
    try: aposta = time.time() - os.stat(os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "onda-barra.llave")).st_mtime < 120      # lo cerro barra.py para acomodar algo: no es una caida
    except OSError: aposta = False
    if escritorio["visto"] and not aposta:
        c = escritorio["caidas"] = [t for t in escritorio["caidas"] if time.monotonic() - t < RATO] + [time.monotonic()]
        if len(c) >= 2: c.clear(); GLib.timeout_add_seconds(12, lambda: sin_dock() and False)
    escritorio["visto"] = True


def falta_plasma(bus=None, nombre=None):
    """Nunca una pantalla sin escritorio: systemd se rinde si se cae varias veces seguidas, y aqui se vuelve a prender."""
    if not escritorio["visto"] or escritorio.get("mira"): return
    escritorio["mira"] = True; GLib.timeout_add_seconds(15, prende_plasma, [0])
def prende_plasma(n):
    def hay(u): return subprocess.run(["systemctl", "--user", "is-active", "-q", u], timeout=20).returncode == 0
    n[0] += 1; u = "plasma-plasmashell.service"
    try:
        if hay(u) or not hay("graphical-session.target") or n[0] > 8: escritorio["mira"] = False; return False      # volvio solo, o se esta cerrando la sesion
        subprocess.run(["systemctl", "--user", "reset-failed", u], timeout=20); subprocess.run(["systemctl", "--user", "start", "--no-block", u], timeout=20)
    except subprocess.TimeoutExpired: pass
    return True


def a_pedido():
    """Lo que ya no prende solo al entrar (asienta.sh): cada cosa, solo si esta persona la usa."""
    c = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    try: celular = any(re.fullmatch(r"[0-9a-f_-]{16,}", x) for x in os.listdir(f"{c}/kdeconnect"))      # una carpeta por celular enlazado
    except OSError: celular = False
    if celular:
        try: pide("org.kde.kdeconnect", "/modules/kdeconnect", "org.freedesktop.DBus.Peer", "Ping", espera=25)      # con nombrarlo, el bus lo prende
        except Fallo as e: print("celular:", repr(e), flush=True)
    try: ayudas = re.search(r"(?m)^(StickyKeys|SlowKeys|BounceKeys|MouseKeys|VisibleBell|ArtsBell|Gestures|Enabled)=true", open(f"{c}/kaccessrc").read())
    except OSError: ayudas = None
    if ayudas: subprocess.Popen(["systemd-run", "--user", "--quiet", "--collect", "--unit=onda-ayudas", "kaccess"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return False


def sin_dock():
    guion = "panels().forEach(function(p) { p.widgets('org.kde.plasma.icontasks').forEach(function(t) { t.currentConfigGroup = ['General']; ['ondaCrece', 'ondaRebota', 'showToolTips'].forEach(function(k) { t.writeConfig(k, false) }); t.reloadConfig() }) })"
    try: pide("org.kde.plasmashell", "/PlasmaShell", "org.kde.PlasmaShell", "evaluateScript", guion, espera=20)
    except Fallo: return
    dice("cuidado", "Apagué los efectos del dock", "El escritorio se estaba cerrando. Los prendes en Ajustes, Dock")


def revisa():
    """Una vez por sesion: lo que cambio en el arranque y la grafica."""
    try:
        with open("/proc/cmdline") as f: orden = f.read()
    except OSError: orden = ""
    if os.path.exists("/var/lib/onda/ya-volvi"): dice("bien", "Volví a como estaba antes", "La última actualización no dejaba encender"); return False
    if os.path.exists("/run/onda/sin-grafica") and "onda.seguro" not in orden:
        seguro = b"\x01" == lee_bytes("/sys/firmware/efi/efivars/SecureBoot-8be4df61-93ca-11d2-aa0d-00e098032b8c")[-1:]
        dice("cuidado", "Tu gráfica no arrancó", "Secure Boot no la deja. Arréglalo en Bienvenida, Drivers" if seguro else "Entraste con gráficos básicos. Mira Bienvenida, Drivers"); return False
    if "onda.seguro=2" in orden: dice("cuidado", "Entraste con gráficos básicos", "Antes no llegó al escritorio. En Defensa, Volver atrás, regresas a un punto bueno"); return False
    if "onda.seguro=1" in orden: dice("cuidado", "Entraste sin NVIDIA", "Antes no llegó al escritorio. Al reiniciar prueba de nuevo"); return False
    hay = any(v == "0x10de" for v in lee_todos("/sys/bus/pci/devices", "vendor", "class", "0x03"))
    if hay and not os.path.exists("/proc/driver/nvidia/version") and corre("/usr/lib/onda/grafica.py", "familia") == "nueva" and "nomodeset" not in orden and "nvidia" not in orden:
        seguro = b"\x01" == lee_bytes("/sys/firmware/efi/efivars/SecureBoot-8be4df61-93ca-11d2-aa0d-00e098032b8c")[-1:]
        dice("cuidado", "NVIDIA no arrancó", "Secure Boot no la deja. Arréglalo en Bienvenida, Drivers" if seguro else "Entra con otro núcleo, o revisa Drivers en Bienvenida")
    return False
def enchufe(bus=None, quien=None, ruta=None, interfaz=None, senal=None, datos=None):
    """Sin cargador, la pantalla de la notebook puede bajar a 60 Hz: gasta bastante menos. Al enchufar vuelve a como estaba."""
    if datos is not None and "OnBattery" not in datos.unpack()[1]: return
    if corre("kreadconfig6", "--file", "ondarc", "--group", "Bateria", "--key", "hz60") != "true": return
    try: sin = pide("org.freedesktop.UPower", "/org/freedesktop/UPower", "org.freedesktop.DBus.Properties", "Get", "org.freedesktop.UPower", "OnBattery", sistema=True)
    except (Fallo, TypeError): sin = "true" in corre("busctl", "get-property", "org.freedesktop.UPower", "/org/freedesktop/UPower", "org.freedesktop.UPower", "OnBattery")
    if sin and os.path.exists(os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "onda-juego.json")): return   # en medio de un juego no se toca
    try: l = json.loads(corre("kscreen-doctor", "-j"))["outputs"]
    except (ValueError, KeyError): return
    g = os.path.expanduser("~/.config/onda/hz")
    for o in l:
        if not o.get("enabled") or not re.match(r"eDP|LVDS|DSI", o["name"]): continue
        m = {x["id"]: x for x in o["modes"]}; hoy = m.get(o["currentModeId"])
        if not hoy: continue
        if sin and hoy["refreshRate"] > 75:
            q = [x for x in m.values() if x["size"] == hoy["size"] and 58 < x["refreshRate"] < 62]
            if q:
                os.makedirs(os.path.dirname(g), exist_ok=True)
                with open(g, "w") as f: f.write(hoy["name"])
                corre("kscreen-doctor", f"output.{o['name']}.mode.{q[0]['name']}")
        elif not sin and os.path.exists(g):
            with open(g) as f: n = f.read().strip()
            os.unlink(g)
            if any(x["name"] == n for x in m.values()): corre("kscreen-doctor", f"output.{o['name']}.mode.{n}")
def disco():
    """Cada tres horas: si un disco dice que esta por fallar, se avisa a tiempo para copiar las cosas. Una vez por semana, no mas."""
    try: m = [x for x in json.loads(corre("/usr/bin/python3", "-I", "-c", "import sys; sys.path.insert(0, '/usr/lib/onda'); import json, revisa; print(json.dumps(revisa.discos()))")) if x["mal"]]
    except ValueError: return True
    if m and time.time() - float(corre("kreadconfig6", "--file", "ondarc", "--group", "Cuida", "--key", "disco") or 0) > 604800:
        corre("kwriteconfig6", "--file", "ondarc", "--group", "Cuida", "--key", "disco", str(int(time.time()))); dice("cuidado", "Tu disco está fallando", "Copia ya tus archivos en otro lado: Ajustes, Copias")
    return True
def lee_bytes(r):
    try:
        with open(r, "rb") as f: return f.read(64)
    except OSError: return b""
def lee_todos(d, que, clase, empieza):
    for x in os.listdir(d) if os.path.isdir(d) else ():
        if lee_bytes(f"{d}/{x}/{clase}").decode(errors="ignore").startswith(empieza): yield lee_bytes(f"{d}/{x}/{que}").decode(errors="ignore").strip()


if __name__ == "__main__":
    Gio.bus_watch_name(Gio.BusType.SESSION, "org.kde.KWin", Gio.BusNameWatcherFlags.NONE, kwin, None)
    Gio.bus_watch_name(Gio.BusType.SESSION, "org.kde.plasmashell", Gio.BusNameWatcherFlags.NONE, plasma, falta_plasma)
    GLib.timeout_add_seconds(int(os.environ.get("ONDA_CUIDA", "30")), revisa)
    sistema = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
    sistema.signal_subscribe("org.freedesktop.UPower", "org.freedesktop.DBus.Properties", "PropertiesChanged", "/org/freedesktop/UPower", None, Gio.DBusSignalFlags.NONE, enchufe)
    GLib.timeout_add_seconds(15, lambda: enchufe() and False); GLib.timeout_add_seconds(8, a_pedido)
    GLib.timeout_add_seconds(240, lambda: disco() and False); GLib.timeout_add_seconds(10800, disco)
    GLib.MainLoop().run()
