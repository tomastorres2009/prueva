#!/usr/bin/python3 -I
"""Notas: archivos de texto normales en Documentos/Notas, para que sigan siendo tuyas sin esta app.

notas.py lista | lee ID | nueva | borra ID | agrega TEXTO         (guardar: el texto entra por la entrada: guarda ID)
"""
import json, os, re, subprocess, sys, time
sys.dont_write_bytecode = True
class Mal(Exception): pass
try: DOC = subprocess.run(["xdg-user-dir", "DOCUMENTS"], capture_output=True, text=True, timeout=5).stdout.strip()
except (OSError, subprocess.TimeoutExpired): DOC = ""
D = os.path.join(DOC or os.path.expanduser("~"), "Notas"); os.makedirs(D, exist_ok=True)
VIEJA = os.path.join(DOC or os.path.expanduser("~"), "Notas de Esparki.txt")
if os.path.exists(VIEJA) and not os.path.exists(f"{D}/Notas de Esparki.txt"): os.rename(VIEJA, f"{D}/Notas de Esparki.txt")
def ruta(n):
    if not n.endswith(".txt") or "/" in n or n.startswith("."): raise Mal("Esa nota no existe")
    return f"{D}/{n}"
def lee(n):
    try:
        with open(ruta(n), encoding="utf-8", errors="replace") as f: return f.read(2_000_000)
    except OSError: raise Mal("Esa nota ya no está") from None
def ficha(n):
    t = lee(n); l = [x.strip() for x in t.split("\n") if x.strip()]
    return {"id": n, "titulo": l[0][:80] if l else "Nota nueva", "resto": " ".join(l[1:])[:140], "en": os.path.getmtime(ruta(n)), "todo": t[:20000]}
def lista():
    v = [ficha(n) for n in os.listdir(D) if n.endswith(".txt") and not n.startswith(".")]; return {"l": sorted(v, key=lambda x: -x["en"]), "carpeta": D}
def nueva(t=""):
    b = time.strftime("Nota %Y-%m-%d %H.%M.%S"); n, k = b + ".txt", 1
    while os.path.exists(ruta(n)): k += 1; n = f"{b} {k}.txt"
    guarda(n, t); return {"id": n}
def guarda(n, t):
    f = ruta(n)
    with open(f + ".parte", "w", encoding="utf-8") as x: x.write(t); x.flush(); os.fsync(x.fileno())
    os.replace(f + ".parte", f); return {"si": True}
def borra(n):
    f = ruta(n)
    if not os.path.exists(f): raise Mal("Esa nota ya no está")
    if subprocess.run(["gio", "trash", f], stderr=subprocess.DEVNULL).returncode: raise Mal("No pude mandarla a la papelera")
    return {"si": True}
def main(a):
    if a == ["lista"]: return lista()
    if a == ["nueva"]: return nueva()
    if len(a) == 2 and a[0] == "agrega":
        f = f"{D}/Notas de Esparki.txt"; nuevo = not os.path.exists(f)
        with open(f, "a", encoding="utf-8") as f: f.write("Notas de Esparki\n\n" * nuevo + f"{time.strftime('%d/%m/%Y %H:%M')}  {a[1]}\n")
        return {"si": True}
    if len(a) == 2 and a[0] == "lee": return {"t": lee(a[1])}
    if len(a) == 2 and a[0] == "borra": return borra(a[1])
    if len(a) == 2 and a[0] == "guarda": return guarda(a[1], sys.stdin.read())
    print(__doc__); sys.exit(2)
try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
