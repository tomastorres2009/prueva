#!/usr/bin/python3 -I
"""Avisa en la isla cuando un programa empieza a usar la camara o el microfono, y mide que gasta bateria.
Casi no trabaja: el microfono llega como aviso del sistema de sonido, y la camara se mira por el ahorro de energia de su puerto."""
import glob, json, os, re, subprocess, sys, time
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + "/esparki", os.path.dirname(os.path.abspath(__file__))]; sys.dont_write_bytecode = True
from gi.repository import GLib  # noqa: E402
RUN = os.environ.get("XDG_RUNTIME_DIR") or "/tmp"; CG = f"/sys/fs/cgroup/user.slice/user-{os.getuid()}.slice/user@{os.getuid()}.service"; NO = {"pipewire", "wireplumber", "plasmashell", "kwin_wayland", "Esparki", "onda-esparki", "speech-dispatcher", "kdeconnectd"}
visto = {"mic": set(), "camara": set()}; avisado = {}
def isla(t, x): subprocess.Popen(["gdbus", "call", "--session", "-d", "org.onda.Isla", "-o", "/org/onda/Isla", "-m", "org.onda.Isla.Alerta", json.dumps({"tipo": "info", "titulo": t, "texto": x}, ensure_ascii=False)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def nombre(p, c):
    try:
        with open(f"/proc/{p}/cgroup") as f: m = re.search(r"app-(?:flatpak-|dbus-:\S*?-)?(.+?)(?:-\d+|@[^/]*)?\.(?:scope|service)", f.read())
    except OSError: m = None
    i = m[1].encode().decode("unicode_escape", "replace") if m else ""
    for b in (os.path.expanduser("~/.local/share"), "/usr/local/share", "/usr/share", "/var/lib/flatpak/exports/share"):
        try:
            with open(f"{b}/applications/{i}.desktop", encoding="utf-8", errors="replace") as f: t = f.read(20000); n = re.search(r"^Name\[es\]=(.+)$", t, re.M) or re.search(r"^Name=(.+)$", t, re.M); return n[1] if n else c
        except OSError: pass
    return {"chrome": "Chrome", "firefox-esr": "Firefox", "code": "VS Code"}.get(c, c)
def cambia(que, ahora):
    for n in ahora - visto[que]:
        if n not in NO and time.time() - avisado.get((que, n), 0) > 60: avisado[que, n] = time.time(); isla(f"{n} usa tu {'micrófono' if que == 'mic' else 'cámara'}", "Si no fuiste tú, míralo en Defensa, Permisos")
    visto[que] = ahora
def micro():
    try: l = json.loads(subprocess.run(["pactl", "-f", "json", "list", "source-outputs"], capture_output=True, text=True, timeout=6).stdout or "[]")
    except (OSError, ValueError, subprocess.TimeoutExpired): return
    v = set()
    for x in l:
        p = x.get("properties", {})
        if p.get("stream.capture.sink") == "true" or p.get("stream.monitor") == "true" or "peak" in str(p.get("media.name", "")).lower(): continue
        i = p.get("application.process.id", ""); n = p.get("application.name") or p.get("application.process.binary") or "Un programa"
        if n in NO or p.get("application.process.binary") in NO: continue
        v.add(nombre(i, n) if str(i).isdigit() else n)
    cambia("mic", v)
def oye(c, cond):
    if cond & GLib.IO_HUP: GLib.timeout_add_seconds(20, abre); return False
    l = c.readline()
    if "source-output" in l and ("'new'" in l or "'remove'" in l) and not espera[0]: espera[0] = GLib.timeout_add(700, lambda: (espera.__setitem__(0, 0), micro())[1] and False)
    return True
espera = [0]
def abre():
    try: p = subprocess.Popen(["pactl", "subscribe"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, env={**os.environ, "LC_ALL": "C"})
    except OSError: return False
    c = GLib.IOChannel.unix_new(p.stdout.fileno()); c._p = p; GLib.io_add_watch(p.stdout, GLib.IO_IN | GLib.IO_HUP, lambda f, k: oye(f, k)); return False
def prendida():
    for d in glob.glob("/sys/class/video4linux/video*/device"):
        d = os.path.realpath(d); s = os.path.dirname(d) + "/power/runtime_status"
        try:
            with open(s) as f:
                if f.read().strip() == "active": return True
        except OSError: return True
    return False
def camara():
    if not os.path.isdir("/sys/class/video4linux"): return True
    v = set()
    if prendida():
        c = {os.path.realpath(x) for x in glob.glob("/dev/video*")}
        for d in glob.glob("/proc/[0-9]*/fd"):
            try:
                if any(os.path.realpath(f"{d}/{x}") in c for x in os.listdir(d)):
                    p = d.split("/")[2]
                    with open(f"/proc/{p}/comm") as f: v.add(nombre(p, f.read().strip()))
            except OSError: continue
    cambia("camara", v - NO); return True
# --- gasto por programa: segundos de procesador de cada uno mientras no esta enchufada
gasto = {"desde": 0, "carga": 0, "l": {}, "antes": {}}
def lee(f):
    try:
        with open(f) as g: return g.read().strip()
    except OSError: return ""
def bateria():
    b = next((x for x in glob.glob("/sys/class/power_supply/*") if lee(x + "/type") == "Battery" and lee(x + "/scope") != "Device"), None)
    if not b: return False
    if lee(b + "/status") != "Discharging": gasto.update(desde=0, antes={}); return True
    if not gasto["desde"]: gasto.update(desde=time.time(), carga=int(lee(b + "/capacity") or 0), l={}, antes={})
    a = {}
    for d in glob.glob(CG + "/app.slice/*.scope") + glob.glob(CG + "/app.slice/*.service") + glob.glob(CG + "/session.slice/*.service"):
        m = re.search(r"usage_usec (\d+)", lee(d + "/cpu.stat")); n = os.path.basename(d)
        if m: a[n] = int(m[1]) / 1e6
    for n, s in a.items(): gasto["l"][n] = gasto["l"].get(n, 0) + max(0, s - gasto["antes"].get(n, s if not gasto["antes"] else 0))
    gasto["antes"] = a; s = {}
    for n, x in gasto["l"].items():
        m = re.search(r"^app-(?:flatpak-|dbus-:\S*?-)?(.+?)(?:-\d+|@.*)?\.(?:scope|service)$", n); k = m[1].encode().decode("unicode_escape", "replace") if m else {"plasma-plasmashell.service": "Escritorio", "plasma-kwin_wayland.service": "Ventanas"}.get(n, "Onda y sistema"); s[k] = s.get(k, 0) + x
    with open(f"{RUN}/onda-gasto.json.n", "w") as f: json.dump({"desde": gasto["desde"], "carga": gasto["carga"], "ahora": int(lee(b + "/capacity") or 0), "l": s}, f)
    os.replace(f"{RUN}/onda-gasto.json.n", f"{RUN}/onda-gasto.json"); return True
# --- cuando se escribio la contraseña por ultima vez: con eso desbloquea.py sabe si el celular todavia puede abrir
def toca():
    with open(f"{RUN}/onda-clave", "w"): pass
def candado(_c, _s, _r, _i, _m, p):
    d = p.unpack()[1]
    if d.get("LockedHint") is not False: return
    try: celular = time.time() - os.stat(f"{RUN}/onda-desbloqueo").st_mtime < 15
    except OSError: celular = False
    if not celular: toca()
def cuida_clave():
    from gi.repository import Gio
    if not os.path.exists(f"{RUN}/onda-clave"): toca()     # recien entro: para llegar aca puso su contraseña
    try:
        b = Gio.bus_get_sync(Gio.BusType.SYSTEM, None); s = b.call_sync("org.freedesktop.login1", "/org/freedesktop/login1/user/self", "org.freedesktop.DBus.Properties", "Get", GLib.Variant("(ss)", ("org.freedesktop.login1.User", "Display")), None, 0, 5000, None).unpack()[0][1]
        b.signal_subscribe("org.freedesktop.login1", "org.freedesktop.DBus.Properties", "PropertiesChanged", s, None, 0, candado); cuida_clave.bus = b
    except GLib.Error as e: print("candado:", e.message, flush=True)
if __name__ == "__main__":
    cuida_clave(); micro(); avisado.clear(); abre(); GLib.timeout_add_seconds(4, camara); bateria(); GLib.timeout_add_seconds(120, bateria); GLib.MainLoop().run()
