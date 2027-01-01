#!/usr/bin/python3 -I
"""Cambios de toda la PC que pide Ajustes, con clave (pkexec). Solo estas ordenes, y cada dato se revisa.

  raiz.py nombre TEXTO | entrar USUARIO | entrar - | zona REGION/CIUDAD | hora si/no | idioma xx_XX | repara PAQUETE
  raiz.py fecha "AAAA-MM-DD HH:MM" | puerto "si NOMBRE PUERTO[-PUERTO]" | puerto "no NOMBRE"      (puerto: solo lo abre para las redes de casa)
  raiz.py servicio NOMBRE | completa paquetes | comparte CARPETA | nocomparte NOMBRE      (comparte: la clave de la red entra por la entrada estandar)
"""
import os, pwd, re, subprocess, sys, unicodedata
ENTRAR = "/etc/sddm.conf.d/zz-onda-entrar.conf"


def mal(t): print(t, file=sys.stderr); sys.exit(2)
def corre(*o): subprocess.run(o, check=True, env={"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LC_ALL": "C.UTF-8"})
def escribe(ruta, t):
    with open(ruta + ".onda", "w") as f: f.write(t)
    os.chmod(ruta + ".onda", 0o644); os.replace(ruta + ".onda", ruta)


def nombre(t):
    t = re.sub(r"[\x00-\x1f\x7f\"'\\]", "", t).strip()[:60]
    # El nombre bonito se ve en pantalla; el de la red no admite espacios ni tildes.
    r = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode()).strip("-")[:40].strip("-")
    if not t or not r: mal("nombre")
    with open("/etc/hosts") as f: h = f.read()
    h = re.sub(r"(?m)^127\.0\.1\.1[ \t].*$", f"127.0.1.1\t{r}", h) if re.search(r"(?m)^127\.0\.1\.1[ \t]", h) else h.rstrip("\n") + f"\n127.0.1.1\t{r}\n"
    escribe("/etc/hosts", h)   # primero: sin esto «sudo» se demora buscando el nombre nuevo
    corre("hostnamectl", "set-hostname", "--static", r); corre("hostnamectl", "set-hostname", "--pretty", t)


def entrar(u):
    if u == "-":
        if os.path.exists(ENTRAR): os.unlink(ENTRAR)
        return
    try: p = pwd.getpwnam(u)
    except KeyError: mal("usuario")
    # Cada quien lo activa solo para si.
    if p.pw_uid < 1000 or str(p.pw_uid) != os.environ.get("PKEXEC_UID"): mal("usuario")
    import importlib.util
    m = importlib.util.spec_from_file_location("codigos", "/usr/lib/onda/codigos.py"); c = importlib.util.module_from_spec(m); m.loader.exec_module(c)
    if not c.permitido(p.pw_uid): mal(c.NO)
    escribe(ENTRAR, f"[Autologin]\nUser={u}\nSession=plasma\n")


def zona(z):
    if not re.fullmatch(r"[A-Za-z]+(?:/[A-Za-z0-9_+-]+){0,2}", z) or not os.path.isfile(f"/usr/share/zoneinfo/{z}"): mal("zona")
    corre("timedatectl", "set-timezone", z)


def repara(p):
    """Vuelve a poner un programa como lo firmo Debian. Se baja de nuevo: no se confia en la copia que hay en el disco."""
    if not re.fullmatch(r"[a-z0-9][a-z0-9+.-]{1,80}", p) or subprocess.run(["dpkg-query", "-W", "-f=${db:Status-Status}", p], capture_output=True, text=True).stdout.split("installed")[0]: mal("paquete")
    corre("apt-get", "clean"); corre("env", "DEBIAN_FRONTEND=noninteractive", "apt-get", "-y", "--no-remove", "--reinstall", "-o", "Dpkg::Options::=--force-confold", "install", p)


def idioma(l):
    if not re.fullmatch(r"[a-z]{2,3}_[A-Z]{2}", l): mal("idioma")
    with open("/usr/share/i18n/SUPPORTED") as f:
        if f"{l}.UTF-8 UTF-8\n" not in f.read(): mal("idioma")
    with open("/etc/locale.gen") as f: g = f.read()
    n = f"{l}.UTF-8 UTF-8"
    if not re.search(rf"(?m)^{re.escape(n)}\s*$", g):
        g, k = re.subn(rf"(?m)^#\s*{re.escape(n)}\s*$", n, g)
        escribe("/etc/locale.gen", g if k else g.rstrip("\n") + f"\n{n}\n")
    corre("locale-gen")


def servicio(n):
    if n not in ("NetworkManager", "bluetooth", "cups"): mal("servicio")
    corre("systemctl", "reset-failed", n); corre("systemctl", "restart", n)


def completa(q):
    """Termina las instalaciones que quedaron a medias. No quita nada."""
    if q != "paquetes": mal("uso")
    e = ["env", "DEBIAN_FRONTEND=noninteractive"]; o = ["-o", "Dpkg::Options::=--force-confold"]
    subprocess.run([*e, "dpkg", "--force-confold", "--configure", "-a"], env={"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LC_ALL": "C.UTF-8"})
    corre(*e, "apt-get", "-y", "--no-remove", "-f", *o, "install")


def fecha(t):
    import datetime
    try: d = datetime.datetime.strptime(t, "%Y-%m-%d %H:%M")
    except ValueError: mal("fecha")
    if not 2024 <= d.year <= 2100: mal("fecha")
    corre("timedatectl", "set-ntp", "false"); corre("timedatectl", "set-time", t + ":00")


