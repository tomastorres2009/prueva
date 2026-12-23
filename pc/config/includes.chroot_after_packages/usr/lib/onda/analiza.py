#!/usr/bin/python3
"""Analisis a pedido, con avance. Corre como la persona que lo pide y le pasa cada archivo abierto al motor.

Uso: analiza.py rapido | completo | RUTA...      Escribe una linea JSON por novedad.
"""
import array, concurrent.futures as cf, json, os, socket, stat, sys, time
SOCKET = "/var/run/clamav/clamd.ctl"
CASA = os.path.expanduser("~")
SALTA = {"/proc", "/sys", "/dev", "/run", "/snap", "/var/lib/onda-defensa"}
MAX = 500 << 20


def dice(**d):
    print(json.dumps(d, ensure_ascii=False), flush=True)


def lugares(modo):
    if modo == "rapido":
        l = [os.path.join(CASA, x) for x in ("Descargas", "Downloads", "Escritorio", "Documentos", ".config/autostart", ".config/systemd/user", ".local/bin", ".local/share/applications", "bin", ".bashrc", ".zshrc", ".profile")] + ["/tmp", "/var/tmp", "/dev/shm"]
        # y los programas que estan corriendo ahora
        for p in os.listdir("/proc"):
            if p.isdigit():
                try:
                    e = os.readlink(f"/proc/{p}/exe")
                    if not e.endswith(" (deleted)"):
                        l.append(e)
                except OSError:
                    pass
        return l
    return [CASA, "/usr/local", "/opt", "/tmp", "/var/tmp"]


def archivos(l):
    vistos = set()
    def uno(r):
        try:
            s = os.lstat(r)
        except OSError:
            return
        if stat.S_ISREG(s.st_mode) and s.st_size and (s.st_dev, s.st_ino) not in vistos:
            vistos.add((s.st_dev, s.st_ino)); yield r, s.st_size
    for r in l:
        if os.path.isdir(r) and not os.path.islink(r):
            for d, ds, fs in os.walk(r):
                ds[:] = [x for x in ds if os.path.join(d, x) not in SALTA]
                for f in fs:
                    yield from uno(os.path.join(d, f))
        else:
            yield from uno(r)


def mira(r):
    """Devuelve el nombre del virus, '' si esta limpio o None si no se pudo leer."""
    try:
        fd = os.open(r, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError:
        return None
    try:
        with socket.socket(socket.AF_UNIX) as s:
            s.settimeout(180); s.connect(SOCKET); s.sendall(b"zFILDES\0")
            s.sendmsg([b"\0"], [(socket.SOL_SOCKET, socket.SCM_RIGHTS, array.array("i", [fd]))])
            t = b""
            while not t.endswith(b"\0"):
                x = s.recv(4096)
                if not x:
                    break
                t += x
        t = t.rstrip(b"\0").decode(errors="replace")
        return t.split(": ", 1)[1][:-6] if t.endswith(" FOUND") else "" if t.endswith(" OK") else None
    except OSError:
        return None
    finally:
        os.close(fd)


def main():
    a = sys.argv[1:] or ["rapido"]
    for _ in range(60):  # el motor tarda unos segundos en despertar
        try:
            with socket.socket(socket.AF_UNIX) as s:
                s.settimeout(5); s.connect(SOCKET); s.sendall(b"zPING\0")
                if s.recv(16).startswith(b"PONG"):
                    break
        except OSError:
            pass
        dice(fase="motor"); time.sleep(2)
    else:
        dice(fase="error", texto="El motor todavía no está listo"); return 2
    dice(fase="contando")
    l = list(archivos(lugares(a[0]) if a[0] in ("rapido", "completo") else [os.path.abspath(x) for x in a]))
    total = len(l) or 1; ini = time.time(); hechos = malos = omitidos = 0; ult = 0
    dice(fase="mirando", hechos=0, total=len(l))
    with cf.ThreadPoolExecutor(max_workers=max(2, min(6, (os.cpu_count() or 2) // 2))) as pool:
        def tarea(x):
            return x[0], (None if x[1] > MAX else mira(x[0]))
        for r, v in pool.map(tarea, l):
            hechos += 1
            if v is None:
                omitidos += 1
            elif v:
                malos += 1; dice(fase="amenaza", ruta=r, virus=v)
            if time.time() - ult > 0.15:
                ult = time.time(); dice(fase="mirando", hechos=hechos, total=total, archivo=r.replace(CASA, "~", 1))
    dice(fase="listo", hechos=hechos, amenazas=malos, omitidos=omitidos, segundos=round(time.time() - ini))
    return 0


if __name__ == "__main__":
    sys.exit(main())
