#!/usr/bin/python3 -I
"""Que todo funcione desde el primer encendido: revisa las piezas de la PC y arregla lo que se puede sin preguntar.

primera.py raiz      lo corre el sistema al encender, hasta que un encendido salga completo (maximo 5)
primera.py sesion    lo corre la sesion: sonido, barra, isla; y cuenta lo que haya quedado
No quita programas, no toca archivos de nadie y no cambia nada que la persona haya apagado despues.
"""
import glob, json, os, re, subprocess, sys, time
D = "/var/lib/onda"; F = D + "/primera.json"; VIVO = os.path.isdir("/run/live")
def corre(*o, espera=25):
    try: r = subprocess.run(o, capture_output=True, text=True, timeout=espera, stdin=subprocess.DEVNULL, env={**os.environ, "PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LC_ALL": "C.UTF-8", "DEBIAN_FRONTEND": "noninteractive"}); return r.returncode, r.stdout if o[0] == "pactl" else r.stdout + r.stderr
    except (OSError, subprocess.TimeoutExpired): return 1, ""
def lee(f):
    try:
        with open(f, errors="replace") as g: return g.read().strip()
    except OSError: return ""
def ficha():
    try: return json.loads(lee(F))
    except ValueError: return {}
def guarda(d):
    os.makedirs(D, exist_ok=True)
    with open(F + ".n", "w") as f: json.dump(d, f, ensure_ascii=False)
    os.chmod(F + ".n", 0o644); os.replace(F + ".n", F)


def servicios(hice):
    """Lo que tiene que estar andando. Uno que fallo al encender casi siempre anda al segundo intento."""
    mal = []
    for n, dice in (("NetworkManager.service", "la red"), ("bluetooth.service", "el Bluetooth"), ("cups.socket", "la impresora"), ("power-profiles-daemon.service", "los modos de energía"), ("udisks2.service", "los discos"), ("clamav-daemon.socket", "el antivirus"), ("systemd-timesyncd.service", "la hora")):
        if corre("systemctl", "cat", n)[0]: continue
        if n == "bluetooth.service" and not glob.glob("/sys/class/bluetooth/hci*"): continue
        if corre("systemctl", "is-active", n)[0] == 0: continue
        corre("systemctl", "unmask", n); corre("systemctl", "enable", n); corre("systemctl", "reset-failed", n); corre("systemctl", "restart", n, espera=60)
        for _ in range(4):   # con la PC todavia encendiendo, a veces arranca un poco despues
            if corre("systemctl", "is-active", n)[0] == 0: break
            time.sleep(3); corre("systemctl", "reset-failed", n); corre("systemctl", "start", n, espera=60)
        (hice if corre("systemctl", "is-active", n)[0] == 0 else mal).append(dice)
    return mal


def radios(hice):
    """Wifi y Bluetooth: prendidos, y despiertos si su modulo no los encontro."""
    pci = corre("lspci", "-nnk")[1]; hay = bool(re.search(r"Network controller|Wireless", pci))
    if hay and not glob.glob("/sys/class/net/*/wireless"):
        # El modulo pudo llegar antes que su firmware: se quita, se busca otra vez y se carga
        for b in re.split(r"\n(?=\S)", pci):
            if re.search(r"Network controller|Wireless", b.split("\n")[0]):
                for m in re.findall(r"Kernel modules: (.+)", b):
                    for x in m.split(", "): corre("modprobe", "-r", x); corre("modprobe", x)
        try:
            with open("/sys/bus/pci/rescan", "w") as f: f.write("1")
        except OSError: pass
        time.sleep(6)
        if glob.glob("/sys/class/net/*/wireless"): hice.append("el wifi")
    blando = [d for d in glob.glob("/sys/class/rfkill/rfkill*") if lee(d + "/soft") == "1"]
    if blando:
        corre("rfkill", "unblock", "all"); time.sleep(2); hice.append("el wifi y el Bluetooth, que venían bloqueados")
    if hay and "disabled" in corre("nmcli", "radio", "wifi")[1]: corre("nmcli", "radio", "wifi", "on"); "el wifi" in hice or hice.append("el wifi")
    if glob.glob("/sys/class/bluetooth/hci*") and "Powered: yes" not in corre("bluetoothctl", "show")[1]: corre("bluetoothctl", "power", "on")
    return ["el wifi"] if hay and not glob.glob("/sys/class/net/*/wireless") else []


