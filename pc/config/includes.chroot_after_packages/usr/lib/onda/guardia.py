#!/usr/bin/python3
"""Guardia de Onda: el servicio que mantiene despierto el antivirus.

- Baja las firmas la primera vez y prende el motor (clamd) cuando estan listas.
- Vigila en vivo las carpetas por donde entran cosas (clamonacc, con bloqueo).
- Con menos de 11 GB de memoria el motor duerme (ocupa 1 GB): despierta solo cuando llega un archivo o alguien analiza, y se vuelve a dormir.
- Revisa cada USB al conectarla.
- Aparta lo infectado en una cuarentena que solo root puede leer y avisa a la isla.

Corre como root; todo lo que llega por D-Bus se trata como desconfiable.
"""
import glob, grp, json, os, pwd, re, secrets, shutil, signal, stat, subprocess, sys, threading, time
import dbus, dbus.service
from dbus.mainloop.glib import DBusGMainLoop, threads_init
from gi.repository import Gio, GLib

NOMBRE, RUTA = "org.onda.Defensa", "/org/onda/Defensa"
BASE = "/var/lib/onda-defensa"
CUARENTENA = f"{BASE}/cuarentena"
INDICE = f"{BASE}/indice.json"
HISTORIAL = f"{BASE}/historial.jsonl"
OPCIONES = "/etc/onda/defensa.json"
CONF = "/run/onda-defensa/vigilancia.conf"
FIRMAS = "/var/lib/clamav"
SOCKET = "/var/run/clamav/clamd.ctl"
ENTRADAS = ["Descargas", "Downloads", "Escritorio", "Desktop", "Documentos", ".config/autostart", ".local/share/applications", ".local/bin", "bin"]
TOPE = 2 << 30  # lo mas grande que se guarda en cuarentena


def memoria_gb():
    with open("/proc/meminfo") as f:
        return int(f.readline().split()[1]) / 1048576


def lee_json(ruta, defecto):
    try:
        with open(ruta) as f:
            return json.load(f)
    except (OSError, ValueError):
        return defecto


def escribe_json(ruta, dato, modo=0o644):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    tmp = f"{ruta}.{secrets.token_hex(4)}"
    with open(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, modo), "w") as f:
        json.dump(dato, f, ensure_ascii=False)
        f.flush(); os.fsync(f.fileno())
    os.replace(tmp, ruta)


def firmas():
    """Fecha de la firma mas nueva, o 0 si todavia no hay."""
    t = 0
    for n in ("daily.cvd", "daily.cld", "main.cvd", "main.cld", "onda.hdb"):
        try:
            t = max(t, os.stat(f"{FIRMAS}/{n}").st_mtime)
        except OSError:
            pass
    return int(t)


def acceso(m):
    """Traduce una linea del registro de accesos, o nada si no dice quien entro."""
    if x := re.search(r"pam_unix\((sddm|kde|kscreenlocker\S*|login|sshd|sudo|su|su-l|polkit-1):auth\): authentication failure;.*?\buser=([\w.-]+)", m): return {"tipo": "fallo", "por": x[1], "quien": x[2], "nota": (y := re.search(r"rhost=(\S+)", m)) and y[1] or ""}
    if x := re.search(r"pam_unix\((sddm|login|sshd|su|su-l):session\): session opened for user ([\w.-]+)", m): return {"tipo": "entro", "por": x[1], "quien": x[2], "nota": ""}
    if x := re.match(r"\s*([\w.-]+) : .*COMMAND=(.{1,160})", m):
        if "incorrect password" in m or "NOT in sudoers" in m: return None   # ya salio como fallo
        return {"tipo": "orden", "por": "sudo", "quien": x[1], "nota": x[2]}
    if x := re.match(r"Accepted (\w+) for ([\w.-]+) from (\S+)", m): return {"tipo": "entro", "por": "sshd", "quien": x[2], "nota": x[3]}
    return None


def sistema(*orden, espera=60):
    return subprocess.run(orden, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=espera)


# Fotos, musica y texto no se ejecutan: por ellos no vale la pena despertar al motor. Lo que aun se esta bajando se mira al terminar.
NO_MIRA = (".jpg", ".jpeg", ".png", ".webp", ".avif", ".heic", ".gif", ".mp4", ".mkv", ".webm", ".mov", ".mp3", ".m4a", ".ogg", ".flac", ".wav", ".txt", ".md", ".crdownload", ".part", ".partial", ".tmp")


