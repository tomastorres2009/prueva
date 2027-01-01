#!/usr/bin/python3 -I
"""Entrar con PIN o patron, tambien al encender. La contraseña siempre sirve igual.

pin.py servicio          lo corre el sistema (onda-pin.socket): el unico que ve las claves guardadas y el que cuenta los intentos
pin.py pam               lo llama la pantalla de bloqueo con lo que se escribio
pin.py pon pin|patron    recibe {"contrasena": ..., "clave": ...} por la entrada
pin.py quita | estado    (JSON)

Un PIN es corto: lo que lo cuida es que no se pueda probar de a miles. Lo guardado solo lo lee el sistema y, tras cinco errores, hay que esperar cada vez mas.
"""
import hashlib, hmac, json, os, pwd, re, secrets, socket, struct, subprocess, sys, time
sys.dont_write_bytecode = True
def pieza(n):
    import importlib.util
    s = importlib.util.spec_from_file_location(n, os.path.join(os.path.dirname(os.path.abspath(__file__)), n + ".py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
SOC = "/run/onda-pin.sock"; D = "/var/lib/onda/pin"; LIBRES = 5
FORMA = {"pin": re.compile(r"[0-9]{4,12}"), "patron": re.compile(r"p(?!.*(.).*\1)[0-8]{4,9}")}
def molida(c, sal): return hashlib.scrypt(c.encode(), salt=sal, n=2 ** 15, r=8, p=1, maxmem=2 ** 26).hex()
def de(uid): return f"{D}/{int(uid)}.json"
def lee(uid):
    try:
        with open(de(uid)) as f: d = json.load(f); return d if isinstance(d, dict) and d.get("tipo") in FORMA and d.get("de") == pwd.getpwuid(uid).pw_name else {}      # el de una persona borrada no sirve para la siguiente
    except (OSError, ValueError, KeyError): return {}
def guarda(uid, d):
    os.makedirs(D, mode=0o700, exist_ok=True); os.chmod(D, 0o700); n = de(uid) + ".n"
    with os.fdopen(os.open(n, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f: json.dump(d, f); f.flush(); os.fsync(f.fileno())
    os.replace(n, de(uid))


def facil(tipo, c):
    """Las que cualquiera prueba primero."""
    if tipo == "patron": return False
    p = [(int(b) - int(a)) % 10 for a, b in zip(c, c[1:])]; return len(set(c)) == 1 or set(p) in ({1}, {9})


# El llavero (claves de Chrome, del wifi) se abre con la contraseña. Para que el PIN tambien lo abra, su llave se guarda tapada con el PIN: sin el, no sirve de nada.
def tapa(c, sal): return hashlib.scrypt(c.encode(), salt=sal, n=2 ** 16, r=8, p=1, maxmem=2 ** 27, dklen=56)
def guarda_llave(uid, clave, c, k=b""):
    if not k:
        try:
            k = pieza("cartera").suya(pwd.getpwuid(uid).pw_dir + "/.local/share/kwalletd", clave.encode())
        except (OSError, KeyError, ValueError): return {}
    sal = secrets.token_bytes(16); return {"llave": bytes(a ^ b for a, b in zip(k, tapa(c, sal))).hex(), "llave_sal": sal.hex()}
def abre_llave(d, c): return bytes(a ^ b for a, b in zip(bytes.fromhex(d["llave"]), tapa(c, bytes.fromhex(d["llave_sal"])))).hex() if d.get("llave") else ""


def contrasena(uid, c):
    """La contraseña de siempre, comprobada por el sistema."""
    try: u = pwd.getpwuid(uid).pw_name
    except KeyError: return False
    if not c or "\0" in c: return False
    r = subprocess.run(["/usr/sbin/unix_chkpwd", u, "nonull"], input=c.encode() + b"\0", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20); return r.returncode == 0


def atiende(uid, p, ahora=time.time):
    q = p.get("que")
    if uid == 0 and q == "prueba":      # la pantalla de entrada (SDDM) pregunta como administrador, por la persona que va a entrar
        try: uid = pwd.getpwnam(str(p.get("de", ""))).pw_uid
        except KeyError: return {"ok": False, "nada": True}
    if str(q).startswith("cod_"):      # la proteccion con codigos vive en el mismo servicio: es el unico que ve lo guardado
        if q == "cod_hecho": pieza("codigos").hecho(uid); return {}
        return pieza("codigos").atiende(uid, p, contrasena)
    d = lee(uid)
    if q == "estado": return {"tipo": d.get("tipo", ""), "largo": d.get("largo", 0), "espera": max(0, round(d.get("hasta", 0) - ahora()))}
    if q == "prueba":
        if not d: return {"ok": False, "nada": True}
        c = str(p.get("clave", ""))[:64]
        if not FORMA[d["tipo"]].fullmatch(c): return {"ok": False, "nada": True}      # es la contraseña: no cuenta como error del PIN
        if (e := d.get("hasta", 0) - ahora()) > 0: return {"ok": False, "espera": round(e)}
        # El error se anota antes de mirar: cortar la luz justo ahi no regala intentos.
        n = d.get("fallos", 0) + 1; d["fallos"] = n; d["hasta"] = ahora() + min(3600, 30 * 2 ** (n - LIBRES)) if n >= LIBRES else 0; guarda(uid, d)
        if hmac.compare_digest(molida(c, bytes.fromhex(d["sal"])), d["huella"]):
            d["fallos"] = 0; d["hasta"] = 0
            if k := d.pop("cruda", ""): d.update(guarda_llave(uid, "", c, bytes.fromhex(k)))
            guarda(uid, d); return {"ok": True, "llave": abre_llave(d, c)}
        return {"ok": False, "espera": round(max(0, d["hasta"] - ahora()))}
    if q == "llave":      # un PIN puesto antes de que abriera el llavero: la aprende al entrar con la contraseña, y se tapa con el PIN la proxima vez que se use
        k = str(p.get("llave", ""))
        if d and not d.get("llave") and re.fullmatch(r"[0-9a-f]{112}", k): d["cruda"] = k; guarda(uid, d)
        return {}
    if q in ("pon", "quita"):
        if not pieza("codigos").permitido(uid): return {"error": "Tienes puesta la protección con códigos: pide uno en Ajustes, Usuario", "codigos": True}
        # Quien se sienta en una sesion abierta no puede cambiarlo sin saber la contraseña.
        k = f"{D}/.{int(uid)}.c"; t = 0
        try: t = float(open(k).read())
        except (OSError, ValueError): pass
        if ahora() - t < 2: return {"error": "Espera un momento y prueba otra vez"}
        if not contrasena(uid, str(p.get("contrasena", ""))[:512]):
            os.makedirs(D, mode=0o700, exist_ok=True)
            with open(k, "w") as f: f.write(str(ahora()))
            return {"error": "Esa no es tu contraseña"}
        if q == "quita":
            if os.path.exists(de(uid)): os.unlink(de(uid))
            return {"tipo": "", "largo": 0}
        tipo, c = p.get("tipo"), str(p.get("clave", ""))
        if tipo not in FORMA or not FORMA[tipo].fullmatch(c): return {"error": "El PIN va de 4 a 12 números" if tipo == "pin" else "Une al menos 4 puntos"}
        if facil(tipo, c): return {"error": "Ese PIN lo adivina cualquiera. Prueba otro"}
        sal = secrets.token_bytes(16); guarda(uid, {**guarda_llave(uid, str(p.get("contrasena", "")), c), "de": pwd.getpwuid(uid).pw_name, "tipo": tipo, "largo": len(c) if tipo == "pin" else 0, "sal": sal.hex(), "huella": molida(c, sal), "fallos": 0, "hasta": 0}); return {"tipo": tipo, "largo": len(c) if tipo == "pin" else 0}
    return {"error": "No entendí"}


def servicio():
    s = socket.socket(fileno=3); s.settimeout(60)      # sin nadie que pregunte se cierra: el sistema lo abre otra vez cuando haga falta
    while True:
        try: c, _ = s.accept()
        except (TimeoutError, socket.timeout): return
        with c:
            c.settimeout(5)
            try:
                _, uid, _ = struct.unpack("3i", c.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12)); b = b""      # quien pregunta lo dice el sistema, no el que llama
                while not b.endswith(b"\n") and len(b) < 4096:
                    x = c.recv(4096)
                    if not x: break
                    b += x
                p = json.loads(b); r = atiende(uid, p) if isinstance(p, dict) else {"error": "No entendí"}
            except (OSError, ValueError, struct.error, subprocess.SubprocessError): r = {"error": "No se pudo"}
            try: c.sendall(json.dumps(r, ensure_ascii=False).encode() + b"\n")
            except OSError: pass


def pide(p):
    try:
        with socket.socket(socket.AF_UNIX) as s:
            s.settimeout(25); s.connect(SOC); s.sendall(json.dumps(p).encode() + b"\n"); b = b""
            while not b.endswith(b"\n"):
                x = s.recv(4096)
                if not x: break
                b += x
        return json.loads(b)
    except (OSError, ValueError): return {"error": "El sistema no contestó"}


def anota(r):
    """La pantalla de bloqueo solo necesita saber que dibujar: no es secreto."""
    if "tipo" in r:
        for k, v in (("modo", r["tipo"]), ("largo", r["largo"])): subprocess.run(["kwriteconfig6", "--file", "ondarc", "--group", "Bloqueo", "--key", k, str(v)], timeout=20)
    return r


def main(a):
    if a == ["servicio"]: servicio(); return 0
    if a == ["pam"]:
        c = sys.stdin.buffer.read(600).rstrip(b"\0\n").decode("utf-8", "replace")
        r = pide({"que": "prueba", "clave": c, "de": os.environ.get("PAM_USER", "")}); bien = r.get("ok") is True
        if bien and r.get("llave") and os.getuid(): subprocess.run(["/usr/bin/python3", "-I", "/usr/lib/onda/cartera.py", "llave"], input=r["llave"].encode(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)
        return 0 if bien else 1
    if a == ["llave"]: pide({"que": "llave", "llave": sys.stdin.read(200).strip()}); return 0
    if a == ["estado"]: r = pide({"que": "estado"})
    elif a == ["quita"] or len(a) == 2 and a[0] == "pon" and a[1] in FORMA:
        try: d = json.loads(sys.stdin.read(4096))
        except ValueError: d = {}
        r = anota(pide({"que": a[0], "tipo": a[-1], "contrasena": d.get("contrasena", ""), "clave": d.get("clave", "")}))
    else: print(__doc__); return 2
    print(json.dumps(r, ensure_ascii=False)); return 1 if "error" in r else 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
