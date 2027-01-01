#!/usr/bin/python3 -I
"""Lo de Android que necesita permiso de toda la PC. android_raiz.py prepara | arm si|no | google si|no | nvidia si|no|otra | codigo | arregla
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
def corre(*o, espera=300):
    try: return subprocess.run(o, capture_output=True, text=True, timeout=espera, env=AMB)
    except (OSError, subprocess.TimeoutExpired) as e: return subprocess.CompletedProcess(o, 127, "", str(e))      # que falte un programa no corta una vuelta atras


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
    if os.path.exists(NV): fase("Volviendo a poner lo de NVIDIA"); pon_nvidia() or falla("Cambió, pero lo de NVIDIA no quedó. Apágalo y vuelve a prenderlo")
    p = {"persist.waydroid.multi_windows": "true", **(PROPS if os.path.exists(V + "/onda-arm.lista") else {})}
    cfg(p); rehace(); print("listo: " + ("Google Play está puesto. La primera vez hay que registrar el equipo" if si else "Volvió el Android sin Google"))


# --- Android dibujando con la NVIDIA: github.com/Shiro836/waydroid-nvidia (MIT). Solo si la persona prende el boton, y con su clave.
# Se baja de ahi, con las huellas de la version que se reviso; no viaja dentro de Onda y no se actualiza solo.
VN = "v0.3.0"; BN = f"https://github.com/Shiro836/waydroid-nvidia/releases/download/{VN}/"; NV = "/usr/bin/waydroid-nvidia-setup"; GUARDA = "/var/lib/onda/waydroid"
PIEZAS = {
    f"waydroid-nvidia-host-x86_64-{VN}.tar.zst": "0da15da39ef91859bc647d8c97ffc52f7d64485dc62b75c14b76278eac3de18f",
    f"waydroid-nvidia-guest-android-x86_64-{VN}.tar.zst": "2aba1bdee8cdbc10e591edd534f8a16e73aeeeb5eb04187f5f5ed6defb5a821c",
    f"waydroid-nvidia-guest-prebuilts-{VN}.tar.zst": "152a706245ec0b7ed30078224201fc67fba6a60cdf389dbfece32b4432be6cbe",
    f"waydroid-nvidia-native-x86_64-{VN}.tar.zst": "6181d9d062493c7647d47aaa45b93c721c123a131f8337c69269e2c35a40c3f8",
    f"waydroid-nvidia-vendor-x86_64-{VN}.zip": "fd02c4ad11fc4a2b46119bb9f14c9d8481d40cb7ede1ebf20397c6ddfdbfe64c",
    f"waydroid-nvidia-vendor-ota-{VN}.json": "72622d5c84e1387d7e8a11c241ae870024bdfe5a59f636b2222f5325ebf5e529"}
FUENTE = (f"https://github.com/Shiro836/waydroid-nvidia/archive/refs/tags/{VN}.tar.gz", "88730458e7e6d6a402b509d28a6a87c1c16d7dcc457e222d0a473336ccb6930a")
def lee1(f):
    try:
        with open(f) as g: return g.read().strip()
    except OSError: return ""
def equipo(): return lee1("/sys/module/nvidia/version") + " " + os.uname().release


def pon_nvidia():
    """Su instalador prueba el controlador en la grafica antes de cambiar nada, y si algo no va deja la imagen que habia."""
    r = corre(NV, espera=1500); print((r.stdout + r.stderr)[-2500:], file=sys.stderr)
    if r.returncode == 0:
        os.makedirs(GUARDA, exist_ok=True)
        with open(GUARDA + "/probado", "w") as f: f.write(equipo())
    return r.returncode == 0


def sin_nvidia():
    """Vuelve el Android de Onda, tal como estaba."""
    corre("waydroid", "container", "stop"); corre("systemctl", "stop", "waydroid-container"); i = "/usr/lib/waydroid-nvidia/install.sh"
    if os.path.exists(i): r = corre("bash", i, "--uninstall", espera=600); print((r.stdout + r.stderr)[-1500:], file=sys.stderr)
    d = sorted(glob.glob(GUARDA + "/*.deb")); r = corre("dpkg", "-i", d[-1]) if d else None
    if not r or r.returncode or not os.path.exists("/usr/bin/waydroid"): r = corre("apt-get", "install", "-y", "--reinstall", "waydroid", espera=900)
    corre("systemctl", "daemon-reload"); corre("systemctl", "disable", "waydroid-container.service")
    if not os.path.exists("/usr/bin/waydroid"): falla("Falta terminar de volver. Conéctate a internet y toca «Arreglar Android»")
    cfg(dibujo()); rehace()
    if os.path.exists(GUARDA + "/probado"): os.unlink(GUARDA + "/probado")


def aparta():
    """Quita el programa de Android con todo y su configuracion (dpkg la guarda como suya y el otro instalador no la pisaria). Los datos se esconden mientras tanto."""
    V2 = V + ".onda"; r = corre("dpkg", "--remove", "waydroid")
    if r.returncode: return r
    os.rename(V, V2)
    try: return corre("dpkg", "--purge", "waydroid")
    finally:
        if os.path.isdir(V): shutil.rmtree(V)
        os.rename(V2, V)


def nvidia(que):
    if os.path.isdir(V + ".onda"):      # se corto la luz justo ahi
        if os.path.isdir(V): shutil.rmtree(V)
        os.rename(V + ".onda", V)
    if que == "no": fase("Volviendo al Android de antes"); sin_nvidia(); print("listo: Android volvió a como estaba"); return
    v = lee1("/sys/module/nvidia/version")
    if not v: falla("No hay una gráfica NVIDIA con su controlador andando")
    if int(v.split(".")[0]) < 570: falla("El controlador de NVIDIA es muy viejo. Actualiza Onda y vuelve a probar")
    if lee1("/sys/module/nvidia_drm/parameters/modeset") != "Y": falla("Falta reiniciar para que la gráfica quede lista")
    if que == "otra":      # cambio el controlador o el nucleo: hay que probarla de nuevo o Android no abre
        fase("Probándolo otra vez en tu gráfica"); pon_nvidia() or falla("Tu gráfica no pasó la prueba. Apágalo para volver al Android de antes"); print("listo: Android ya usa tu NVIDIA"); return
    if not os.path.exists(CFG): prepara()
    if shutil.disk_usage("/var/lib").free < 5e9: falla("Faltan 5 GB libres")
    with tempfile.TemporaryDirectory(dir="/var/tmp") as t:
        f = f"{t}/waydroid-nvidia-{VN}.tar.gz"
        try:
            for n, h in PIEZAS.items(): baja(BN + n, h, f"{t}/{n}")
            baja(*FUENTE, f)
        except OSError: falla("Se cortó la descarga. No cambié nada")
        with open(t + "/SHA256SUMS", "w") as s: s.writelines(f"{h}  {n}\n" for n, h in PIEZAS.items())
        fase("Preparando el cambio"); os.makedirs(GUARDA, exist_ok=True); PQ = ["lxc", "python3-gbinder", "python3-dbus", "python3-gi", "gir1.2-gtk-3.0", "nftables", "dnsmasq-base", "binutils", "e2fsprogs", "zstd", "git", "make", "patch", "curl"]
        corre("apt-get", "update", espera=300); r = corre("apt-get", "install", "-y", "--no-install-recommends", *PQ, espera=900)
        if r.returncode: print(r.stderr[-800:], file=sys.stderr); falla("Faltó un programa de apoyo. No cambié nada")
        if not glob.glob(GUARDA + "/*.deb"): os.chmod(GUARDA, 0o755); subprocess.run(["apt-get", "download", "-o", "APT::Sandbox::User=root", "waydroid"], cwd=GUARDA, env=AMB, capture_output=True, timeout=300)      # para poder volver aunque no haya internet
        if not glob.glob(GUARDA + "/*.deb"): falla("No pude guardar una copia del Android de ahora. No cambié nada")
        os.makedirs(t + "/s"); r = corre("tar", "-xzf", f, "-C", t + "/s", "--strip-components=1")
        if r.returncode: falla("No se pudo abrir lo que bajó. No cambié nada")
        corre("waydroid", "container", "stop"); corre("systemctl", "stop", "waydroid-container"); fase("Cambiando el motor de Android")
        try: r = aparta()
        except OSError as e: r = subprocess.CompletedProcess([], 1, "", str(e))
        if r.returncode == 0: r = corre("bash", t + "/s/packaging/install.sh", "--tag", VN, "--from", t, "--no-deps", espera=900)
        if r.returncode: print((r.stdout + r.stderr)[-2500:], file=sys.stderr); fase("No se pudo. Dejando todo como estaba"); sin_nvidia(); falla("No se pudo instalar. Android quedó como estaba")
        cfg(quita=("ro.hardware.egl", "ro.hardware.gralloc", "ro.hardware.vulkan"))
    fase("Probándolo en tu gráfica. Tarda un par de minutos")
    if not pon_nvidia(): fase("Tu gráfica no lo aceptó. Dejando todo como estaba"); sin_nvidia(); falla("Tu gráfica no pasó la prueba. Android quedó como estaba")
    print("listo: Android ya usa tu NVIDIA")


def codigo():
    """El numero con el que Google reconoce este Android (google.com/android/uncertified)."""
    r = corre("waydroid", "shell", "--", "sh", "-c", "sqlite3 /data/data/com.google.android.gsf/databases/gservices.db \"select value from main where name='android_id';\"", espera=30)
    m = re.search(r"^\d{10,}$", r.stdout, re.M); print("listo: " + m[0]) if m else falla("Abre Google Play una vez y vuelve a intentar")


def arregla():
    """Android no abre: se apaga todo, se revisa pieza por pieza y se vuelve a armar. Las apps y sus datos no se tocan."""
    fase("Apagando Android"); corre("waydroid", "container", "stop", espera=60); corre("systemctl", "stop", "waydroid-container", espera=60)
    for p in corre("pgrep", "-f", "lxc-start.*waydroid").stdout.split(): corre("kill", "-9", p)
    fase("Revisando sus piezas"); corre("modprobe", "binder_linux"); corre("mount", "-t", "binder", "binder", "/dev/binderfs") if os.path.isdir("/dev/binderfs") and not os.listdir("/dev/binderfs") else None
    if not os.path.exists("/usr/bin/waydroid"):
        fase("Volviendo a poner Android"); corre("apt-get", "update"); r = corre("apt-get", "install", "-y", "--reinstall", "waydroid", espera=900)
        if r.returncode: falla("No se pudo volver a poner. Revisa el internet")
    if not os.path.exists(CFG) or not os.path.isdir(V + "/rootfs"):
        fase("Preparándolo de nuevo"); r = corre("waydroid", "init", "-f", espera=1500)
        if r.returncode or not os.path.exists(CFG): print((r.stdout + r.stderr)[-1500:], file=sys.stderr); falla("Android no se pudo preparar en este equipo")
    propio = os.path.exists(NV)
    if propio and lee1(GUARDA + "/probado") != equipo():
        fase("Probando tu NVIDIA")
        if not pon_nvidia(): fase("No pasó la prueba. Vuelvo al Android de antes"); sin_nvidia(); propio = False
    if not propio: cfg(dibujo())      # sin una grafica que entienda, dibuja con el procesador
    cfg(deaqui()); rehace(); fase("Encendiéndolo"); corre("systemctl", "daemon-reload"); corre("systemctl", "reset-failed", "waydroid-container"); corre("systemctl", "start", "waydroid-container", espera=60); time.sleep(2)
    if corre("systemctl", "is-active", "waydroid-container").stdout.strip() != "active": print(corre("journalctl", "-u", "waydroid-container", "-n", "20", "--no-pager").stdout, file=sys.stderr); falla("El motor de Android no quiere encender")
    print("listo: Android quedó como nuevo")


a = sys.argv[1:]
if a == ["prepara"]: prepara()
elif a == ["arregla"]: arregla()
elif len(a) == 2 and a[0] in ("arm", "google") and a[1] in ("si", "no"): {"arm": arm, "google": google}[a[0]](a[1] == "si")
elif len(a) == 2 and a[0] == "nvidia" and a[1] in ("si", "no", "otra"): nvidia(a[1])
elif a == ["codigo"]: codigo()
else: sys.exit(2)
