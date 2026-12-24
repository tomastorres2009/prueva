#!/usr/bin/python3 -I
"""Cambios de toda la PC que pide Ajustes, con clave (pkexec). Solo estas ordenes, y cada dato se revisa.

  raiz.py nombre TEXTO | entrar USUARIO | entrar - | zona REGION/CIUDAD | hora si/no | idioma xx_XX | repara PAQUETE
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


a = sys.argv[1:]
if len(a) != 2: mal("uso")
if a[0] == "hora" and a[1] in ("si", "no"): corre("timedatectl", "set-ntp", "true" if a[1] == "si" else "false")
elif a[0] in ("nombre", "entrar", "zona", "idioma", "repara"): {"nombre": nombre, "entrar": entrar, "zona": zona, "idioma": idioma, "repara": repara}[a[0]](a[1])
else: mal("uso")
