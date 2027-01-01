"""Oido y voz de Esparki, todo dentro de la PC: el audio no sale a internet ni se guarda en disco."""
import array, collections, os, queue, re, subprocess, sys, threading, time
sys.path.insert(0, "/usr/lib/onda/voz")
MODELOS = "/usr/share/onda/voz"
RITMO = 16000


def hay():
    return os.path.isdir("/usr/lib/onda/voz/sherpa_onnx") and os.path.exists(f"{MODELOS}/silero_vad.onnx")


def _elegida():
    try:
        with open(os.path.expanduser("~/.config/onda/voz")) as f: q = f.read().strip()
    except OSError: return "onda"
    return q if re.fullmatch(r"es_[A-Z]{2}-[a-z]+-[a-z]+", q) else "onda"
def hilos():
    return max(1, min(4, (os.cpu_count() or 2) // 2))


def libre():
    """Gigas de memoria que quedan."""
    try:
        with open("/proc/meminfo") as f: return next(int(l.split()[1]) for l in f if l.startswith("MemAvailable")) / 1048576
    except (OSError, StopIteration): return 0


def justa():
    """PC de poca memoria (menos de 12 GB): los modelos se cargan al llamarla y se sueltan al rato. Asi quedan 800 MB para lo demas."""
    try:
        with open("/proc/meminfo") as f: return next(int(l.split()[1]) for l in f if l.startswith("MemTotal")) < 12 * 1048576
    except (OSError, StopIteration): return True


def devuelve():
    """Lo soltado vuelve al sistema de verdad; sin esto Python se lo queda guardado."""
    import ctypes, gc
    gc.collect()
    try: ctypes.CDLL("libc.so.6").malloc_trim(0)
    except (OSError, AttributeError): pass


class Oido:
    def __init__(self):
        self.escribe = None; self.candado = threading.Lock(); self.usado = 0; self.lento = os.path.isdir("/run/live")      # desde una memoria USB cargar tarda mucho: ahi se queda puesto

    def _modelo(self):
        if self.escribe is None:
            import sherpa_onnx
            t0 = time.monotonic(); w = f"{MODELOS}/oido"
            self.escribe = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f"{w}/encoder.int8.onnx", decoder=f"{w}/decoder.int8.onnx", joiner=f"{w}/joiner.int8.onnx", tokens=f"{w}/tokens.txt", model_type="nemo_transducer", num_threads=hilos())
            self.lento = self.lento or time.monotonic() - t0 > 4      # en un disco lento no se suelta mas: haria esperar cada vez que la llaman
        self.usado = time.monotonic()
        return self.escribe

    def calienta(self):
        with self.candado: self._modelo()

    def a_mano(self):
        """Deja los archivos del modelo en la memoria de paso del sistema (que los demas le quitan cuando quieran): despues carga en segundo y medio."""
        try:
            for n in ("encoder", "decoder", "joiner"):
                f = os.open(f"{MODELOS}/oido/{n}.int8.onnx", os.O_RDONLY)
                try: os.posix_fadvise(f, 0, 0, os.POSIX_FADV_WILLNEED)
                finally: os.close(f)
        except OSError: pass

    def descansa(self):
        """Suelta la memoria del modelo si hace rato que nadie habla y a la PC le hace falta."""
        if self.escribe is None or self.lento and libre() > 0.8 or time.monotonic() - self.usado < (300 if justa() else 600) or not justa() and libre() > 2.5: return
        if not self.candado.acquire(blocking=False): return      # alguien lo esta usando
        try: self.escribe = None
        finally: self.candado.release()
        devuelve()

    def texto(self, muestras):
        with self.candado:
            import numpy as np
            r = self._modelo(); s = r.create_stream(); s.accept_waveform(RITMO, np.concatenate([np.zeros(4800, np.float32), np.asarray(muestras, np.float32), np.zeros(6400, np.float32)])); r.decode_stream(s)
            t = re.sub(r"\[.*?\]|\(.*?\)|♪", "", s.result.text).strip()
        return t if re.search(r"\w", t) else ""

    @staticmethod
    def detector(silencio=0.7, tope=12):
        import sherpa_onnx
        c = sherpa_onnx.VadModelConfig(); c.silero_vad.model = f"{MODELOS}/silero_vad.onnx"; c.silero_vad.threshold = 0.5
        c.silero_vad.min_silence_duration = silencio; c.silero_vad.min_speech_duration = 0.2; c.silero_vad.max_speech_duration = tope; c.sample_rate = RITMO; c.num_threads = 1
        return sherpa_onnx.VoiceActivityDetector(c, buffer_size_in_seconds=30)

    def trozos(self, corta, nivel=None, fuente=None):
        """El microfono de a 32 ms, con el volumen ya emparejado. Lo lee un hilo aparte: aunque aqui se este pensando, no se pierde nada."""
        import numpy as np
        p = subprocess.Popen(fuente or ["parec", "--format=s16le", f"--rate={RITMO}", "--channels=1", "--latency-msec=32", "--client-name=Esparki"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        q = queue.Queue()
        def lee():
            try:
                while len(b := p.stdout.read(1024)) == 1024: q.put(b)
            except (OSError, ValueError): pass
            q.put(None)
        threading.Thread(target=lee, daemon=True).start(); pico = 0.03
        try:
            while not corta():
                try: b = q.get(timeout=0.25)
                except queue.Empty: continue   # sin señal: se vuelve a mirar si hay que parar
                if b is None: break
                f = np.frombuffer(b, np.int16).astype(np.float32) / 32768
                # Muchos microfonos de notebook llegan muy bajitos: se sube hasta 12 veces, segun lo mas fuerte de los ultimos segundos.
                # Baja rapido: un golpe en la mesa no puede dejarla sorda un rato.
                pico = max(0.03, pico * 0.992, float(np.abs(f).max())); f = f * min(12.0, max(1.0, 0.35 / pico))
                if nivel: nivel(min(1.0, float(np.sqrt(np.mean(f * f))) * 9))
                yield f
        finally:
            p.kill(); p.wait()

    def frases(self, corta, nivel=None, silencio=0.7, tope=12, fuente=None):
        """Va entregando cada frase oida (muestras). Termina cuando corta() es verdad."""
        v = self.detector(silencio, tope)
        for f in self.trozos(corta, nivel, fuente):
            v.accept_waveform(f)
            while not v.empty():
                m = list(v.front.samples); v.pop(); yield m
        v.flush()
        while not v.empty() and not corta():
            m = list(v.front.samples); v.pop(); yield m

    def una(self, trozos, pausa=0.6, tope=15, espera=8, mientras=None, antes=()):
        """Una frase, transcrita mientras se dice: cada rato se repasa entera en otro hilo y mientras(texto) recibe como va.
        Asi al callar ya esta casi lista. Devuelve None si nadie hablo en «espera» segundos y "" si no se entendio."""
        import numpy as np
        v = self.detector(0.1, 30); previo = collections.deque(antes, maxlen=max(16, len(antes))); partes = []; en = False; quieto = pasado = 0.0
        largo = voz_hasta = 0; hecho = [0, ""]; hilo = None; otra = 0
        def repasa(x, hasta):
            t = self.texto(x); hecho[:] = [hasta, t]
            if mientras and t: mientras(t)
        for f in trozos:
            d = len(f) / RITMO; v.accept_waveform(f)
            while not v.empty(): v.pop()
            hay = v.is_speech_detected()
            if not en:
                previo.append(f); pasado += d
                if hay: en = True; partes = list(previo); largo = voz_hasta = sum(map(len, partes))
                elif pasado > espera: return None
                continue
            partes.append(f); largo += len(f)
            if hay: voz_hasta = largo; quieto = 0
            else: quieto += d
            # Otro repaso cuando hay algo nuevo que oir, y siempre en cuanto hace una pausa: ese suele ser el definitivo
            if (hilo is None or not hilo.is_alive()) and hecho[0] < voz_hasta and (largo - otra > RITMO * 0.45 or quieto >= 0.16):
                otra = largo; hilo = threading.Thread(target=repasa, args=(np.concatenate(partes), voz_hasta), daemon=True); hilo.start()
            if quieto >= pausa or largo > tope * RITMO and (quieto >= 0.25 or largo > tope * 1.4 * RITMO): break
        self.ultimas = partes      # por si lo que sigue ya empezaba
        if not en: return None
        if hilo: hilo.join()
        return hecho[1] if hecho[0] >= voz_hasta else self.texto(np.concatenate(partes))


class Llamador:
    """Espera a que digan «Oye Esparki». Es un oido chiquito hecho solo para eso: no escribe ni entiende lo demas, y casi no gasta.
    Oye los sonidos y no las letras, porque al oido grande el nombre le sale escrito de mil formas."""
    VENTANA = 32480   # casi dos segundos, que es lo que mira cada vez

    def __init__(self, oido, umbral=0.3):
        import numpy as np
        self.pronto = None      # se llama si el modelo grande aun no carga pero ya casi no hay duda: la isla sale enseguida
        self.np = np; self.oido = oido; self.umbral = umbral; self.dicho = ""; self.v = Oido.detector(0.1, 30); self.ult = collections.deque(maxlen=self.VENTANA // 512 + 4)
        self.quieto = 99.0; self.van = 0; self.nota = 0.0; self.frase = []; self.tras = None; self.alto = 0.0
        try:
            import onnxruntime as ort
            o = ort.SessionOptions(); o.intra_op_num_threads = 1; o.inter_op_num_threads = 1; o.log_severity_level = 3; d = f"{MODELOS}/llamado"
            self.mel, self.ras = (ort.InferenceSession(f"{d}/{x}.onnx", o, providers=["CPUExecutionProvider"]) for x in ("mel", "rasgos")); self.c = dict(np.load(f"{d}/cabeza.npz"))
        except Exception as e:
            print("llamador: sin el oido chiquito:", repr(e)[:120], flush=True); self.c = None; time.sleep(0.01)

    def limpia(self):
        """Borron y cuenta nueva, para que lo de antes no la llame otra vez."""
        self.ult.clear(); self.v.reset(); self.quieto = 99.0; self.van = 0; self.nota = 0.0; self.frase = []; self.dicho = ""; self.tras = None; self.alto = 0.0

    def puntaje(self, x):
        """De 0 a 1, que tanto suena a «Oye Esparki» lo que termina ahora."""
        np = self.np; c = self.c
        m = self.mel.run(None, {self.mel.get_inputs()[0].name: (x * 32767).astype(np.float32)[None]})[0].reshape(-1, 32)[-196:] / 10 + 2
        r = self.ras.run(None, {self.ras.get_inputs()[0].name: np.stack([m[i:i + 76] for i in range(0, 121, 8)])[..., None].astype(np.float32)})[0].reshape(16, 96)
        h = ((r - c["med"]) / c["des"]).T
        for w, b, d in (("a_weight", "a_bias", 1), ("b_weight", "b_bias", 2)):
            k = c[w]; n = h.shape[1] - 2 * d; h = np.maximum(sum(k[:, :, j] @ h[:, j * d:j * d + n] for j in range(3)) + c[b][:, None], 0)
        h = np.maximum(c["d_weight"] @ h.reshape(-1) + c["d_bias"], 0)
        return float(1 / (1 + np.exp(-(c["e_weight"] @ h + c["e_bias"])[0])))

    def oye(self, f):
        """Un trozo de microfono. Devuelve True cuando la acaban de llamar."""
        self.ult.append(f); self.v.accept_waveform(f)
        while not self.v.empty(): self.v.pop()
        hay = self.v.is_speech_detected(); self.quieto = 0 if hay else self.quieto + len(f) / RITMO
        if self.c is None: return self.a_la_antigua(f, hay)
        self.van += len(f)
        if self.tras is not None:      # sono a su nombre: se oye un cuarto de segundo mas antes de creerlo, porque «oye, espera» empieza igual
            self.tras.append(f)
            if len(self.tras) < 8: return False
            x = self.np.concatenate(self.ult)[-self.VENTANA:]; self.alto = max(self.alto, self.puntaje(x)) if len(x) == self.VENTANA else self.alto
            if self.oido.escribe is None and self.alto > 0.9 and self.pronto: self.pronto()
            si = self.seguro(x, self.alto)
            if os.environ.get("ONDA_PRUEBA"): print(f"llamado {self.alto:.2f} {si} {self.oido.texto(x)!r}", flush=True)      # solo en las pruebas: lo que se oye no se anota
            if si: return True
            self.tras = None; self.nota = 0.0; self.van = -2560; return False
        if self.quieto > 0.45 or self.van < 1280: return False      # en silencio no hay nada que mirar
        self.van = 0; x = self.np.concatenate(self.ult)
        if len(x) < self.VENTANA: x = self.np.concatenate([self.np.zeros(self.VENTANA - len(x), self.np.float32), x])
        n = self.puntaje(x[-self.VENTANA:]); si = (n + self.nota) / 2 > self.umbral; self.nota = n
        if si:
            self.tras = []; self.alto = n
            if self.oido.escribe is None: threading.Thread(target=self.oido.calienta, daemon=True).start()
        return False

    def seguro(self, x, n):
        """Segunda opinion, del oido grande: con musica o la tele de fondo el chiquito a veces se confunde. No tiene que escribir bien el nombre
        (casi nunca puede), solo haber oido algo con su sonido: «Ella es Parky», «oye, spaki». Con dudas se le pide que se parezca mas."""
        from entiende import llama, plano
        t = self.oido.texto(x); p = plano(t); q = p.translate(str.maketrans("спбвткаиз", "spbvtkaiz"))
        # Si lo escribio en español corriente, es que se lo decian a otro: «oye, es para aquí», «oye, espera», «esparcí la arena»
        if re.search(r"\b(?:es (?:parte|parec\w*|parej\w*|patri\w*|tarde|carlos)|esparc\w*|espera\w*|espana|espa[cn]\w*|especi\w*|martes)\b", p): return False
        if n < 0.97 and re.search(r"\b(?:es (?:par\w*|para|pati|por|paquit\w*)|paquita|esta\w*|este|esto\w*|marq\w*|parce\w*|pati)\b", p) and not re.search(r"\b(?:es )?parq?[uk]?[iy]\b", p): return False
        if llama(t) or n >= 0.985: return True
        return bool(re.search(r"[szx] ?(?:e ?)?[pbvt] ?[aeiouyr]", q)) and len(t) < 60 and (n > 0.6 or self.parecido(q) > 0.55)

    @staticmethod
    def parecido(p):
        import difflib
        s = re.sub(r"[^a-z]", "", p.replace("qu", "k").replace("c", "k").replace("y", "i").replace("h", "").replace("ll", "i"))
        return max(difflib.SequenceMatcher(None, s, x, False).ratio() for x in ("oiesparki", "eiesparki"))

    def a_la_antigua(self, f, hay):
        """Sin el oido chiquito (falta onnxruntime): con el grande, al terminar cada frase corta."""
        from entiende import llama
        if hay and not self.frase: self.frase = list(self.ult)[-16:]
        elif self.frase: self.frase.append(f)
        if not self.frase or self.quieto < 0.5: return False
        x, self.frase = self.np.concatenate(self.frase), []
        if len(x) > RITMO * 8: return False
        t = self.oido.texto(x)
        if llama(t): self.dicho = t; return True
        return False

    def entero(self):
        """Todo lo de antes, con el llamado incluido: a veces el oido grande entiende mejor la orden si la oye desde el principio."""
        return list(self.ult)[:-3 - len(self.tras or ())]

    @classmethod
    def sin_nombre(cls, t):
        """Quita del comienzo las palabras que mas suenan a «Oye Esparki», escritas como sea."""
        from entiende import llama, plano, sin_llamada
        if llama(t): return sin_llamada(t)
        pal = t.split(); mejor = max(range(1, min(5, len(pal)) + 1), key=lambda k: cls.parecido(plano(" ".join(pal[:k]))), default=0)
        return " ".join(pal[mejor:]) if mejor and cls.parecido(plano(" ".join(pal[:mejor]))) >= 0.5 else t

    def resto(self):
        """Lo ultimo que se oyo, por si la orden ya venia empezando."""
        return list(self.ult)[-3 - len(self.tras or ()):]


def suena(cual):
    """Un sonido corto de Onda, bajito y sin esperar a que termine."""
    try: subprocess.Popen(["pw-play", "--volume", "0.5", f"/usr/share/sounds/Onda/stereo/{cual}.oga"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    except OSError: pass


PASO = 0.065   # el servicio deja pasar uno cada 60 ms


def sobre(muestras, ritmo):
    """Que tan fuerte suena cada trocito, de 0 a 1 comparado con lo mas fuerte de la frase."""
    n = max(1, int(ritmo * PASO)); m = list(muestras); r = [(sum(x * x for x in m[i:i + n]) / len(m[i:i + n])) ** 0.5 for i in range(0, len(m), n)]
    t = max(r + [0.04]); return [min(1.0, x / t) ** 0.75 for x in r]


class Boca:
    def __init__(self):
        self.tts = None; self.usada = 0; self.proceso = None; self.candado = threading.Lock(); self.turno = 0; self.nivel = None   # recibe de 0 a 1 que tan fuerte suena, mientras suena

    def prepara(self):
        if self.tts is None:
            import sherpa_onnx
            d = f"{MODELOS}/piper"; q = os.environ.get("ONDA_VOZ") or _elegida(); e = d
            if q != "onda" and os.path.exists(x := os.path.expanduser(f"~/.local/share/onda/voces/{q}")): d = x
            onnx = next(f for f in sorted(os.listdir(d)) if f.endswith(".onnx"))
            self.tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f"{d}/{onnx}", tokens=f"{d}/tokens.txt", data_dir=f"{e}/espeak-ng-data"), num_threads=hilos())))
        self.usada = time.monotonic(); return self.tts

    def descansa(self):
        if self.tts is None or not justa() or time.monotonic() - self.usada < 300 or not self.candado.acquire(blocking=False): return
        try: self.tts = None
        finally: self.candado.release()
        devuelve()

    def dice(self, texto, ritmo=1.0):
        """Habla frase por frase para empezar pronto. Bloquea hasta terminar; calla() la corta."""
        self.turno += 1; yo = self.turno
        with self.candado:
            for f in [x for x in re.split(r"(?<=[.!?…])\s+", re.sub(r"https?://\S+|[*_#`]", "", texto)) if x.strip()]:
                if yo != self.turno: return
                a = self.prepara().generate(f, sid=0, speed=ritmo)
                if yo != self.turno: return
                b = array.array("h", (int(max(-1, min(1, x)) * 32000) for x in a.samples)).tobytes()
                self.proceso = subprocess.Popen(["paplay", "--raw", "--format=s16le", f"--rate={a.sample_rate}", "--channels=1", "--client-name=Esparki"], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
                if self.nivel: threading.Thread(target=self.mueve, args=(self.proceso, sobre(a.samples, a.sample_rate)), daemon=True).start()
                try: self.proceso.communicate(b, timeout=90)
                except (subprocess.TimeoutExpired, BrokenPipeError): self.proceso.kill()

    def mueve(self, proceso, niveles):
        """Avisa el volumen de cada momento al compas de lo que suena, para la ola de la isla."""
        t0 = time.monotonic() + 0.1   # lo que tarda en salir el primer sonido
        while proceso.poll() is None:
            i = int((time.monotonic() - t0) / PASO)
            if i >= len(niveles): break
            if i >= 0: self.nivel(niveles[i])
            time.sleep(PASO)
        self.nivel(0.0)

    def calla(self):
        self.turno += 1
        if self.proceso and self.proceso.poll() is None: self.proceso.kill()
