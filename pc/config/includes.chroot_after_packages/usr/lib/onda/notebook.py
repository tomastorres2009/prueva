#!/usr/bin/python3 -I
"""Lo propio de la notebook: ventiladores, luces del teclado, bateria y graficas. Habla directo con el nucleo (asus-wmi), sin programas de por medio.

Sin permisos:  notebook.py mira | sigue
Con permisos (pkexec):  curva CUAL T:P,T:P,...(8)  |  curva normal  |  sopla  |  luz NIVEL MODO RRGGBB VELOCIDAD  |  aplica
"""
import glob, json, os, re, signal, subprocess, sys, time
S = ""; GUARDA = "/etc/onda/notebook.json"
MODOS = {"fijo": 0, "respira": 1, "colores": 2, "destello": 10}; VEL = {"lento": 0, "medio": 1, "rapido": 2}


class Mal(Exception): pass
def lee(r, d=""):
    try:
        with open(S + r) as f: return f.read().strip()
    except (OSError, UnicodeDecodeError): return d
def pon(r, v):
    with open(S + r, "w") as f: f.write(str(v))
def hay(p): return [x[len(S):] for x in sorted(glob.glob(S + p))]
def num(r):
    try: return int(lee(r))
    except ValueError: return None
def sensor(*nombres): return next((d for d in hay("/sys/class/hwmon/hwmon*") if lee(d + "/name") in nombres), "")
def guardado():
    try:
        with open(GUARDA) as f: d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError): return {}


# --- mirar
antes = [0, 0]
def uso():
    v = [int(x) for x in lee("/proc/stat").split("\n")[0].split()[1:9]]; q = v[3] + v[4]; t = sum(v); a, b = t - antes[0], q - antes[1]; antes[:] = t, q; return max(0, min(100, round(100 * (a - b) / a))) if a else 0
