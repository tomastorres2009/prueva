#!/usr/bin/python3
"""El motor de Archivos. Nada se pisa: lo que se reemplaza va a la papelera, y una copia a medias nunca queda con el nombre final.

archivos.py copia|mueve DESTINO CHOQUE RUTA...     CHOQUE: ambos | reemplaza | salta. Una linea por avance
archivos.py choca DESTINO RUTA...                  cuales ya existen alla
archivos.py bota|borra|restaura RUTA... | vacia    papelera. borra y restaura solo aceptan lo que esta en ella
archivos.py crea CARPETA carpeta|texto NOMBRE | renombra RUTA NOMBRE | deshace
archivos.py ordena [CARPETA]                       pilas: cada archivo suelto a la carpeta de su tipo (sin CARPETA, el Escritorio)
archivos.py comprime DESTINO zip|7z|tar.gz RUTA... | extrae RUTA DESTINO   (la clave, si lleva, entra por stdin)
archivos.py previa RUTA | pesa RUTA... | minis RUTA... | busca CARPETA TEXTO
archivos.py especial recientes|favoritos|compartido|papelera | lugares | monta NODO | expulsa NODO | favorito RUTA si|no | etiqueta COLOR|nada RUTA...
archivos.py ejecuta RUTA.AppImage
archivos.py con RUTA | abrecon APP RUTA... | siempre APP RUTA
archivos.py espacio CARPETA | repetidos CARPETA | viejas
"""
import configparser, errno, glob, json, mimetypes, os, re, secrets, shutil, signal, stat, subprocess, sys, time, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
CASA = os.path.expanduser("~"); BASURA = f"{CASA}/.local/share/Trash"; DIARIO = f"{CASA}/.local/state/onda/archivos-deshacer.json"; MIO = f"{CASA}/.config/onda-archivos.json"
COMPRIMIDO = (".zip", ".rar", ".7z", ".tar", ".tar.gz", ".tgz", ".tar.xz", ".txz", ".tar.bz2", ".tbz2", ".tar.zst", ".tzst", ".iso", ".cab")
PARTE = ".onda-parte-"


class Mal(Exception): pass
def dice(**d): print(json.dumps(d, ensure_ascii=False), flush=True)
def lee(r, d):
    try:
        with open(r, encoding="utf-8") as f: v = json.load(f)
        return v if type(v) is type(d) else d
    except (OSError, ValueError): return d
def guarda(r, v):
    os.makedirs(os.path.dirname(r), exist_ok=True)
    with open(r + ".n", "w", encoding="utf-8") as f: json.dump(v, f, ensure_ascii=False)
    os.replace(r + ".n", r)
def porque(e, que=""):
    n = getattr(e, "errno", None); q = f"«{os.path.basename(que)}»" if que else "Eso"
    return {errno.EACCES: f"{q} es del sistema o de otra persona", errno.EPERM: f"{q} es del sistema o de otra persona", errno.ENOSPC: "No queda espacio en ese disco", errno.EROFS: "Ese disco es solo para leer",
            errno.ENOENT: f"{q} ya no está ahí", errno.EFBIG: "Ese disco no acepta archivos tan grandes", errno.ENAMETOOLONG: "El nombre es demasiado largo", errno.EIO: "El disco dio un error al leer"}.get(n, f"No pude con {q}")


# --- deshacer: se guarda lo ultimo que se hizo, con lo justo para volver atras
def anota(que, pares):
    if pares: guarda(DIARIO, (lee(DIARIO, []) + [{"que": que, "pares": pares, "cuando": int(time.time())}])[-30:])
def deshace():
    l = lee(DIARIO, [])
    if not l: raise Mal("No hay nada que deshacer")
    u = l.pop(); n = 0; mal = 0
    if u["que"] == "nombres":
        v = [(a, b, f"{os.path.dirname(b)}/.onda-{os.getpid()}-{i}") for i, (a, b) in enumerate(u["pares"]) if os.path.lexists(b)]; otros = {b for _, b, _ in v}
        v = [x for x in v if not os.path.lexists(x[0]) or x[0] in otros]
        for _, b, t in v: os.rename(b, t)
        for a, _, t in v: os.rename(t, a)
        guarda(DIARIO, l)
        if not v: raise Mal("Ya no se puede: esos archivos cambiaron de lugar")
        return dice(listo=True, hechos=len(v), fallos=len(u["pares"]) - len(v), dice="Volvieron los nombres de antes")
    for a, b in reversed(u["pares"]):
        try:
            if a and en_basura(a) and u["que"] != "bota": saca(a, b)      # lo reemplazado vuelve
            elif u["que"] in ("mueve", "renombra"):
                if not os.path.lexists(b) or os.path.lexists(a): mal += 1; continue
                os.makedirs(os.path.dirname(a), exist_ok=True); corre(b, a)
            elif u["que"] in ("copia", "crea"):
                if os.path.lexists(b): a_la_basura(b)
                else: mal += 1; continue
            elif u["que"] == "bota": saca(b, a)
            n += 1
        except (OSError, Mal): mal += 1
    guarda(DIARIO, l)
    if not n: raise Mal("Ya no se puede: esos archivos cambiaron de lugar")
    dice(listo=True, hechos=n, fallos=mal, dice={"mueve": "Volvió a su lugar", "renombra": "Volvió el nombre de antes", "copia": "Quité la copia", "crea": "Quité lo nuevo", "bota": "Lo saqué de la papelera"}[u["que"]])


