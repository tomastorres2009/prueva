#!/usr/bin/python3 -I
"""Puntos para volver atras: una foto del sistema (nunca de tus archivos) con Timeshift.

  puntos.py solo        lo llama el sistema cada dia: hace uno si cambio algo o si paso una semana
  puntos.py crea [NOTA] | lista | vuelve NOMBRE | borra NOMBRE
"""
import datetime, json, os, re, shutil, subprocess, sys
CONF, NOTA, GUARDA = "/etc/timeshift/timeshift.json", "Onda", 3


class Mal(Exception): pass
def corre(*o, espera=3600):
    try: return subprocess.run(o, capture_output=True, text=True, timeout=espera, env={"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LC_ALL": "C.UTF-8"})
    except (OSError, subprocess.TimeoutExpired) as e: raise Mal(f"No se pudo: {e}") from None


def prepara():
    if os.path.exists("/run/live"): raise Mal("Desde la USB no se guardan puntos: todo se borra al apagar")
    f = corre("findmnt", "-no", "UUID,FSTYPE", "/").stdout.split()
    if len(f) != 2 or f[1] not in ("ext4", "btrfs", "xfs"): raise Mal("Este disco no permite guardar puntos")
    d = shutil.disk_usage("/"); hay = lista(False)
    # El primero ocupa casi lo mismo que el sistema; los demas, solo lo que cambio.
    if d.free < (12e9 if hay else 30e9) or d.free < d.total * 0.12: raise Mal("Falta espacio en el disco para guardar un punto")
    try:
        with open(CONF) as a: c = json.load(a)
    except (OSError, ValueError):
        with open("/etc/timeshift/default.json") as a: c = json.load(a)
    # Siempre por copia de archivos: el modo de btrfs exige unas subcarpetas que el instalador no siempre hace.
    n = {**c, "backup_device_uuid": f[0], "do_first_run": "false", "btrfs_mode": "false", "exclude": sorted({*c.get("exclude", []), "/.onda-antes/***"})}
    if n != c:
        with open(CONF + ".n", "w") as a: json.dump(n, a, indent=2)
        os.replace(CONF + ".n", CONF)


def lista(falla=True):
    if not os.path.exists(CONF): return []
    r = corre("timeshift", "--list", "--scripted", espera=120)
    # Sin puntos todavia, timeshift tambien sale con error.
    if r.returncode and falla and "No snapshots found" not in r.stdout: raise Mal("No pude leer los puntos")
    v = []
    for l in r.stdout.splitlines():
        m = re.match(r"\s*\d+\s+>\s+(\d{4}-\d\d-\d\d_\d\d-\d\d-\d\d)\s+(\S+)\s*(.*)", l)
        if m: v.append({"nombre": m[1], "nota": m[3].strip(), "propio": m[3].strip().startswith(NOTA)})
    return v


def crea(nota):
    prepara(); r = corre("timeshift", "--create", "--comments", f"{NOTA}: {nota}", "--scripted")   # sin --tags: esta version rechaza hasta su propio valor por defecto
    if r.returncode:
        # El detalle va al registro; a la persona le llega la frase corta.
        print("timeshift:", (r.stdout + r.stderr)[-1500:], file=sys.stderr); raise Mal("No se pudo guardar el punto")
    # Solo se retiran los que hizo Onda sola; los que pidio la persona se quedan.
    viejos = [x for x in lista() if x["nota"].startswith(f"{NOTA}: solo")][:-GUARDA]
    for x in viejos: corre("timeshift", "--delete", "--snapshot", x["nombre"], "--scripted")
    return {"bien": True}


def solo():
    v = [x for x in lista(False) if x["propio"]]; ult = datetime.datetime.strptime(v[-1]["nombre"], "%Y-%m-%d_%H-%M-%S") if v else None
    try: cambio = datetime.datetime.fromtimestamp(os.path.getmtime("/var/lib/dpkg/status"))
    except OSError: cambio = None
    if ult and (datetime.datetime.now() - ult).days < 7 and not (cambio and cambio > ult and (datetime.datetime.now() - ult).days >= 1): return {"bien": True, "nada": True}
    # Un sistema que arranco en modo seguro no es un buen lugar al que volver.
    with open("/proc/cmdline") as f:
        if "onda.seguro=" in f.read(): return {"bien": True, "nada": True}
    return crea("solo")


