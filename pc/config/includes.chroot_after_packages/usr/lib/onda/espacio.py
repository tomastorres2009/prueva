#!/usr/bin/python3
"""En que se va el disco, por partes y contado para Ajustes. Cada renglon es un JSON; el ultimo dice listo."""
import json, os, stat, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
CASA = os.path.expanduser("~")
VISTOS = set()


def carpeta(n, d):
    r = subprocess.run(["xdg-user-dir", n], capture_output=True, text=True).stdout.strip()
    return r if r and r != CASA else f"{CASA}/{d}"
def pesa(*rutas):
    """Suma sin salir del disco ni contar dos veces los enlaces duros. Lo que no se puede leer se salta."""
    t = 0; cola = [r for r in rutas if os.path.isdir(r) and not os.path.islink(r)]
    while cola:
        try: l = list(os.scandir(cola.pop()))
        except OSError: continue
        for e in l:
            try: s = e.stat(follow_symlinks=False)
            except OSError: continue
            if stat.S_ISDIR(s.st_mode) and s.st_dev not in DISCOS and os.path.ismount(e.path) or (s.st_nlink > 1 and not stat.S_ISDIR(s.st_mode) and (s.st_ino, s.st_dev) in VISTOS): continue
            if s.st_nlink > 1 and not stat.S_ISDIR(s.st_mode): VISTOS.add((s.st_ino, s.st_dev))
            t += s.st_blocks * 512
            if stat.S_ISDIR(s.st_mode): cola.append(e.path)
    return t


DISCOS = {os.stat("/").st_dev, os.stat(CASA).st_dev}
v = os.statvfs("/"); total, libre = v.f_blocks * v.f_frsize, v.f_bavail * v.f_frsize
def dice(**d): print(json.dumps(d, ensure_ascii=False), flush=True)
dice(total=total, libre=libre)
suma = 0
JUEGOS = [f"{CASA}/.local/share/Steam/steamapps", f"{CASA}/.steam/debian-installation/steamapps", f"{CASA}/Games", f"{CASA}/.var/app/com.heroicgameslauncher.hgl"]
for i, rutas in (("juegos", JUEGOS), ("apps", ["/var/lib/flatpak", f"{CASA}/.local/share/flatpak", "/opt"]), ("fotos", [carpeta("PICTURES", "Imágenes")]), ("videos", [carpeta("VIDEOS", "Vídeos")]),
                 ("musica", [carpeta("MUSIC", "Música")]), ("documentos", [carpeta("DOCUMENTS", "Documentos")]), ("descargas", [carpeta("DOWNLOAD", "Descargas")]), ("papelera", [f"{CASA}/.local/share/Trash"])):
    p = pesa(*dict.fromkeys(map(os.path.realpath, rutas))); suma += p; dice(parte=i, pesa=p)
dice(parte="sistema", pesa=max(0, total - v.f_bfree * v.f_frsize - suma), listo=True)