NOMBRES_NO = ("mimeinfo.cache", ".directory", "user-dirs.dirs")   # los reescribe el escritorio a cada rato


def de_fabrica(r):
    """Un acceso directo igual, letra por letra, a uno que ya instalo el sistema (por ejemplo el del instalador en el Escritorio)."""
    if not r.endswith(".desktop"): return False
    try:
        with open(r, "rb") as f: b = f.read(65536)
        for x in glob.glob("/usr/share/applications/*.desktop") + glob.glob("/etc/xdg/autostart/*.desktop"):
            if os.path.getsize(x) == len(b):
                with open(x, "rb") as f:
                    if f.read() == b: return True
    except OSError: pass
    return False


class Llegadas:
    """La vigilancia liviana: el nucleo avisa cuando algo queda escrito en las carpetas de entrada y ahi se revisa. Se maneja igual que el proceso de clamonacc."""
    def __init__(self, g, carpetas):
        self.g, self.vivo, self.m, self.cola, self.candado, self.va = g, True, {}, {}, threading.Lock(), False
        GLib.idle_add(self.empieza, carpetas)
    def poll(self): return None if self.vivo else 0
    def terminate(self):
        self.vivo = False
        for m in self.m.values(): m.cancel()
        self.m = {}
    def empieza(self, carpetas):
        for c in carpetas: self.mira(c, 2)
        GLib.timeout_add_seconds(2, self.vuelta); return False
    def mira(self, c, hondo):
        """La carpeta y lo de adentro hasta dos niveles; con un tope, para no quedarse sin avisos del nucleo."""
        if c in self.m or len(self.m) >= 600 or os.path.islink(c) or not os.path.isdir(c): return
        try: m = Gio.File.new_for_path(c).monitor_directory(Gio.FileMonitorFlags.WATCH_MOVES, None)
        except GLib.Error: return
        m.connect("changed", self.paso, hondo); self.m[c] = m
        if hondo:
            try:
                with os.scandir(c) as l: hijas = [x.path for x in l if x.is_dir(follow_symlinks=False) and x.name not in ("node_modules", ".git", ".venv")]
            except OSError: hijas = []
            for x in hijas: self.mira(x, hondo - 1)
    def paso(self, _m, f, otro, que, hondo):
        E = Gio.FileMonitorEvent
        if que in (E.DELETED, E.MOVED_OUT): m = self.m.pop(f.get_path() or "", None); m and m.cancel(); return
        r = (otro if que == E.RENAMED else f).get_path() if que in (E.CREATED, E.CHANGES_DONE_HINT, E.MOVED_IN, E.RENAMED) else None
        if not r: return
        if os.path.isdir(r) and not os.path.islink(r):
            if hondo: self.mira(r, hondo - 1)
            if que in (E.CREATED, E.MOVED_IN, E.RENAMED): self.encola(r)
        elif que != E.CREATED and not r.lower().endswith(NO_MIRA): self.encola(r)
    def encola(self, r):
        with self.candado: self.cola[r] = time.time()
    def vuelta(self):
        if not self.vivo: return False
        if not self.va and self.cola: self.va = True; threading.Thread(target=self.revisa, daemon=True).start()
        return True
    def revisa(self):
        try:
            with self.candado: l = [r for r, t in self.cola.items() if time.time() - t > 1.5][:300]; [self.cola.pop(r) for r in l]
            v = []
            for r in l:
                try: s = os.lstat(r)
                except OSError: continue
                if stat.S_ISDIR(s.st_mode) and os.listdir(r) or stat.S_ISREG(s.st_mode) and 0 < s.st_size <= 200 << 20 and os.path.basename(r) not in NOMBRES_NO and not de_fabrica(r): v.append(r)
            if not v: return
            self.g.uso = time.time(); print("llegadas:", len(v), "por revisar, el primero", os.path.basename(v[0])[:60], flush=True)
            p = subprocess.run(["clamdscan", "--fdpass", "--infected", "--no-summary", "--", *v], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, errors="replace", timeout=900)
            for x in p.stdout.splitlines():
                m = re.match(r"^(/.+): (\S+) FOUND$", x.strip())
                if m: self.g.aparta(m[1], m[2])
            if p.returncode == 2: print("llegadas: el motor no pudo mirar todo", flush=True)
        except (OSError, subprocess.SubprocessError) as e: print("llegadas:", e, flush=True)
        finally: self.va = False


