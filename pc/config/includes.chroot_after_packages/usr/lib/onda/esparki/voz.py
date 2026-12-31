"""Oido y voz de Esparki, todo dentro de la PC: el audio no sale a internet ni se guarda en disco."""
import array, os, re, select, subprocess, sys, threading, time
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


class Oido:
    def __init__(self):
        self.escribe = None; self.candado = threading.Lock(); self.usado = 0

    def _modelo(self):
        if self.escribe is None:
            import sherpa_onnx
            w = f"{MODELOS}/oido"
            self.escribe = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f"{w}/encoder.int8.onnx", decoder=f"{w}/decoder.int8.onnx", joiner=f"{w}/joiner.int8.onnx", tokens=f"{w}/tokens.txt", model_type="nemo_transducer", num_threads=hilos())
        self.usado = time.monotonic()
        return self.escribe

    def calienta(self):
        with self.candado: self._modelo()

    def descansa(self, segundos=600):
        """Suelta la memoria del modelo si hace rato que nadie habla."""
        with self.candado:
            if self.escribe is not None and time.monotonic() - self.usado > segundos: self.escribe = None

    def texto(self, muestras):
        with self.candado:
            r = self._modelo(); s = r.create_stream(); s.accept_waveform(RITMO, [0.0] * 4800 + list(muestras) + [0.0] * 6400); r.decode_stream(s)
            t = re.sub(r"\[.*?\]|\(.*?\)|♪", "", s.result.text).strip()
        return t if re.search(r"\w", t) else ""

    @staticmethod
    def detector(silencio=0.7, tope=12):
        import sherpa_onnx
        c = sherpa_onnx.VadModelConfig(); c.silero_vad.model = f"{MODELOS}/silero_vad.onnx"; c.silero_vad.threshold = 0.5
        c.silero_vad.min_silence_duration = silencio; c.silero_vad.min_speech_duration = 0.2; c.silero_vad.max_speech_duration = tope; c.sample_rate = RITMO; c.num_threads = 1
        return sherpa_onnx.VoiceActivityDetector(c, buffer_size_in_seconds=30)

    def frases(self, corta, nivel=None, silencio=0.7, tope=12, fuente=None):
        """Va entregando cada frase oida (muestras). Termina cuando corta() es verdad."""
        v = self.detector(silencio, tope)
        p = subprocess.Popen(fuente or ["parec", "--format=s16le", f"--rate={RITMO}", "--channels=1", "--latency-msec=50", "--client-name=Esparki"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        resto = b""; pico = 0.03
        try:
            while not corta():
                if not select.select([p.stdout], [], [], 0.25)[0]: continue   # sin señal: se vuelve a mirar si hay que parar
                b = os.read(p.stdout.fileno(), 1024 - len(resto))
                if not b: break
                resto += b
                if len(resto) < 1024: continue
                b, resto = resto, b""
                a = array.array("h", b); f = [x / 32768 for x in a]
                # Muchos microfonos de notebook llegan muy bajitos: se sube hasta 12 veces, segun lo mas fuerte de los ultimos segundos
                pico = max(pico * 0.997, max(map(abs, f))); g = min(12.0, max(1.0, 0.35 / max(pico, 0.004))); f = [x * g for x in f] if g > 1 else f
                if nivel: nivel(min(1.0, (sum(x * x for x in f) / len(f)) ** 0.5 * 9))
                v.accept_waveform(f)
                while not v.empty():
                    m = list(v.front.samples); v.pop(); yield m
            v.flush()
            while not v.empty() and not corta():
                m = list(v.front.samples); v.pop(); yield m
        finally:
            p.kill(); p.wait()


PASO = 0.065   # el servicio deja pasar uno cada 60 ms


def sobre(muestras, ritmo):
    """Que tan fuerte suena cada trocito, de 0 a 1 comparado con lo mas fuerte de la frase."""
    n = max(1, int(ritmo * PASO)); m = list(muestras); r = [(sum(x * x for x in m[i:i + n]) / len(m[i:i + n])) ** 0.5 for i in range(0, len(m), n)]
    t = max(r + [0.04]); return [min(1.0, x / t) ** 0.75 for x in r]


class Boca:
    def __init__(self):
        self.tts = None; self.proceso = None; self.candado = threading.Lock(); self.turno = 0; self.nivel = None   # recibe de 0 a 1 que tan fuerte suena, mientras suena

    def prepara(self):
        if self.tts is None:
            import sherpa_onnx
            d = f"{MODELOS}/piper"; q = os.environ.get("ONDA_VOZ") or _elegida(); e = d
            if q != "onda" and os.path.exists(x := os.path.expanduser(f"~/.local/share/onda/voces/{q}")): d = x
            onnx = next(f for f in sorted(os.listdir(d)) if f.endswith(".onnx"))
            self.tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f"{d}/{onnx}", tokens=f"{d}/tokens.txt", data_dir=f"{e}/espeak-ng-data"), num_threads=hilos())))
        return self.tts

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
