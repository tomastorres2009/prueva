#!/usr/bin/python3 -I
"""Actualiza Onda desde su repositorio. Una sola linea dice que version hay; va firmada, y sin la firma de Onda no entra nada.

nueva.py busca            (el sistema, cada seis horas) mira la linea, descarga y comprueba
nueva.py instala          guarda un punto para volver, copia lo nuevo y lo asienta. Un renglon JSON por paso
nueva.py estado | avisa   lo que hay listo; el aviso en la pantalla
/etc/onda/nueva.conf puede traer otra direccion de la linea ({"linea": "https://..."}).
"""
import base64, hashlib, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time, urllib.request
LINEA = "https://raw.githubusercontent.com/tomastorres2009/prueva/main/actualizacion/estable"
FIRMA = "/usr/share/onda/firma.pub"; D = "/var/lib/onda/nueva"; ESTADO = "/var/lib/onda/nueva.json"; MAN = "/usr/share/onda/manifiesto.json"; AMB = {"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LC_ALL": "C.UTF-8", "DEBIAN_FRONTEND": "noninteractive"}
class Mal(Exception): pass
def dice(**o): print(json.dumps(o, ensure_ascii=False), flush=True)
def corre(*o, espera=1800, **k): return subprocess.run(o, capture_output=True, text=True, timeout=espera, env=AMB, **k)
def numeros(v): return tuple(int(x) for x in v.split("."))
def tengo():
    try:
        with open("/usr/share/onda/version") as f: return f.read().strip()
    except OSError: return "0"
def huella(r):
    h = hashlib.sha256()
    try:
        with open(r, "rb") as f:
            while b := f.read(1 << 20): h.update(b)
    except OSError: return ""
    return h.hexdigest()
def estado():
    try:
        with open(ESTADO, encoding="utf-8") as f: d = json.load(f)
    except (OSError, ValueError): d = {}
    d["tengo"] = tengo(); d["lista"] = bool(d.get("version") and numeros(d["version"]) > numeros(d["tengo"]) and d.get("bajada")); d["reinicia"] = os.path.exists("/run/onda-reinicia"); return d
def anota(d):
    os.makedirs(os.path.dirname(ESTADO), exist_ok=True)
    with open(ESTADO + ".n", "w", encoding="utf-8") as f: json.dump(d, f, ensure_ascii=False)
    os.chmod(ESTADO + ".n", 0o644); os.replace(ESTADO + ".n", ESTADO)


def baja(u, a=None, tope=400_000_000, aviso=None):
    if not u.startswith("https://") and not u.startswith("http://127.0.0.1:"): raise Mal("La dirección no es segura")
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Onda " + tengo(), "Cache-Control": "no-cache"}), timeout=30) as r:
            if a is None: return r.read(100_000)
            n, t = 0, int(r.headers.get("Content-Length") or 0)
            with open(a + ".parte", "wb") as f:
                while b := r.read(1 << 18):
                    n += len(b); f.write(b); aviso and aviso(n, t)
                    if n > tope: raise Mal("La descarga es más grande de lo que debería")
            os.replace(a + ".parte", a)
    except OSError as e: raise Mal("Sin internet no puedo buscar versiones nuevas") from e
def verdadera(linea, firma):
    """La firma es ed25519: solo quien tiene la clave de Onda puede hacer una que pase."""
    with tempfile.TemporaryDirectory() as t:
        for n, b in (("l", linea), ("f", firma)):
            with open(f"{t}/{n}", "wb") as f: f.write(b)
        return corre("openssl", "pkeyutl", "-verify", "-rawin", "-pubin", "-inkey", FIRMA, "-in", f"{t}/l", "-sigfile", f"{t}/f", espera=20).returncode == 0