# --- papelera (la misma de todo el escritorio)
def a_la_basura(r):
    """Devuelve donde quedo. En otro disco usa la papelera de ese disco."""
    r = os.path.abspath(r); s = os.lstat(r)
    if os.path.ismount(r) or r in ("/", CASA) or r.startswith(BASURA): raise Mal("Eso no se puede borrar desde aquí")
    os.makedirs(BASURA, exist_ok=True); b = BASURA; origen = r
    if os.lstat(BASURA).st_dev != s.st_dev:
        raiz = os.path.dirname(r)
        while not os.path.ismount(raiz): raiz = os.path.dirname(raiz)
        b = f"{raiz}/.Trash-{os.getuid()}"; origen = os.path.relpath(r, raiz)
    os.makedirs(b + "/files", 0o700, True); os.makedirs(b + "/info", 0o700, True)
    n, x = nombre_ext(os.path.basename(r), stat.S_ISDIR(s.st_mode)); i = 1
    while True:
        q = f"{n}{x}" if i == 1 else f"{n}.{i}{x}"
        try: f = os.open(f"{b}/info/{q}.trashinfo", os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError: i += 1; continue
        if os.path.lexists(f"{b}/files/{q}"): os.close(f); os.unlink(f"{b}/info/{q}.trashinfo"); i += 1; continue
        break
    with os.fdopen(f, "w") as o: o.write(f"[Trash Info]\nPath={urllib.parse.quote(origen)}\nDeletionDate={time.strftime('%Y-%m-%dT%H:%M:%S')}\n")
    try: os.rename(r, f"{b}/files/{q}")
    except OSError: os.unlink(f"{b}/info/{q}.trashinfo"); raise
    return f"{b}/files/{q}"


def ficha_basura(r):
    d, q = os.path.split(r); b = os.path.dirname(d); p = configparser.RawConfigParser(); p.optionxform = str
    try: p.read(f"{b}/info/{q}.trashinfo", encoding="utf-8"); i = p["Trash Info"]; o = urllib.parse.unquote(i["Path"]); return (o if o.startswith("/") else os.path.join(os.path.dirname(b), o)), i.get("DeletionDate", "")
    except (configparser.Error, KeyError, OSError): return "", ""
def en_basura(r):
    d = os.path.dirname(os.path.abspath(r)); return d == BASURA + "/files" or re.search(rf"/\.Trash-{os.getuid()}/files$", d) is not None
def saca(r, a=None):
    if not en_basura(r) or not os.path.lexists(r): raise Mal("Eso ya no está en la papelera")
    a = a or ficha_basura(r)[0]
    if not a: raise Mal("No sé de dónde salió ese archivo. Arrástralo a una carpeta")
    os.makedirs(os.path.dirname(a), exist_ok=True); a = libre(a); corre(r, a); quita_ficha(r); return a
def quita_ficha(r):
    try: os.unlink(f"{os.path.dirname(os.path.dirname(r))}/info/{os.path.basename(r)}.trashinfo")
    except OSError: pass
def borra_del_todo(r):
    if not en_basura(r): raise Mal("Solo se borra para siempre lo que está en la papelera")
    if os.path.isdir(r) and not os.path.islink(r):
        def suelta(f, x, e): os.chmod(os.path.dirname(x), 0o700); os.chmod(x, 0o700, follow_symlinks=False) if not os.path.islink(x) else None; f(x)
        shutil.rmtree(r, onexc=suelta)
    else: os.unlink(r)
    quita_ficha(r)


# --- nombres
def nombre_ext(n, carpeta=False):
    if carpeta: return n, ""
    for e in (".tar.gz", ".tar.xz", ".tar.bz2", ".tar.zst"):
        if n.lower().endswith(e) and len(n) > len(e): return n[:-len(e)], n[-len(e):]
    return os.path.splitext(n)
def libre(r):
    if not os.path.lexists(r): return r
    d, n = os.path.split(r); b, x = nombre_ext(n, os.path.isdir(r)); b = re.sub(r" \(\d+\)$", "", b); i = 2
    while os.path.lexists(f"{d}/{b} ({i}){x}"): i += 1
    return f"{d}/{b} ({i}){x}"
def bueno(n):
    n = n.strip()
    if not n or n in (".", "..") or "/" in n or "\0" in n: raise Mal("Ese nombre no sirve: no puede estar vacío ni llevar /")
    if len(n.encode()) > 250: raise Mal("Ese nombre es demasiado largo")
    return n


# --- copiar y mover
class Avance:
    def __init__(s, total, cuantos): s.total, s.cuantos, s.va, s.n, s.t, s.t0, s.nombre = total, cuantos, 0, 0, 0, time.monotonic(), ""
    def suma(s, b):
        s.va += b; t = time.monotonic()
        if t - s.t > 0.12:
            s.t = t; v = s.va / max(0.4, t - s.t0); dice(va=s.va, total=s.total, n=s.n, de=s.cuantos, nombre=s.nombre, falta=round((s.total - s.va) / v) if v and t - s.t0 > 2 else None)
def cuenta(rutas):
    b = n = 0
    for r in rutas:
        cola = [r]
        while cola:
            x = cola.pop()
            try: s = os.lstat(x)
            except OSError: continue
            if stat.S_ISDIR(s.st_mode):
                try: cola += [e.path for e in os.scandir(x)]
                except OSError: pass
            else: b += s.st_size if stat.S_ISREG(s.st_mode) else 0; n += 1
    return b, n
def corre(a, b, av=None):
    """Mueve. En el mismo disco es al instante; a otro disco copia, revisa y recien ahi quita el original."""
    if os.path.lexists(b): raise FileExistsError(errno.EEXIST, "ya existe", b)
    try: os.rename(a, b)
    except OSError as e:
        if e.errno != errno.EXDEV: raise
        copia_uno(a, b, av or Avance(1, 1), True)
def copia_archivo(a, b, av):
    s = os.lstat(a); t = f"{os.path.dirname(b)}/{PARTE}{secrets.token_hex(4)}"; av.nombre = os.path.basename(a); TEMPORALES.add(t)
    try:
        with open(a, "rb") as x, open(t, "xb") as y:
            hechos = 0
            while True:
                try: k = os.copy_file_range(x.fileno(), y.fileno(), 8 << 20)
                except OSError as e:
                    if e.errno not in (errno.EXDEV, errno.EINVAL, errno.ENOSYS, errno.EOPNOTSUPP): raise
                    k = 0
                if not k: break
                hechos += k; av.suma(k)
            x.seek(hechos); y.seek(hechos)
            while p := x.read(4 << 20): y.write(p); hechos += len(p); av.suma(len(p))
            y.flush(); os.fsync(y.fileno()) if os.fstat(y.fileno()).st_dev != s.st_dev else None
        if os.path.getsize(t) != hechos: raise OSError(errno.EIO, "quedo cortado")
        try: shutil.copystat(a, t, follow_symlinks=False)
        except OSError: pass     # en una USB no hay permisos que copiar
        if os.path.lexists(b): raise FileExistsError(errno.EEXIST, "ya existe", b)
        os.rename(t, b)
    finally:
        TEMPORALES.discard(t)
        if os.path.lexists(t): os.unlink(t)
def copia_uno(a, b, av, quita=False):
    s = os.lstat(a)
    if stat.S_ISLNK(s.st_mode): os.symlink(os.readlink(a), b)
    elif stat.S_ISDIR(s.st_mode):
        os.mkdir(b)
        for n in sorted(os.listdir(a)): copia_uno(f"{a}/{n}", f"{b}/{n}", av, quita)
        try: shutil.copystat(a, b)
        except OSError: pass
        if quita: os.rmdir(a)
        return
    elif stat.S_ISREG(s.st_mode): copia_archivo(a, b, av)
    else: return     # tuberias y dispositivos no se copian
    av.n += 1
    if quita: os.unlink(a)
def junta(a, b, av, mueve, choque, pares):
    """Una carpeta sobre otra del mismo nombre: se juntan."""
    for n in sorted(os.listdir(a)): pasa(f"{a}/{n}", f"{b}/{n}", av, mueve, choque, pares)
    if mueve:
        try: os.rmdir(a)
        except OSError: pass
def pasa(a, b, av, mueve, choque, pares):
    if os.path.lexists(b):
        if choque == "salta": x, n = cuenta([a]); av.n += n; av.suma(x); return
        if choque == "ambos": b = libre(b)
        elif os.path.isdir(a) and not os.path.islink(a) and os.path.isdir(b) and not os.path.islink(b): return junta(a, b, av, mueve, choque, pares)
        else: pares.append([a_la_basura(b), b])     # lo reemplazado se puede recuperar
    av.nombre = os.path.basename(a); (corre(a, b, av) if mueve else copia_uno(a, b, av)); pares.append([a, b])
def lleva(mueve, destino, choque, rutas):
    destino = os.path.realpath(destino)
    if choque not in ("ambos", "reemplaza", "salta") or not os.path.isdir(destino): raise Mal("Esa carpeta ya no está")
    if not os.access(destino, os.W_OK): raise Mal(f"«{os.path.basename(destino) or 'El disco'}» es del sistema: ahí no puedes guardar")
    v = []
    for r in map(os.path.abspath, rutas):
        if not os.path.lexists(r): continue
        if os.path.isdir(r) and not os.path.islink(r) and (destino + "/").startswith(os.path.realpath(r) + "/"): raise Mal(f"No puedo poner «{os.path.basename(r)}» dentro de sí misma")
        if mueve and os.path.realpath(os.path.dirname(r)) == destino: continue
        if mueve and (r in ("/", CASA) or os.path.ismount(r)): raise Mal("Eso no se puede mover")
        v.append(r)
    if not v: return dice(listo=True, hechos=0, nuevos=[])
    aca = os.stat(destino).st_dev; b, n = cuenta(v); hace_falta = b if not mueve else sum(cuenta([r])[0] for r in v if os.lstat(r).st_dev != aca)
    f = os.statvfs(destino)
    if hace_falta and f.f_bavail * f.f_frsize < hace_falta + (32 << 20): raise Mal(f"No cabe: faltan {mide(hace_falta + (32 << 20) - f.f_bavail * f.f_frsize)}")
    av = Avance(b, n); pares = []; mal = []; nuevos = []; dice(va=0, total=b, n=0, de=n, nombre=os.path.basename(v[0]))
    try:
        for r in v:
            m = f"{destino}/{os.path.basename(r)}"; antes = len(pares)
            if not mueve and os.path.realpath(os.path.dirname(r)) == destino: m = libre(m)   # copiar en el mismo lugar: otra al lado
            try: pasa(r, m, av, mueve, choque, pares)
            except OSError as e:
                if e.errno in (errno.ENOSPC, errno.EROFS): raise Mal(porque(e)) from None
                mal.append(porque(e, r))
            nuevos += [p[1] for p in pares[antes:] if os.path.dirname(p[1]) == destino]
    finally: anota("mueve" if mueve else "copia", pares)
    dice(listo=True, hechos=len(pares), nuevos=nuevos, fallos=mal[:3], nfallos=len(mal))
def mide(b): return f"{b / 1e9:.1f} GB".replace(".", ",") if b >= 1e9 else f"{max(1, round(b / 1e6))} MB"


# --- comprimidos. bsdtar no deja que un archivo se salga de la carpeta (../ o rutas absolutas)
NADA = "-"     # sin clave igual se le pasa una: si no, bsdtar se queda preguntando para siempre
def clave(): return "" if sys.stdin.isatty() else sys.stdin.read(4096).strip("\n")
def bsd(*a, c="", **k): return subprocess.run(["bsdtar", *a, "--passphrase", c or NADA], stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace", env={**os.environ, "LC_ALL": "C.UTF-8"}, **k)
def comprime(destino, tipo, rutas):
    if tipo not in ("zip", "7z", "tar.gz"): raise Mal("No conozco ese tipo")
    b = os.path.dirname(os.path.abspath(rutas[0])); n = nombre_ext(os.path.basename(rutas[0]), os.path.isdir(rutas[0]))[0] if len(rutas) == 1 else os.path.basename(b) or "Archivos"
    if any(os.path.dirname(os.path.abspath(r)) != b for r in rutas): raise Mal("Elige archivos de una misma carpeta")
    a = libre(f"{destino}/{n}.{tipo}"); t = f"{destino}/{PARTE}{secrets.token_hex(4)}.{tipo}"; TEMPORALES.add(t); total, de = cuenta(rutas); dice(va=0, total=total, n=0, de=de, nombre=os.path.basename(a))
    p = subprocess.Popen(["bsdtar", "-a", "-cf", t, "-C", b, "--", *("./" + os.path.basename(r) if os.path.basename(r).startswith(("-", "@")) else os.path.basename(r) for r in rutas)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True); HIJOS.append(p)
    # El avance se saca de lo que bsdtar lleva leido.
    while p.poll() is None:
        try:
            with open(f"/proc/{p.pid}/io") as f: v = int(re.search(r"rchar: (\d+)", f.read())[1])
            dice(va=min(v, total), total=total, n=0, de=de, nombre=os.path.basename(a))
        except (OSError, TypeError): pass
        time.sleep(0.25)
    if p.returncode or not os.path.exists(t): raise Mal("No pude comprimirlo. Revisa que haya espacio")
    os.rename(t, a); TEMPORALES.discard(t); anota("crea", [["", a]]); dice(listo=True, hechos=1, nuevos=[a])
def extrae(r, destino):
    c = clave(); n = nombre_ext(os.path.basename(r))[0]; l = bsd("-tvf", r, c=c, timeout=120); total = sum(int(m[1]) for x in l.stdout.splitlines() if (m := re.match(r"-\S+\s+\d+\s+\S+\s+\S+\s+(\d+)\s", x)))
    pide = "assphrase" in l.stderr or "ncrypted" in l.stderr
    if l.returncode and not l.stdout and not pide: raise Mal("Ese archivo está dañado o no lo sé abrir")
    f = os.statvfs(destino)
    if f.f_bavail * f.f_frsize < total + (32 << 20): raise Mal(f"No cabe: al extraerlo ocupa {mide(total)}")
    t = f"{destino}/{PARTE}{secrets.token_hex(4)}"; os.mkdir(t); TEMPORALES.add(t); dice(va=0, total=total, n=0, de=0, nombre=os.path.basename(r))
    p = subprocess.Popen(["bsdtar", "-xf", r, "-C", t, "--no-same-owner", "--no-same-permissions", "--passphrase", c or NADA], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, env={**os.environ, "LC_ALL": "C.UTF-8"}); HIJOS.append(p)
    while p.poll() is None:
        try:
            with open(f"/proc/{p.pid}/io") as f: v = int(re.search(r"wchar: (\d+)", f.read())[1])
            dice(va=min(v, total), total=total, n=0, de=0, nombre=os.path.basename(r))
        except (OSError, TypeError): pass
        time.sleep(0.25)
    e = p.stderr.read()
    if p.returncode and ("assphrase" in e or "ncrypted" in e): return dice(clave=True, mala=bool(c))
    if p.returncode and not os.listdir(t): raise Mal("Ese archivo está dañado o no lo sé abrir")
    d = os.listdir(t); a = libre(f"{destino}/{d[0] if len(d) == 1 else n}"); os.rename(f"{t}/{d[0]}" if len(d) == 1 else t, a)
    if len(d) == 1: os.rmdir(t)
    TEMPORALES.discard(t); anota("crea", [["", a]]); dice(listo=True, hechos=1, nuevos=[a], fallos=["Algunas partes estaban dañadas"] if p.returncode else [], nfallos=1 if p.returncode else 0)


# --- mirar
def atributo(r, k):
    try: return os.getxattr(r, "user." + k).decode("utf-8", "replace")
    except OSError: return ""
def ficha(r, **mas):
    s = os.lstat(r); e = stat.S_ISLNK(s.st_mode)
    if e:
        try: s = os.stat(r)
        except OSError: pass
    return {"n": os.path.basename(r), "r": r, "d": stat.S_ISDIR(s.st_mode), "t": 0 if stat.S_ISDIR(s.st_mode) else s.st_size, "c": int(s.st_mtime), "o": os.path.basename(r).startswith("."), "e": e, "q": atributo(r, "xdg.tags").split(",")[0], **mas}
def fichas(rutas):
    v = []
    for r in rutas:
        try: v.append(ficha(r))
        except OSError: continue
    return v
def cada(r):
    from datetime import datetime
    try: return datetime.fromisoformat(r).timestamp()
    except ValueError: return 0
def xdg(q, d):
    try: b = subprocess.run(["xdg-user-dir", q], capture_output=True, text=True, timeout=5).stdout.strip()
    except (OSError, subprocess.TimeoutExpired): b = ""
    return b if b and os.path.realpath(b) != os.path.realpath(CASA) else f"{CASA}/{d}"
def especial(q):
    if q == "favoritos": return fichas(lee(MIO, {}).get("favoritos", []))
    if q == "compartido":       # lo que llego del celular o de otra PC: compartir.py le deja una marca
        v = []
        for d, ds, fs in os.walk(xdg("DOWNLOAD", "Descargas")):
            if d.count("/") - xdg("DOWNLOAD", "Descargas").count("/") > 2: ds[:] = []
            v += [os.path.join(d, x) for x in fs if atributo(os.path.join(d, x), "onda.llego")]
        r = fichas(v)
        for x in r: x["c"] = int(float(atributo(x["r"], "onda.llego") or 0)) or x["c"]
        return sorted(r, key=lambda x: -x["c"])[:200]
    if q == "papelera":
        v = []
        for b in [BASURA] + [f"{m}/.Trash-{os.getuid()}" for m in montados()]:
            try: l = list(os.scandir(b + "/files"))
            except OSError: continue
            for e in l:
                o, c = ficha_basura(e.path)
                try: v.append(ficha(e.path, **{"n": os.path.basename(o) or e.name, "de": o, "c": int(cada(c)) or int(e.stat(follow_symlinks=False).st_mtime)}))
                except OSError: continue
        return sorted(v, key=lambda x: -x["c"])
    import xml.etree.ElementTree as X
    v = {}
    try:
        for b in X.parse(f"{CASA}/.local/share/recently-used.xbel").getroot().iter("bookmark"):
            u = urllib.parse.urlparse(b.get("href", ""))
            if u.scheme == "file": v[urllib.parse.unquote(u.path)] = cada(max(b.get("visited", ""), b.get("modified", "")).replace("Z", "+00:00"))
    except (OSError, X.ParseError): pass
    for d in (xdg("DOWNLOAD", "Descargas"), xdg("DOCUMENTS", "Documentos"), xdg("DESKTOP", "Escritorio"), xdg("PICTURES", "Imágenes")):
        try: l = list(os.scandir(d))
        except OSError: continue
        for e in l:
            try:
                if e.is_file() and not e.name.startswith("."): v[e.path] = max(v.get(e.path, 0), e.stat().st_mtime)
            except OSError: continue
    r = []
    for p, c in sorted(v.items(), key=lambda x: -x[1])[:140]:
        try: f = ficha(p)
        except OSError: continue
        if not f["d"] and not p.endswith((".desktop", ".crdownload", ".part")): f["c"] = int(c); r.append(f)
    return r[:100]


def bloques():
    try: l = json.loads(subprocess.run(["lsblk", "-J", "-b", "-o", "NAME,PATH,SIZE,FSTYPE,LABEL,PARTLABEL,MOUNTPOINT,RM,HOTPLUG,TYPE,MODEL,PARTTYPENAME"], capture_output=True, text=True, timeout=8).stdout)["blockdevices"]
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired): return []
    v = []
    def baja(x, padre):
        x["fuera"] = bool(x.get("rm") or x.get("hotplug") or padre and padre["fuera"]); x["modelo"] = (x.get("model") or padre and padre["modelo"] or "").strip(); v.append(x)
        for h in x.get("children") or []: baja(h, x)
    for x in l: baja(x, None)
    return v
def montados(): return [x["mountpoint"] for x in bloques() if (x.get("mountpoint") or "").startswith(("/media/", "/run/media/", "/mnt/"))]
def lugares():
    v = []
    for x in bloques():
        m = x.get("mountpoint") or ""; f = x.get("fstype") or ""; p = x.get("parttypename") or ""
        if not f or f in ("swap", "crypto_LUKS", "LVM2_member", "squashfs") or m in ("/", "/home", "/boot", "/boot/efi", "[SWAP]") or m.startswith(("/run/live", "/usr/lib/live")) or re.search("EFI|recovery|reserved", p, re.I) or x.get("type") == "loop" and not m: continue
        if f == "BitLocker" and any(h.get("mountpoint") for h in x.get("children") or []): continue      # ya esta abierto: se ve el de adentro
        w = f in ("ntfs", "BitLocker") and not x["fuera"]
        v.append({"nodo": x["path"], "ruta": m, "usb": x["fuera"] or x["path"].startswith("/dev/loop"), "windows": w, "cerrado": f == "BitLocker", "nombre": x.get("label") if f != "BitLocker" and x.get("label") else ("Windows" if w else x["modelo"] if x["fuera"] and x["modelo"] else "Disco de " + mide(x["size"]))})
    q = os.path.expanduser("~")
    return {"privada": q + "/Privada" if os.path.ismount(q + "/Privada") else "", "nubes": [x for x in sorted(glob.glob(q + "/Nube/*")) if os.path.ismount(x)], "discos": v, "carpetas": {k: r for k, d in (("DOCUMENTS", "Documentos"), ("DOWNLOAD", "Descargas"), ("PICTURES", "Imágenes"), ("VIDEOS", "Videos"), ("MUSIC", "Música"), ("DESKTOP", "Escritorio")) if os.path.isdir(r := xdg(k, d))}, "favoritos": lee(MIO, {}).get("favoritos", []), "proyectos": next((d for d in (f"{CASA}/Proyectos", f"{CASA}/proyectos", f"{CASA}/Projects") if os.path.isdir(d)), "")}
def disco(que, nodo):
    if not any(x["path"] == nodo for x in bloques()): raise Mal("Ese disco ya no está")
    r = subprocess.run(["udisksctl", "mount" if que == "monta" else "unmount", "-b", nodo], capture_output=True, text=True, timeout=120)
    if r.returncode:
        if "busy" in r.stderr: raise Mal("Hay algo abierto en ese disco. Ciérralo y vuelve a probar")
        if "ntfs" in r.stderr.lower() and re.search("hibern|unclean|dirty", r.stderr, re.I): raise Mal("Windows quedó en pausa. Enciéndelo y apágalo del todo una vez")
        raise Mal("No pude abrir ese disco" if que == "monta" else "No pude expulsarlo")
    if que == "expulsa":
        d = next((x for x in bloques() if x["path"] == nodo), None)
        if d and d.get("type") == "loop" or re.match(r"/dev/loop\d", nodo): subprocess.run(["udisksctl", "loop-delete", "-b", re.match(r"/dev/loop\d+", nodo)[0]], capture_output=True, timeout=60)
        elif d and d["fuera"]: subprocess.run(["udisksctl", "power-off", "-b", nodo], capture_output=True, timeout=60)
        return dice(listo=True)
    dice(listo=True, ruta=next((x["mountpoint"] for x in bloques() if x["path"] == nodo), ""))


def tipo(r):
    from gi.repository import Gio
    return Gio.content_type_guess(r, None)[0] if not os.path.exists(r) else Gio.File.new_for_path(r).query_info("standard::content-type", 0, None).get_content_type()
def previa(r):
    d = ficha(r); s = os.stat(r) if os.path.exists(r) else os.lstat(r); n = r.lower()
    d.update(origen=re.sub(r"^www\.", "", urllib.parse.urlparse(atributo(r, "xdg.origin.url") or atributo(r, "xdg.referrer.url")).netloc), mio=s.st_uid == os.getuid(), escribe=os.access(r, os.W_OK), ejecuta=not d["d"] and bool(s.st_mode & 0o100), dentro=None)
    if d["e"]: d["va"] = os.path.realpath(r)
    if d["d"]: d["cosas"] = sum(1 for _ in os.scandir(r)); return d
    try:
        if n.endswith(COMPRIMIDO):
            l = bsd("-tvf", r, timeout=25).stdout.splitlines(); f = [m for x in l if (m := re.match(r"([-dl])\S+\s+\d+\s+\S+\s+\S+\s+(\d+)\s+\S+\s+\S+\s+\S+\s+(.*)$", x))]
            d["dentro"] = [m[3].split(" -> ")[0] for m in f if m[1] == "-"][:60]; d["archivos"] = sum(m[1] == "-" for m in f); d["alextraer"] = sum(int(m[2]) for m in f)
        elif n.endswith((".mp3", ".flac", ".ogg", ".m4a", ".wav", ".opus", ".aac")):
            import mutagen
            m = mutagen.File(r, easy=True); d["dura"] = round(m.info.length) if m else 0; d["titulo"] = (m.get("title") or [""])[0] if m else ""; d["artista"] = (m.get("artist") or [""])[0] if m else ""
        elif n.endswith(".pdf"):
            m = re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", r], capture_output=True, text=True, errors="replace", timeout=10).stdout); d["paginas"] = int(m[1]) if m else 0
        elif (t := tipo(r)).startswith("image/") and not n.endswith(".svg"):
            from PIL import Image
            with Image.open(r) as i: d["ancho"], d["alto"] = i.size
        elif t.startswith("text/") or t in ("application/json", "application/xml", "application/x-shellscript", "application/javascript", "application/x-desktop", "application/toml", "application/yaml", "application/sql") or s.st_size and s.st_size < 200000:
            with open(r, "rb") as f: b = f.read(6000)
            if b"\0" not in b: d["texto"] = b.decode("utf-8", "replace")[:4000]
    except Exception: pass     # sin vista previa igual se ven los datos
    return d


def pesa(rutas):
    os.nice(10)
    for r in rutas:
        t = 0; cola = [r]; vistos = set()
        while cola:
            try: l = list(os.scandir(cola.pop()))
            except OSError: continue
            for e in l:
                try: s = e.stat(follow_symlinks=False)
                except OSError: continue
                if stat.S_ISDIR(s.st_mode): cola.append(e.path) if not os.path.ismount(e.path) else None
                elif s.st_nlink > 1 and (s.st_dev, s.st_ino) in vistos: continue
                else: vistos.add((s.st_dev, s.st_ino)) if s.st_nlink > 1 else None; t += s.st_blocks * 512
        dice(ruta=r, pesa=t)
def minis(rutas):
    import galeria as g
    os.nice(10); os.makedirs(f"{g.C}/minis", exist_ok=True)
    for r in rutas:
        try:
            m = g.mini(r, os.stat(r))
            if not os.path.exists(m):
                n = r.lower(); t = m + ".n"
                if n.endswith(g.VIDEO): subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", "1", "-i", "file:" + r, "-frames:v", "1", "-vf", "scale=-2:'min(420,ih)'", "-f", "image2", "-c:v", "mjpeg", t], timeout=40, stderr=subprocess.DEVNULL)
                elif n.endswith(".pdf"): subprocess.run(["pdftoppm", "-jpeg", "-singlefile", "-f", "1", "-scale-to", "420", r, t], timeout=30, stderr=subprocess.DEVNULL); os.replace(t + ".jpg", t)
                else: i = g.abre(r); i.thumbnail((900, 420)); g.plana(i).save(t, "JPEG", quality=84)
                os.replace(t, m)
            dice(ruta=r, mini=m)
        except Exception: continue


def plano(t):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c))
def busca(d, q):
    q = plano(q).split(); vistos = set(); n = 0
    if not q: return
    def sale(r, **m):
        nonlocal n
        if r in vistos or n >= 400: return
        try: f = ficha(r, **m)
        except OSError: return
        vistos.add(r); n += 1; dice(**f)
    cola = [d]
    while cola and n < 400:
        b = cola.pop(0)
        try: l = sorted(os.scandir(b), key=lambda e: e.name.lower())
        except OSError: continue
        for e in l:
            if e.name.startswith(".") or e.name in ("node_modules", "__pycache__"): continue
            p = plano(e.name)
            if all(x in p for x in q): sale(e.path)
            try:
                if e.is_dir(follow_symlinks=False) and not (b == "/" and e.name in ("proc", "sys", "dev", "run")): cola.append(e.path)
            except OSError: pass
    # Y lo que esta escrito adentro, si el indice lo tiene.
    try: r = subprocess.run(["baloosearch6", "-l", "40", "-d", d, " ".join(q)], capture_output=True, text=True, timeout=6).stdout
    except (OSError, subprocess.TimeoutExpired): return
    for x in r.splitlines():
        if x.startswith("/"): sale(x, dentro=True)


