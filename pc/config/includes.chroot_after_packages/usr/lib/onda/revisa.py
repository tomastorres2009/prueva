#!/usr/bin/python3 -I
"""Revisa las partes de la PC y dice que hacer con lo que falle. No cambia nada.

revisa.py          JSON: cada parte, si anda y que hacer
revisa.py texto    lo mismo para la terminal
revisa.py qr       JSON: un resumen corto en un codigo QR, para mandarlo desde el celular aunque la PC no tenga internet
"""
import glob, json, os, re, shutil, subprocess, sys, unicodedata
def corre(*o, espera=8):
    try: r = subprocess.run(o, capture_output=True, text=True, timeout=espera, env={**os.environ, "LC_ALL": "C"}); return r.stdout if r.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired): return ""
def lee(f):
    try:
        with open(f, errors="replace") as g: return g.read().strip()
    except OSError: return ""
def discos():
    """Lo que cada disco interno dice de su salud (SMART). Lo lee UDisks cada diez minutos: no pide permisos ni despierta el disco."""
    try: o = json.loads(corre("busctl", "--json=short", "call", "org.freedesktop.UDisks2", "/org/freedesktop/UDisks2", "org.freedesktop.DBus.ObjectManager", "GetManagedObjects"))["data"][0]
    except (ValueError, KeyError, IndexError, TypeError): return []
    D, N, A = "org.freedesktop.UDisks2.Drive", "org.freedesktop.UDisks2.NVMe.Controller", "org.freedesktop.UDisks2.Drive.Ata"; r = []
    for i in o.values():
        def g(f, k, d=0): return i.get(f, {}).get(k, {}).get("data", d)
        if D not in i or g(D, "ConnectionBus", "") == "usb" or g(D, "Removable", False): continue
        mal = ""
        if g(N, "SmartUpdated"):
            w = g(N, "SmartCriticalWarning", [])   # el calor va y viene: no es que el disco este malo
            mal = "Está por fallar" if "degraded" in w else "Ya no deja guardar" if "readonly" in w else "Se está gastando" if "spare" in w else ""; t, h = g(N, "SmartTemperature"), g(N, "SmartPowerOnHours")
        elif g(A, "SmartUpdated"): mal = "Está por fallar" if g(A, "SmartFailing", False) else ""; t, h = g(A, "SmartTemperature"), g(A, "SmartPowerOnSeconds") // 3600
        else: continue
        r.append({"nombre": g(D, "Model", ""), "mal": mal, "grados": round(t - 273.15) if t else 0, "horas": h})
    return r
def bloqueado(q): return any(lee(d + "/type") == q and lee(d + "/state") != "1" for d in glob.glob("/sys/class/rfkill/*"))
def revisa():
    pci = corre("lspci", "-nn"); r = []; asus = "ASUS" in lee("/sys/class/dmi/id/sys_vendor").upper(); port = lee("/sys/class/dmi/id/chassis_type") in ("8", "9", "10", "14", "31", "32")
    def v(dice, bien, arreglo="", hay=True): hay and r.append({"dice": dice, "bien": bool(bien), "arreglo": "" if bien else arreglo})
    nv = re.search(r"(?:VGA|3D|Display).*NVIDIA", pci); sb = "enabled" in corre("mokutil", "--sb-state")
    v("Gráfica NVIDIA", corre("nvidia-smi", "-L"), "Apaga Secure Boot en la BIOS" if sb else "Reinicia, o entra a Drivers", bool(nv) and corre("/usr/lib/onda/grafica.py", "familia").strip() == "nueva")
    v("Gráfica AMD o Intel", [x for x in glob.glob("/dev/dri/renderD*") if "nvidia" not in lee(f"/sys/class/drm/{os.path.basename(x)}/device/uevent")], "Actualiza la gráfica en Drivers y núcleo", bool(re.search(r"(?:VGA|3D|Display).*(?:AMD|ATI|Intel)", pci)))
    v("Vulkan para juegos", glob.glob("/usr/share/vulkan/icd.d/*.json") and (nv is None or glob.glob("/usr/share/vulkan/icd.d/nvidia*")), "Falta el driver de la gráfica")
    v("Wifi", glob.glob("/sys/class/net/*/wireless") and not bloqueado("wlan"), "Está apagado, o en modo avión" if glob.glob("/sys/class/net/*/wireless") else "Puede necesitar el núcleo nuevo", bool(re.search(r"Network controller|Wireless", pci)) or port)
    v("Internet", corre("nmcli", "networking", "connectivity").strip() == "full", "Conéctate a una red en Ajustes, Red")
    v("Bluetooth", glob.glob("/sys/class/bluetooth/hci*") and not bloqueado("bluetooth"), "Enciéndelo en Red y Bluetooth", port)
    s = corre("pactl", "list", "short", "sinks"); v("Sonido", [x for x in s.splitlines() if "auto_null" not in x and "onda_" not in x], "Reinicia, o prueba el núcleo nuevo")
    s = corre("pactl", "list", "short", "sources"); v("Micrófono", [x for x in s.splitlines() if "monitor" not in x and "onda_" not in x], "No encontré ninguno. Conecta uno")
    v("Cámara", [x for x in glob.glob("/sys/class/video4linux/video*") if "/virtual/" not in os.path.realpath(x)], "Mira si tiene una tapa o una tecla que la apaga", port)
    v("Panel táctil", "ouchpad" in lee("/proc/bus/input/devices"), "Prueba la tecla que lo apaga, suele ser Fn con F10", port)
    v("Ventiladores y luces ASUS", os.path.isdir("/sys/devices/platform/asus-nb-wmi"), "Falta el módulo de ASUS. Prueba el núcleo nuevo", asus and port)
    v("Modos de energía", corre("powerprofilesctl", "get"), "Reinicia la PC", port)
    v("Límite de carga", glob.glob("/sys/class/power_supply/BAT*/charge_control_end_threshold"), "Tu modelo no deja ponerlo", asus and port)
    d = discos(); m = [x for x in d if x["mal"]]; v("Salud del disco", not m, f"{m[0]['mal']}. Copia ya tus archivos a otro lado" if m else "", bool(d))
    f = shutil.disk_usage("/"); v("Espacio en el disco", f.free > 15e9, "Quedan menos de 15 GB")
    return {"modelo": re.sub(r"([^ _]+)_\1$", r"\1", lee("/sys/class/dmi/id/product_name").strip()), "nucleo": os.uname().release, "seguro": sb, "l": r}