def linea():
    try:
        with open("/etc/onda/nueva.conf") as f: u = json.load(f)["linea"]
    except (OSError, ValueError, KeyError, TypeError): u = LINEA
    b = baja(u); firma, _, l = b.strip().partition(b" ")          # «firma {json}», todo en un renglon
    try: ok = verdadera(l, base64.b64decode(firma, validate=True))
    except ValueError: ok = False
    if not ok: raise Mal("La actualización no trae la firma de Onda. No la toqué")
    d = json.loads(l)
    if not re.fullmatch(r"\d+(\.\d+){1,3}", d["version"]): raise Mal("La actualización viene mal hecha")
    return d
def busca(ruido=False):
    if os.path.exists("/run/live"): return
    d = linea(); e = estado()
    if numeros(d["version"]) <= numeros(tengo()): anota({"version": d["version"], "vista": time.time()}); return
    if e.get("version") == d["version"] and e.get("bajada") and all(huella(f"{D}/{p['n']}") == p["sha256"] for p in e["partes"]): anota({**{k: v for k, v in e.items() if k not in ("tengo", "lista", "reinicia")}, "vista": time.time()}); return
    if shutil.disk_usage("/var").free < 3e9: raise Mal("Falta espacio en el disco para la actualización")
    shutil.rmtree(D, ignore_errors=True); os.makedirs(D, mode=0o755); quedan = []
    def trae(p):
        if not re.fullmatch(r"[\w.+-]+", p["n"]): raise Mal("La actualización viene mal hecha")
        baja(p["url"], f"{D}/{p['n']}", aviso=(lambda n, t: dice(paso="Descargando", va=round(n / t, 2) if t else 0)) if ruido else None)
        if huella(f"{D}/{p['n']}") != p["sha256"]: raise Mal("La descarga llegó dañada. Se intenta de nuevo más tarde")
        quedan.append(p)
    for p in d["partes"]:
        if p.get("deb") and corre("dpkg-query", "-W", "-f=${Version}", p["deb"], espera=20).stdout == p["v"]: continue
        if p.get("solo"):   # lo pesado (fondos) solo si cambio algo ahi
            with tarfile.open(f"{D}/{d['partes'][0]['n']}") as t: m = json.load(t.extractfile(MAN[1:]))["a"]
            if all(huella("/" + r) == h for r, (h, _) in m.items() if r.startswith(p["solo"]) and h != "enlace"): continue
        trae(p)
    anota({"version": d["version"], "nota": d.get("nota", ""), "partes": quedan, "bajada": True, "vista": time.time()})