def grafica(hice):
    """NVIDIA: si falta su modulo para este nucleo, lo arma. Con Secure Boot no puede entrar: la otra grafica dibuja mientras tanto."""
    hay = any(lee(d + "/vendor") == "0x10de" and lee(d + "/class").startswith("0x03") for d in glob.glob("/sys/bus/pci/devices/*"))
    if not hay or os.path.exists("/proc/driver/nvidia/version") or re.search(r"nomodeset|onda\.seguro", lee("/proc/cmdline")): return []
    if corre("/usr/lib/onda/grafica.py", "familia")[1].strip() != "nueva": return []      # usa el libre, que ya prendio grafica.py
    if corre("modprobe", "nvidia-drm", espera=60)[0] == 0 and os.path.exists("/proc/driver/nvidia/version"): hice.append("la gráfica NVIDIA"); return []
    if lee_bytes("/sys/firmware/efi/efivars/SecureBoot-8be4df61-93ca-11d2-aa0d-00e098032b8c")[-1:] == b"\x01": return ["secure"]
    if not VIVO:
        k = os.uname().release
        if not glob.glob(f"/lib/modules/{k}/build"): return ["la gráfica NVIDIA"]
        corre("dkms", "autoinstall", "-k", k, espera=1500); corre("depmod", k, espera=120)
        if corre("modprobe", "nvidia-drm", espera=60)[0] == 0 and os.path.exists("/proc/driver/nvidia/version"): corre("update-initramfs", "-u", "-k", k, espera=300); hice.append("la gráfica NVIDIA"); return ["reinicia"]
    return ["la gráfica NVIDIA"]
def lee_bytes(r):
    try:
        with open(r, "rb") as f: return f.read(64)
    except OSError: return b""


def otro_nucleo(d, mal, hice):
    """El wifi no aparece con el nucleo estable: se prueba una vez con el nuevo. Si tampoco anda, se vuelve al estable."""
    N = "/usr/lib/onda/nucleo.sh"
    if VIVO: return ""
    viejo = os.uname().release.startswith("6.12."); hay = "nuevo " in corre(N, "cuales")[1]; q = d.get("prueba", "")
    if "el wifi" in mal and not q and viejo and hay and lee("/etc/onda/nucleo") in ("", "estable") and corre(N, "usa", "nuevo", espera=180)[0] == 0: mal.append("reinicia-wifi"); return "probando"
    if q == "probando" and not viejo:
        if "el wifi" not in mal: hice.append("el wifi"); return "sirvio"
        corre(N, "usa", "estable", espera=180); return "no-sirvio"
    return q


def raiz():
    if os.geteuid(): sys.exit("Va como administrador")
    d = ficha(); n = d.get("veces", 0) + 1
    if not VIVO: corre("/usr/lib/onda/equipos.py", "pon", espera=90)
    if not VIVO and glob.glob("/usr/lib/onda/nucleo/vmlinuz-*"): corre("/usr/lib/onda/nucleo.sh", "pon", espera=900)
    if d.get("listo") or n > 5: return
    hice = []; mal = servicios(hice) + radios(hice) + grafica(hice); q = otro_nucleo(d, mal, hice)
    guarda({"veces": n, "hice": hice, "mal": mal, "listo": not mal, "cuando": int(time.time()), "contado": False, "prueba": q}); print("hice:", hice, "falta:", mal)


