#!/usr/bin/python3 -I
"""Cambiar la contraseña con calma: un codigo que solo se ve en la app Códigos (que tiene su propia contraseña) y una hora de espera.
Si alguien se sienta en la PC abierta y se sabe la clave, no alcanza: le falta el codigo, y la hora da tiempo de cancelar. Todo pasa en esta PC.

codigos.py estado                 (JSON) si esta prendido y en que va el pedido
codigos.py activa|pide|confirma|abre|renueva|olvide|apaga      datos por la entrada, en JSON
codigos.py cancela | aviso | pam  pam lo llama el sistema cuando alguien cambia una contraseña, por cualquier camino

Lo guardado lo ve solo el sistema: lo atiende el mismo servicio del PIN, que es quien llama a atiende().
"""
import hashlib, hmac, json, os, pwd, secrets, subprocess, sys, time
D = "/var/lib/onda/codigos"; HORA = 3600; DIA = 86400; VALE = 600; LIBRES = 5
def _de(uid): return f"{D}/{int(uid)}.json"
def _lee(uid):
    try:
        with open(_de(uid)) as f: d = json.load(f); return d if isinstance(d, dict) and d.get("de") == pwd.getpwuid(uid).pw_name else {}
    except (OSError, ValueError, KeyError): return {}
def _guarda(uid, d):
    os.makedirs(D, mode=0o700, exist_ok=True); n = _de(uid) + ".n"
    with os.fdopen(os.open(n, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f: json.dump(d, f); f.flush(); os.fsync(f.fileno())
    os.replace(n, _de(uid))
def _molida(c, sal): return hashlib.scrypt(c.encode(), salt=bytes.fromhex(sal), n=2 ** 15, r=8, p=1, maxmem=2 ** 26).hex()
def _hora():
    """La hora de pared y el rato que lleva prendida la PC: adelantar el reloj no acorta la espera."""
    try:
        with open("/proc/sys/kernel/random/boot_id") as f: b = f.read().strip()
    except OSError: b = ""
    return {"t": time.time(), "b": b, "p": time.clock_gettime(time.CLOCK_BOOTTIME)}
def _pasado(d, ya): return ya["p"] - d["p"] if d.get("b") == ya["b"] else max(0, ya["t"] - d["t"])


def _fase(d, ya):
    """(en que va, segundos que faltan)"""
    p = d.get("pedido")
    if not p: return "", 0
    if not p.get("confirmado"): r = VALE - _pasado(p["nace"], ya); return ("codigo", r) if r > 0 else ("", 0)
    r = _pasado(p["confirmado"], ya); return ("espera", HORA - r) if r < HORA else ("listo", HORA + DIA - r) if r < HORA + DIA else ("", 0)
def permitido(uid, ahora=_hora):
    """Lo que preguntan el cambio de contraseña, el del PIN y el de entrar sin clave."""
    d = _lee(uid); return not d or _fase(d, ahora())[0] == "listo"
NO = "Tienes puesta la protección con códigos: pide uno en Ajustes, Usuario"


def _clave(uid, d, c, ya):
    """La de la app Códigos, con el mismo freno del PIN. None si esta bien, o lo que hay que decir."""
    if (e := d.get("freno", 0) - ya["t"]) > 0: return f"Muchos intentos. Espera {round(e)} segundos"
    n = d["fallos"] = d.get("fallos", 0) + 1; d["freno"] = ya["t"] + min(3600, 30 * 2 ** (n - LIBRES)) if n >= LIBRES else 0; _guarda(uid, d)
    if not hmac.compare_digest(_molida(str(c)[:128], d["sal"]), d["huella"]): return "Esa no es la contraseña de Códigos"
    d["fallos"] = 0; d["freno"] = 0; _guarda(uid, d); return None


def atiende(uid, p, contrasena, ahora=_hora):
    q, d, ya = p.get("que", "")[4:], _lee(uid), ahora(); fase, falta = _fase(d, ya); o = d.get("olvido")
    def dice(**k): f, r = _fase(d, ahora()); return {"si": bool(d), "fase": f, "falta": round(r), "olvido": max(0, round(DIA - _pasado(d["olvido"], ya))) if d.get("olvido") else None, **k}
    if q == "estado": return dice()
    if q == "puede": return {"ok": permitido(uid, ahora), "dice": NO}
    if q == "cancela":      # cancelar es siempre lo seguro: no pide nada
        if d and (d.pop("pedido", None) or d.pop("olvido", None)): d.pop("olvido", None); _guarda(uid, d)
        return dice()
    if q in ("activa", "pide", "olvide") and not contrasena(uid, str(p.get("contrasena", ""))[:512]): return {"error": "Esa no es la contraseña de tu PC"}
    if q in ("activa", "renueva"):
        c = str(p.get("nueva", ""))
        if not 6 <= len(c) <= 128: return {"error": "Ponle 6 letras o números por lo menos"}
        if q == "activa" and d: return {"error": "Ya está prendida"}
        if q == "activa" and contrasena(uid, c): return {"error": "Tiene que ser distinta a la de tu PC"}
        if q == "renueva":      # con la de antes, o un dia despues de haber dicho que se olvido
            if not d: return {"error": "No está prendida"}
            if not (o and _pasado(o, ya) >= DIA) and (m := _clave(uid, d, p.get("clave", ""), ya)): return {"error": m}
        sal = secrets.token_hex(16); d = {**({} if q == "activa" else d), "de": pwd.getpwuid(uid).pw_name, "sal": sal, "huella": _molida(c, sal), "fallos": 0, "freno": 0}; d.pop("olvido", None); _guarda(uid, d); return dice()
    if not d: return {"error": "La protección con códigos no está prendida"}
    if q == "pide":
        if fase in ("espera", "listo"): return dice()
        d["pedido"] = {"codigo": f"{secrets.randbelow(10 ** 6):06d}", "nace": ya, "malas": 0, "para": str(p.get("para", ""))[:40]}; _guarda(uid, d); return dice(nuevo=True)
    if q == "confirma":
        if fase != "codigo": return {"error": "Ese código ya venció. Pide otro"}
        x = d["pedido"]; x["malas"] += 1
        if x["malas"] > 5: d.pop("pedido"); _guarda(uid, d); return {"error": "Muchos intentos. Pide otro código"}
        if not hmac.compare_digest(x["codigo"], "".join(c for c in str(p.get("codigo", "")) if c.isdigit())[:12]): _guarda(uid, d); return {"error": "Ese no es el código"}
        x.pop("codigo"); x["confirmado"] = ya; d["vistos"] = [{"t": round(ya["t"]), "para": x["para"]}, *d.get("vistos", [])][:20]; _guarda(uid, d); return dice()
    if q == "abre":
        if m := _clave(uid, d, p.get("clave", ""), ya): return {"error": m}
        return dice(codigo=d["pedido"]["codigo"] if fase == "codigo" else "", para=(d.get("pedido") or {}).get("para", ""), vistos=d.get("vistos", []))
    if q == "olvide":
        if not o: d["olvido"] = ya; _guarda(uid, d)
        return dice()
    if q == "apaga":
        if m := _clave(uid, d, p.get("clave", ""), ya): return {"error": m}
        if fase != "listo": return {"error": "Para apagarla también hace falta el código y la hora de espera"}
        os.unlink(_de(uid)); d = {}; return {"si": False, "fase": "", "falta": 0}
    return {"error": "No entendí"}


def hecho(uid):
    """La contraseña ya se cambio: ese permiso no sirve dos veces."""
    d = _lee(uid)
    if d.pop("pedido", None): _guarda(uid, d)


# --- del lado de la persona ---
def pide(p):
    import importlib.util
    s = importlib.util.spec_from_file_location("pin", "/usr/lib/onda/pin.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m.pide(p)
def isla(tipo, titulo, texto, boton=None):
    d = {"tipo": tipo, "titulo": titulo, "texto": texto, **({"boton": boton} if boton else {})}
    subprocess.run(["gdbus", "call", "--session", "-d", "org.onda.Isla", "-o", "/org/onda/Isla", "-m", "org.onda.Isla.Alerta", json.dumps(d, ensure_ascii=False)], capture_output=True, timeout=5)
def notifica(titulo, texto, abre=True):
    """Queda tambien en los avisos, por si no se estaba mirando. El codigo nunca va en el aviso."""
    subprocess.Popen(["notify-send", "-a", "Códigos", "-i", "onda-codigos", *(["-h", "string:desktop-entry:onda-codigos"] if abre else []), "--", titulo, texto], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
def reloj(r):
    """Que avise cuando se cumpla la hora, aunque Ajustes se cierre. Al volver a entrar se pone otra vez (onda-codigos.desktop)."""
    subprocess.run(["systemctl", "--user", "stop", "onda-codigos.timer"], capture_output=True)
    if r.get("fase") == "espera": subprocess.run(["systemd-run", "--user", "--quiet", "--collect", "--unit=onda-codigos", f"--on-active={max(1, r['falta'] + 1)}", "/usr/bin/python3", "-I", "/usr/lib/onda/codigos.py", "aviso"], capture_output=True)


def main(a):
    if a == ["pam"]:      # passwd y parientes. El sistema (root, sin nadie detras) pasa: es quien arregla la PC
        if os.getuid() == 0 and os.environ.get("PAM_RUSER", "root") in ("", "root"): return 0
        # passwd corre como el sistema, y el servicio mira quien llama: hay que volver a ser la persona antes de preguntar
        u = os.getuid(); hay = True
        if os.geteuid() == 0: hay = os.path.exists(f"/var/lib/onda/codigos/{u}.json"); os.setresuid(u, u, u)
        if not hay: return 0
        r = pide({"que": "cod_puede"})
        if r.get("ok") is not True: print(NO if "error" not in r else r["error"]); return 1
        return 0
    if a == ["aviso"]:
        r = pide({"que": "cod_estado"})
        if r.get("fase") == "listo": notifica("Ya puedes cambiar tu contraseña", "Ajustes, Usuario. Tienes un día para hacerlo")
        elif r.get("fase") == "espera": reloj(r)
        return 0
    if len(a) == 1 and a[0] in ("estado", "cancela", "activa", "pide", "confirma", "abre", "renueva", "olvide", "apaga"):
        d = {}
        if a[0] not in ("estado", "cancela"):
            try: d = json.loads(sys.stdin.read(4096))
            except ValueError: pass
        r = pide({**(d if isinstance(d, dict) else {}), "que": "cod_" + a[0]})
        if r.get("nuevo"): notifica("Te llegó un código", "Ábrelo en Códigos. Vale 10 minutos")
        if a[0] == "confirma" and r.get("fase") == "espera": reloj(r); notifica("Alguien va a cambiar tu contraseña", "Se podrá en una hora. Si no fuiste tú, abre Códigos y cancela")
        if a[0] == "olvide" and "error" not in r: notifica("Alguien dijo que olvidó la contraseña de Códigos", "Se podrá poner otra en un día. Si no fuiste tú, abre Códigos y cancela")
        if a[0] in ("cancela", "apaga"): reloj({})
        print(json.dumps(r, ensure_ascii=False)); return 1 if "error" in r else 0
    print(__doc__); return 2
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