def instala():
    e = estado()
    if not e["lista"]: busca(True); e = estado()
    if not e["lista"]: dice(fin=True, nada=True); return
    for p in e["partes"]:
        if huella(f"{D}/{p['n']}") != p["sha256"]: shutil.rmtree(D, ignore_errors=True); anota({}); raise Mal("Lo descargado cambió. Búscala otra vez")
    dice(paso="Guardando un punto para volver", va=.1); r = corre("/usr/lib/onda/puntos.py", "crea", f"Antes de Onda {e['version']}", espera=3600); punto = r.returncode == 0
    if not punto: dice(ojo="No pude guardar un punto para volver atrás")
    dice(paso="Copiando lo nuevo", va=.35); T = "/var/lib/onda/nueva-abierta"; shutil.rmtree(T, ignore_errors=True); os.makedirs(T, mode=0o700)
    for p in e["partes"]:
        if not p.get("deb"):
            with tarfile.open(f"{D}/{p['n']}") as t: t.extractall(T, filter="tar")
    with open(T + MAN, encoding="utf-8") as f: nuevo = json.load(f)["a"]
    try:
        with open(MAN, encoding="utf-8") as f: viejo = json.load(f)["a"]
    except (OSError, ValueError): viejo = {}
    guardados = []
    for r, (h, modo) in nuevo.items():
        de, a = f"{T}/{r}", f"/{r}"
        if not os.path.lexists(de) or r in ("usr/share/onda/version", MAN[1:]): continue                                          # fondos que no cambiaron
        if r.startswith("etc/calamares") and not os.path.isdir("/etc/calamares"): continue   # el instalador ya no esta
        if h != "enlace" and r.startswith("etc/") and os.path.isfile(a) and huella(a) not in (h, viejo.get(r, [""])[0]): guardados.append(r); continue     # la persona lo cambio: se respeta
        os.makedirs(os.path.dirname(a), exist_ok=True); n = a + ".onda-nuevo"
        if os.path.lexists(n): os.unlink(n)
        if h == "enlace": os.symlink(os.readlink(de), n)
        else: shutil.copyfile(de, n); os.chmod(n, modo)
        os.replace(n, a)
    for r, (h, _) in viejo.items():                                                   # lo que Onda ya no trae, si nadie lo toco
        if r not in nuevo and os.path.isfile(f"/{r}") and huella(f"/{r}") == h: os.unlink(f"/{r}")
    dice(paso="Instalando los programas", va=.6); debs = [f"{D}/{p['n']}" for p in e["partes"] if p.get("deb")]
    try:
        with open("/usr/share/onda/hacen-falta") as f: faltan = [x for x in f.read().split() if corre("dpkg-query", "-W", "-f=${db:Status-Status}", x, espera=20).stdout != "installed"]
    except OSError: faltan = []
    if faltan: corre("apt-get", "update", "-qq")
    if debs or faltan:
        r = corre("apt-get", "install", "-y", "--no-install-recommends", "-o", "Dpkg::Options::=--force-confold", "-o", "DPkg::Lock::Timeout=300", *debs, *faltan)
        if r.returncode: raise Mal("No se pudieron instalar los programas. Puedes volver al punto guardado" if punto else "No se pudieron instalar los programas")
    # La version y la lista de archivos van al final: si algo falla antes, la actualizacion se puede repetir
    dice(paso="Terminando", va=.85); antes = tengo(); shutil.copyfile(f"{T}/usr/share/onda/version", "/usr/share/onda/version"); r = corre("sh", "/usr/lib/onda/asienta.sh")
    if r.returncode:
        with open("/usr/share/onda/version", "w") as f: f.write(antes + "\n")
        raise Mal("Algo no quedó en su sitio. Puedes volver al punto guardado, en Defensa")
    shutil.copyfile(T + MAN, MAN); shutil.rmtree(T, ignore_errors=True); shutil.rmtree(D, ignore_errors=True); anota({"version": e["version"], "vista": time.time(), "puesta": time.time()}); open("/run/onda-reinicia", "w").close()
    dice(fin=True, version=e["version"], respetados=guardados)
def avisa():
    e = estado(); F = os.path.join(os.environ.get("XDG_STATE_HOME") or os.path.expanduser("~/.local/state"), "onda/nueva-avisada")
    if not e["lista"]: return
    try:
        with open(F) as f: v, t = f.read().split()
        if v == e["version"] and time.time() - float(t) < 86400: return
    except (OSError, ValueError): pass
    os.makedirs(os.path.dirname(F), exist_ok=True)
    with open(F, "w") as f: f.write(f"{e['version']} {time.time()}")
    r = subprocess.run(["notify-send", "-a", "Onda", "-i", "onda", "-A", "ver=Actualizar", f"Onda {e['version']} está lista", e.get("nota") or "Ya se descargó. Instálala cuando quieras"], capture_output=True, text=True)
    if r.stdout.strip() == "ver": subprocess.Popen(["onda-ajustes", "actualizar"], start_new_session=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    try:
        if a in (["busca"], ["instala"]) and os.geteuid(): raise Mal("Hace falta permiso de administrador")
        if a == ["busca"]: busca(); dice(**estado())
        elif a == ["instala"]: instala()
        elif a == ["estado"]: dice(**estado())
        elif a == ["avisa"]: avisa()
        else: print(__doc__); sys.exit(2)
    except Mal as e: dice(error=str(e)); sys.exit(1)
    except (KeyError, ValueError, TypeError, tarfile.TarError, subprocess.TimeoutExpired, OSError) as e: dice(error="La actualización no se pudo poner", detalle=f"{type(e).__name__}: {e}"[:300]); sys.exit(1)
