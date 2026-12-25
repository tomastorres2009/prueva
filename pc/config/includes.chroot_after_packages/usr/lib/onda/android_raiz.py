#!/usr/bin/python3 -I
"""Lo de Android que necesita permiso de toda la PC. android_raiz.py prepara | arm si|no | google si|no | codigo
Imprime «fase: texto» y al final «listo: texto» o «error: texto»."""
import configparser, glob, hashlib, os, re, shutil, subprocess, sys, tempfile, time, urllib.request, zipfile
V = "/var/lib/waydroid"; CFG = V + "/waydroid.cfg"; TRAIDAS = "/usr/share/waydroid-extra/images"
ARM = ("https://github.com/supremegamers/vendor_google_proprietary_ndk_translation-prebuilt/archive/68734c52556d3d7a6db34c603dd9276915c29f2f.zip", "a142d1586c9eafb5edf62277110f2128bc03066179a6783bcaa33ee322e1cbd0")
PROPS = {"ro.product.cpu.abilist": "x86_64,x86,arm64-v8a,armeabi-v7a,armeabi", "ro.product.cpu.abilist32": "x86,armeabi-v7a,armeabi", "ro.product.cpu.abilist64": "x86_64,arm64-v8a",
         "ro.dalvik.vm.native.bridge": "libndk_translation.so", "ro.enable.native.bridge.exec": "1", "ro.vendor.enable.native.bridge.exec": "1", "ro.vendor.enable.native.bridge.exec64": "1",
         "ro.ndk_translation.version": "0.2.3", "ro.dalvik.vm.isa.arm": "x86", "ro.dalvik.vm.isa.arm64": "x86_64"}
AMB = {"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LC_ALL": "C.UTF-8", "HOME": "/root"}


def fase(t): print("fase: " + t, flush=True)
def falla(t): print("error: " + t, flush=True); sys.exit(1)
def corre(*o, espera=300): return subprocess.run(o, capture_output=True, text=True, timeout=espera, env=AMB)


def cfg(pone=None, quita=()):
    c = configparser.ConfigParser(); c.optionxform = str; c.read(CFG)
    if not c.has_section("properties"): c.add_section("properties")
    for k, v in (pone or {}).items(): c.set("properties", k, v)
    for k in quita: c.remove_option("properties", k)
    with open(CFG + ".onda", "w") as f: c.write(f)
    os.replace(CFG + ".onda", CFG)


def rehace():
    """Vuelve a armar los ajustes de Android sin bajar nada."""
    r = corre("waydroid", "upgrade", "-o")
    if r.returncode: falla("Android no aceptó el cambio")


def dibujo():
    """Sin una grafica que Android entienda (una maquina virtual, o solo NVIDIA), que dibuje con el procesador en vez de quedarse en negro."""
    bueno = False
    for u in glob.glob("/sys/class/drm/renderD*/device/uevent"):
        with open(u) as f: bueno |= f.read().split("DRIVER=")[-1].split("\n")[0] in ("amdgpu", "radeon", "i915", "xe", "nouveau")
    return {} if bueno else {"ro.hardware.egl": "swiftshader", "ro.hardware.gralloc": "default", "ro.hardware.vulkan": "pastel"}


def deaqui():
    """Android en el idioma y la hora de la PC."""
    def lee(f):
        try:
            with open(f) as g: return g.read()
        except OSError: return ""
    l = re.search(r"^LANG=\"?([a-z]{2})_([A-Z]{2})", lee("/etc/locale.conf") + "\n" + lee("/etc/default/locale"), re.M); z = os.path.realpath("/etc/localtime").partition("/zoneinfo/")[2]
    return {"persist.sys.locale": f"{l[1]}-{l[2]}" if l else "es-US", **({"persist.sys.timezone": z} if z else {})}


def prepara():
    if os.path.exists(CFG) and os.path.isdir(V + "/rootfs"): print("listo: Ya estaba"); return
    r = corre("waydroid", "init")
    if r.returncode or not os.path.exists(CFG): print((r.stdout + r.stderr)[-1500:], file=sys.stderr); falla("Android no se pudo preparar en este equipo")
    # Cada app en su ventana, y nada de sensores que una PC no tiene.
    cfg({"persist.waydroid.multi_windows": "true", **dibujo(), **deaqui()}); rehace(); print("listo: Android está preparado")


def baja(url, sha, a):
    h = hashlib.sha256(); va = 0; antes = 0
    with urllib.request.urlopen(url, timeout=60) as r, open(a, "wb") as f:
        while b := r.read(1 << 20):
            f.write(b); h.update(b); va += len(b)
            if va - antes > 5e6: antes = va; fase(f"Bajando, {va // 1000000} MB")
    if h.hexdigest() != sha: falla("Lo que bajó no es lo que esperaba. No cambié nada")


