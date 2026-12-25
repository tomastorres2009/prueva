#!/usr/bin/python3 -I
"""Revisa las partes de la PC y dice que hacer con lo que falle. No cambia nada. revisa.py [texto]"""
import glob, json, os, re, shutil, subprocess, sys
def corre(*o, espera=8):
    try: r = subprocess.run(o, capture_output=True, text=True, timeout=espera, env={**os.environ, "LC_ALL": "C"}); return r.stdout if r.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired): return ""
def lee(f):
    try:
        with open(f, errors="replace") as g: return g.read().strip()
    except OSError: return ""
def bloqueado(q): return any(lee(d + "/type") == q and lee(d + "/state") != "1" for d in glob.glob("/sys/class/rfkill/*"))
def revisa():
    pci = corre("lspci", "-nn"); r = []; asus = "ASUS" in lee("/sys/class/dmi/id/sys_vendor").upper(); port = lee("/sys/class/dmi/id/chassis_type") in ("8", "9", "10", "14", "31", "32")
    def v(dice, bien, arreglo="", hay=True): hay and r.append({"dice": dice, "bien": bool(bien), "arreglo": "" if bien else arreglo})
    nv = re.search(r"(?:VGA|3D|Display).*NVIDIA", pci); sb = "enabled" in corre("mokutil", "--sb-state")
    v("Gráfica NVIDIA", corre("nvidia-smi", "-L"), "Apaga Secure Boot en la BIOS" if sb else "Reinicia, o entra a Drivers", bool(nv))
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
    f = shutil.disk_usage("/"); v("Espacio en el disco", f.free > 15e9, "Quedan menos de 15 GB")
    return {"modelo": lee("/sys/class/dmi/id/product_name"), "nucleo": os.uname().release, "seguro": sb, "l": r}
if __name__ == "__main__":
    d = revisa()
    if sys.argv[1:] == ["texto"]:
        print(f"\n  Onda en {d['modelo']}, núcleo {d['nucleo']}\n")
        for x in d["l"]: print(f"  {'✓' if x['bien'] else '✗'} {x['dice']}" + (f"\n      {x['arreglo']}" if x["arreglo"] else ""))
        print()
    else: print(json.dumps(d, ensure_ascii=False))
