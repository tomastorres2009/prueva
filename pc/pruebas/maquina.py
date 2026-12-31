"""Una PC virtual con KVM que se maneja como lo haria una persona: raton, teclado y fotos. Y una consola para mirar por dentro."""
import json, os, re, socket, subprocess, time
AQUI = os.environ.get("TALLER", "/mnt/t"); FOTOS = f"{AQUI}/fotos"; os.makedirs(FOTOS, exist_ok=True)
ANCHO, ALTO = 1920, 1080
TECLAS = {" ": "spc", "-": "slash", ".": "dot", ",": "comma"}


class Maquina:
    def __init__(self, disco, iso=None, nombre="m", seguro=False):
        self.seguro = seguro
        self.disco, self.iso, self.nombre, self.n = disco, iso, nombre, 0
        self.vars = f"{AQUI}/{nombre}-vars.fd"
        if not os.path.exists(self.vars): subprocess.run(["cp", "/usr/share/OVMF/OVMF_VARS_4M.ms.fd" if seguro else "/usr/share/OVMF/OVMF_VARS_4M.fd", self.vars], check=True)

    def prende(self, vivo=False, extra="", usb=False):
        for f in ("qmp", "ser"):
            if os.path.exists(f"{AQUI}/{f}"): os.unlink(f"{AQUI}/{f}")
        o = ["qemu-system-x86_64", "-machine", "q35,accel=kvm", "-cpu", "host", "-smp", "4", "-m", "7800", "-rtc", "base=localtime",
             "-drive", "if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd", "-drive", f"if=pflash,format=raw,file={self.vars}",
             "-drive", f"file={self.disco},if=none,id=d,format=qcow2,cache=unsafe,discard=unmap", "-device", "nvme,drive=d,serial=ONDA",
             "-device", f"virtio-vga,xres={ANCHO},yres={ALTO}", "-display", "none", "-device", "qemu-xhci", "-device", "usb-tablet", "-device", "usb-kbd",
             "-device", "ich9-intel-hda", "-device", "hda-duplex,audiodev=a", "-audiodev", "none,id=a", "-nic", "user,model=e1000e",
             "-qmp", f"unix:{AQUI}/qmp,server,nowait", "-serial", f"file:{AQUI}/{self.nombre}-serie.log", "-serial", f"unix:{AQUI}/ser,server,nowait"]
        if self.seguro:
            o[2] = "q35,accel=kvm,smm=on"; o[o.index("if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd")] = "if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.ms.fd"; o += ["-global", "driver=cfi.pflash01,property=secure,value=on"]
        if usb: o += ["-drive", f"file={self.iso},format=raw,readonly=on,if=none,id=u", "-device", "usb-storage,drive=u,bootindex=0"]
        if vivo:
            o += ["-drive", f"file={self.iso},format=raw,readonly=on,if=none,id=u", "-device", "usb-storage,drive=u", "-kernel", f"{AQUI}/live/vmlinuz", "-initrd", f"{AQUI}/live/initrd",
                  "-append", f"boot=live components quiet splash username=onda user-fullname=Onda hostname=onda locales=es_CO.UTF-8 keyboard-layouts=latam timezone=America/Bogota utc=no systemd.debug_shell=ttyS1 {extra}"]
        self.p = subprocess.Popen(o, env={**os.environ, "TZ": "America/Bogota"}); time.sleep(2)
        self.q = self._une("qmp"); self.qf = self.q.makefile("rw"); self.qf.readline(); self.qmp("qmp_capabilities")
        self.s = socket.socket(socket.AF_UNIX); self.s.connect(f"{AQUI}/ser"); self.s.settimeout(1); self.t0 = time.time()

    def qmp(self, que, **a):
        self.qf.write(json.dumps({"execute": que, **({"arguments": a} if a else {})}) + "\n"); self.qf.flush()
        while True:
            r = json.loads(self.qf.readline())
            if "return" in r or "error" in r: return r

    def foto(self, dice):
        self.n += 1; f = f"{FOTOS}/{self.nombre}-{self.n:02d}-{dice}"; self.qmp("screendump", filename=f + ".ppm"); time.sleep(.4)
        subprocess.run(["convert", f + ".ppm", "-quality", "82", f + ".jpg"]); os.unlink(f + ".ppm"); print(f"[{time.time() - self.t0:.0f}s] foto {dice}", flush=True); return f + ".jpg"

    def pelicula(self, dice, segundos, cada=1.0):
        """Una foto por segundo en una sola hoja, y cuantos segundos seguidos estuvo la pantalla en negro."""
        from PIL import Image, ImageDraw, ImageStat
        v = []; t0 = time.time(); f = f"{AQUI}/cuadro.ppm"
        while time.time() - t0 < segundos:
            t = time.time(); self.qmp("screendump", filename=f); time.sleep(.12)
            try: i = Image.open(f).convert("RGB")
            except (OSError, ValueError, SyntaxError): continue
            v.append((t - t0, ImageStat.Stat(i.convert("L")).extrema[0][1] < 24, i.resize((320, 180)))); time.sleep(max(0, cada - (time.time() - t)))
        W = Image.new("RGB", (320 * 6, 180 * ((len(v) + 5) // 6))); d = ImageDraw.Draw(W); peor = 0; ini = None
        for k, (t, n, i) in enumerate(v):
            W.paste(i, (k % 6 * 320, k // 6 * 180)); d.text((k % 6 * 320 + 6, k // 6 * 180 + 4), f"{t:.0f}s{' NEGRO' if n else ''}", fill=(255, 220, 90))
            ini = (t if ini is None else ini) if n else None; peor = max(peor, t - ini if ini is not None else 0)
        self.n += 1; W.save(f"{FOTOS}/{self.nombre}-{self.n:02d}-{dice}.jpg", quality=80); print(f"[{time.time() - self.t0:.0f}s] pelicula {dice}: {len(v)} cuadros, lo mas largo en negro {peor:.0f} s", flush=True); return peor

    def clic(self, x, y, espera=1.2, doble=False):
        ev = lambda *e: self.qmp("input-send-event", events=list(e))
        ev({"type": "abs", "data": {"axis": "x", "value": int(x * 32767 / ANCHO)}}, {"type": "abs", "data": {"axis": "y", "value": int(y * 32767 / ALTO)}}); time.sleep(.25)
        for _ in range(2 if doble else 1):
            for d in (True, False): ev({"type": "btn", "data": {"down": d, "button": "left"}}); time.sleep(.08)
        time.sleep(espera)

    def tecla(self, *t, espera=.12):
        self.qmp("send-key", keys=[{"type": "qcode", "data": x} for x in t]); time.sleep(espera)

    def escribe(self, texto):
        for c in texto: self.tecla(*(["shift", c.lower()] if c.isupper() else [TECLAS.get(c, c)]))

    def sh(self, orden, espera=60, calla=False):
        """Corre algo dentro, como administrador, y devuelve lo que dijo."""
        try:
            while True: self.s.recv(65536)
        except (TimeoutError, socket.timeout): pass
        m = f"F{int(time.time() * 1000) % 10 ** 9}"; self.s.sendall(f"stty -echo cols 400; {orden}; echo {m[:3]}''{m[3:]}_$?\n".encode()); b = b""; t = time.time()
        while time.time() - t < espera:
            try: b += self.s.recv(65536)
            except (TimeoutError, socket.timeout): continue
            if re.search(m.encode() + rb"_\d+", b): break
        r = re.sub(r"\x1b[\[\]()][0-9;?]*[A-Za-z]?", "", b.decode(errors="replace")).replace("\r", ""); r = re.split(m + r"_\d+", r)[0].split("\n", 1)[-1].strip()
        if not calla: print(f"[{time.time() - self.t0:.0f}s] $ {orden[:110]}\n{r}", flush=True)
        return r

    def hasta(self, orden, dice, tope=300):
        """Espera a que una orden conteste algo."""
        t = time.time()
        while time.time() - t < tope:
            if self.p.poll() is not None: raise SystemExit(f"la maquina se apago esperando: {dice}")
            if r := self.sh(orden, 15, True): print(f"[{time.time() - self.t0:.0f}s] {dice}: {r[:120]}", flush=True); return r
            time.sleep(3)
        self.foto("no-llego")
        self.sh("systemctl --failed --no-legend; systemctl status onda-basico sddm --no-pager | cut -c1-170 | head -40; ls -lR /run/onda; cat /run/onda/*.env /run/onda/sddm.conf; ls -l /etc/sddm.conf.d; ps -eo args | grep -iE 'xorg|greeter|kwin|plymouth' | grep -v grep | cut -c1-160", 30)
        self.sh("journalctl -b --no-pager -o short-monotonic | grep -iE 'sddm|xorg|plymouth|onda-basico|kwin|plasmashell|coredump\\[' | grep -v 'drkonqi' | cut -c1-200 | tail -60; grep -E '\\(EE\\)' /var/log/Xorg.0.log | tail", 30)
        raise SystemExit(f"no llego: {dice}")

    def como(self, orden, **k):
        """Como la persona que entro, con su pantalla y sus variables."""
        return self.sh(f"runuser -u $(id -nu 1000) -- env XDG_RUNTIME_DIR=/run/user/1000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus {orden}", **k)
    def abre(self, *orden):
        """Lo abre dentro de su sesion, igual que si hubiera tocado el icono."""
        return self.como("systemd-run --user --collect --quiet " + " ".join(orden))

    def _une(self, n):
        """La maquina tarda un rato, a veces largo, en abrir su enchufe."""
        for _ in range(120):
            try: q = socket.socket(socket.AF_UNIX); q.connect(f"{AQUI}/{n}"); return q
            except OSError: q.close(); time.sleep(.5)
        raise SystemExit("la maquina no prendio")

    def trae_a(self, de, a):
        """Un archivo de pc/ a cualquier lugar de adentro, por la consola."""
        import base64
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", de), "rb") as f: b = base64.b64encode(f.read()).decode()
        self.sh(f"rm -f {a}.b", calla=True)
        for i in range(0, len(b), 900): self.sh(f"printf %s {b[i:i + 900]} >> {a}.b", 20, True)
        return self.sh(f"base64 -d {a}.b > {a}; wc -c {a}", 20)

    def trae(self, *rutas):
        """Pone en la PC archivos de la receta mas nuevos que los de la ISO. El taller los sirve por la red de la maquina."""
        if not getattr(Maquina, "sirve", None): Maquina.sirve = subprocess.Popen(["python3", "-m", "http.server", "8123", "-d", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../config/includes.chroot_after_packages")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); subprocess.Popen(["python3", "-m", "http.server", "8124", "-d", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../config/packages.chroot")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
        for r in rutas: self.sh(f"curl -fsS --retry 5 --retry-connrefused http://10.0.2.2:8123/{r} -o /{r} && chmod 755 /{r} && md5sum /{r}", 60)

    def apaga(self, a_lo_bruto=False):
        if a_lo_bruto: self.p.kill()
        else: self.sh("systemctl poweroff", 2, True)
        try: self.p.wait(120)
        except subprocess.TimeoutExpired: self.foto("no-se-apaga"); self.p.kill(); self.p.wait()
