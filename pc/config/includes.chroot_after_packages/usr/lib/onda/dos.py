#!/usr/bin/python3 -I
"""Los comandos de Windows en la terminal de Onda. dos.py COMANDO cosas...

Los nombres de abajo (C) se ponen como alias en share/onda/terminal/dos.sh. Lo que se borra va a la papelera, igual que en Archivos.
"""
import datetime, fnmatch, glob, json, os, re, shutil, signal, socket, subprocess, sys, time
L = "/usr/lib/onda"; sys.path.insert(0, L); sys.dont_write_bytecode = True
CASA = os.path.expanduser("~")
class Mal(Exception): pass
def tenue(t): return f"\033[2m{t}\033[0m" if sys.stdout.isatty() and not os.environ.get("NO_COLOR") else t
def sale(*o, espera=20):
    try: return subprocess.run(o, capture_output=True, text=True, errors="replace", timeout=espera).stdout
    except (OSError, subprocess.TimeoutExpired): return ""
def datos(*o):
    try: return json.loads(sale(*o) or "[]")
    except ValueError: return []
def lanza(*o):
    if not shutil.which(o[0]): raise Mal(f"No está {o[0]} en esta PC")
    subprocess.Popen(o, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
def pasa(*o):
    if not shutil.which(o[0]): raise Mal(f"No está {o[0]} en esta PC")
    sys.stdout.flush(); os.execvp(o[0], o)
def miles(n): return f"{n:,}".replace(",", ".")

# --- rutas: C:\Users\Tomas\Documents es ~/Documentos
XDG = {"documents": "DOCUMENTS", "documentos": "DOCUMENTS", "downloads": "DOWNLOAD", "descargas": "DOWNLOAD", "desktop": "DESKTOP", "escritorio": "DESKTOP", "pictures": "PICTURES", "imágenes": "PICTURES", "imagenes": "PICTURES", "music": "MUSIC", "música": "MUSIC", "musica": "MUSIC", "videos": "VIDEOS"}
VARS = {"userprofile": CASA, "homepath": CASA, "home": CASA, "appdata": CASA + "/.config", "localappdata": CASA + "/.local/share", "temp": "/tmp", "tmp": "/tmp", "username": os.path.basename(CASA), "public": "/home", "systemdrive": "C:", "cd": os.getcwd()}
def xdg(n):
    try:
        with open(CASA + "/.config/user-dirs.dirs") as f: m = re.search(rf'^XDG_{XDG[n]}_DIR="(.+)"', f.read(), re.M)
    except OSError: m = None
    return m[1].replace("$HOME", CASA) if m else None
def unidades():
    v = []
    for x in datos("lsblk", "-J", "-o", "MOUNTPOINT,LABEL,FSTYPE").get("blockdevices", []) if shutil.which("lsblk") else []:
        for y in [x] + (x.get("children") or []):
            m = y.get("mountpoint") or ""
            if m.startswith(("/media/", "/run/media/", "/mnt/")): v.append(m)
    return sorted(set(v))
def ruta(t):
    """De como se escribe en Windows a la de verdad. Mayusculas y minusculas dan igual, como alla."""
    t = re.sub(r"%([^%]+)%", lambda m: VARS.get(m[1].lower(), m[0]), t.strip().strip('"')).replace("\\", "/")
    m = re.match(r"([A-Za-z]):(/?)(.*)$", t)
    if m:
        l, r = m[1].upper(), m[3]
        if l == "C":
            if not m[2] and not r: return os.getcwd()
            p = r.split("/")
            if p[0].lower() in ("users", "usuarios"):
                q = p[1] if len(p) > 1 else ""; t = "/home" if not q else "/".join([f"/home/{q}" if os.path.isdir(f"/home/{q}") else CASA] + p[2:])
            else: t = "/" + r
        else:
            u = unidades(); i = ord(l) - ord("D")
            if not 0 <= i < len(u): raise Mal(f"El sistema no puede encontrar la unidad {l}:")
            t = u[i] + "/" + r
    t = os.path.expanduser(t) or "."
    if os.path.lexists(t): return t
    a = os.path.normpath(os.path.join(os.getcwd(), t)); d = "/"
    for n in [x for x in a.split("/") if x]:   # parte por parte, sin mirar mayusculas
        s = os.path.join(d, n)
        if not os.path.lexists(s) and not re.search(r"[*?]", n):
            if d.rstrip("/") == CASA and n.lower() in XDG and os.path.isdir(xdg(n.lower()) or ""): s = xdg(n.lower())
            else:
                try: s = next((os.path.join(d, x) for x in sorted(os.listdir(d)) if x.lower() == n.lower()), s)
                except OSError: pass
        d = s
    return t if not os.path.lexists(os.path.dirname(d)) else d if t.startswith("/") else os.path.relpath(d)
def abre(t, carpetas=True):
    """Lo que calza con un nombre o con *.txt. En Windows *.* es todo."""
    r = ruta(t)
    if os.path.lexists(r) or not re.search(r"[*?]", os.path.basename(r)): return [r] if os.path.lexists(r) else []
    d, n = os.path.split(r); n = "*" if n == "*.*" else n
    try: v = sorted(os.listdir(d or "."), key=str.lower)
    except OSError: return []
    v = [os.path.join(d, x) for x in v if fnmatch.fnmatchcase(x.lower(), n.replace("[", "[[]").lower()) and not x.startswith(".")]
    return [x for x in v if carpetas or not os.path.isdir(x)]
def parte(a, largas=()):
    """Separa /s /q de los nombres. /tmp es una carpeta y no una opcion."""
    o, r = {}, []
    for x in a:
        if re.fullmatch(r"(/[A-Za-z?](:[^/]*|-?[A-Za-z]?)?)+", x) and not (len(x) > 3 and ":" not in x and x.count("/") == 1) or x.lower().lstrip("/") in largas and x[:1] == "/":
            for y in ([x[1:]] if x.lower().lstrip("/") in largas else x[1:].split("/")):
                k, _, v = y.partition(":")
                if not v and k.lower() not in largas and len(k) > 1: k, v = k[0], k[1:]
                o[k.lower()] = v
        else: r.append(x)
    return o, r
TODOS = False
def seguro(t):
    global TODOS
    if TODOS: return True
    if not sys.stdin.isatty(): raise Mal("Hace falta confirmar. Agrega /y (o /q al borrar)")
    try: r = input(f"{t} (Sí/No/Todos): ").strip().lower()
    except (EOFError, KeyboardInterrupt): print(); raise SystemExit(1) from None
    TODOS = r[:1] == "t"; return r[:1] in ("s", "y", "t")

# --- archivos
def fecha(s): return datetime.datetime.fromtimestamp(s).strftime("%d/%m/%Y  %I:%M ") + ("a. m." if time.localtime(s).tm_hour < 12 else "p. m.")
def dir_(a):
    """dir [carpeta o *.txt] [/a /b /s /w /o:n|s|d]|Lo que hay en una carpeta"""
    o, r = parte(a); v = [ruta(x) for x in r] or ["."]; hallo = False
    def lista(d, filtro):
        try: e = list(os.scandir(d))
        except PermissionError: raise Mal("Acceso denegado.") from None
        e = [x for x in e if ("a" in o or x.name[0] != ".") and (not filtro or fnmatch.fnmatchcase(x.name.lower(), filtro.lower()))]
        if "a" in o and o["a"].lstrip(":"): e = [x for x in e if x.is_dir() == ("d" in o["a"].lower() and "-" not in o["a"])]
        k = o.get("o", "n").lower(); q = k.lstrip("-:")[:1] or "n"
        return sorted(e, key=lambda x: (x.stat(follow_symlinks=False).st_size if q == "s" else x.stat(follow_symlinks=False).st_mtime if q == "d" else (not x.is_dir(), x.name.lower()) if q == "g" else os.path.splitext(x.name)[1].lower() if q == "e" else x.name.lower()), reverse=k.startswith("-"))
    for x in v:
        d, f = (x, "") if os.path.isdir(x) else os.path.split(x); d = d or "."; f = "" if f == "*.*" else f
        if not os.path.isdir(d): raise Mal("El sistema no puede encontrar la ruta especificada.")
        T = [0, 0, 0]
        for raiz in ([d] if "s" not in o else (w for w, h, _ in os.walk(d) if not h.sort() or True)):
            try: e = lista(raiz, f)
            except (Mal, OSError):
                if "s" in o: continue
                raise
            if not e and ("s" in o or f): continue
            hallo = True
            if "b" in o: [print(os.path.join(os.path.abspath(raiz), y.name) if "s" in o else y.name) for y in e]; continue
            print(f"\n Directorio de {os.path.abspath(raiz)}\n"); n = p = c = 0
            if "w" in o:
                w = [f"[{y.name}]" if y.is_dir() else y.name for y in e]; an = max(map(len, w), default=1) + 2; q = max(1, shutil.get_terminal_size().columns // an)
                for i in range(0, len(w), q): print("".join(z.ljust(an) for z in w[i:i + q]).rstrip())
            for y in e:
                s = y.stat(follow_symlinks=False); es = y.is_dir()
                if es: c += 1
                else: n += 1; p += s.st_size
                if "w" not in o: print(f"{fecha(s.st_mtime)}  {'<DIR>'.ljust(15) if es else miles(s.st_size).rjust(15)} {y.name}")
            print(f"{str(n).rjust(16)} archivos {miles(p).rjust(15)} bytes"); T[0] += n; T[1] += p; T[2] += c
        if hallo and "b" not in o:
            if "s" in o: print(f"\n     Total de archivos en la lista:\n{str(T[0]).rjust(16)} archivos {miles(T[1]).rjust(15)} bytes")
            print(f"{str(T[2]).rjust(16)} carpetas {miles(shutil.disk_usage(d).free).rjust(15)} bytes libres")
        if f and not hallo: raise Mal("No se encuentra el archivo")
def uno(de, a, o):
    """Un archivo, completo o nada: primero a un lado y despues con su nombre."""
    if os.path.lexists(a):
        if os.path.exists(a) and os.path.samefile(de, a): raise Mal("No se puede copiar un archivo sobre sí mismo.")
        if os.path.isdir(a): raise Mal(f"{a} es una carpeta.")
        if "y" not in o and not seguro(f"¿Sobrescribir {a}?"): return 0
    t = f"{a}.onda-{os.getpid()}"
    try: shutil.copy2(de, t, follow_symlinks=False); os.replace(t, a)
    finally:
        if os.path.lexists(t): os.unlink(t)
    return 1
def copy(a):
    """copy QUÉ [DÓNDE] [/y]|Copia archivos"""
    o, r = parte(a)
    if not r or len(r) > 2 and not os.path.isdir(ruta(r[-1])): raise Mal("La sintaxis del comando no es correcta. Va así: copy foto.jpg Documentos\n(si un nombre tiene espacios, va entre comillas)")
    v = [x for t in r[:-1] or r for x in abre(t)]; d = ruta(r[-1]) if len(r) > 1 else "."   # bash entrega los *.txt ya abiertos: por eso pueden venir varios
    if len(v) == 1 and os.path.isdir(v[0]): v = [x.path for x in os.scandir(v[0])]
    v = [x for x in v if os.path.isfile(x)]
    if not v: raise Mal("El sistema no puede encontrar el archivo especificado.")
    if len(v) > 1 and not os.path.isdir(d): raise Mal("Para copiar varios, el destino tiene que ser una carpeta que exista.")
    n = 0
    for x in v: n += uno(x, os.path.join(d, os.path.basename(x)) if os.path.isdir(d) else d, o)
    print(f"{str(n).rjust(9)} archivo(s) copiado(s).")
def xcopy(a):
    """xcopy CARPETA DÓNDE [/s /e /y]|Copia una carpeta entera (también robocopy)"""
    o, r = parte(a, ("mir", "xo", "np", "move", "purge", "copyall")); r = [x for x in r if not re.fullmatch(r"/[A-Za-z]+(:\S*)?", x)]
    if len(r) < 2: raise Mal("Va así: xcopy Carpeta Destino /e")
    de, a_ = ruta(r[0]), ruta(r[1])
    if os.path.isfile(de) or re.search(r"[*?]", de): return copy([r[0], r[1]] + (["/y"] if "y" in o else []))
    if not os.path.isdir(de): raise Mal("El sistema no puede encontrar la ruta especificada.")
    if (os.path.realpath(a_) + "/").startswith(os.path.realpath(de) + "/"): raise Mal("No se puede copiar una carpeta dentro de ella misma.")
    if ROBO: o["e"] = ""; o["y"] = ""
    if {"mir", "purge", "move"} & set(o): print("Copio todo, pero no borro nada en el origen ni en el destino.")
    n = 0
    for w, h, f in os.walk(de):
        q = os.path.join(a_, os.path.relpath(w, de)); os.makedirs(q, exist_ok=True)
        for x in f: n += uno(os.path.join(w, x), os.path.normpath(os.path.join(q, x)), o)
        if not {"s", "e"} & set(o): break
    print(f"{n} archivo(s) copiado(s).")
ROBO = False
def robocopy(a):
    global ROBO; ROBO = True; xcopy(a)
def move(a):
    """move QUÉ DÓNDE [/y]|Mueve archivos o carpetas"""
    o, r = parte(a)
    if len(r) < 2 or len(r) > 2 and not os.path.isdir(ruta(r[-1])): raise Mal("La sintaxis del comando no es correcta. Va así: move foto.jpg Documentos")
    v = [x for t in r[:-1] for x in abre(t)]; d = ruta(r[-1]); n = 0
    if not v: raise Mal("El sistema no puede encontrar el archivo especificado.")
    if len(v) > 1 and not os.path.isdir(d): raise Mal("Para mover varios, el destino tiene que ser una carpeta que exista.")
    for x in v:
        q = os.path.join(d, os.path.basename(os.path.abspath(x))) if os.path.isdir(d) else d
        if os.path.lexists(q):
            if os.path.exists(q) and os.path.samefile(x, q): raise Mal("Ya está ahí.")
            if os.path.isdir(q): raise Mal(f"Ya hay una carpeta {q}.")
            if "y" not in o and not seguro(f"¿Sobrescribir {q}?"): continue
            basura(q)
        shutil.move(x, q); n += 1
    print(f"{str(n).rjust(9)} movido(s).")
def basura(x):
    import archivos
    try: archivos.a_la_basura(x)
    except archivos.Mal as e: raise Mal(str(e)) from None
def del_(a):
    """del QUÉ [/s /q]|Borra archivos: van a la papelera"""
    o, r = parte(a); n = 0
    if not r: raise Mal("La sintaxis del comando no es correcta. Va así: del viejo.txt")
    for t in r:
        p = ruta(t); es = os.path.isdir(p); d, f = (p, "*") if es else os.path.split(p); f = "*" if f == "*.*" else f
        if "s" in o: v = [os.path.join(w, x) for w, h, fs in os.walk(d or ".") for x in fs if fnmatch.fnmatchcase(x.lower(), f.lower()) and x[0] != "."]
        else: v = [x for x in abre(os.path.join(p, "*") if es else t) if not os.path.isdir(x) or os.path.islink(x)]
        if not v: print(f"No se pudo encontrar {t}", file=sys.stderr); continue
        if (es or f == "*" or "p" in o or len(v) > 20) and "q" not in o and not seguro(f"{os.path.abspath(d or '.')}: son {len(v)} archivos. ¿Los borro?"): continue
        for x in v: basura(x); n += 1
    if n: print(tenue(f"{n} a la papelera. Si te equivocaste, ahí los recuperas."))
    return 0 if n else 1
def rd(a):
    """rd CARPETA [/s /q]|Quita una carpeta: con /s también lo de adentro"""
    o, r = parte(a)
    if not r: raise Mal("La sintaxis del comando no es correcta. Va así: rd Carpeta /s")
    for t in r:
        for p in abre(t) or [""]:
            if not p: raise Mal("El sistema no puede encontrar el archivo especificado.")
            if not os.path.isdir(p) or os.path.islink(p): raise Mal("El nombre del directorio no es válido.")
            if os.path.realpath(p) in (os.path.realpath(CASA), "/") or (os.path.realpath(CASA) + "/").startswith(os.path.realpath(p) + "/"): raise Mal("Ahí está todo lo tuyo: esa carpeta no se borra.")
            if not os.listdir(p): os.rmdir(p); continue
            if "s" not in o: raise Mal("El directorio no está vacío. Con /s se quita con todo lo de adentro.")
            if "q" not in o and not seguro(f"{p}, ¿está seguro?"): continue
            basura(p); print(tenue(f"{p} quedó en la papelera."))
def md(a):
    """md CARPETA|Crea una carpeta"""
    _, r = parte(a)
    if not r: raise Mal("La sintaxis del comando no es correcta. Va así: md Nueva")
    for t in r:
        p = ruta(t)
        if os.path.lexists(p): raise Mal(f"Ya existe el subdirectorio o el archivo {t}.")
        os.makedirs(p)
def ren(a):
    """ren VIEJO NUEVO|Cambia el nombre"""
    _, r = parte(a)
    if len(r) != 2 or "/" in r[1] or "\\" in r[1]: raise Mal("La sintaxis del comando no es correcta. Va así: ren viejo.txt nuevo.txt")
    v = abre(r[0])
    if not v: raise Mal("El sistema no puede encontrar el archivo especificado.")
    P = []
    for x in v:
        d, n = os.path.split(os.path.normpath(x)); b, e = os.path.splitext(n); nb, ne = os.path.splitext(r[1])
        P.append((x, os.path.join(d, (b if nb == "*" else nb) + (e if ne == ".*" else ne)) if "*" in r[1] else os.path.join(d, r[1])))
    if "?" in r[1] or any("*" in y for _, y in P): raise Mal("Con varios va así: ren *.txt *.md")
    if len({y for _, y in P}) < len(P) or any(os.path.lexists(y) and not (os.path.exists(x) and os.path.samefile(x, y)) for x, y in P): raise Mal("Ya existe un archivo con ese nombre.")
    for x, y in P: os.rename(x, y)
def type_(a):
    """type ARCHIVO|Muestra lo que dice un archivo"""
    if not a: raise Mal("La sintaxis del comando no es correcta. Va así: type notas.txt")
    for t in a:
        v = [x for x in abre(t) if os.path.isfile(x)]
        if not v: raise Mal("El sistema no puede encontrar el archivo especificado.")
        for x in v:
            if len(a) > 1 or len(v) > 1: print(f"\n{x}\n")
            with open(x, "rb") as f: b = f.read(50_000_000)
            for c in (["utf-16"] if b[:2] in (b"\xff\xfe", b"\xfe\xff") else ["utf-8-sig", "cp1252", "latin-1"]):
                try: s = b.decode(c); break
                except UnicodeDecodeError: pass
            sys.stdout.write(re.sub(r"\x1b", "", s)); s.endswith("\n") or print()
def tree(a):
    """tree [CARPETA] [/f]|Las carpetas en forma de árbol"""
    o, r = parte(a); d = ruta(r[0]) if r else "."
    if not os.path.isdir(d): raise Mal("El sistema no puede encontrar la ruta especificada.")
    print(os.path.abspath(d))
    def baja(p, s):
        try: e = sorted((x for x in os.scandir(p) if x.name[0] != "." and ("f" in o or x.is_dir(follow_symlinks=False))), key=lambda x: (x.is_dir(), x.name.lower()))
        except OSError: return
        for i, x in enumerate(e):
            u = i == len(e) - 1; print(s + ("└───" if u else "├───") + x.name)
            if x.is_dir(follow_symlinks=False): baja(x.path, s + ("    " if u else "│   "))
    baja(d, "")
def attrib(a):
    """attrib [+r | -r] ARCHIVO|Ver o poner «solo lectura»"""
    m = [x.lower() for x in a if re.fullmatch(r"[+-][A-Za-z]", x)]; r = [x for x in a if x.lower() not in m] or ["*"]
    if set(m) & {"+h", "-h", "+s", "-s"}: print("En Onda un archivo se oculta poniéndole un punto delante: ren notas.txt .notas.txt")
    for t in r:
        for x in abre(t):
            q = os.stat(x).st_mode
            if "+r" in m: os.chmod(x, q & ~0o222)
            elif "-r" in m: os.chmod(x, q | 0o200)
            elif not m: print(f"{' ' if q & 0o200 else 'R'}    {os.path.abspath(x)}")
def mklink(a):
    """mklink ENLACE DESTINO|Un acceso a otro archivo o carpeta"""
    o, r = parte(a)
    if len(r) != 2: raise Mal("Va así: mklink Enlace Destino")
    d = os.path.abspath(ruta(r[1])); (os.link if "h" in o else os.symlink)(d, ruta(r[0])); print(f"Enlace creado: {r[0]} → {d}")
def findstr(a):
    """findstr TEXTO [ARCHIVO] [/i /s /n /v /m]|Busca un texto dentro de los archivos"""
    o = {}; r = []; ex = []
    for x in a:
        if x[:3].lower() == "/c:": ex.append(x[3:].strip('"'))
        elif re.fullmatch(r"(/[A-Za-z])+", x): o.update((y.lower(), "") for y in x if y != "/")
        else: r.append(x)
    if not ex:
        if not r: raise Mal('Va así: findstr /i "hola" *.txt')
        ex = r.pop(0).split() if "x" not in o else [r.pop(0)]
    c = ["grep", "--color=auto", "-G" if "r" in o or any(re.search(r"\.\*|\[|^\^|\$$", x) for x in ex) else "-F"] + [{"i": "-i", "n": "-n", "v": "-v", "m": "-l", "x": "-x"}[k] for k in o if k in "invmx"]
    for x in ex: c += ["-e", x]
    if "s" in o:
        d, f = os.path.split(ruta(r[0]) if r else "*"); c += ["-r", f"--include={'*' if f == '*.*' else f}", "--", d or "."]
    elif r:
        v = [x for t in r for x in abre(t, False)]
        if not v: raise Mal(f"FINDSTR: no se puede abrir {r[0]}")
        c += ["--"] + v
    pasa(*c)
def where_(a):
    """where PROGRAMA|Dónde está un programa"""
    v = [x for t in a for x in dict.fromkeys(sale("which", "-a", re.sub(r"\.exe$", "", t, flags=re.I)).split("\n")) if x]
    if not v: raise Mal("INFORMACIÓN: no se pudo encontrar ese programa.")
    print("\n".join(v))
def clip(a):
    """ALGO | clip|Copia al portapapeles lo que salga de otro comando"""
    if sys.stdin.isatty(): raise Mal("Va después de otro comando: dir | clip")
    pasa("wl-copy")

# --- red
def dns():
    v = re.findall(r"IP4\.DNS\[\d+\]:(\S+)", sale("nmcli", "-t", "-f", "IP4.DNS", "device", "show"))
    if not v:
        try:
            with open("/etc/resolv.conf") as f: v = re.findall(r"^nameserver (\S+)", f.read(), re.M)
        except OSError: pass
    return list(dict.fromkeys(v))
def mascara(p): n = (0xffffffff << 32 - p) & 0xffffffff; return ".".join(str(n >> s & 255) for s in (24, 16, 8, 0))
def ipconfig(a):
    """ipconfig [/all /release /renew /flushdns]|Tu dirección en la red"""
    o = {x.lower().lstrip("/-") for x in a}
    if "flushdns" in o:
        if shutil.which("resolvectl") and subprocess.run(["resolvectl", "flush-caches"], capture_output=True).returncode == 0: return print("Se vació correctamente la caché de resolución de DNS.")
        return print("Onda no guarda direcciones viejas de páginas: no hay nada que vaciar.")
    if {"release", "renew"} & o:
        v = [l.split(":")[0] for l in sale("nmcli", "-t", "-f", "DEVICE,TYPE,STATE", "device").splitlines() if l.split(":")[1:2] and l.split(":")[1] in ("wifi", "ethernet") and ("renew" in o or l.split(":")[2].startswith("connected"))]
        for d in v:
            if "release" in o or "renew" in o: subprocess.run(["nmcli", "device", "disconnect", d], capture_output=True)
            if "renew" in o: subprocess.run(["nmcli", "-w", "25", "device", "connect", d], capture_output=True)
        if "release" in o: return print("Red desconectada. Vuelve con: ipconfig /renew")
    P = {}
    for r in datos("ip", "-j", "route", "show", "default") or []: P.setdefault(r.get("dev"), r.get("gateway", ""))
    print("\nConfiguración IP de Onda\n"); D = dns()
    if "all" in o: print(f"   Nombre de host. . . . . . . . . : {socket.gethostname()}\n")
    for i in datos("ip", "-j", "addr") or []:
        n = i.get("ifname", "")
        if n == "lo" or re.match(r"(docker|br-|veth|virbr|waydroid)", n) and "all" not in o: continue
        w = os.path.isdir(f"/sys/class/net/{n}/wireless"); print(f"{'Adaptador de LAN inalámbrica Wi-Fi' if w else 'Adaptador de Ethernet'} ({n}):\n")
        L_ = []; ip = i.get("addr_info") or []
        if "all" in o: L_.append(("Dirección física", (i.get("address") or "").upper().replace(":", "-")))
        if not any(x["family"] == "inet" for x in ip): L_.append(("Estado de los medios", "medios desconectados" if i.get("operstate") != "UP" else "sin dirección todavía"))
        for x in ip:
            if x["family"] == "inet6": L_.append(("Vínculo: dirección IPv6 local" if x.get("scope") == "link" else "Dirección IPv6", x["local"]))
            else: L_ += [("Dirección IPv4", x["local"]), ("Máscara de subred", mascara(x["prefixlen"]))]
        if P.get(n): L_.append(("Puerta de enlace predeterminada", P[n]))
        if "all" in o and P.get(n) and D: L_.append(("Servidores DNS", ", ".join(D)))
        for k, v in L_: print("   " + (k + " ").ljust(34, ".") + ": " + v)
        print()
def tracert(a):
    """tracert PÁGINA|Por dónde pasa tu conexión"""
    r = [x for x in a if x[:1] not in "-/"]
    if not r: raise Mal("Va así: tracert google.com")
    try: ip = socket.getaddrinfo(r[0], None, socket.AF_INET)[0][4][0]
    except OSError: raise Mal(f"No se puede resolver el nombre del sistema de destino {r[0]}.") from None
    print(f"\nTraza a {r[0]} [{ip}] sobre un máximo de 30 saltos:\n")
    for t in range(1, 31):
        q = ""; m = []
        for _ in range(3):
            i = time.monotonic(); s = sale("ping", "-n", "-c1", "-W1", "-t", str(t), ip, espera=5); d = (time.monotonic() - i) * 1000
            x = re.search(r"From (\S+?):? icmp_seq", s) or re.search(r"bytes from (\S+?):", s); y = re.search(r"time=([\d.]+)", s)
            if x: q = x[1]; m.append(f"{max(1, round(float(y[1]) if y else d)):>4} ms")
            else: m.append("   *   ")
        print(f"{t:>3}  {'  '.join(m)}   {q or 'Tiempo de espera agotado para esta solicitud.'}", flush=True)
        if q == ip: break
    print("\nTraza completa.")
def ping(a):
    """ping PÁGINA [-t] [-n 4]|Mira si algo contesta"""
    if "-c" in a: pasa("/usr/bin/ping", *a)
    v = []; n = "4"; i = 0
    while i < len(a):
        x = a[i].lower().replace("/", "-", 1)
        if x == "-t" and not a[i + 1:i + 2] or x == "-t" and not a[i + 1].isdigit(): n = ""
        elif x == "-n" and a[i + 1:i + 2] and a[i + 1].isdigit(): n = a[i + 1]; i += 1
        elif x == "-l" and a[i + 1:i + 2] and a[i + 1].isdigit(): v += ["-s", a[i + 1]]; i += 1
        else: v.append(a[i])
        i += 1
    pasa("/usr/bin/ping", *(["-c", n] if n else []), *v)
def netstat(a):
    """netstat [-ano]|Las conexiones abiertas"""
    f = "".join(x[1:] for x in a if x[:1] in "-/").lower(); s = sale("ss", "-H", "-tun" + ("a" if "a" in f else "") + ("p" if "o" in f or "b" in f else ""))
    E = {"ESTAB": "ESTABLECIDO", "LISTEN": "ESCUCHANDO", "TIME-WAIT": "ESPERANDO", "CLOSE-WAIT": "CERRANDO", "SYN-SENT": "LLAMANDO", "UNCONN": ""}
    print("\nConexiones activas\n\n" + f"  Proto  {'Dirección local'.ljust(28)}{'Dirección remota'.ljust(28)}{'Estado'.ljust(14)}" + ("PID" if "o" in f or "b" in f else ""))
    for l in s.splitlines():
        c = l.split(None, 6)
        if len(c) < 6: continue
        p = re.search(r'"([^"]+)",pid=(\d+)', c[6]) if len(c) > 6 else None
        print(f"  {c[0].upper():<5}  {c[4]:<28}{c[5]:<28}{E.get(c[1], c[1]):<14}" + (f"{p[2]} {p[1]}" if p else ""))
def nslookup(a):
    """nslookup PÁGINA|La dirección de una página"""
    if not a: raise Mal("Va así: nslookup google.com")
    D = dns(); print(f"Servidor:  {D[0] if D else 'el de tu red'}\n")
    try:
        if re.fullmatch(r"[\d.]+", a[0]): print(f"Nombre:    {socket.gethostbyaddr(a[0])[0]}\nDirección: {a[0]}")
        else: print(f"Nombre:    {a[0]}\nDirección: " + "\n           ".join(dict.fromkeys(x[4][0] for x in socket.getaddrinfo(a[0], None))))
    except OSError: raise Mal(f"No encuentra {a[0]}: dominio inexistente o sin internet") from None
def arp(a):
    """arp -a|Los equipos que se ven en tu red"""
    print(f"\n  {'Dirección de Internet'.ljust(26)}{'Dirección física'.ljust(22)}Red")
    for x in datos("ip", "-j", "neigh") or []:
        if x.get("lladdr"): print(f"  {x['dst'].ljust(26)}{x['lladdr'].replace(':', '-').ljust(22)}{x['dev']}")
def getmac(a):
    """getmac|La dirección física de tu red"""
    for x in datos("ip", "-j", "link") or []:
        if x.get("ifname") != "lo": print(f"{(x.get('address') or '').upper().replace(':', '-').ljust(20)} {x['ifname']}")
def route(a):
    """route print|Las rutas de la red"""
    if a and a[0].lower() != "print": raise Mal("Aquí solo se miran: route print")
    print(sale("ip", "route"), end="")
def netsh(a):
    """netsh wlan show networks | profiles | profile NOMBRE key=clear|Redes wifi"""
    t = " ".join(a).lower()
    if "show network" in t: pasa("nmcli", "-f", "SSID,SIGNAL,SECURITY", "device", "wifi", "list")
    m = re.search(r'show profiles? (?:name=)?"?(.+?)"?(?: key=clear)?$', " ".join(a), re.I)
    if m and m[1].lower() != "key=clear":
        s = sale("nmcli", "-s", "-g", "802-11-wireless.ssid,802-11-wireless-security.psk", "connection", "show", m[1]).split("\n")
        if not s[0]: raise Mal(f"No hay un perfil {m[1]}")
        return print(f"Red:        {s[0]}\nContraseña: " + ((s[1:] or [""])[0] or "(abierta)" if "key=clear" in t else "agrega key=clear para verla"))
    if "show profile" in t: return print("\n".join("  " + l.rsplit(":", 1)[0].replace("\\:", ":") for l in sale("nmcli", "-t", "-f", "NAME,TYPE", "connection").splitlines() if l.endswith("wireless")))
    raise Mal("De netsh están: netsh wlan show networks, y netsh wlan show profiles")

# --- la PC
def tasklist(a):
    """tasklist|Lo que está abierto"""
    print(f"\n{'Nombre'.ljust(28)}{'PID'.rjust(8)}  {'Usuario'.ljust(14)}{'Memoria'.rjust(14)}\n{'=' * 28}{' ' + '=' * 7}  {'=' * 13} {'=' * 14}")
    for l in sale("ps", "-eo", "pid=,user:32=,rss=,comm=", "--sort=comm").splitlines():
        p, u, m, c = l.split(None, 3)
        if int(m): print(f"{c[:27].ljust(28)}{p.rjust(8)}  {u[:13].ljust(14)}{miles(int(m)).rjust(11)} KB")
def taskkill(a):
    """taskkill /im PROGRAMA | /pid NÚMERO [/f]|Cierra un programa"""
    f = False; q = []; i = 0
    while i < len(a):
        x = a[i].lower().replace("-", "/", 1)
        if x == "/f": f = True
        elif x in ("/im", "/pid") and i + 1 < len(a): q.append((x[1:], a[i + 1])); i += 1
        elif x != "/t": raise Mal("Va así: taskkill /im chrome /f")
        i += 1
    if not q: raise Mal("Va así: taskkill /im chrome /f")
    T = [l.split(None, 2) for l in sale("ps", "-eo", "pid=,uid=,comm=").splitlines()]
    for k, v in q:
        n = re.sub(r"\.exe$", "", v, flags=re.I).lower(); s = {"msedge": "chrome", "explorer": "onda-archivos", "code": "code", "taskmgr": "onda-tareas"}.get(n, n)
        w = [t for t in T if (t[0] == v if k == "pid" else fnmatch.fnmatchcase(t[2].lower(), s[:15]))]
        if not w: raise Mal(f"ERROR: no se encontró el proceso «{v}».")
        if any(re.match(r"kwin_|startplasma|systemd|sddm|init$", t[2]) for t in w): raise Mal(f"«{v}» sostiene tu escritorio: cerrarlo te sacaría de la sesión.")
        for p, u, c in w:
            try: os.kill(int(p), signal.SIGKILL if f else signal.SIGTERM); print(f"CORRECTO: se {'terminó' if f else 'pidió cerrar'} {c} (PID {p}).")
            except ProcessLookupError: pass
            except PermissionError: raise Mal(f"ERROR: acceso denegado. {c} es del sistema.") from None
def lee(p, d=""):
    try:
        with open(p) as f: return f.read().strip()
    except OSError: return d
def ver(a):
    """ver|La versión de Onda"""
    print(f"\nOnda [Versión {lee('/usr/share/onda/version', '?')}]")
def systeminfo(a):
    """systeminfo|Los datos de tu PC"""
    c = lee("/proc/cpuinfo"); m = dict(re.findall(r"^(\w+):\s+(\d+)", lee("/proc/meminfo"), re.M)); arr = time.time() - float(lee("/proc/uptime", "0").split()[0]); x = re.search(r"model name\s*: (.+)", c); D = "/sys/class/dmi/id/"; fa, mo = lee(D + "sys_vendor"), lee(D + "product_name")
    v = [("Nombre de host", socket.gethostname()), ("Nombre del sistema operativo", "Onda"), ("Versión", lee("/usr/share/onda/version", "?") + " (Debian 13, núcleo " + os.uname().release + ")"), ("Usuario", os.path.basename(CASA)), ("Tiempo de arranque", datetime.datetime.fromtimestamp(arr).strftime("%d/%m/%Y, %H:%M")),
         ("Fabricante", fa), ("Modelo", mo), ("Procesador", x[1].strip() if x else os.uname().machine), ("Versión del BIOS", (lee(D + "bios_version") + ", " + lee(D + "bios_date")).strip(", ")), ("Memoria total", miles(int(m.get("MemTotal", 0)) // 1024) + " MB"), ("Memoria disponible", miles(int(m.get("MemAvailable", 0)) // 1024) + " MB"), ("Disco libre", miles(shutil.disk_usage("/").free // 10**9) + " GB")]
    print(); [print((k + ":").ljust(32) + z) for k, z in v if z]
def vol(a):
    """vol|Tus discos y cuánto les queda"""
    d = {"/": "C:"}; d.update({u: f"{chr(68 + i)}:" for i, u in enumerate(unidades())})
    for p, l in d.items(): t = shutil.disk_usage(p); print(f"{l}  {p.ljust(34)}{miles(t.free // 10**9).rjust(6)} GB libres de {miles(t.total // 10**9)}")
def shutdown(a):
    """shutdown /s | /r | /l | /h | /a [/t SEGUNDOS]|Apagar, reiniciar, salir, hibernar o cancelar"""
    if not a or not any(x[:1] == "/" or re.fullmatch(r"-[srlat]", x) for x in a) or "-h" in a or "-c" in a or "now" in a: pasa("/usr/sbin/shutdown", *a)
    o = {x.lower()[1:] for x in a if x[:1] in "/-"}; t = next((a[i + 1] for i, x in enumerate(a[:-1]) if x.lower() in ("/t", "-t")), "30")
    if not t.isdigit(): raise Mal("Los segundos van en número: shutdown /s /t 60")
    if "a" in o:
        if subprocess.run(["systemctl", "--user", "stop", "onda-apaga.timer"], capture_output=True).returncode: raise Mal("No había un apagado en camino.")
        return print("Listo, ya no se apaga.")
    if "l" in o: pasa("dbus-send", "--session", "--print-reply=literal", "--dest=org.kde.Shutdown", "/Shutdown", "org.kde.Shutdown.logout")
    q = "hibernate" if "h" in o else "reboot" if o & {"r", "g"} else "poweroff" if o & {"s", "p"} else ""
    if not q: raise Mal("Va así: shutdown /s /t 0 (apagar) o shutdown /r /t 0 (reiniciar)")
    if q == "hibernate" or "p" in o or t == "0": pasa("systemctl", q)
    subprocess.run(["systemctl", "--user", "stop", "onda-apaga.timer"], capture_output=True)
    if subprocess.run(["systemd-run", "--user", "--quiet", f"--on-active={t}s", "--timer-property=AccuracySec=1s", "--unit=onda-apaga", "systemctl", q], capture_output=True).returncode: raise Mal("No pude programarlo.")
    print(f"La PC se {'reinicia' if q == 'reboot' else 'apaga'} en {t} segundos. Para cancelar: shutdown /a")

# --- abrir
APPS = {"calc": ("onda-calculadora",), "taskmgr": ("onda-tareas",), "control": ("onda-ajustes",), "explorer": ("onda-archivos",), "mspaint": ("onda-estudio", "pizarra"), "cleanmgr": ("onda-archivos", "espacio"), "devmgmt.msc": ("onda-bienvenida", "equipo"), "ncpa.cpl": ("onda-ajustes", "red"), "appwiz.cpl": ("onda-ajustes", "apps"), "desk.cpl": ("onda-ajustes", "pantalla"), "diskmgmt.msc": ("partitionmanager",), "diskpart": ("partitionmanager",),
        "wt": ("konsole",), "cmd": ("konsole",), "powershell": ("konsole",), "chrome": ("google-chrome-stable",), "msedge": ("google-chrome-stable",), "iexplore": ("google-chrome-stable",), "code": ("code",), "steam": ("steam",), "winword": ("libreoffice", "--writer"), "excel": ("libreoffice", "--calc"), "powerpnt": ("libreoffice", "--impress"), "winver": ("onda-ajustes", "acerca")}
def app(n):
    def f(a): lanza(*APPS[n], *(a if n == "calc" else []))
    f.__doc__ = AYUDA_APPS.get(n); return f
AYUDA_APPS = {"calc": "calc|La calculadora", "taskmgr": "taskmgr|El administrador de tareas", "control": "control|Los ajustes", "mspaint": "mspaint|La pizarra para dibujar"}
def explorer(a):
    """explorer [CARPETA]|Abre Archivos"""
    r = ruta(a[0]) if a else CASA
    if not os.path.exists(r): raise Mal("El sistema no puede encontrar la ruta especificada.")
    lanza("onda-archivos", os.path.abspath(r))
def notepad(a):
    """notepad [ARCHIVO]|Escribir: con un archivo lo abre, y si no existe lo crea"""
    if not a: return lanza("onda-notas")
    r = os.path.abspath(ruta(" ".join(a)))
    if not os.path.exists(r):
        if not seguro(f"No existe {r}. ¿Lo creo?"): return
        open(r, "x").close()
    lanza("onda-textos", r)
def start(a):
    """start PROGRAMA | ARCHIVO | PÁGINA|Abre lo que sea"""
    a = [x for i, x in enumerate(a) if not re.fullmatch(r"/[A-Za-z]+", x) and not (i == 0 and x == "" and len(a) > 1)]
    if not a: return lanza("konsole", "--workdir", os.getcwd())
    n = re.sub(r"\.exe$", "", a[0], flags=re.I).lower()
    if n == "notepad": return notepad(a[1:])
    if n == "explorer": return explorer(a[1:])
    if n.startswith("ms-settings:"): return lanza("onda-ajustes", *({"network": ["red"], "display": ["pantalla"], "appsfeatures": ["apps"], "bluetooth": ["red"]}.get(re.split(r"[-]", n[12:])[0], [])))
    if n in APPS: return lanza(*APPS[n], *a[1:])
    if re.match(r"(https?|mailto|steam):", a[0], re.I): return lanza("xdg-open", a[0])
    r = ruta(a[0])
    if os.path.isdir(r): return lanza("onda-archivos", os.path.abspath(r))
    if os.path.exists(r): return lanza("xdg-open", os.path.abspath(r))
    if shutil.which(n): return lanza(n, *a[1:])
    if re.match(r"www\.|[\w-]+(\.[\w-]+)*\.(com|co|net|org|io|dev|app|gov|edu)(/|$)", a[0], re.I): return lanza("xdg-open", "https://" + a[0])
    raise Mal(f"Onda no puede encontrar «{a[0]}». Para instalarlo: onda instala {a[0]}")
def arregla(a):
    """sfc /scannow|Revisa y arregla Onda (también dism y chkdsk)"""
    print("Abro Herramientas, en la parte que revisa y arregla Onda."); lanza("onda-herramientas", "arregla")
def winget(a):
    """winget install | uninstall | search | upgrade NOMBRE|Instalar y quitar programas"""
    v = [x for x in a[1:] if x[:1] != "-"]; q = {"install": "instala", "add": "instala", "search": "instala", "uninstall": "quita", "remove": "quita", "upgrade": "actualiza", "update": "actualiza"}.get((a or [""])[0].lower())
    if not q: raise Mal("Va así: winget install blender")
    pasa("onda", q, *([] if q == "actualiza" else v))
def no_hay(t):
    def f(a): raise Mal(t)
    return f
C = {"dir": dir_, "copy": copy, "xcopy": xcopy, "robocopy": robocopy, "move": move, "del": del_, "erase": del_, "rd": rd, "md": md, "ren": ren, "rename": ren, "type": type_, "tree": tree, "attrib": attrib, "mklink": mklink, "findstr": findstr, "where.exe": where_, "clip": clip,
     "ipconfig": ipconfig, "ping": ping, "tracert": tracert, "netstat": netstat, "nslookup": nslookup, "arp": arp, "getmac": getmac, "route": route, "netsh": netsh,
     "tasklist": tasklist, "taskkill": taskkill, "systeminfo": systeminfo, "ver": ver, "vol": vol, "shutdown": shutdown, "logoff": lambda a: shutdown(["/l"]), "start": start, "explorer": explorer, "notepad": notepad, "sfc": arregla, "dism": arregla, "chkdsk": arregla, "winget": winget,
     "format": no_hay("Para borrar y dejar lista una memoria: Herramientas, en Memorias USB. Aquí no, para que no se borre un disco por una letra."), "regedit": no_hay("Onda no tiene registro. Todo se cambia en Ajustes: escribe control"), "gpedit.msc": no_hay("Onda no tiene directivas. Todo se cambia en Ajustes: escribe control"), "msconfig": no_hay("Lo que abre al prender está en Ajustes, en Apps: escribe control")}
C.update({n: app(n) for n in ("calc", "taskmgr", "control", "mspaint", "cleanmgr", "devmgmt.msc", "ncpa.cpl", "appwiz.cpl", "desk.cpl", "diskmgmt.msc", "diskpart", "winver", "wt", "cmd", "powershell")})
def ayuda(a=()):
    """help|Esta lista"""
    print("\nLos comandos de Windows que entiende Onda. Con /? cada uno explica cómo va.\n")
    for n, f in C.items():
        if f.__doc__ and "|" in f.__doc__ and n not in ("erase", "rename", "robocopy", "dism", "chkdsk"): print("  " + n.replace(".exe", "").upper().ljust(12) + f.__doc__.rsplit("|", 1)[1])
    print("  " + "CD".ljust(12) + "Entrar a una carpeta: cd Documentos, cd..\n  " + "CLS".ljust(12) + "Limpiar la pantalla\n\nLos de Linux también sirven, y lo propio de Onda está en: onda ayuda")
C["help"] = ayuda
def main(a):
    if not a: return ayuda()
    if a[0] == "ruta": print(os.path.abspath(ruta(" ".join(a[1:])))); return
    if a[0] == "nombres": print(" ".join(C)); return
    f = C[a[0]]
    if "/?" in a[1:]:
        d = (f.__doc__ or a[0] + "|").rsplit("|", 1); print(f"{d[1]}\n\n  {d[0]}"); return
    return f(a[1:])
if __name__ == "__main__":
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    try: sys.exit(main(sys.argv[1:]) or 0)
    except Mal as e: print(e, file=sys.stderr); sys.exit(1)
    except KeyboardInterrupt: print(); sys.exit(130)
    except PermissionError as e: print(f"Acceso denegado: {e.filename or ''}", file=sys.stderr); sys.exit(1)
    except OSError as e: print(f"No se pudo: {e.strerror or e}", file=sys.stderr); sys.exit(1)
