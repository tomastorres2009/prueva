#!/usr/bin/python3 -I
"""Imprimir desde las apps de Onda.

  imprime.py lista                                       {"l": [{"id", "dice", "doble"}], "de": la de siempre}
  imprime.py manda RUTA IMPRESORA COPIAS PAGINAS DOBLE GRIS      PAGINAS: «1-3,5», o «-» para todas
"""
import json, os, re, subprocess, sys
class Mal(Exception): pass
def corre(*o, t=20):
    try: p = subprocess.run(o, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=t, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8", "HOME": os.path.expanduser("~")})
    except (OSError, subprocess.TimeoutExpired): return 1, ""
    return p.returncode, p.stdout
def opciones(i):
    """Lo que esa impresora sabe hacer: {opcion: [valores]}"""
    return {m[1]: m[2].replace("*", "").split() for m in re.finditer(r"(?m)^([\w-]+)/[^:\n]*: (.*)$", corre("lpoptions", "-p", i, "-l")[1])}
def lista():
    d = corre("lpstat", "-d")[1]; m = re.search(r": (\S+)$", d.strip()); l = []
    for i in corre("lpstat", "-e")[1].split("\n"):
        if not re.fullmatch(r"[^\s/#-][^\s/#]*", i): continue
        x = re.search(r"(?m)^\s*Description: (.+)$", corre("lpstat", "-l", "-p", i)[1]); l.append({"id": i, "dice": x[1].strip() if x else i.replace("_", " "), "doble": any("uplex" in k for k in opciones(i))})
    return {"l": l, "de": m[1] if m and any(x["id"] == m[1] for x in l) else ""}
def manda(r, i, n, pag, doble, gris):
    if not os.path.isfile(r): raise Mal("Ese archivo ya no está")
    if not re.fullmatch(r"[^\s/#-][^\s/#]*", i) or not n.isdigit() or not 1 <= int(n) <= 99: raise Mal("Revisa las copias")
    o = ["lp", "-d", i, "-n", n, "-t", os.path.basename(r)[:80], "-o", "fit-to-page", "-o", "sides=" + ("two-sided-long-edge" if doble == "si" else "one-sided")]
    if pag != "-":
        if not re.fullmatch(r"\d+(-\d+)?(,\d+(-\d+)?)*", pag): raise Mal("Las páginas van así: 1-3, 5")
        o += ["-P", pag]
    if gris == "si":
        o += ["-o", "print-color-mode=monochrome"]
        k = opciones(i).get("ColorModel", []); g = next((x for x in ("Gray", "Grayscale", "KGray", "Black") if x in k), "")
        if g: o += ["-o", f"ColorModel={g}"]
    if corre(*o, "--", r, t=60)[0]: raise Mal("La impresora no lo recibió. Mira que esté encendida")
    return {"si": True}
if __name__ == "__main__":
    a = sys.argv[1:]
    try: print(json.dumps(lista() if a == ["lista"] else manda(*a[1:]) if len(a) == 7 and a[0] == "manda" else {"error": "Eso no"}, ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