# --- que ocupa espacio
def espacio(d):
    """Las carpetas mas pesadas: un nivel, y las grandes se abren un poco mas."""
    os.nice(5); f = os.statvfs(d); dice(total=f.f_blocks * f.f_frsize, libre=f.f_bavail * f.f_frsize)
    def suma(r):
        t = 0; cola = [r]
        while cola:
            try: l = list(os.scandir(cola.pop()))
            except OSError: continue
            for e in l:
                try: s = e.stat(follow_symlinks=False)
                except OSError: continue
                # Desde la USB cada archivo dice ser de otro disco: lo que cuenta es si ahi hay algo montado.
                if stat.S_ISDIR(s.st_mode): cola.append(e.path) if not os.path.ismount(e.path) else None
                else: t += s.st_blocks * 512
        return t
    for e in sorted(os.scandir(d), key=lambda e: e.name):
        if e.is_symlink() or os.path.ismount(e.path): continue
        try: b = suma(e.path) if e.is_dir() else e.stat().st_blocks * 512
        except OSError: continue
        if b: dice(ruta=e.path, n=e.name, d=e.is_dir(), pesa=b)
def repetidos(d):
    """Iguales byte a byte. Solo carpetas de la persona, nunca ocultas ni proyectos."""
    import hashlib
    os.nice(10); por = {}
    for b, ds, fs in os.walk(d):
        ds[:] = [x for x in ds if not x.startswith(".") and x not in ("node_modules", "__pycache__", "steamapps") and not os.path.exists(f"{b}/{x}/.git") and not os.path.ismount(f"{b}/{x}")]
        for n in fs:
            r = f"{b}/{n}"
            try: s = os.lstat(r)
            except OSError: continue
            if stat.S_ISREG(s.st_mode) and s.st_size >= 200000 and s.st_nlink == 1: por.setdefault(s.st_size, []).append((s.st_mtime, r))
    def huella(r, todo):
        h = hashlib.blake2b(digest_size=20)
        with open(r, "rb") as f:
            if not todo: h.update(f.read(65536))
            else:
                while p := f.read(4 << 20): h.update(p)
        return h.digest()
    for t, l in sorted(por.items(), reverse=True):
        for todo in (False, True):
            g = {}
            for m, r in l:
                try: g.setdefault(huella(r, todo), []).append((m, r))
                except OSError: continue
            l = [x for v in g.values() if len(v) > 1 for x in v]
            if not l: break
        else:
            for v in g.values():
                if len(v) > 1: dice(t=t, rutas=[r for _, r in sorted(v)])     # el primero es el mas viejo: el original
