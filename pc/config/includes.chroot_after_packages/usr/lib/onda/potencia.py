#!/usr/bin/python3 -I
"""Silencioso, equilibrado o turbo. Todos los botones pasan por aca.

potencia.py estado | pon power-saver|balanced|performance      (JSON)

Se lo pide a power-profiles-daemon y despues mira si la placa de verdad cambio. Si el servicio no sabe hacerlo en este equipo, o dice que si y la
placa sigue igual, se escribe directo en la placa (notebook.py perfil). Si nada sirve, dice por que: antes el boton no hacia nada y no contaba nada.
"""
import json, os, re, subprocess, sys, time
MODOS = {"power-saver": ("Silencioso", ("quiet", "low-power", "cool")), "balanced": ("Equilibrado", ("balanced",)), "performance": ("Turbo", ("performance", "balanced-performance"))}
P = "/sys/firmware/acpi/platform_profile"; AMB = {**os.environ, "LC_ALL": "C.UTF-8", "PATH": "/usr/sbin:/usr/bin:/sbin:/bin"}
def corre(*o, t=25):
    try: return subprocess.run(o, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=t, env=AMB)
    except (OSError, subprocess.TimeoutExpired) as e: return subprocess.CompletedProcess(o, 1, "", str(e))
def lee(r):
    try:
        with open(r) as f: return f.read().strip()
    except OSError: return ""
def placa(): return next((k for k, (_, l) in MODOS.items() if lee(P) in l), "")
def sabe_placa(): l = lee(P + "_choices").split(); return [k for k, (_, q) in MODOS.items() if set(q) & set(l)]
def servicio(): return corre("powerprofilesctl", "get").stdout.strip()
def sabe_servicio(): return re.findall(r"^[* ]+([a-z-]+):$", corre("powerprofilesctl", "list").stdout, re.M)
def estado(): s = servicio(); hay = [k for k in MODOS if k in sabe_servicio() or k in sabe_placa()]; return {"modo": placa() or s, "modos": hay, "servicio": s}
def pon(m):
    r = corre("powerprofilesctl", "set", m); fin = time.monotonic() + 1.5
    while time.monotonic() < fin and (servicio() != m or placa() not in ("", m)): time.sleep(.15)
    if m in sabe_placa() and placa() != m: corre("pkexec", "/usr/lib/onda/notebook.py", "perfil", m)
    e = estado()
    if e["modo"] == m:
        # Con curvas propias el equipo sigue sonando igual: elegir un modo las quita
        try: d = json.loads(corre("/usr/bin/python3", "-I", "/usr/lib/onda/notebook.py", "mira").stdout); mia = any(x["mia"] for x in (d.get("curvas") or {}).values())
        except (ValueError, KeyError, AttributeError): mia = False
        if mia: corre("pkexec", "/usr/lib/onda/notebook.py", "curva", "normal")
        return e
    if m not in e["modos"]: e["error"] = f"Esta PC no tiene {MODOS[m][0].lower()}"
    else: e["error"] = "La placa no aceptó el cambio" + (": " + r.stderr.strip().splitlines()[-1][:120] if r.stderr.strip() else "")
    return e
def main(a):
    if a == ["estado"]: r = estado()
    elif len(a) == 2 and a[0] == "pon" and a[1] in MODOS: r = pon(a[1])
    else: print(__doc__); return 2
    print(json.dumps(r, ensure_ascii=False)); return "error" in r
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
