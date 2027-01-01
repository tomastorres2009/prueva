#!/usr/bin/python3 -I
"""Drive, OneDrive y Dropbox como carpetas (rclone). nube.py estado | conecta drive|onedrive|dropbox | abre NOMBRE | cierra NOMBRE | olvida NOMBRE | todas
La entrada se hace en la pagina del proveedor; aca solo queda el permiso, que se puede quitar desde esa cuenta."""
import configparser, json, os, re, subprocess, sys, time
C = os.path.expanduser("~"); B = C + "/Nube"; F = C + "/.config/rclone/rclone.conf"; N = {"drive": "Google Drive", "onedrive": "OneDrive", "dropbox": "Dropbox"}
class Mal(Exception): pass
def lee():
    c = configparser.ConfigParser(interpolation=None); c.read(F); return [{"id": s, "nombre": N[c[s]["type"]], "tipo": c[s]["type"], "carpeta": f"{B}/{N[c[s]['type']]}{s.removeprefix('onda-' + c[s]['type'])}", "listo": bool(c[s].get("token"))} for s in c.sections() if s.startswith("onda-") and c[s].get("type") in N]
def estado(): return {"puede": os.path.exists("/usr/bin/rclone"), "l": [{**x, "abierta": os.path.ismount(x["carpeta"])} for x in lee() if x["listo"]]}      # sin terminar de entrar todavia no es tuya
def abre(i):
    x = next((x for x in lee() if x["id"] == i), None)
    if not x: raise Mal("Esa nube ya no está conectada")
    if os.path.ismount(x["carpeta"]): return estado()
    os.makedirs(x["carpeta"], exist_ok=True)
    subprocess.run(["systemd-run", "--user", "--collect", "--quiet", f"--unit={i}", "-p", "Restart=on-failure", "-p", "RestartSec=20", "rclone", "mount", f"{i}:", x["carpeta"], "--vfs-cache-mode", "full", "--vfs-cache-max-size", "3G", "--vfs-cache-max-age", "168h", "--dir-cache-time", "10m", "--drive-skip-gdocs=false", "--drive-export-formats", "link.html"], capture_output=True, timeout=10)
    for _ in range(60):
        if os.path.ismount(x["carpeta"]): return estado()
        time.sleep(.25)
    raise Mal("No pude abrirla. Revisa el internet")
def cierra(i):
    x = next((x for x in lee() if x["id"] == i), None)
    if x: subprocess.run(["systemctl", "--user", "stop", i], capture_output=True, timeout=30); subprocess.run(["fusermount3", "-u", x["carpeta"]], capture_output=True, timeout=10)
    return estado()
def conecta(t):
    ya = {x["id"] for x in lee()}; i = next(f"onda-{t}{'' if k == 1 else f'-{k}'}" for k in range(1, 9) if f"onda-{t}{'' if k == 1 else f'-{k}'}" not in ya)
    extra = {"drive": ["scope", "drive"], "onedrive": ["drive_type", "personal"], "dropbox": []}[t]
    try: r = subprocess.run(["rclone", "config", "create", i, t, *extra, "config_is_local", "true"], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired: r = None
    if not r or r.returncode or not next((x for x in lee() if x["id"] == i), {}).get("listo"): subprocess.run(["rclone", "config", "delete", i], capture_output=True, timeout=20); raise Mal(f"No se terminó de entrar a {N[t]}")
    os.chmod(F, 0o600); return abre(i)
def main(a):
    if a == ["estado"]: return estado()
    if len(a) == 2 and a[0] == "conecta" and a[1] in N: return conecta(a[1])
    if len(a) == 2 and re.fullmatch(r"onda-[a-z0-9-]+", a[1]):
        if a[0] == "abre": return abre(a[1])
        if a[0] == "cierra": return cierra(a[1])
        if a[0] == "olvida": cierra(a[1]); subprocess.run(["rclone", "config", "delete", a[1]], capture_output=True, timeout=20); return estado()
    if a == ["todas"]:
        for x in lee():
            try: abre(x["id"])
            except Mal: pass
        return estado()
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