def viejas():
    d = xdg("DOWNLOAD", "Descargas"); h = time.time() - 90 * 86400; v = []
    try: l = list(os.scandir(d))
    except OSError: l = []
    for e in l:
        try: s = e.stat(follow_symlinks=False)
        except OSError: continue
        if not e.name.startswith(".") and stat.S_ISREG(s.st_mode) and max(s.st_mtime, s.st_atime, s.st_ctime) < h: v.append(ficha(e.path))
    return sorted(v, key=lambda x: -x["t"])


PILAS = (("Fotos", ".jpg .jpeg .png .webp .gif .bmp .heic .heif .avif .tif .tiff .svg"), ("Videos", ".mp4 .mkv .webm .mov .avi .m4v .3gp"), ("Música", ".mp3 .flac .ogg .m4a .wav .opus .aac"), ("Documentos", ".pdf .doc .docx .odt .txt .md .rtf .epub"), ("Hojas y presentaciones", ".xls .xlsx .ods .csv .ppt .pptx .odp"),
         ("Comprimidos", ".zip .rar .7z .tar .gz .xz .bz2 .zst .tgz .iso"), ("Código", ".py .js .ts .html .css .json .java .c .cpp .h .sh .sql .php .rs .go .ipynb .kt .dart"), ("Instaladores", ".deb .appimage .exe .msi .apk .flatpakref .run"))