def arm(si):
    if not os.path.exists(CFG): prepara()
    s = V + "/overlay/system"
    if si:
        with tempfile.TemporaryDirectory(dir="/var/tmp") as t:
            fase("Bajando lo de ARM")
            try: baja(*ARM, t + "/a.zip")
            except OSError: falla("No hay internet")
            fase("Poniéndolo en Android"); corre("waydroid", "container", "stop")
            with zipfile.ZipFile(t + "/a.zip") as z: z.extractall(t + "/x")
            o = glob.glob(t + "/x/*/prebuilts")[0]; hechos = []
            for d, _, fs in os.walk(o):
                r = os.path.relpath(d, o); a = os.path.normpath(os.path.join(s, r)); os.makedirs(a, exist_ok=True); os.chmod(a, 0o755)
                for f in fs:
                    x = os.path.join(a, f); shutil.copyfile(os.path.join(d, f), x); b = "bin" in r.split("/"); os.chown(x, 0, 2000 if b else 0); os.chmod(x, 0o755 if b else 0o644); hechos.append(os.path.relpath(x, s))
            with open(V + "/onda-arm.lista", "w") as f: f.write("\n".join(hechos))
        cfg(PROPS)
    else:
        corre("waydroid", "container", "stop")
        try:
            with open(V + "/onda-arm.lista") as f: l = f.read().split("\n")
        except OSError: l = []
        for x in l:
            p = os.path.normpath(os.path.join(s, x))
            if p.startswith(s + "/") and os.path.isfile(p): os.unlink(p)
        if l: os.unlink(V + "/onda-arm.lista")
        cfg(quita=PROPS)
    rehace(); print("listo: " + ("Ya puedes abrir apps hechas para ARM" if si else "Quité lo de ARM"))


def google(si):
    """La version con Google la baja Waydroid de su propio servidor. Lo que trae Onda se aparta y vuelve si algo sale mal."""
    ap = TRAIDAS + "-aparte"; corre("waydroid", "container", "stop")
    if si:
        if shutil.disk_usage("/var/lib").free < 6e9: falla("Faltan 6 GB libres")
        if os.path.isdir(TRAIDAS): os.rename(TRAIDAS, ap)
        p = subprocess.Popen(["waydroid", "init", "-f", "-s", "GAPPS"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=AMB); fase("Bajando Android con Google Play, cerca de 1 GB")
        ult = 0
        for l in p.stdout:
            m = re.search(r"([\d.]+) ?MB/([\d.]+) ?MB", l.split("\r")[-1])
            if m and time.time() - ult > 1.5: ult = time.time(); fase(f"Bajando, {float(m[1]):.0f} de {float(m[2]):.0f} MB")
        bien = p.wait() == 0 and os.path.exists(V + "/images/system.img")
        if not bien:
            if os.path.isdir(ap): os.rename(ap, TRAIDAS)
            corre("waydroid", "init", "-f"); falla("No se pudo bajar. Android quedó como estaba")
    else:
        if os.path.isdir(ap): os.rename(ap, TRAIDAS)
        r = corre("waydroid", "init", "-f")
        if r.returncode: falla("No se pudo volver")
        for f in ("system.img", "vendor.img"):
            if os.path.exists(f"{V}/images/{f}"): os.unlink(f"{V}/images/{f}")
    p = {"persist.waydroid.multi_windows": "true", **(PROPS if os.path.exists(V + "/onda-arm.lista") else {})}
    cfg(p); rehace(); print("listo: " + ("Google Play está puesto. La primera vez hay que registrar el equipo" if si else "Volvió el Android sin Google"))


def codigo():
    """El numero con el que Google reconoce este Android (google.com/android/uncertified)."""
    r = corre("waydroid", "shell", "--", "sh", "-c", "sqlite3 /data/data/com.google.android.gsf/databases/gservices.db \"select value from main where name='android_id';\"", espera=30)
    m = re.search(r"^\d{10,}$", r.stdout, re.M); print("listo: " + m[0]) if m else falla("Abre Google Play una vez y vuelve a intentar")


a = sys.argv[1:]
if a == ["prepara"]: prepara()
elif len(a) == 2 and a[0] in ("arm", "google") and a[1] in ("si", "no"): {"arm": arm, "google": google}[a[0]](a[1] == "si")
elif a == ["codigo"]: codigo()
else: sys.exit(2)
