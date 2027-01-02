#!/usr/bin/python3 -I
"""El llavero donde Chrome, VS Code y otros guardan sus claves, listo sin preguntar.

Entrando con contraseña lo crea el sistema con esa misma clave. Entrando solo no hay clave que usar, y cada programa
abria el asistente de carteras. Aqui se crea sin clave: lo cuida lo mismo que cuida la sesion. Uno que ya existe no se toca.
"""
import hashlib, hmac, json, os, subprocess, sys, time
D = (os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")) + "/kwalletd"
def pon_sal(D, sal=None):
    os.makedirs(D, 0o700, True); sal = sal or os.urandom(56)
    with open(os.open(f"{D}/kdewallet.salt", os.O_CREAT | os.O_TRUNC | os.O_WRONLY, 0o600), "wb") as f: f.write(sal)
    return sal
def crea():
    if os.path.isdir("/run/live/medium") or os.environ.get("PAM_KWALLET5_LOGIN"): return "la pone el sistema"
    if os.path.exists("/run/onda/entra.conf"): return "lo crea la clave al desbloquear"      # la sesion se armo antes de la clave (entra.sh): crearlo aqui lo dejaba sin clave para siempre
    if os.path.exists(f"{D}/kdewallet.kwl"): return "ya estaba"
    import dbus
    b = dbus.SessionBus(); k = dbus.Interface(b.get_object("org.kde.kwalletd6", "/modules/kwalletd6"), "org.kde.KWallet")
    if "kdewallet" in k.wallets(): return "ya estaba"
    sal = pon_sal(D)
    k.pamOpen("kdewallet", dbus.ByteArray(hashlib.pbkdf2_hmac("sha512", b"", sal, 50000, 56)), 0)   # el mismo calculo que hace KWallet
    for _ in range(30):
        time.sleep(.2)
        if os.path.exists(f"{D}/kdewallet.kwl"): return "creada"
    os.unlink(f"{D}/kdewallet.salt"); return "no se pudo"
def abre(llave):
    """Con la sesion armada antes de la clave (entra.sh), el llavero nace cerrado: lo abre la misma clave que abre la pantalla. Sin esto, Chrome la volveria a pedir."""
    os.environ.setdefault("DBUS_SESSION_BUS_ADDRESS", f"unix:path=/run/user/{os.getuid()}/bus")
    import dbus
    k = dbus.Interface(dbus.SessionBus().get_object("org.kde.kwalletd6", "/modules/kwalletd6"), "org.kde.KWallet")
    if k.isOpen("kdewallet", signature="s"): return
    k.pamOpen("kdewallet", dbus.ByteArray(llave), 0); D = os.path.expanduser("~/.local/share/kwalletd")
    # Entre la 0.29 y la 0.30, una instalacion nueva lo creaba sin clave. Si sigue vacio (60 bytes) se hace otra vez, ahora con la suya; si ya guarda algo no se toca
    for _ in range(10):
        if k.isOpen("kdewallet", signature="s"): return
        time.sleep(.1)
    if os.path.exists(f"{D}/kdewallet.kwl") and os.path.getsize(f"{D}/kdewallet.kwl") <= 60 and not os.path.exists(f"{D}/onda-llave.json"):
        with open(f"{D}/kdewallet.salt", "rb") as f: sal = f.read(200)
        k.deleteWallet("kdewallet"); pon_sal(D, sal); k.pamOpen("kdewallet", dbus.ByteArray(llave), 0)      # KWallet borra tambien la sal, y la llave se hizo con ella
# El llavero se cerro con la contraseña que habia cuando nacio. Si despues se cambia la de la PC, aqui queda su llave, tapada con la nueva.
def _tapa(t, sal): return hashlib.scrypt(t, salt=sal, n=2 ** 15, r=8, p=1, maxmem=2 ** 26, dklen=88)
def suya(D, t):
    """La llave del llavero a partir de la contraseña de la PC."""
    try:
        with open(f"{D}/onda-llave.json") as f: d = json.load(f)
        m = _tapa(t, bytes.fromhex(d["sal"])); k = bytes(a ^ b for a, b in zip(bytes.fromhex(d["llave"]), m))
        if hmac.compare_digest(hmac.new(m[56:], k, "sha256").hexdigest(), d["sello"]): return k
    except (OSError, ValueError, KeyError): pass
    with open(f"{D}/kdewallet.salt", "rb") as f: return hashlib.pbkdf2_hmac("sha512", t, f.read(200), 50000, 56)
def muda(vieja, nueva):
    """La llama el cambio de contraseña, que es el unico momento en que se saben las dos."""
    if not os.path.exists(f"{D}/kdewallet.kwl") or not os.path.exists(f"{D}/kdewallet.salt"): return
    k = suya(D, vieja.encode()); sal = os.urandom(16); m = _tapa(nueva.encode(), sal)
    with open(os.open(f"{D}/onda-llave.n", os.O_CREAT | os.O_TRUNC | os.O_WRONLY, 0o600), "w") as f: json.dump({"sal": sal.hex(), "llave": bytes(a ^ b for a, b in zip(k, m)).hex(), "sello": hmac.new(m[56:], k, "sha256").hexdigest()}, f)
    os.replace(f"{D}/onda-llave.n", f"{D}/onda-llave.json")
def cerrado():
    """Si el llavero existe pero la contraseña de hoy no lo abrio (se habia cambiado antes de que Onda supiera pasarle la nueva)."""
    import dbus
    return os.path.exists(f"{D}/kdewallet.kwl") and not dbus.Interface(dbus.SessionBus().get_object("org.kde.kwalletd6", "/modules/kwalletd6"), "org.kde.KWallet").isOpen("kdewallet", signature="s")
def junta(vieja, actual):
    u = __import__("pwd").getpwuid(os.getuid()).pw_name
    if subprocess.run(["/usr/sbin/unix_chkpwd", u, "nonull"], input=actual.encode() + b"\0", capture_output=True, timeout=20).returncode: return {"error": "La contraseña de ahora no es esa"}
    abre(suya(D, vieja.encode()))
    for _ in range(10):
        if not cerrado(): muda(vieja, actual); return {"cerrado": False}
        time.sleep(.3)
    return {"error": "Con esa contraseña anterior no abre"}
if __name__ == "__main__":
    if sys.argv[1:] in (["estado"], ["junta"]):
        try:
            d = json.loads(sys.stdin.read(4096)) if sys.argv[1] == "junta" else {}
            print(json.dumps({"cerrado": cerrado()} if sys.argv[1] == "estado" else junta(str(d.get("vieja", "")), str(d.get("actual", ""))), ensure_ascii=False))
        except Exception as e: print(json.dumps({"error": "El llavero no contestó"}, ensure_ascii=False)); print(repr(e), file=sys.stderr)
    elif sys.argv[1:] in (["clave"], ["llave"]):      # las llama PAM al desbloquear; nunca estorban
        try:
            t = sys.stdin.buffer.read(600).rstrip(b"\0\n"); D = (os.path.expanduser("~" + os.environ.get("PAM_USER", "")) if not os.environ.get("HOME") else os.path.expanduser("~")) + "/.local/share/kwalletd"
            if sys.argv[1] == "llave": abre(bytes.fromhex(t.decode()))
            elif os.getuid():
                if not os.path.exists(f"{D}/kdewallet.kwl") and not os.path.exists(f"{D}/kdewallet.salt"): pon_sal(D)
                k = suya(D, t); abre(k); subprocess.run(["/usr/bin/python3", "-I", "/usr/lib/onda/pin.py", "llave"], input=k.hex().encode(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
        except Exception as e: print(type(e).__name__, file=sys.stderr)
    else: print(crea())