def ordena(d):
    d = os.path.realpath(d); v = {}
    if not os.path.isdir(d) or d in ("/", CASA) or not (d + "/").startswith((CASA + "/", "/run/media/", "/media/", "/mnt/")): raise Mal("Ordeno el Escritorio, Descargas o una carpeta tuya")
    for e in os.scandir(d):
        # Los accesos directos y lo que aun se esta bajando se quedan donde estan
        if e.name.startswith(".") or not e.is_file(follow_symlinks=False) or e.name.endswith((".desktop", ".part", ".crdownload", ".parte")): continue
        v.setdefault(next((n for n, x in PILAS if os.path.splitext(e.name)[1].lower() in x.split()), "Otros"), []).append(e.path)
    pares = []
    try:
        for n, l in v.items():
            if n == "Otros" and len(l) < 3 or len(l) < 2 and not os.path.isdir(f"{d}/{n}"): continue      # una carpeta para un solo archivo estorba mas
            os.makedirs(f"{d}/{n}", exist_ok=True)
            for a in l: b = libre(f"{d}/{n}/{os.path.basename(a)}") if os.path.lexists(f"{d}/{n}/{os.path.basename(a)}") else f"{d}/{n}/{os.path.basename(a)}"; os.rename(a, b); pares.append([a, b])
    except OSError as e: raise Mal(porque(e)) from None
    finally: anota("mueve", pares)
    dice(listo=True, hechos=len(pares), pilas=sorted({os.path.basename(os.path.dirname(b)) for _, b in pares}))


