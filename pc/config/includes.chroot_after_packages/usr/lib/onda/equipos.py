#!/usr/bin/python3 -I
"""Lo que necesita cada equipo para andar bien, sabido de antemano. Solo cosas que se pueden deshacer: archivos propios de Onda.

equipos.py mira    JSON: que equipo es y que se le aplica
equipos.py pon     lo aplica (con permisos). Se corre al instalar y al primer encendido; correrlo otra vez no cambia nada
"""
import glob, json, os, subprocess, sys
S = os.environ.get("ONDA_SYS", ""); R = os.environ.get("ONDA_RAIZ", "")
MOD = R + "/etc/modprobe.d/onda-equipo.conf"; DUERME = R + "/var/lib/onda/duerme.json"
# Notebooks sin grafica integrada donde se sabe que Linux despierta pero la pantalla sigue negra (FA506NFR, FA506NCR: Ryzen 7 7435HS)
NO_DESPIERTA = ("FA506NFR", "FA506NCR", "FA506NCG", "FA507NFR", "FA507NUR", "FA507NVR")
def lee(r, d=""):
    try:
        with open(S + r, errors="replace") as f: return f.read().strip()
    except OSError: return d
def pci():
    v = []
    for d in glob.glob(S + "/sys/bus/pci/devices/*"):
        x = d[len(S):]; v.append((lee(x + "/vendor"), lee(x + "/device"), lee(x + "/class")))
    return v
def mira():
    p = pci(); g = [x for x in p if x[2].startswith("0x03")]
    sola = any(x[0] == "0x10de" for x in g) and not any(x[0] in ("0x1002", "0x8086") for x in g)
    m = lee("/sys/class/dmi/id/product_name"); placa = lee("/sys/class/dmi/id/board_name")
    portatil = lee("/sys/class/dmi/id/chassis_type") in ("8", "9", "10", "14", "31", "32")
    return {"modelo": m, "solaNvidia": sola, "portatil": portatil, "realtek": any(x[0] == "0x10ec" and x[1] in ("0xb852", "0xb85b", "0x8852", "0xc852", "0xb851") for x in p),
            "noDespierta": sola and portatil and any(n in (m + " " + placa).upper() for n in NO_DESPIERTA)}
def lineas(d):
    v = []
    # Sin otra grafica, la NVIDIA siempre esta dibujando la pantalla: dejarla dormirse a ratos no ahorra nada y es lo que mas rompe al despertar
    if d["solaNvidia"]: v.append("options nvidia NVreg_DynamicPowerManagement=0x00")
    return v
def escribe(r, t):
    os.makedirs(os.path.dirname(r), exist_ok=True)
    with open(r + ".n", "w") as f: f.write(t)
    os.chmod(r + ".n", 0o644); os.replace(r + ".n", r)
def pon():
    d = mira(); l = lineas(d); t = "# Lo escribe Onda segun el equipo (equipos.py). Se puede borrar.\n" + "\n".join(l) + "\n"; cambio = []
    if l and lee(MOD) != t.strip(): escribe(MOD, t); cambio.append("nvidia")
    # Dormir arranca apagado en los modelos que no despiertan. La persona puede probarlo en Ajustes, Bateria.
    if d["noDespierta"] and not os.path.exists(DUERME) and not S:
        subprocess.run(["/usr/lib/onda/duerme.py", "sabido"], timeout=60); cambio.append("dormir")
    return {**d, "cambio": cambio}
if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["mira"]: print(json.dumps(mira(), ensure_ascii=False))
    elif a == ["pon"]: print(json.dumps(pon(), ensure_ascii=False))
    else: sys.exit(__doc__)
