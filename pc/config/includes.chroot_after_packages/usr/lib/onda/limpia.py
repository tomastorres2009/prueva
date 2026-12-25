#!/usr/bin/python3 -I
"""Limpieza sin riesgo: solo lo que se vuelve a crear solo, y la papelera de hace mas de un mes.

limpia.py mira | ahora | cada si/no | mes        (mes: lo llama el reloj, y avisa cuanto libero)
"""
import json, os, shutil, subprocess, sys, time
C = os.path.expanduser("~"); V = 30 * 86400; F = C + "/.config/onda/limpieza"
# Carpetas que cada programa rehace al usarlas. Nada de sesiones, claves ni documentos.
CACHES = (("Miniaturas viejas", ".cache/thumbnails", V), ("Cosas de internet", ".cache/google-chrome/Default/Cache", 0), ("Cosas de internet", ".cache/google-chrome/Default/Code Cache", 0), ("Cosas de internet", ".cache/mozilla", 7 * 86400), ("Paquetes de programar", ".cache/pip", 0), ("Paquetes de programar", ".npm/_cacache", 0), ("Paquetes de programar", ".cache/yarn", 0), ("Gráficos de juegos", ".cache/mesa_shader_cache_db", 3 * V))
def viejos(d, edad):
    h = time.time()
    for b, ds, fs in os.walk(d):
        if os.path.islink(b): ds[:] = []; continue
        for f in fs:
            r = os.path.join(b, f)
            try: s = os.lstat(r)
            except OSError: continue
            if h - max(s.st_mtime, s.st_atime) >= edad: yield r, s.st_blocks * 512
def papelera():
    t = C + "/.local/share/Trash"
    try: l = os.listdir(t + "/files")
    except OSError: return
    for n in l:
        try:
            i = f"{t}/info/{n}.trashinfo"
            if time.time() - os.stat(i).st_mtime < V: continue
        except OSError: continue
        yield f"{t}/files/{n}", i
def pesa(r):
    if not os.path.isdir(r) or os.path.islink(r):
        try: return os.lstat(r).st_blocks * 512
        except OSError: return 0
    return sum(p for _, p in viejos(r, -1e12))
def haz(borra):
    s = {}
    abierto = subprocess.run(["pgrep", "-x", "-u", str(os.getuid()), "chrome|firefox-esr|firefox"], capture_output=True).returncode == 0
    for n, d, e in CACHES:
        if n == "Cosas de internet" and borra and abierto: continue       # con el navegador abierto no se le quita nada de las manos
        for r, p in viejos(f"{C}/{d}", e):
            if borra:
                try: os.unlink(r)
                except OSError: continue
            s[n] = s.get(n, 0) + p
    for r, i in list(papelera()):
        s["Papelera de hace un mes"] = s.get("Papelera de hace un mes", 0) + pesa(r)
        if borra:
            shutil.rmtree(r, True) if os.path.isdir(r) and not os.path.islink(r) else os.unlink(r)
            if not os.path.lexists(r): os.unlink(i)
    if borra: subprocess.run(["flatpak", "uninstall", "--user", "--unused", "-y", "--noninteractive"], capture_output=True, timeout=300) if shutil.which("flatpak") else None
    return {"l": [{"dice": k, "pesa": v} for k, v in sorted(s.items(), key=lambda x: -x[1]) if v > 1e6], "total": sum(s.values())}
def cada(): return not os.path.exists(F) or open(F).read().strip() != "no"
def main(a):
    if a == ["mira"]: return {**haz(False), "cada": cada()}
    if a == ["ahora"]: return {**haz(True), "hecho": True, "cada": cada()}
    if len(a) == 2 and a[0] == "cada" and a[1] in ("si", "no"):
        os.makedirs(os.path.dirname(F), exist_ok=True)
        with open(F, "w") as f: f.write(a[1])
        return {"cada": a[1] == "si"}
    if a == ["mes"]:
        if not cada(): return {}
        r = haz(True)
        if r["total"] > 200e6: subprocess.run(["notify-send", "-a", "Onda", "-i", "onda-ajustes", "Limpieza del mes", f"Liberé {r['total'] / 1e9:.1f} GB de cosas que ya no servían".replace(".", ",")], timeout=10)
        return r
    print(__doc__); sys.exit(2)
if __name__ == "__main__": print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