def nombres(n, rutas):
    """Varios de una vez: «Paseo 1.jpg», «Paseo 2.jpg»... en el orden en que llegan. Se deshace como cualquier otro."""
    n = bueno(n); l = [os.path.abspath(x) for x in rutas]; cifras = len(str(len(l))); van = set(l); pares = []; metas = []
    for i, a in enumerate(l, 1):
        x = "" if os.path.isdir(a) else nombre_ext(os.path.basename(a))[1]; b = f"{os.path.dirname(a)}/{bueno(f'{n} {i:0{cifras}}{x}')}"
        if os.path.lexists(b) and b not in van: raise Mal(f"Ya hay algo que se llama «{os.path.basename(b)}»")
        metas.append(b)
    # Primero a un nombre de paso: asi no se pisan entre ellos si ya se llamaban parecido
    paso = [f"{os.path.dirname(a)}/.onda-{os.getpid()}-{i}" for i, a in enumerate(l)]; van = 0
    try:
        for a, t in zip(l, paso): os.rename(a, t); van += 1
    except OSError as e:
        for a, t in list(zip(l, paso))[:van]: os.rename(t, a)
        raise Mal(porque(e)) from None
    for a, t, b in zip(l, paso, metas): os.rename(t, b); a != b and pares.append([a, b])
    anota("nombres", pares); dice(listo=True, hechos=len(l), nuevos=metas)