def resumen(largo=1000):
    """Lo justo para saber que pasa. Sin nombres, redes ni direcciones: solo el equipo y lo que fallo."""
    d = revisa(); cmd = lee("/proc/cmdline"); L = []
    def junta(*x): return " ".join(str(y).strip() for y in x if str(y).strip())
    v = re.search(r'VERSION_ID="?([\d.]+)|PRETTY_NAME="([^"]+)', lee("/etc/os-release")); L.append(junta(v[2] or "Onda " + v[1] if v else "Onda", "|", d["modelo"], "BIOS", lee("/sys/class/dmi/id/bios_version")))
    L.append(junta("nucleo", d["nucleo"], "SB" if d["seguro"] else "", " ".join(x for x in cmd.split() if re.match(r"nomodeset|onda\.seguro|acpi_backlight|boot=live|modprobe\.blacklist", x))))
    g = [re.sub(r"^\S+ [^:]*: |Corporation |\(rev.*", "", x) for x in corre("lspci", "-nn").splitlines() if re.search(r"VGA|3D|Display|Network|Wireless", x)]; L += [x[:70] for x in g]
    L.append(junta("nvidia", (re.search(r"  ([\d.]+)  ", lee("/proc/driver/nvidia/version")) or ["", "no"])[1], "dri", ",".join(sorted(os.listdir("/dev/dri"))) if os.path.isdir("/dev/dri") else "no", "sesion", os.environ.get("XDG_SESSION_TYPE", "?"), "luz", ",".join(os.listdir("/sys/class/backlight")) if os.path.isdir("/sys/class/backlight") else "no", "sueño", lee("/sys/power/mem_sleep")))
    L.append("falla: " + (", ".join(x["dice"] for x in d["l"] if not x["bien"]) or "nada")); s = [x.split()[0] for x in corre("systemctl", "--failed", "--no-legend", "--plain").splitlines() if x.split()]
    if s: L.append("servicios: " + ", ".join(s))
    e = []
    for x in reversed(corre("journalctl", "-b", "-p", "3", "-o", "cat", "--no-pager", "-n", "200", espera=12).splitlines()):
        x = re.sub(r"\b(?:[0-9a-f]{2}:){5}[0-9a-f]{2}\b|\b\d{1,3}(?:\.\d{1,3}){3}\b|[0-9a-f]{8}-[0-9a-f-]{27}|/home/[^/\s]+", "*", x.strip(), flags=re.I)[:110]
        if x and not any(x[:40] == y[:40] for y in e): e.append(x)
    t = "\n".join(L)
    for x in e:
        if len(t) + len(x) + 2 > largo: break
        t += "\n" + x
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()[:largo]
if __name__ == "__main__":
    if sys.argv[1:] == ["qr"]:
        import segno
        t = resumen(); print(json.dumps({"t": t, "qr": ["".join(str(int(x)) for x in f) for f in segno.make(t, micro=False, error="l").matrix]})); sys.exit()
    d = revisa()
    if sys.argv[1:] == ["texto"]:
        print(f"\n  Onda en {d['modelo']}, núcleo {d['nucleo']}\n")
        for x in d["l"]: print(f"  {'✓' if x['bien'] else '✗'} {x['dice']}" + (f"\n      {x['arreglo']}" if x["arreglo"] else ""))
        print()
    else: print(json.dumps(d, ensure_ascii=False))