# --- lo de cada sesion
def sonido():
    """Que se escuche: hay salida, no es la vacia, no esta en silencio ni casi en cero."""
    def salidas():
        try: return [x for x in json.loads(corre("pactl", "-f", "json", "list", "sinks")[1]) if x["name"] != "auto_null" and not x["name"].startswith("onda_")]
        except (ValueError, KeyError): return []
    s = salidas()
    if not s: corre("systemctl", "--user", "restart", "wireplumber", "pipewire", "pipewire-pulse", espera=40); time.sleep(5); s = salidas()
    if not s: return False, False
    toco = False; d = corre("pactl", "get-default-sink")[1].strip(); x = next((y for y in s if y["name"] == d), None)
    # Si la elegida es la tele por HDMI sin nada conectado, se pasa a los parlantes
    def libre(y): p = next((q for q in y.get("ports", []) if q["name"] == y.get("active_port")), None); return bool(p) and p.get("availability") == "not available"
    if x is None or libre(x):
        y = next((y for y in s if not libre(y) and "hdmi" not in y["name"].lower()), next((y for y in s if not libre(y)), None))
        if y and y is not x: corre("pactl", "set-default-sink", y["name"]); x = y; toco = True
    x = x or s[0]; v = max([int(z["value_percent"].strip(" %")) for z in x.get("volume", {}).values()] or [100])
    if x.get("mute"): corre("pactl", "set-sink-mute", x["name"], "0"); toco = True
    if v < 15: corre("pactl", "set-sink-volume", x["name"], "45%"); toco = True
    return True, toco


def sesion():
    cf = os.path.expanduser("~/.config/onda/primera"); veces = int(lee(cf) or 0)
    if veces >= 99: return
    hice = []; suena, toco = sonido(); toco and hice.append("el sonido")
    for p in ("plasmashell", "onda-isla"):
        if corre("pgrep", "-x", "-u", str(os.getuid()), p)[0]:
            corre(*(("systemctl", "--user", "restart", "plasma-plasmashell") if p == "plasmashell" else ("systemd-run", "--user", "--collect", "--quiet", "--", p)), espera=60); time.sleep(6)
            if corre("pgrep", "-x", "-u", str(os.getuid()), p)[0] == 0: hice.append("la barra" if p == "plasmashell" else "la isla")
    corre("systemctl", "--user", "reset-failed"); d = ficha(); hice = d.get("hice", []) + hice if not d.get("contado") else hice
    try: r = json.loads(corre("/usr/bin/python3", "-I", "/usr/lib/onda/revisa.py", espera=60)[1])
    except ValueError: r = {"l": []}
    # Solo lo que uno espera que funcione siempre. Internet no cuenta: puede que todavia no haya elegido su wifi.
    mal = [x for x in r["l"] if not x["bien"] and x["dice"] in ("Gráfica NVIDIA", "Gráfica AMD o Intel", "Vulkan para juegos", "Wifi", "Bluetooth", "Sonido", "Panel táctil", "Modos de energía")]
    os.makedirs(os.path.dirname(cf), exist_ok=True)
    with open(cf, "w") as f: f.write("99" if not mal else str(min(veces + 1, 99 if veces >= 3 else 98)))
    u = lambda l: l[0] if len(l) == 1 else ", ".join(l[:-1]) + " y " + l[-1]
    if mal: a = ("cuidado", "Falta " + (mal[0]["dice"] if len(mal) == 1 else f"revisar {len(mal)} cosas"), (mal[0]["arreglo"] if len(mal) == 1 else u([x["dice"] for x in mal])) + ". Míralo en Bienvenida")
    if "reinicia-wifi" in d.get("mal", []): a = ("cuidado", "Reinicia para probar tu wifi", "Dejé listo un núcleo más nuevo que quizás sí lo conoce")
    elif mal: pass
    elif "reinicia" in d.get("mal", []): a = ("cuidado", "Reinicia para estrenar tu gráfica", "Ya quedó lista la NVIDIA")
    else: a = ("bien", "Todo funciona en tu PC", ("Arreglé " + (u(l) if len(l := list(dict.fromkeys(hice))) < 3 else f"{len(l)} cosas que venían mal")) if hice else "Revisé gráfica, wifi, Bluetooth y sonido")
    print(json.dumps({"hice": hice, "mal": [x["dice"] for x in mal], "suena": suena, "aviso": a}, ensure_ascii=False), flush=True)
    for _ in range(8):
        c = corre("busctl", "--user", "call", "org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Alerta", "s", json.dumps({"tipo": a[0], "titulo": a[1], "texto": a[2]}, ensure_ascii=False))[0]
        if c == 0: return
        time.sleep(5)
    corre("notify-send", "-a", "Onda", a[1], a[2])


if __name__ == "__main__": {"raiz": raiz, "sesion": sesion}.get((sys.argv + [""])[1], lambda: sys.exit(__doc__))()