# --- abrir con
def con(r):
    from gi.repository import Gio
    t = tipo(r); d = Gio.AppInfo.get_default_for_type(t, False); v = []
    for a in ([d] if d else []) + Gio.AppInfo.get_recommended_for_type(t) + Gio.AppInfo.get_fallback_for_type(t):
        if a.get_id() and a.should_show() and all(x["id"] != a.get_id() for x in v): v.append({"id": a.get_id(), "nombre": a.get_name(), "icono": a.get_icon().to_string() if a.get_icon() else ""})
    if t.startswith("text/") or t in ("application/json", "application/octet-stream", "application/x-shellscript"):
        for a in Gio.AppInfo.get_recommended_for_type("text/plain"):
            if a.should_show() and all(x["id"] != a.get_id() for x in v): v.append({"id": a.get_id(), "nombre": a.get_name(), "icono": ""})
    return {"tipo": t, "de": d.get_id() if d else "", "apps": v[:12]}


TEMPORALES, HIJOS = set(), []
def corta(*_):
    for p in HIJOS:
        if p.poll() is None: p.terminate()
    raise SystemExit(143)     # los finally limpian; lo ya copiado queda anotado para deshacer
def main():
    signal.signal(signal.SIGTERM, corta); a = sys.argv[1:]; q = a[0] if a else ""; r = a[1:]
    try:
        if q in ("copia", "mueve") and len(r) >= 3: lleva(q == "mueve", r[0], r[1], r[2:])
        elif q == "choca" and len(r) >= 2: dice(l=[os.path.basename(x) for x in r[1:] if os.path.lexists(f"{r[0]}/{os.path.basename(x)}") and os.path.realpath(os.path.dirname(os.path.abspath(x))) != os.path.realpath(r[0])])
        elif q == "bota" and r:
            p = []; mal = []
            for x in r:
                try: p.append([os.path.abspath(x), a_la_basura(x)])
                except OSError as e: mal.append(porque(e, x))
            anota("bota", p); dice(listo=True, hechos=len(p), fallos=mal[:3], nfallos=len(mal))
        elif q in ("borra", "restaura") and r:
            n = []
            for x in r: n.append(saca(x)) if q == "restaura" else borra_del_todo(x)
            dice(listo=True, hechos=len(r), nuevos=n)
        elif q == "vacia" and not r:
            for x in especial("papelera"):
                try: borra_del_todo(x["r"])
                except OSError: continue
            dice(listo=True, hechos=1)
        elif q == "crea" and len(r) == 3 and r[1] in ("carpeta", "texto"):
            x = libre(f"{r[0]}/{bueno(r[2])}"); os.mkdir(x) if r[1] == "carpeta" else open(x, "x").close(); anota("crea", [["", x]]); dice(listo=True, hechos=1, nuevos=[x])
        elif q == "renombra" and len(r) == 2:
            v = os.path.abspath(r[0]); x = f"{os.path.dirname(v)}/{bueno(r[1])}"
            if x == v: return dice(listo=True, hechos=0, nuevos=[v])
            if os.path.lexists(x) and not os.path.samefile(v, x): raise Mal(f"Ya hay algo que se llama «{os.path.basename(x)}»")
            os.rename(v, x); anota("renombra", [[v, x]]); dice(listo=True, hechos=1, nuevos=[x])
        elif q == "nombres" and len(r) >= 3: nombres(r[0], r[1:])
        elif q == "deshace": deshace()
        elif q == "ordena" and len(r) < 2: ordena(r[0] if r else xdg("DESKTOP", "Escritorio"))
        elif q == "comprime" and len(r) >= 3: comprime(os.path.abspath(r[0]), r[1], r[2:])
        elif q == "extrae" and len(r) == 2: extrae(os.path.abspath(r[0]), os.path.abspath(r[1]))
        elif q == "previa" and len(r) == 1: dice(**previa(r[0]))
        elif q == "pesa": pesa(r)
        elif q == "minis": minis(r)
        elif q == "busca" and len(r) == 2: busca(r[0], r[1])
        elif q == "especial" and r and r[0] in ("recientes", "favoritos", "compartido", "papelera"): dice(l=especial(r[0]))
        elif q == "lugares": dice(**lugares())
        elif q in ("monta", "expulsa") and len(r) == 1: disco(q, r[0])
        elif q == "favorito" and len(r) == 2:
            d = lee(MIO, {}); l = [x for x in d.get("favoritos", []) if x != r[0]]; d["favoritos"] = l + ([r[0]] if r[1] == "si" else []); guarda(MIO, d); dice(listo=True)
        elif q == "etiqueta" and len(r) >= 2:
            for x in r[1:]:
                try: os.setxattr(x, "user.xdg.tags", r[0].encode()) if r[0] != "nada" else os.removexattr(x, "user.xdg.tags")
                except OSError as e:
                    if e.errno != errno.ENODATA: raise Mal("Ese disco no guarda etiquetas") from None
            dice(listo=True, hechos=len(r) - 1)
        elif q == "con" and len(r) == 1: dice(**con(r[0]))
        elif q in ("abrecon", "siempre") and len(r) >= 2:
            from gi.repository import Gio
            x = next((y for y in Gio.AppInfo.get_all() if y.get_id() == r[0]), None)
            if not x: raise Mal("Esa app ya no está")
            if q == "siempre": x.set_as_default_for_type(tipo(r[1]))
            else: subprocess.Popen(["gtk-launch", r[0], *r[1:]], start_new_session=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            dice(listo=True)
        elif q == "ejecuta" and len(r) == 1:
            if not r[0].lower().endswith(".appimage") or not os.path.isfile(r[0]): raise Mal("Eso no es un programa que pueda abrir")
            os.chmod(r[0], os.stat(r[0]).st_mode | 0o100); subprocess.Popen([os.path.abspath(r[0])], cwd=CASA, start_new_session=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); dice(listo=True)
        elif q == "espacio" and len(r) == 1: espacio(r[0]); dice(listo=True)
        elif q == "repetidos" and len(r) == 1: repetidos(r[0]); dice(listo=True)
        elif q == "viejas": dice(l=viejas())
        else: print(__doc__); return 2
    except Mal as e: dice(error=str(e)); return 1
    except OSError as e: dice(error=porque(e, e.filename if isinstance(e.filename, str) else "")); return 1
    finally:
        for t in list(TEMPORALES):
            try: shutil.rmtree(t) if os.path.isdir(t) else os.unlink(t)
            except OSError: pass


if __name__ == "__main__": sys.exit(main())
