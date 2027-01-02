#!/usr/bin/python3 -I
"""Que grafica NVIDIA hay y que controlador le toca. Las Intel y AMD no necesitan nada: su controlador es parte del sistema.

grafica.py familia     nueva (GTX 16, RTX: el que trae Onda) | media (GTX 900, GTX 10, MX: el 550 de Debian) | vieja (antes de 2014: solo el libre) | nada
grafica.py enciende    en cada arranque, antes de la pantalla de entrada: a las que no van con el que trae Onda les pone el libre, que viene bloqueado

NVIDIA reparte los numeros por generacion: Turing empieza en 0x1e00 y Maxwell en 0x1340.
"""
import glob, os, subprocess, sys
def lee(r):
    try:
        with open(r) as f: return f.read().strip()
    except OSError: return ""
def numeros():
    p = lee("/run/onda/gpu-prueba")      # solo para las pruebas: ahi nada mas escribe el administrador
    if p: return [int(x, 16) for x in p.split()]
    return [int(lee(d + "/device") or "0", 16) for d in sorted(glob.glob("/sys/bus/pci/devices/*")) if lee(d + "/vendor") == "0x10de" and lee(d + "/class").startswith("0x03")]
def familia():
    n = max(numeros(), default=0)
    return "" if not n else "nueva" if n >= 0x1e00 else "media" if n >= 0x1340 else "vieja"
def corre(*o): return subprocess.run(o, capture_output=True, text=True, timeout=60)
def enciende():
    f = familia()
    if f in ("", "nueva") or "onda.seguro" in lee("/proc/cmdline") or "nomodeset" in lee("/proc/cmdline"): return
    if f == "media" and corre("modinfo", "-F", "version", "nvidia-current").stdout.strip().startswith("550."):
        if not corre("modprobe", "nvidia-drm", "modeset=1").returncode and os.path.exists("/proc/driver/nvidia/version"): print("con el 550"); return
    corre("modprobe", "-r", "-i", "nvidia_drm", "nvidia_modeset", "nvidia_uvm", "nvidia")
    r = corre("modprobe", "nouveau", "modeset=1"); print("con el libre" if not r.returncode else r.stderr)
    # Sin su modulo, las librerias de NVIDIA tumban lo que dibuja en 3D: todo por Mesa
    os.makedirs("/run/onda", exist_ok=True)
    with open("/run/onda/basico.env", "w") as s: s.write("__EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/50_mesa.json\n__GLX_VENDOR_LIBRARY_NAME=mesa\n")
if __name__ == "__main__":
    a = (sys.argv + [""])[1]
    if a == "familia": print(familia())
    elif a == "enciende": enciende()
    else: print(__doc__); sys.exit(2)
