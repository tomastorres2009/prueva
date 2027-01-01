#!/usr/bin/python3 -I
"""El llavero donde Chrome, VS Code y otros guardan sus claves, listo sin preguntar.

Entrando con contraseña lo crea el sistema con esa misma clave. Entrando solo no hay clave que usar, y cada programa
abria el asistente de carteras. Aqui se crea sin clave: lo cuida lo mismo que cuida la sesion. Uno que ya existe no se toca.
"""
import hashlib, hmac, json, os, subprocess, sys, time
D = (os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")) + "/kwalletd"
def crea():
    if os.path.isdir("/run/live/medium") or os.environ.get("PAM_KWALLET5_LOGIN"): return "la pone el sistema"
    if os.path.exists(f"{D}/kdewallet.kwl"): return "ya estaba"
    import dbus
    b = dbus.SessionBus(); k = dbus.Interface(b.get_object("org.kde.kwalletd6", "/modules/kwalletd6"), "org.kde.KWallet")
    if "kdewallet" in k.wallets(): return "ya estaba"
    os.makedirs(D, 0o700, True); sal = os.urandom(56)
    with open(os.open(f"{D}/kdewallet.salt", os.O_CREAT | os.O_TRUNC | os.O_WRONLY, 0o600), "wb") as f: f.write(sal)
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
    if not k.isOpen("kdewallet", signature="s"): k.pamOpen("kdewallet", dbus.ByteArray(llave), 0)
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
if __name__ == "__main__":
    if sys.argv[1:] in (["clave"], ["llave"]):      # las llama PAM al desbloquear; nunca estorban
        try:
            t = sys.stdin.buffer.read(600).rstrip(b"\0\n"); D = (os.path.expanduser("~" + os.environ.get("PAM_USER", "")) if not os.environ.get("HOME") else os.path.expanduser("~")) + "/.local/share/kwalletd"
            if sys.argv[1] == "llave": abre(bytes.fromhex(t.decode()))
            elif os.getuid() and os.path.exists(f"{D}/kdewallet.kwl"):
                k = suya(D, t); abre(k); subprocess.run(["/usr/bin/python3", "-I", "/usr/lib/onda/pin.py", "llave"], input=k.hex().encode(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
        except Exception as e: print(type(e).__name__, file=sys.stderr)
    else: print(crea())
