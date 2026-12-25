#!/usr/bin/python3 -I
"""Subtitulos en vivo de lo que suene en la PC. El audio no se guarda ni sale a internet.

subtitulos.py prende | apaga | alterna | estado | corre
En ondarc, [Subtitulos] idioma: «original» o «es» (lo que oiga en ingles sale en español)
"""
import array, collections, json, os, signal, subprocess, sys, threading, time
sys.dont_write_bytecode = True; YO = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [f"{YO}/esparki", YO]
PID = f"{os.environ.get('XDG_RUNTIME_DIR') or '/tmp'}/onda-subtitulos.pid"
def vivo():
    try:
        with open(PID) as f: p = int(f.read())
        with open(f"/proc/{p}/cmdline") as f: return p if "subtitulos.py" in f.read() else 0
    except (OSError, ValueError): return 0
def gusto(): return subprocess.run(["kreadconfig6", "--file", "ondarc", "--group", "Subtitulos", "--key", "idioma", "--default", "es"], capture_output=True, text=True).stdout.strip()
def isla(met, d):
    from recado import Fallo, pide
    try: pide("org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", met, json.dumps(d, ensure_ascii=False), espera=3)
    except Fallo: pass
def corre():
    import voz
    if not voz.hay(): isla("Alerta", {"tipo": "cuidado", "titulo": "Falta la voz de Esparki", "texto": "Los subtítulos la necesitan"}); return 1
    with open(PID, "w") as f: f.write(str(os.getpid()))
    fin = threading.Event(); [signal.signal(s, lambda *_: fin.set()) for s in (signal.SIGTERM, signal.SIGINT)]; pasa = gusto() == "es"
    isla("Subtitulo", {"t": "Preparando los subtítulos", "nota": True, "vive": True}); o = voz.Oido(); o.calienta(); v = o.detector(0.65, 10)
    if pasa:
        try: import traductor; traductor.motor("en", "es")
        except Exception: pasa = False       # sin traductor quedan en su idioma
    isla("Subtitulo", {"t": "Escuchando lo que suene", "nota": True})
    hay = threading.Condition(); cola = collections.deque(); parcial = [None]
    # Un solo hilo escribe. Las frases completas van en orden; de lo que se esta diciendo solo importa lo ultimo.
    def escribe():
        while not fin.is_set():
            with hay:
                if not cola and parcial[0] is None: hay.wait(0.5)
                if cola: m, ya = cola.popleft(), True; parcial[0] = None
                elif parcial[0] is not None: m, ya = parcial[0], False; parcial[0] = None
                else: continue
            t = o.texto(m)
            if not t: continue
            d = {"t": t, "ya": ya}
            if not ya and len(t.split()) < 4: continue          # con dos palabras se equivoca mas de lo que ayuda
            if pasa and len(t) > 3 and traductor.adivina(t) == "en":
                try: d = {"t": traductor.traduce("en", "es", t)["t"], "ya": ya, "pasado": True}
                except Exception: pass
            isla("Subtitulo", d)
    h = threading.Thread(target=escribe, daemon=True); h.start()
    dicho = []; antes = collections.deque(maxlen=10); ult = time.monotonic(); resto = b""; p = None
    import select
    try:
        while not fin.is_set():
            if p is None or p.poll() is not None:      # al cambiar de parlantes a audifonos la toma se corta: se vuelve a abrir
                if p: fin.wait(1)
                p = subprocess.Popen(["parec", "--format=s16le", f"--rate={voz.RITMO}", "--channels=1", "--latency-msec=60", "--client-name=Subtítulos", "-d", "@DEFAULT_MONITOR@"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL); os.set_blocking(p.stdout.fileno(), False); resto = b""
            if not select.select([p.stdout], [], [], 0.3)[0]: continue
            b = os.read(p.stdout.fileno(), 65536)
            if not b: fin.wait(0.2); continue
            resto += b
            while len(resto) >= 1024:
                f = [x / 32768 for x in array.array("h", resto[:1024])]; resto = resto[1024:]; v.accept_waveform(f)
                if v.is_speech_detected():
                    if not dicho: dicho = [x for a in antes for x in a]
                    dicho += f
                    if time.monotonic() - ult > 1.1 and len(dicho) > voz.RITMO:
                        ult = time.monotonic()
                        with hay: parcial[0] = dicho[-voz.RITMO * 12:]; hay.notify()
                antes.append(f)
                while not v.empty():
                    m = list(v.front.samples); v.pop(); dicho = []; ult = time.monotonic()
                    with hay: cola.append(m); hay.notify()
                    while len(cola) > 3: cola.popleft()      # si la PC no alcanza, se salta lo viejo
    finally:
        if p: p.kill(); p.wait()
        fin.set(); h.join(8); isla("Subtitulo", {"t": "", "vive": False})
        if vivo() == os.getpid(): os.unlink(PID)
    return 0
def prende():
    if not vivo(): subprocess.Popen(["/usr/bin/python3", "-I", os.path.abspath(__file__), "corre"], start_new_session=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def apaga():
    if p := vivo(): os.kill(p, signal.SIGTERM)
if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["corre"]: sys.exit(0 if vivo() else corre())
    if a == ["prende"]: prende(); r = True
    elif a == ["apaga"]: apaga(); r = False
    elif a == ["alterna"]: r = not vivo(); (prende if r else apaga)()
    elif a == ["estado"]: r = bool(vivo())
    else: print(__doc__); sys.exit(2)
    print(json.dumps({"si": r}))