def vuelve(nombre):
    """Deja el sistema como estaba en ese punto. Tus archivos y tus ajustes no se tocan.

    Se hace aca y no con «timeshift --restore»: sin pantalla sale diciendo que todo fue bien sin haber copiado nada."""
    d = f"/timeshift/snapshots/{nombre}"; o = f"{d}/localhost"
    if not all(os.path.isdir(f"{o}/{x}") for x in ("etc", "usr/bin", "var/lib/dpkg")) or not os.path.exists(f"{o}/usr/lib/systemd/systemd") or not os.path.exists(f"{d}/info.json"): raise Mal("Ese punto está incompleto. No toqué nada")
    if not os.path.ismount("/boot/efi") and os.path.isdir("/sys/firmware/efi"): raise Mal("La partición de arranque no está montada. No toqué nada")
    # Lo que nunca se cambia: tus carpetas, lo que el sistema arma al encender, los discos, los propios puntos y como se montan los discos de hoy.
    fuera = ["/home/*", "/root/*", "/dev/*", "/proc/*", "/sys/*", "/run/*", "/tmp/*", "/var/tmp/*", "/mnt/*", "/media/*", "/timeshift", "/timeshift/*", "/lost+found", "/swapfile", "/etc/fstab", "/etc/crypttab", "/etc/timeshift/*",
             "/etc/passwd*", "/etc/shadow*", "/etc/group*", "/etc/gshadow*", "/etc/subuid*", "/etc/subgid*", "/etc/hostname", "/etc/hosts", "/etc/NetworkManager/system-connections/*", "/var/lib/bluetooth/*", "/var/log/*", "/var/lib/docker/*", "/var/lib/flatpak/*"]
    with open(f"{d}/exclude.list") as f: fuera += [x.strip() for x in f if x.strip() and not x.startswith("+")]
    # -c no: basta fecha y tamaño. Sin -X: timeshift no guarda esos permisos especiales y copiarlos vacios los borraria de lo que no cambio.
    orden = ["rsync", "-a", "--delete-delay", "--force", "--sparse", *(f"--exclude={x}" for x in dict.fromkeys(fuera))]
    r = corre(*orden, f"{o}/", "/", espera=7200)
    if r.returncode not in (0, 24): print("rsync:", (r.stdout + r.stderr)[-1500:], file=sys.stderr); raise Mal("No se pudo terminar de volver. Reinicia y prueba otra vez")
    # Se comprueba de verdad: una segunda pasada no debe encontrar nada que cambiar en los programas.
    f = corre(*orden, "-n", "--itemize-changes", f"{o}/usr/", "/usr/", espera=3600)
    if f.returncode or [x for x in f.stdout.splitlines() if x[:2] in (">f", "*d")]: raise Mal("Algo no quedó igual al punto. Reinicia y prueba otra vez")
    # Timeshift no guarda las capacidades; esta es la que deja a KWin dibujar sin tirones (la pone el paquete al instalarse).
    try: corre("setcap", "cap_sys_nice+ep", "/usr/bin/kwin_wayland", espera=20)
    except Mal: pass
    os.sync(); return {"bien": True, "reinicia": True}


def main(a):
    if os.geteuid(): raise Mal("Hace falta la clave de administrador")
    if a == ["solo"]: return solo()
    if a and a[0] == "crea": return crea(re.sub(r"[^\w .,áéíóúñÁÉÍÓÚÑ-]", "", " ".join(a[1:]))[:60] or "a mano")
    if a == ["lista"]: return lista()
    if len(a) == 2 and a[0] in ("vuelve", "borra"):
        if a[1] not in [x["nombre"] for x in lista()]: raise Mal("Ese punto no existe")
        if a[0] == "vuelve": return vuelve(a[1])
        r = corre("timeshift", "--delete", "--snapshot", a[1], "--scripted")
        if r.returncode: raise Mal("No se pudo")
        return {"bien": True}
    raise Mal("No entiendo ese pedido")


if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