PUERTOS = "/etc/onda/puertos.json"      # lo que abrio la persona, para mostrarlo sin pedir permisos
def puerto(t):
    import json
    try:
        with open(PUERTOS) as f: d = json.load(f)
    except (OSError, ValueError): d = {}
    que, _, resto = t.partition(" ")
    def regla(p, *mas):
        for red in CASA:
            for proto in ("tcp", "udp"): corre("ufw", *mas, "allow", "proto", proto, "from", red, "to", "any", "port", p.replace("-", ":"))
    if que == "si":
        n, _, p = resto.rpartition(" "); n = re.sub(r"[^\w .:+-]", "", n).strip()[:40]
        m = re.fullmatch(r"(\d{1,5})(?:-(\d{1,5}))?", p)
        if not n or not m or not all(1 <= int(x) <= 65535 for x in m.groups() if x) or m[2] and not 0 < int(m[2]) - int(m[1]) <= 1000: mal("puerto")
        if n in d: regla(d[n], "delete")
        regla(p); d[n] = p
    elif que == "no" and resto in d: regla(d.pop(resto), "delete")
    else: mal("puerto")
    os.makedirs("/etc/onda", exist_ok=True); escribe(PUERTOS, json.dumps(d, ensure_ascii=False))


# --- carpetas en la red (Samba). Cada una es de quien la comparte y pide su clave; solo se ve desde redes de casa.
RED, CASA = "/etc/samba/onda.conf", ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")
def quien():
    try: p = pwd.getpwuid(int(os.environ["PKEXEC_UID"]))
    except (KeyError, ValueError): mal("usuario")
    if p.pw_uid < 1000: mal("usuario")
    return p
def compartidas():
    try:
        with open(RED) as f: t = f.read()
    except OSError: return {}
    return {m[1]: (m[2], m[3]) for m in re.finditer(r"(?m)^\[(.+)\]\n   path = (.+)\n   valid users = (.+)$", t)}
def pon_red(d):
    t = "# Lo escribe Onda (Herramientas, Carpetas en la red)\n" + "".join(f"[{n}]\n   path = {r}\n   valid users = {u}\n   read only = no\n   browseable = yes\n   create mask = 0644\n   directory mask = 0755\n   follow symlinks = no\n" for n, (r, u) in d.items())
    escribe(RED, t)
    with open("/etc/samba/smb.conf") as f: c = f.read()
    if f"include = {RED}" not in c:
        # Sin invitados ni protocolos viejos. Las carpetas de fabrica (impresoras, casas) no se comparten.
        escribe("/etc/samba/smb.conf", f"[global]\n   workgroup = WORKGROUP\n   server string = %h\n   server role = standalone server\n   map to guest = never\n   server min protocol = SMB2\n   hosts allow = 127. 10. 172.16.0.0/12 192.168. 169.254. fe80::/10\n   load printers = no\n   disable spoolss = yes\n   log file = /var/log/samba/log.%m\n   max log size = 1000\n   logging = file\n   unix password sync = no\n   include = {RED}\n")
    for red in CASA:
        for puerto, proto in (("445", "tcp"), ("3702", "udp"), ("5357", "tcp"), ("5355", "udp")): corre("ufw", *([] if d else ["delete"]), "allow", "proto", proto, "from", red, "to", "any", "port", puerto) if d or subprocess.run(["ufw", "show", "added"], capture_output=True, text=True).stdout.count(f"port {puerto}") else None
    corre("testparm", "-s", "/etc/samba/smb.conf")
    for s in ("smbd", "wsdd2"): corre("systemctl", *(("enable",) if d else ("disable", "--now")), s); d and corre("systemctl", "restart", s)
def comparte(r):
    p = quien(); r = os.path.realpath(r); k = sys.stdin.readline().rstrip("\n") if not sys.stdin.isatty() else ""
    if not r.startswith(os.path.realpath(p.pw_dir) + "/") or not os.path.isdir(r) or os.stat(r).st_uid != p.pw_uid or re.search(r"[\x00-\x1f%]", r) or any(x.startswith(".") for x in r.split("/")): mal("carpeta")
    d = compartidas(); n = b = re.sub(r"[^\w .-]", "", os.path.basename(r)).strip(" .")[:60] or "Carpeta"; i = 1
    if n.lower() in ("global", "homes", "printers", "ipc$", "print$"): n = b = "Carpeta " + n
    while n in d and d[n][0] != r: i += 1; n = f"{b} {i}"
    # La casa se cierra a los demas usuarios de la PC: Samba entra como su dueño, asi que no hace falta abrirla.
    ya = subprocess.run(["pdbedit", "-u", p.pw_name], capture_output=True).returncode == 0
    if k:
        if len(k) < 6 or len(k) > 120: mal("clave corta")
        subprocess.run(["smbpasswd", "-s", "-a", p.pw_name], input=f"{k}\n{k}\n", text=True, check=True, stdout=subprocess.DEVNULL)
    elif not ya: mal("falta clave")
    d[n] = (r, p.pw_name); pon_red(d)
def nocomparte(n):
    p = quien(); d = compartidas()
    if n not in d or d[n][1] != p.pw_name: mal("carpeta")
    del d[n]; pon_red(d)



a = sys.argv[1:]
if len(a) != 2: mal("uso")
if a[0] == "hora" and a[1] in ("si", "no"): corre("timedatectl", "set-ntp", "true" if a[1] == "si" else "false")
elif a[0] in ("servicio", "completa", "comparte", "nocomparte", "fecha", "puerto"): {"fecha": fecha, "puerto": puerto, "servicio": servicio, "completa": completa, "comparte": comparte, "nocomparte": nocomparte}[a[0]](a[1])
elif a[0] in ("nombre", "entrar", "zona", "idioma", "repara"): {"nombre": nombre, "entrar": entrar, "zona": zona, "idioma": idioma, "repara": repara}[a[0]](a[1])
else: mal("uso")
