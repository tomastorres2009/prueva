#!/usr/bin/python3
"""Ver y manejar esta PC desde el celular u otra computadora, como el Escritorio remoto de Windows (RDP). Lo sirve krdp, de KDE.

remoto.py estado | prende | apaga
Se prende a mano y dura hasta apagarlo o cerrar la sesion. La clave es nueva cada vez, no es la de la PC, y el cortafuegos solo deja
pasar a los de la misma casa. Cuando alguien entra, la isla lo dice.
"""
import json, os, re, secrets, shutil, signal, socket, subprocess, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "esparki"))
C = os.path.expanduser("~/.config/onda/remoto"); DATOS = f"{C}/entrada.json"; PUERTO = 3389
APPID = "org.kde.krdpserver"; UNIDAD = f"app-{APPID}@onda.service"   # el portal de KDE reconoce al programa por el nombre de su servicio
APP = "https://play.google.com/store/apps/details?id=com.microsoft.rdc.androidx"
class Mal(Exception): pass


def corre(*o, t=20):
    try: r = subprocess.run(o, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=t, env={**os.environ, "LC_ALL": "C.UTF-8"}); return r.returncode, r.stdout
    except (OSError, subprocess.TimeoutExpired): return 1, ""
def andando(): return corre("systemctl", "--user", "is-active", UNIDAD)[1].strip() == "active"
def abierto():
    try: socket.create_connection(("127.0.0.1", PUERTO), 1).close(); return True
    except OSError: return False
def direccion():
    m = re.search(r"src (\d+(?:\.\d+){3})", corre("ip", "-4", "route", "get", "1.1.1.1")[1]); return m[1] if m else ""
def quienes(): return sorted({m[1] for m in re.finditer(r"\s\S+:%d\s+\[?(?:::ffff:)?(\d+(?:\.\d+){3})\]?:\d+" % PUERTO, corre("ss", "-tnH", "state", "established", f"( sport = :{PUERTO} )")[1]) if m[1] != "127.0.0.1"})
def estado():
    d = {"hay": bool(shutil.which("krdpserver")), "si": andando(), "direccion": "", "usuario": "", "clave": "", "quien": [], "qr": []}
    if d["si"]:
        try:
            with open(DATOS) as f: d.update({k: v for k, v in json.load(f).items() if k in ("usuario", "clave")})
        except (OSError, ValueError): pass
        d["direccion"] = direccion(); d["quien"] = quienes()
        try: import segno; d["qr"] = ["".join(str(int(x)) for x in f) for f in segno.make(APP, micro=False, error="m").matrix]
        except ImportError: pass
    return d


def permiso(si):
    """El interruptor es el permiso: sin esto, KDE preguntaria en la pantalla de la PC cada vez, y quien entra desde el celular no esta ahi."""
    p = ("org.freedesktop.impl.portal.PermissionStore", "/org/freedesktop/impl/portal/PermissionStore", "org.freedesktop.impl.portal.PermissionStore")
    if si: return corre("busctl", "--user", "call", *p, "SetPermission", "sbssas", "kde-authorized", "true", "remote-desktop", APPID, "1", "yes")[0] == 0
    return corre("busctl", "--user", "call", *p, "DeletePermission", "sss", "kde-authorized", "remote-desktop", APPID)[0] == 0
def prende():
    if not shutil.which("krdpserver"): raise Mal("Falta la pieza krdp. Actualiza Onda")
    if andando(): return estado()
    if abierto(): raise Mal("Otro programa ya usa ese lugar")
    os.makedirs(C, mode=0o700, exist_ok=True); viejo = os.umask(0o077)
    try:
        if not (os.path.exists(f"{C}/llave.pem") and os.path.exists(f"{C}/cert.pem")):
            if corre("openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "3650", "-subj", "/CN=Onda", "-keyout", f"{C}/llave.pem", "-out", f"{C}/cert.pem", t=60)[0]: raise Mal("No pude crear el certificado")
        # Sin letras que se confundan: se copia a mano en el celular
        with open(DATOS, "w") as f: json.dump({"usuario": "onda", "clave": "".join(secrets.choice("abcdefghjkmnpqrstuvwxyz23456789") for _ in range(10))}, f)
    finally: os.umask(viejo)
    c = subprocess.run(["pkexec", "/usr/lib/onda/raiz.py", "remoto", "si"], stdin=subprocess.DEVNULL, capture_output=True, timeout=300).returncode
    if c in (126, 127): raise Mal("Sin tu clave no puedo abrir la entrada")
    if c: raise Mal("El cortafuegos no me dejó")
    if not permiso(True): raise Mal("KDE no dio el permiso para mostrar la pantalla")
    corre("systemd-run", "--user", "--collect", "--quiet", "--unit", UNIDAD, "-p", "PartOf=graphical-session.target", "-p", "TimeoutStopSec=5", "/usr/bin/python3", "-I", os.path.abspath(__file__), "sirve")
    for _ in range(60):
        if abierto(): return estado()
        time.sleep(.25)
        if _ > 8 and not andando(): break
    apaga(); raise Mal("El escritorio remoto no quiso abrir")
def apaga():
    corre("systemctl", "--user", "stop", UNIDAD); permiso(False)
    subprocess.run(["pkexec", "/usr/lib/onda/raiz.py", "remoto", "no"], stdin=subprocess.DEVNULL, capture_output=True, timeout=300)
    if os.path.exists(DATOS): os.unlink(DATOS)
    return estado()


def sirve():
    """Vive mientras este prendido: cuida al servidor y avisa quien entra y quien se va."""
    from recado import Fallo, pide
    def dice(t, x):
        try: pide("org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Alerta", json.dumps({"tipo": "cuidado", "titulo": t, "texto": x}, ensure_ascii=False), espera=3)
        except Fallo: pass
    with open(DATOS) as f: d = json.load(f)
    p = subprocess.Popen(["krdpserver", "--username", d["usuario"], "--password", d["clave"], "--port", str(PUERTO), "--certificate", f"{C}/cert.pem", "--certificate-key", f"{C}/llave.pem"], stdin=subprocess.DEVNULL)
    signal.signal(signal.SIGTERM, lambda *a: (p.terminate(), sys.exit(0))); hay = []
    while p.poll() is None:
        time.sleep(3); q = quienes()
        for x in q:
            if x not in hay: dice("Alguien ve tu pantalla", f"Desde {x}. Se quita en Ajustes, Red")
        if hay and not q: dice("Ya nadie ve tu pantalla", "El escritorio remoto sigue prendido")
        hay = q
    return p.returncode


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["sirve"]: sys.exit(sirve())
    try: r = {"estado": estado, "prende": prende, "apaga": apaga}[a[0] if len(a) == 1 else ""]()
    except KeyError: sys.exit(__doc__)
    except Mal as e: r = {**estado(), "error": str(e)}
    print(json.dumps(r, ensure_ascii=False)); sys.exit("error" in r)