def grafica():
    """La NVIDIA dormida no se despierta para preguntarle: gastaria bateria."""
    for d in hay("/sys/bus/pci/devices/*"):
        if lee(d + "/vendor") == "0x10de" and lee(d + "/class").startswith("0x03"):
            if lee(d + "/power/runtime_status") == "suspended": return {"nombre": "GeForce", "duerme": True}
            try: r = subprocess.run(["nvidia-smi", "--query-gpu=name,temperature.gpu,utilization.gpu", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=5).stdout.strip().split("\n")[0].split(", ")
            except (OSError, subprocess.TimeoutExpired): r = []
            return {"nombre": re.sub(r"NVIDIA |GeForce | Laptop GPU", "", r[0]), "temp": int(r[1]), "uso": int(r[2])} if len(r) == 3 and r[1].isdigit() and r[2].isdigit() else {"nombre": "GeForce"}
    a = sensor("amdgpu"); u = hay("/sys/class/drm/card*/device/gpu_busy_percent")
    return {"nombre": "Radeon", "temp": (num(a + "/temp1_input") or 0) // 1000, "uso": num(u[0]) or 0} if a and u else None
def ventiladores():
    v = []; a = sensor("asus")
    for d in [a] if a else hay("/sys/class/hwmon/hwmon*"):
        for f in hay(d + "/fan[0-9]*_input"):
            r = num(f); n = lee(f.replace("_input", "_label")).lower()
            if r is not None: v.append({"cual": "gpu" if "gpu" in n else "medio" if "mid" in n else "cpu" if "cpu" in n or not v else "gpu", "rpm": r})
    return v[:3]
def curvas():
    d = sensor("asus_custom_fan_curve"); r = {}
    if not d: return None
    for n, q in ((1, "cpu"), (2, "gpu")):
        p = [[num(f"{d}/pwm{n}_auto_point{i}_temp"), num(f"{d}/pwm{n}_auto_point{i}_pwm")] for i in range(1, 9)]
        if all(None not in x for x in p): r[q] = {"puntos": [[t, round(100 * w / 255)] for t, w in p], "mia": lee(f"{d}/pwm{n}_enable") == "1"}
    return r or None
def luces():
    d = "/sys/class/leds/asus::kbd_backlight"; d = d if hay(d) else next(iter(hay("/sys/class/leds/*kbd_backlight")), "")
    if not d: return None
    g = guardado().get("luz") or {}; return {"nivel": num(d + "/brightness") or 0, "max": num(d + "/max_brightness") or 3, "color": bool(hay(d + "/kbd_rgb_mode") or hay(d + "/multi_intensity")), "modos": bool(hay(d + "/kbd_rgb_mode")), "tono": g.get("tono", "e2503a"), "modo": g.get("modo", "fijo"), "vel": g.get("vel", "medio")}
def bateria():
    d = next((x for x in hay("/sys/class/power_supply/*") if lee(x + "/type") == "Battery" and lee(x + "/scope") != "Device"), "")
    if not d: return None
    f, n = num(d + "/energy_full") or (num(d + "/charge_full") or 0) * (num(d + "/voltage_min_designed") or 0) // 10**6, num(d + "/energy_full_design") or (num(d + "/charge_full_design") or 0) * (num(d + "/voltage_min_designed") or 0) // 10**6
    return {"carga": num(d + "/capacity") or 0, "limite": num(d + "/charge_control_end_threshold"), "wh": round(n / 1e6) if n else 0, "salud": round(100 * f / n) if n else None, "enchufada": lee(d + "/status") != "Discharging"}
def mira():
    c = sensor("k10temp", "zenpower", "coretemp"); m = lee("/sys/class/dmi/id/product_name"); v = lee("/sys/class/dmi/id/sys_vendor"); p = re.search(r"model name\s*: (.*)", lee("/proc/cpuinfo")); n = re.sub(r"\((R|TM)\)|AMD |Intel | with Radeon.*| \d+-Core.*| CPU.*|@.*", "", p[1]).strip() if p else "Procesador"; t = num(c + "/temp1_input") if c else None
    marca = "ASUS" if "ASUS" in v.upper() else v.split()[0] if v else ""; m = re.sub(r"_.*$", "", m)
    return {"modelo": (m if m.upper().startswith(marca.upper()) else f"{marca} {m}").strip(), "asus": marca == "ASUS", "notebook": lee("/sys/class/dmi/id/chassis_type") in ("8", "9", "10", "14", "31", "32") or bateria() is not None, "cpu": {"nombre": n, "temp": t // 1000 if t else None, "uso": uso()}, "gpu": grafica(), "fans": ventiladores(), "curvas": curvas(), "luz": luces(), "bat": bateria()}


# --- cambiar (con permisos)
def curva(cual, t):
    d = sensor("asus_custom_fan_curve")
    if not d: raise Mal("Esta PC no deja cambiar los ventiladores")
    if cual == "normal":
        for n in (1, 2):
            if hay(f"{d}/pwm{n}_enable"): pon(f"{d}/pwm{n}_enable", 2)
        return
    n = {"cpu": 1, "gpu": 2}.get(cual); p = [tuple(map(int, x.split(":"))) for x in t.split(",")] if re.fullmatch(r"\d{1,3}:\d{1,3}(,\d{1,3}:\d{1,3}){7}", t) else []
    if not n or len(p) != 8: raise Mal("No entiendo esa curva")
    # Nunca hacia abajo, y nunca floja con la PC caliente: pase lo que pase arriba, desde 80 grados hay aire de sobra.
    s = []; ta = pa = 0
    for a, b in p:
        a, b = max(ta, min(105, max(20, a))), max(pa, min(100, b)); b = max(b, 100 if a >= 92 else 60 if a >= 80 else 35 if a >= 70 else 0); s.append((a, b)); ta, pa = a, b
    if s[-1][1] < 80: s[-1] = (max(s[-1][0], 90), 100)
    for i, (a, b) in enumerate(s, 1): pon(f"{d}/pwm{n}_auto_point{i}_temp", a); pon(f"{d}/pwm{n}_auto_point{i}_pwm", round(b * 255 / 100))
    pon(f"{d}/pwm{n}_enable", 1); return ",".join(f"{a}:{b}" for a, b in s)
def sopla():
    d = sensor("asus")
    f = [x for x in hay(d + "/pwm[0-9]_enable")] if d else []
    if not f: raise Mal("Esta PC no deja soplar a pedido")
    def basta(*_): raise SystemExit
    signal.signal(signal.SIGTERM, basta); signal.signal(signal.SIGHUP, basta)
    try:
        for x in f: pon(x, 0)
        time.sleep(10)
    finally:
        for x in f: pon(x, 2)
        aplica_curvas()
def luz(nivel, modo, tono, vel, guarda=True):
    d = next(iter(hay("/sys/class/leds/asus::kbd_backlight")), "") or next(iter(hay("/sys/class/leds/*kbd_backlight")), ""); mx = num(d + "/max_brightness") if d else None
    if mx is None: raise Mal("Este teclado no tiene luces")
    if not re.fullmatch(r"\d", str(nivel)) or modo not in MODOS or not re.fullmatch(r"[0-9a-f]{6}", tono) or vel not in VEL: raise Mal("No entiendo ese color")
    r, g, b = (int(tono[i:i + 2], 16) for i in (0, 2, 4))
    if hay(d + "/kbd_rgb_mode"): pon(d + "/kbd_rgb_mode", f"0 {MODOS[modo]} {r} {g} {b} {VEL[vel]}")
    elif hay(d + "/multi_intensity"): pon(d + "/multi_intensity", f"{r} {g} {b}")
    pon(d + "/brightness", min(int(nivel), mx))
def anota(**k):
    d = {**guardado(), **k}; os.makedirs(os.path.dirname(GUARDA), exist_ok=True)
    with open(GUARDA + ".n", "w") as f: json.dump(d, f)
    os.replace(GUARDA + ".n", GUARDA)
def aplica_curvas():
    for q, t in (guardado().get("curvas") or {}).items(): curva(q, t)
def aplica():
    """Al encender y al despertar: el equipo olvida las curvas y los colores."""
    g = guardado()
    for f in (aplica_curvas, lambda: luz(g["luz"]["nivel"], g["luz"]["modo"], g["luz"]["tono"], g["luz"]["vel"]) if g.get("luz") else None):
        try: f()
        except (Mal, OSError, KeyError): pass


def main(a):
    global S, GUARDA
    # Para probar sin el equipo: una carpeta que hace de /sys. Con permisos de verdad no se acepta.
    if a[:1] == ["--sys"] and os.geteuid(): S = a[1]; GUARDA = S + GUARDA; os.makedirs(os.path.dirname(GUARDA), exist_ok=True); a = a[2:]
    try:
        if a == ["mira"]: uso(); time.sleep(0.3); print(json.dumps(mira(), ensure_ascii=False))
        elif a == ["sigue"]:
            uso()
            while True: time.sleep(1.5); print(json.dumps(mira(), ensure_ascii=False), flush=True)
        elif len(a) == 3 and a[0] == "curva": t = curva(a[1], a[2]); anota(curvas={**(guardado().get("curvas") or {}), a[1]: t})
        elif a == ["curva", "normal"]: curva("normal", ""); anota(curvas={})
        elif a == ["sopla"]: sopla()
        elif len(a) == 5 and a[0] == "luz": luz(*a[1:]); anota(luz=dict(zip(("nivel", "modo", "tono", "vel"), a[1:])))
        elif a == ["aplica"]: aplica()
        else: print(__doc__); return 2
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); return 1
    except PermissionError: print(json.dumps({"error": "Hace falta permiso"})); return 1
    except OSError: print(json.dumps({"error": "La notebook no aceptó ese cambio"})); return 1
    except BrokenPipeError: return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