class Guardia(dbus.service.Object):
    def __init__(self, bus):
        super().__init__(dbus.service.BusName(NOMBRE, bus), RUTA)
        self.bus = bus
        os.makedirs(CUARENTENA, mode=0o700, exist_ok=True)
        os.chmod(CUARENTENA, 0o700)
        # Con poca memoria el motor siempre encendido (cerca de 1 GB) molesta mas de lo que ayuda: duerme y despierta solo.
        self.op = {"vivo": True, "usb": True, "siempre": memoria_gb() >= 11, **lee_json(OPCIONES, {})}; self.uso = 0
        self.indice = lee_json(INDICE, [])
        self.candado = threading.Lock()
        self.ojo = None
        self.vistos = set()
        self.bajando = False
        bus.add_signal_receiver(self.monto, "PropertiesChanged", "org.freedesktop.DBus.Properties", "org.freedesktop.UDisks2", path_keyword="ruta")
        threading.Thread(target=self.ronda, daemon=True).start()

    # --- avisos ---
    @dbus.service.signal(NOMBRE, signature="s")
    def Aviso(self, datos):
        pass

    def avisa(self, tipo, titulo, texto="", **mas):
        d = {"tipo": tipo, "titulo": titulo, "texto": texto, "hora": int(time.time()), **mas}
        try:
            with open(HISTORIAL, "a") as f:
                f.write(json.dumps(d, ensure_ascii=False) + "\n")
            os.chmod(HISTORIAL, 0o644)
        except OSError as e:
            print("historial:", e, flush=True)
        GLib.idle_add(self.Aviso, json.dumps(d, ensure_ascii=False))

    # --- motor ---
    def motor(self):
        # Dormido cuenta como listo: el primero que le hable por su enchufe lo despierta.
        return os.path.exists(SOCKET) and sistema("systemctl", "is-active", "--quiet", "clamav-daemon.service" if self.op["siempre"] else "clamav-daemon.socket").returncode == 0

    def despierto(self): return sistema("systemctl", "is-active", "--quiet", "clamav-daemon.service").returncode == 0

    def duerme(self):
        """Dos minutos y medio sin trabajo y el motor devuelve su memoria, que es 1 GB."""
        if self.op["siempre"] or not self.despierto(): self.uso = 0; return
        if not self.uso or sistema("pgrep", "-f", "clamdscan|/usr/lib/onda/analiza.py").returncode == 0: self.uso = time.time(); return
        if time.time() - self.uso > 150: self.uso = 0; sistema("systemctl", "stop", "clamav-daemon.service", espera=90)

    def ronda(self):
        """Una vuelta por minuto: que haya firmas, que el motor ande y que la vigilancia siga viva."""
        while True:
            try:
                if not firmas():
                    if not self.bajando:
                        self.bajando = True
                        self.avisa("info", "Preparando la protección", "Bajando las firmas de virus")
                    # freshclam trae la primera copia; si no hay internet se vuelve a intentar.
                    if sistema("systemctl", "is-active", "--quiet", "clamav-freshclam").returncode:
                        sistema("systemctl", "start", "clamav-freshclam")
                else:
                    if self.bajando:
                        self.bajando = False
                        self.avisa("bien", "Protección lista", "El antivirus ya está cuidando tu PC")
                    if (self.op["vivo"] or self.op["usb"]) and not self.motor():
                        u = "clamav-daemon.service" if self.op["siempre"] else "clamav-daemon.socket"; sistema("systemctl", "reset-failed", "clamav-daemon.service", "clamav-daemon.socket"); sistema("systemctl", "start", u, espera=180)
                    if self.op["vivo"] and self.motor() and (self.ojo is None or self.ojo.poll() is not None):
                        self.prende_ojo()
                    self.duerme()
            except Exception as e:  # la guardia no se cae por una vuelta mala
                print("ronda:", repr(e), flush=True)
            time.sleep(15 if self.bajando or (self.op["vivo"] and self.ojo is None) else 60)

    def carpetas(self):
        l = []
        for u in pwd.getpwall():
            if 1000 <= u.pw_uid < 60000 and os.path.isdir(u.pw_dir):
                for e in ENTRADAS:
                    c = os.path.join(u.pw_dir, e)
                    if os.path.isdir(c) and not os.path.islink(c) and "\n" not in c:
                        l.append(c)
        return l

    def prende_ojo(self):
        l = self.carpetas()
        if not l:
            return
        if not self.op["siempre"]: self.ojo = Llegadas(self, l); return
        os.makedirs(os.path.dirname(CONF), exist_ok=True)
        with open(CONF, "w") as f:
            f.write(f"LocalSocket {SOCKET}\nOnAccessPrevention yes\nOnAccessExtraScanning yes\nOnAccessExcludeUname clamav\nOnAccessExcludeRootUID yes\nOnAccessMaxFileSize 200M\nOnAccessMaxThreads 4\nOnAccessCurlTimeout 8000\n")
            f.writelines(f"OnAccessIncludePath {c}\n" for c in l)
        self.ojo = subprocess.Popen(["/usr/sbin/clamonacc", "--foreground", "--fdpass", f"--config-file={CONF}"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
        threading.Thread(target=self.escucha_ojo, args=(self.ojo,), daemon=True).start()

    def escucha_ojo(self, p):
        for l in p.stdout:
            l = l.strip()
            m = re.match(r"^(/.+): (\S+) FOUND$", l)
            if m:
                self.aparta(m[1], m[2])
            elif "ERROR" in l:
                print("clamonacc:", l, flush=True)

    def apaga_ojo(self):
        p, self.ojo = self.ojo, None
        if p and p.poll() is None:
            p.terminate()

    # --- cuarentena ---
    def aparta(self, ruta, virus, uid=None):
        """Mueve el archivo. No sigue enlaces y comprueba que sea el mismo antes de quitarlo de su lugar."""
        with self.candado:
            ruta = os.path.normpath(ruta)
            carpeta, nombre = os.path.split(ruta)
            try:
                dfd = os.open(carpeta, os.O_RDONLY | os.O_DIRECTORY)
            except OSError:
                return None
            try:
                if os.path.realpath(f"/proc/self/fd/{dfd}") != os.path.realpath(carpeta):
                    return None
                fd = os.open(nombre, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=dfd)
            except OSError:
                os.close(dfd); return None
            try:
                st = os.fstat(fd)
                if not stat.S_ISREG(st.st_mode) or st.st_size > TOPE or (uid is not None and st.st_uid != uid):
                    return None
                idd = secrets.token_hex(8)
                destino = os.open(f"{CUARENTENA}/{idd}", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o000)
                with os.fdopen(os.dup(fd), "rb") as a, os.fdopen(destino, "wb") as b:
                    shutil.copyfileobj(a, b, 1 << 20); b.flush(); os.fsync(b.fileno())
                otra = os.stat(nombre, dir_fd=dfd, follow_symlinks=False)
                if (otra.st_ino, otra.st_dev) != (st.st_ino, st.st_dev):
                    os.unlink(f"{CUARENTENA}/{idd}"); return None
                os.unlink(nombre, dir_fd=dfd)
            except OSError as e:
                print("aparta:", e, flush=True)
                return None
            finally:
                os.close(fd); os.close(dfd)
            self.indice.append({"id": idd, "ruta": ruta, "virus": virus, "hora": int(time.time()), "tam": st.st_size, "uid": st.st_uid, "gid": st.st_gid, "modo": stat.S_IMODE(st.st_mode)})
            escribe_json(INDICE, self.indice, 0o600)
        self.avisa("peligro", "Amenaza bloqueada", nombre, virus=virus, ruta=ruta)
        return idd

    # --- memorias USB ---
    def monto(self, interfaz, cambios, _quita, ruta=None):
        if interfaz != "org.freedesktop.UDisks2.Filesystem" or "MountPoints" not in cambios:
            return
        for p in cambios["MountPoints"]:
            punto = bytes(p).rstrip(b"\0").decode(errors="replace")
            if self.op["usb"] and punto.startswith(("/media/", "/run/media/")):
                threading.Thread(target=self.revisa_usb, args=(punto,), daemon=True).start()

    def revisa_usb(self, punto):
        nombre = os.path.basename(punto) or "USB"
        for _ in range(24):
            if self.motor():
                break
            time.sleep(5)
        else:
            return
        self.avisa("info", "Revisando " + nombre, "Puedes usarla mientras tanto")
        malos = 0
        p = subprocess.Popen(["clamdscan", "--fdpass", "--multiscan", "--infected", "--no-summary", punto], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, errors="replace")
        for l in p.stdout:
            m = re.match(r"^(/.+): (\S+) FOUND$", l.strip())
            if m and self.aparta(m[1], m[2]):
                malos += 1
        cod = p.wait()
        if malos:
            self.avisa("peligro", f"{malos} amenaza{'s' * (malos > 1)} en {nombre}", "Ya está en cuarentena" if malos == 1 else "Ya están en cuarentena")
        elif cod == 0:
            self.avisa("bien", nombre + " está limpia", "")
        else:
            self.avisa("cuidado", "No pude revisar toda " + nombre, "Puedes analizarla desde Defensa")

    # --- permisos ---
    def uid(self, quien):
        return int(self.bus.get_unix_user(quien))

    def exige(self, quien):
        """Pide la clave de administrador con la ventana de siempre."""
        pk = dbus.Interface(self.bus.get_object("org.freedesktop.PolicyKit1", "/org/freedesktop/PolicyKit1/Authority"), "org.freedesktop.PolicyKit1.Authority")
        ok, _, _ = pk.CheckAuthorization(("system-bus-name", {"name": dbus.String(quien, variant_level=1)}), "org.onda.defensa.gestiona", {}, dbus.UInt32(1), "", timeout=170)
        if not ok:
            raise dbus.DBusException("No autorizado", name=NOMBRE + ".NoAutorizado")

    def uno(self, idd):
        d = next((x for x in self.indice if x["id"] == str(idd)), None)
        if not d:
            raise dbus.DBusException("Ya no está en cuarentena", name=NOMBRE + ".NoEsta")
        return d

    # --- quien entro a la PC ---
    @dbus.service.method(NOMBRE, in_signature="", out_signature="s", sender_keyword="quien")
    def Accesos(self, quien=None):
        """Entradas, intentos fallidos y ordenes de administrador de los ultimos 30 dias. Quien no administra la PC ve solo lo suyo."""
        yo = pwd.getpwuid(self.uid(quien)).pw_name
        todo = self.uid(quien) == 0 or yo in grp.getgrnam("sudo").gr_mem
        r = []
        for l in sistema("journalctl", "-q", "-o", "json", "--output-fields=MESSAGE,_COMM,SYSLOG_IDENTIFIER", "--since", "-30 days", "-n", "6000", "SYSLOG_FACILITY=4", "+", "SYSLOG_FACILITY=10", espera=25).stdout.splitlines():
            try: d = json.loads(l); m = d["MESSAGE"]; h = int(d["__REALTIME_TIMESTAMP"]) // 1000000
            except (ValueError, KeyError): continue
            if not isinstance(m, str): continue
            if x := acceso(m): r.append({"hora": h, **x})
        r = [x for x in r if todo or x["quien"] == yo]
        # Varios fallos seguidos por el mismo lado son uno solo con cuenta.
        j = []
        for x in sorted(r, key=lambda x: x["hora"]):
            u = j[-1] if j else None
            if u and all(u[k] == x[k] for k in ("tipo", "por", "quien", "nota")) and x["hora"] - u["hora"] < 300: u["veces"] += 1; u["hora"] = x["hora"]
            else: j.append({**x, "veces": 1})
        hace = time.time() - 86400
        return json.dumps({"lista": j[::-1][:80], "fallos": sum(x["veces"] for x in j if x["tipo"] == "fallo" and x["hora"] > hace), "todo": todo}, ensure_ascii=False)

    # --- puntos para volver atras (crearlos, borrarlos o volver va por puntos.py, con clave) ---
    @dbus.service.method(NOMBRE, out_signature="s")
    def Puntos(self):
        r = []
        for f in glob.glob("/timeshift/snapshots/*/info.json"):
            d = lee_json(f, {}); n = f.split("/")[3]
            try: h = int(time.mktime(time.strptime(n, "%Y-%m-%d_%H-%M-%S")))
            except ValueError: continue
            t = str(d.get("comments", ""))
            r.append({"nombre": n, "hora": h, "solo": t == "Onda: solo", "nota": "" if t == "Onda: solo" else t.removeprefix("Onda: ")[:80]})
        u = shutil.disk_usage("/")
        return json.dumps({"puntos": sorted(r, key=lambda x: -x["hora"]), "libre": u.free, "puede": sistema("findmnt", "-no", "FSTYPE", "/").stdout.strip() in ("ext4", "xfs")}, ensure_ascii=False)

    # --- lo que usa la app ---
    @dbus.service.method(NOMBRE, out_signature="s")
    def Estado(self):
        return json.dumps({"motor": self.motor(), "firmas": firmas(), "bajando": not firmas(), "vivo": self.op["vivo"], "siempre": self.op["siempre"], "dormido": not self.op["siempre"] and not self.despierto(), "vigilando": bool(self.ojo and self.ojo.poll() is None), "usb": self.op["usb"], "cuarentena": len(self.indice), "memoria": round(memoria_gb(), 1)})

    @dbus.service.method(NOMBRE, out_signature="s")
    def Cuarentena(self):
        return json.dumps(sorted(self.indice, key=lambda x: -x["hora"]), ensure_ascii=False)

    @dbus.service.method(NOMBRE, in_signature="ss", out_signature="b", sender_keyword="quien")
    def Aparta(self, ruta, virus, quien=None):
        """La app solo puede apartar archivos de quien la usa."""
        if not re.fullmatch(r"[\w.\-/]{1,120}", str(virus)):
            return False
        return self.aparta(str(ruta), str(virus), self.uid(quien)) is not None

    @dbus.service.method(NOMBRE, in_signature="s", out_signature="s", sender_keyword="quien")
    def Borra(self, idd, quien=None):
        d = self.uno(idd)
        if self.uid(quien) not in (0, d["uid"]):
            self.exige(quien)
        with self.candado:
            try:
                os.unlink(f"{CUARENTENA}/{d['id']}")
            except FileNotFoundError:
                pass
            self.indice.remove(d); escribe_json(INDICE, self.indice, 0o600)
        return "ok"

    @dbus.service.method(NOMBRE, in_signature="s", out_signature="s", sender_keyword="quien")
    def Restaura(self, idd, quien=None):
        """Devuelve el archivo con otro nombre y sin permiso de ejecutar, a la carpeta de su dueño."""
        d = self.uno(idd)
        self.exige(quien)
        u = pwd.getpwuid(d["uid"])
        sale = os.path.join(u.pw_dir, "Restaurado de cuarentena")
        with self.candado:
            # Se escribe con los permisos de su dueño, para no pisar nada ajeno siguiendo un enlace.
            r = subprocess.run(["/usr/sbin/runuser", "-u", u.pw_name, "--", "/bin/sh", "-c", 'mkdir -p "$1" && umask 177 && set -C && cat > "$1/$2.revisar"', "sh", sale, os.path.basename(d["ruta"])], stdin=open(f"{CUARENTENA}/{d['id']}", "rb"))
            if r.returncode:
                raise dbus.DBusException("No se pudo restaurar", name=NOMBRE + ".Fallo")
            os.unlink(f"{CUARENTENA}/{d['id']}"); self.indice.remove(d); escribe_json(INDICE, self.indice, 0o600)
        return sale

    @dbus.service.method(NOMBRE, in_signature="sb", out_signature="s", sender_keyword="quien")
    def Opcion(self, clave, valor, quien=None):
        clave = str(clave)
        if clave not in ("vivo", "usb", "siempre"):
            raise dbus.DBusException("Opción desconocida", name=NOMBRE + ".Fallo")
        if not valor:
            self.exige(quien)  # apagar la proteccion pide clave; prenderla no
        self.op[clave] = bool(valor); escribe_json(OPCIONES, self.op)
        if clave == "vivo" and not valor:
            self.apaga_ojo()
        else:
            if clave == "siempre": self.apaga_ojo()   # la vigilancia cambia de forma: con bloqueo o al llegar
            if self.op["vivo"]: threading.Thread(target=lambda: self.motor() and self.ojo is None and self.prende_ojo(), daemon=True).start()
        return "ok"


def main():
    threads_init()   # se usa D-Bus desde varios hilos: sin esto se puede quedar trabado
    DBusGMainLoop(set_as_default=True)
    g = Guardia(dbus.SystemBus())
    ciclo = GLib.MainLoop()
    for s in (signal.SIGTERM, signal.SIGINT):
        signal.signal(s, lambda *_: (g.apaga_ojo(), ciclo.quit()))
    GLib.timeout_add_seconds(1, lambda: True)  # deja que Python atienda las señales
    ciclo.run()


if __name__ == "__main__":
    sys.exit(main())
