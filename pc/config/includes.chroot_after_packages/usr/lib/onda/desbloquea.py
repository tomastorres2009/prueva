#!/usr/bin/python3 -I
"""Desbloquear la PC con el celular ya emparejado (KDE Connect). Entre los dos va cifrado y solo entra el celular que tu elegiste.

desbloquea.py estado | pon ID si/no | todos si/no          (JSON)
desbloquea.py abre ID | cierra ID                          lo que corre cuando se toca la orden en el celular

Cuidados: hay que prenderlo por celular; solo abre una sesion que ya estaba abierta y se bloqueo (al encender siempre va la contraseña);
y si pasaron 24 horas desde la ultima contraseña escrita, la pide otra vez, igual que hacen los celulares.
"""
import json, os, re, subprocess, sys, time
sys.dont_write_bytecode = True; A = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A, A + "/esparki"]
RUN = os.environ.get("XDG_RUNTIME_DIR") or f"/run/user/{os.getuid()}"
CLAVE, TOQUE = RUN + "/onda-clave", RUN + "/onda-desbloqueo"     # cuando se escribio la contraseña; cuando abrio el celular (los lee vigia.py)
CASA = os.path.expanduser("~/.config"); MIO = CASA + "/onda-desbloqueo.json"; DURA = 24 * 3600
S, D, P = "org.kde.kdeconnect", "org.kde.kdeconnect.device", "kdeconnect_runcommand"
ORDENES = {"abre": ("onda-abre", "Desbloquear la PC"), "cierra": ("onda-cierra", "Bloquear la PC")}
class Mal(Exception): pass
def bueno(i): return bool(re.fullmatch(r"[A-Za-z0-9_-]{1,64}", i))
def lee():
    try:
        with open(MIO) as f: d = json.load(f); return {k: str(v) for k, v in d.items() if bueno(k)} if isinstance(d, dict) else {}
    except (OSError, ValueError): return {}
def escribe(f, t):
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with os.fdopen(os.open(f + ".n", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as g: g.write(t)
    os.replace(f + ".n", f)


# KDE Connect guarda sus ordenes con QSettings: un JSON metido en @ByteArray(...), con las comillas y barras escapadas y lo que no es ASCII en \xNN.
def saca(t):
    m = re.search(r'^commands="?@ByteArray\((.*)\)"?\s*$', t, re.M)
    if not m: return {}
    try: d = json.loads(re.sub(r'\\x([0-9a-f]{1,2})|\\(.)', lambda x: chr(int(x[1], 16)) if x[1] else x[2], m[1]).encode("latin-1").decode("utf-8")); return d if isinstance(d, dict) else {}
    except (ValueError, UnicodeError): return {}
def mete(t, d):
    # Todo ASCII: json escapa los acentos y asi QSettings no tiene nada raro que leer.
    l = 'commands="@ByteArray(' + json.dumps(d, separators=(",", ":")).replace("\\", "\\\\").replace('"', '\\"') + ')"'
    if re.search(r"^commands=.*$", t, re.M): return re.sub(r"^commands=.*$", lambda _: l, t, flags=re.M)
    return (t.rstrip() + "\n" + l + "\n") if "[General]" in t else "[General]\n" + l + "\n" + t


def equipos():
    from recado import Fallo, pide
    from celular import ficha
    try: l = pide(S, "/modules/kdeconnect", "org.kde.kdeconnect.daemon", "devices", False, True, espera=6) or []
    except Fallo: return []
    v = [ficha(i) for i in l if bueno(i)]; return [x for x in v if x["listo"] and x["tipo"] in ("phone", "smartphone", "tablet")]
def estado(): d = lee(); return {"equipos": [{"id": x["id"], "nombre": x["nombre"], "si": x["id"] in d} for x in equipos()]}
def pon(i, si):
    from recado import Fallo, pide
    e = {x["id"]: x["nombre"] for x in equipos()}; d = lee()
    if si and i not in e: raise Mal("Ese celular no está emparejado")
    f = f"{CASA}/kdeconnect/{i}/{P}/config"
    try:
        with open(f, encoding="utf-8", errors="replace") as g: t = g.read()
    except OSError: t = ""
    o = saca(t)
    for q, (k, n) in ORDENES.items():
        if si: o[k] = {"name": n, "command": f"/usr/bin/python3 -I /usr/lib/onda/desbloquea.py {q} {i}"}
        else: o.pop(k, None)
    if si: d[i] = e[i]
    else: d.pop(i, None)
    escribe(MIO, json.dumps(d, ensure_ascii=False)); escribe(f, mete(t, o))
    # Apagar y prender la pieza la hace leer las ordenes nuevas y mandarlas al celular.
    try: pide(S, f"/modules/kdeconnect/devices/{i}", D, "setPluginEnabled", P, False); time.sleep(0.4); pide(S, f"/modules/kdeconnect/devices/{i}", D, "setPluginEnabled", P, True)
    except Fallo: pass
    return estado()


def ctl(*a): return subprocess.run(["loginctl", *a], capture_output=True, text=True, timeout=10, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"})
def sesion():
    s = ctl("show-user", str(os.getuid()), "-p", "Display", "--value").stdout.strip()
    if not re.fullmatch(r"[A-Za-z0-9]{1,32}", s): raise Mal("No hay una sesión abierta")
    return s
def fecha(f):
    try: return os.stat(f).st_mtime
    except OSError: return 0
def avisa(t, x="", tipo="info"): subprocess.run(["gdbus", "call", "--session", "-d", "org.onda.Isla", "-o", "/org/onda/Isla", "-m", "org.onda.Isla.Alerta", json.dumps({"tipo": tipo, "titulo": t, "texto": x}, ensure_ascii=False)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
def abre(i):
    n = lee().get(i); s = sesion()
    if not n: raise Mal("Ese celular no puede desbloquear")
    if ctl("show-session", s, "-p", "LockedHint", "--value").stdout.strip() != "yes": return {"ya": True}
    if not 0 <= time.time() - fecha(CLAVE) < DURA: raise Mal("Hace más de un día que no escribes tu contraseña. Esta vez va en la PC")
    escribe(TOQUE, i)
    if ctl("unlock-session", s).returncode: raise Mal("La sesión no se dejó abrir")
    time.sleep(1.5); avisa("Desbloqueada con el celular", n); return {"bien": True}
def cierra(i):
    if i not in lee(): raise Mal("Ese celular no está autorizado")
    ctl("lock-session", sesion()); return {"bien": True}


def main(a):
    if a == ["estado"]: return estado()
    if len(a) == 3 and a[0] == "pon" and bueno(a[1]) and a[2] in ("si", "no"): return pon(a[1], a[2] == "si")
    if len(a) == 2 and a[0] == "todos" and a[1] in ("si", "no"):
        l = [x["id"] for x in equipos()] if a[1] == "si" else list(lee())
        if a[1] == "si" and not l: raise Mal("Primero empareja tu celular en Red y Bluetooth")
        for i in l: pon(i, a[1] == "si")
        return estado()
    if len(a) == 2 and a[0] in ORDENES and bueno(a[1]): return {"abre": abre, "cierra": cierra}[a[0]](a[1])
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
