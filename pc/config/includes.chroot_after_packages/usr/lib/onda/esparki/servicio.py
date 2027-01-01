#!/usr/bin/python3
"""Esparki, el asistente de Onda. Vive en la sesion y se maneja por D-Bus: la isla, su app y el atajo hablan con el.

Orden de las cosas: oir -> entender sin internet -> si no es una orden conocida, preguntarle al modelo elegido ->
revisar cada accion contra la lista -> confirmar lo delicado -> hacerla -> contestar.
"""
import json, os, queue, re, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dbus, dbus.service
from dbus.mainloop.glib import DBusGMainLoop, threads_init
from gi.repository import GLib
import numpy as np
import dictado, hace, modelos, rutinas, voz
from entiende import corrige, debajo, entiende, llama, plano, sin_llamada
from hace import NoPude

NOMBRE, RUTA = "org.onda.Esparki", "/org/onda/Esparki"
CONF = os.path.expanduser("~/.config/esparki.json")
GUARDA = os.path.expanduser("~/.local/share/esparki")
SI = r"\b(?:si|sip|dale|claro|ok|okey|hazlo|hagale|bueno|listo|confirmo|confirmado|de una|por supuesto|sisas|continua|continue|sigue|siga|prosigue|prosiga|procede|adelante|autorizo|autorizado|permitido|acepto|tienes permiso|esta bien)\b"
# Permiso amplio: vale para el encargo en curso y se vence solo.
TODO = r"^(?!.*\bno (?:te )?(?:autorizo|doy|permito)\b).*(?:\b(?:autorizo|permito|doy permiso|tienes permiso)\b.*\b(?:todo|lo que sea|siempre)\b|\bsin preguntar\w*\b|\bno (?:me )?preguntes (?:mas|nada)\b)"
SI_TODO = r"\b(?:si|dale|haz|hazlo)\b.*\btodo\b"   # solo como respuesta a una pregunta
RATO = 600
NO = r"\b(?:no|nop|cancela|cancelar|dejalo|mejor no|para|nada|olvidalo)\b"
DEFECTO = {"lugar": "", "modelo": "", "habla": True, "llamado": True, "ritmo": 1.0, "debajo": False, "seguida": True}


def lee(ruta, defecto):
    try:
        with open(ruta, encoding="utf-8") as f: return json.load(f)
    except (OSError, ValueError): return defecto


def guarda(ruta, dato):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(os.open(ruta + ".nuevo", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f: json.dump(dato, f, ensure_ascii=False)
    os.replace(ruta + ".nuevo", ruta)


class Esparki(dbus.service.Object):
    def __init__(self, bus):
        super().__init__(dbus.service.BusName(NOMBRE, bus, do_not_queue=True), RUTA)
        self.op = {**DEFECTO, **lee(CONF, {})}
        self.charla = []                       # lo que se le manda al modelo
        self.vista = lee(f"{GUARDA}/charla.json", [])[-200:]
        self.hablado = False; self.escrita = False   # si se contesta con la voz; si se esta charlando por escrito en su app
        self.atenta = False; self.tanda = 0
        self.pendientes = lee(f"{GUARDA}/recordatorios.json", [])
        self.oculto = False; self.permiso = 0   # por debajo; hasta cuando vale «te autorizo a todo»
        self.espera = None                     # accion delicada sin confirmar: [(que, datos)]
        self.oido, self.boca = voz.Oido(), voz.Boca(); self.boca.nivel = self.nivel
        self.corta = threading.Event(); self.oyendo = False
        self.ultimo = ""; self.fase = "nada"; self.t_fase = 0; self.ultimo_nivel = 0
        self.cola = queue.Queue()              # un solo hilo hace las cosas, en orden
        threading.Thread(target=self.trabaja, daemon=True).start()
        threading.Thread(target=self.atento, daemon=True).start()
        GLib.timeout_add_seconds(5, self.reloj)

    # --- hacia afuera ---
    @dbus.service.signal(NOMBRE, signature="s")
    def Cambio(self, d): pass
    @dbus.service.signal(NOMBRE, signature="d")
    def Nivel(self, n): pass
    @dbus.service.signal(NOMBRE, signature="s")
    def Mensaje(self, d): pass

    def pon(self, fase, texto=""):
        self.fase = fase; self.t_fase = time.monotonic()
        if self.oculto and fase not in ("pregunta", "oye", "nada"): return   # por debajo solo aparece si necesita permiso
        GLib.idle_add(self.Cambio, json.dumps({"fase": fase, "texto": texto, "espera": self.atenta, "chat": self.escrita}, ensure_ascii=False))

    def pon_espera(self, si):
        """La isla muestra la esfera apagada solo mientras de verdad oye por si la llaman: quien mira sabe si el microfono esta en uso."""
        if si != self.atenta:
            self.atenta = si; GLib.idle_add(self.Cambio, json.dumps({"fase": "nada" if self.oculto else self.fase, "texto": "", "espera": si, "chat": self.escrita}))

    def nivel(self, n):
        t = time.monotonic()
        if t - self.ultimo_nivel > 0.06: self.ultimo_nivel = t; GLib.idle_add(self.Nivel, float(n))

    def anota(self, quien, texto):
        m = {"quien": quien, "texto": texto, "hora": int(time.time())}
        self.vista = (self.vista + [m])[-200:]; guarda(f"{GUARDA}/charla.json", self.vista)
        GLib.idle_add(self.Mensaje, json.dumps(m, ensure_ascii=False))

    def alerta(self, tipo, titulo, texto=""):
        try:
            hace.llama("org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Alerta", json.dumps({"tipo": tipo, "titulo": titulo, "texto": texto}, ensure_ascii=False))
        except NoPude:
            hace.suelta("notify-send", "-a", "Esparki", "-i", "onda-esparki", "--", titulo, texto)

    # --- el hilo que trabaja ---
    def trabaja(self):
        while True:
            que, dato = self.cola.get()
            try:
                if que == "oye": self.hablado, self.escrita = True, False; self.oye(dato)
                elif que == "llamada":
                    self.hablado, self.escrita = True, False
                    try: self.oye("Dime", trozos=dato[0], antes=dato[1], entero=dato[3])
                    finally: dato[2].set()
                elif que == "dicta": self.escrita = False; self.dicta()
                elif que == "texto":
                    self.hablado, self.escrita = dato["habla"], dato["chat"]; self.procesa(dato["texto"], dato["voz"])
                    if dato["voz"]: self.y_mas()
                else: self.confirma(dato["si"], dato["voz"])
            except NoPude as e:
                self.contesta(str(e), False)
            except Exception as e:
                print("trabaja:", repr(e), flush=True); self.contesta("Algo me falló haciendo eso", False)
            if self.cola.empty() and self.fase != "pregunta":
                fin = time.monotonic() + (1.6 if self.fase == "habla" else min(9, 2.5 + len(self.ultimo) / 15) if self.fase == "dice" and not self.escrita else 0)
                while self.cola.empty() and self.fase != "nada" and time.monotonic() < fin: time.sleep(0.05)
                if self.cola.empty() and self.fase != "pregunta": self.pon("nada"); self.oculto = False

    def oye(self, saludo="", sigue=False, trozos=None, antes=(), entero=()):
        """Escucha una frase y la atiende; lo que va entendiendo se ve en la isla. Se rinde a los ocho segundos de silencio."""
        if not voz.hay(): raise NoPude("Falta la voz en esta instalación. Puedes escribirme en mi app")
        self.boca.calla(); self.corta.clear(); self.oyendo = True; self.pon("oye", saludo)
        threading.Thread(target=self.oido.calienta, daemon=True).start()   # el modelo se carga mientras se habla
        try:
            mic = trozos or self.oido.trozos(self.corta.is_set, self.nivel)
            ve = lambda t: self.oyendo and self.fase == "oye" and len(t) > 3 and self.pon("oye", t)
            t = self.oido.una(mic, antes=antes, espera=30 if self.espera else 5 if sigue else 8, mientras=ve)   # una confirmacion se espera con calma
            if trozos and t is not None:
                limpia = lambda t: re.sub(r"^\W*(?:(?:es)?par)?(?:ki|qui|quí|key|ky)\b\W*", "", t, flags=re.I)      # la cola de «Esparki», si alcanzo a entrar
                def completa():      # pegada al llamado se pierde la primera palabra, o todo: se prueba oyendola desde el principio
                    return corrige(voz.Llamador.sin_nombre(self.oido.texto(np.concatenate([*entero, *self.oido.ultimas])))) if entero and self.oido.ultimas else ""
                t = corrige(limpia(t))
                if len(re.sub(r"\W", "", t)) < 3:
                    t = completa()
                    if len(re.sub(r"\W", "", t)) < 4:      # era solo el llamado: la orden viene despues, o ya empezaba
                        t = self.oido.una(mic, antes=self.oido.ultimas[-16:], espera=6, mientras=ve); t = corrige(limpia(t)) if t else t
                elif not entiende(t):
                    u = completa()
                    if entiende(u) or len(u) > len(t) + 3: t = u
        except OSError: raise NoPude("No encontré el micrófono") from None
        finally: self.oyendo = False
        if self.corta.is_set(): return
        if t and not trozos and not entiende(t) and entiende(u := corrige(voz.Llamador.sin_nombre(t))): t = u      # dijo su nombre otra vez, y salio mal escrito
        if t is None and (sigue or trozos): return      # no quiso decir nada mas: se despide callado
        if t is None:
            self.contesta("No te oí. Revisa el micrófono en Ajustes", False) if self.espera is None else self.confirma(False, True); return
        if not t:
            if not sigue: self.contesta("No te entendí, ¿me lo repites?", True)
            return
        if sigue and re.fullmatch(r"(?:no|nada|nada mas|no gracias|gracias|eso es todo|listo|ya|chao|adios)(?: gracias)?(?: esparki)?", sin_llamada(t)): return
        self.procesa(t, True)
        self.y_mas()

    def dicta(self):
        """Escribe lo que se hable en la casilla donde esta el cursor, hasta que se apague, se calle un rato o diga «para de escribir»."""
        if not voz.hay(): raise NoPude("Falta la voz en esta instalación")
        self.boca.calla(); self.corta.clear(); self.oyendo = True; self.pon("dicta", "Habla, yo escribo")
        threading.Thread(target=self.oido.calienta, daemon=True).start()
        try: dictado.corre(self.oido, self.oido.trozos(self.corta.is_set, self.nivel), self.corta.is_set, lambda t: self.fase == "dicta" and self.pon("dicta", t), self.alerta)
        except OSError: self.alerta("cuidado", "No encontré el micrófono", "Revísalo en Ajustes, Sonido")
        finally: self.oyendo = False; self.pon("nada")

    def y_mas(self):
        """Charla seguida: tras contestar deja el oido abierto unos segundos, sin que haya que volver a llamarla."""
        if self.op["seguida"] and self.op["habla"] and self.espera is None and not self.oculto and not self.corta.is_set() and self.cola.empty() and self.fase in ("habla", "listo"): self.oye("¿Algo más?", True)

    def procesa(self, t, con_voz=False):
        t = t.strip()[:2000]; self.tanda += 1; yo = self.tanda; self.anota("tu", t); self.pon("piensa", "" if self.escrita else t); p = sin_llamada(t)
        if re.search(TODO, p) or self.espera is not None and re.search(SI_TODO, p) and not entiende(t):
            self.permiso = time.monotonic() + RATO
            if self.espera is not None: return self.confirma(True, con_voz)
            if len(p.split()) <= 7: return self.contesta("Listo, por diez minutos no te pregunto. Di «vuelve a preguntar» cuando quieras")
        if re.search(r"\bvuelve a preguntar\w*\b|\bya no te autorizo\b|\bquita el permiso\b", p):
            self.permiso = 0; return self.contesta("Vuelvo a preguntarte antes de cada cosa delicada")
        if re.search(r"\b(?:vuelve a mostrar\w*|muestrame (?:todo|lo que haces)|ya no por debajo)\b", p):
            self.op["debajo"] = False; guarda(CONF, self.op); return self.contesta("Te muestro lo que voy haciendo")
        t, tapado, siempre = debajo(t); p = sin_llamada(t)
        if siempre:
            self.op["debajo"] = True; guarda(CONF, self.op); return self.contesta("Desde ahora trabajo por debajo y solo aparezco si necesito permiso")
        self.oculto = tapado or self.op["debajo"] or self.espera is not None and self.oculto   # el «si» sigue el mismo encargo
        if self.espera is not None:
            if re.search(NO, p) and not entiende(t): return self.confirma(False, con_voz)
            if re.search(SI, p) and len(p.split()) <= 7: return self.confirma(True, con_voz)
            self.espera = None
        ru = rutinas.de(t)
        if ru:      # una rutina es la suma de frases que ya sabe hacer; lo delicado igual pregunta
            acciones = [x for f in ru["pasos"] for x in (entiende(f) or [])]
            if acciones: return self.ejecuta(acciones, "", con_voz)
        acciones, dice = entiende(t), ""
        if not acciones and p:
            lugar, modelo = self.op["lugar"], self.op["modelo"]
            if (not lugar or not modelo) and modelos.con_frecuencia(): lugar, modelo = "frecuencia", "esparki"      # quien entro con su cuenta ya tiene con quien conversar
            if not lugar or not modelo:
                self.espera = [("buscar", {"que": sin_llamada(t) and re.sub(r"^\W*(?:oye\W+)?(?:esparki|sparky)\W+", "", t, flags=re.I), "sitio": "google"})]
                return self.pregunta("Eso no lo sé hacer solo. ¿Lo busco en Google?", con_voz)
            self.charla = (self.charla + [{"role": "user", "content": t}])[-16:]
            while self.charla and self.charla[0]["role"] != "user": self.charla.pop(0)
            try:
                dice, acciones = modelos.piensa(lugar, modelo, self.charla)
            except NoPude:
                self.charla.pop()
                if yo != self.tanda: return
                raise
            if yo != self.tanda:      # la persona le dijo que parara mientras pensaba
                self.charla.pop(); return
            self.charla.append({"role": "assistant", "content": json.dumps({"decir": dice, "acciones": [{"accion": q, **{k: v for k, v in d.items() if k != "accion"}} for q, d in acciones]}, ensure_ascii=False)})
        self.ejecuta(acciones, dice, con_voz)

    def ejecuta(self, acciones, dice, con_voz, confirmado=False):
        hechas = []
        for i, (que, d) in enumerate(acciones):
            d = d if confirmado and i == 0 else hace.revisa(que, d)
            if d is None:
                hechas.append("Una parte no la pude hacer"); continue
            if que == "calla":
                self.boca.calla(); return self.pon("nada")
            if que in hace.DELICADAS and not (confirmado and i == 0):
                q = hace.pregunta(que, d)
                if q and (que == "papelera" or time.monotonic() >= self.permiso):   # borrar para siempre se pregunta siempre
                    self.espera = [(que, d), *acciones[i + 1:]]
                    return self.pregunta(" ".join([*hechas, q]), con_voz)
            if self.oculto and que in ("abrir", "buscar", "poner", "web", "carpeta", "ajustes", "virus", "actualiza"):
                try: hace.esconde_lo_que_abra()
                except NoPude: pass
            if que in ("instalar", "desinstalar"): self.pon("piensa", ("Instalando " if que == "instalar" else "Quitando ") + d.get("nombre", d["app"]))
            hechas.append(self.temporizador(**d) if que == "temporizador" else self.recuerda(**d) if que == "recuerda" else hace.haz(que, d))
            if que in ("instalar", "desinstalar"): self.alerta("bien", hechas[-1])
        # Si el modelo ya dijo algo se usa eso, salvo que la respuesta tenga un dato que el no conoce.
        datos = [h for (q, _), h in zip(acciones, hechas) if q in ("dato", "cuenta") or q == "medios" and h.startswith("Suena")]
        self.contesta(" ".join([dice, *datos]) if dice else ". ".join(hechas) or "Dime qué necesitas")

    def pregunta(self, q, con_voz):
        self.anota("esparki", q); self.pon("pregunta", q)
        if con_voz or self.oculto and not self.escrita:   # por debajo no hay ventana que mirar: se pregunta y se responde hablando
            self.hablado = True; self.habla(q); self.cola.put(("oye", q))

    def confirma(self, si, con_voz=False):
        e, self.espera = self.espera, None
        if not e: return
        if not si: return self.contesta("Listo, no hago nada")
        self.ejecuta(e, "", con_voz, True)

    def contesta(self, t, repite=False):
        self.anota("esparki", t)
        if self.oculto:
            self.alerta("bien", "Esparki terminó" if len(t) > 70 else t, t if len(t) > 70 else ""); return
        self.ultimo = t
        if not self.hablado or not self.op["habla"]: self.pon("dice", t); return      # a lo escrito se contesta escrito
        self.pon("habla", t); self.habla(t)
        if repite: self.cola.put(("oye", ""))

    def habla(self, t):
        if not self.op["habla"] or not voz.hay(): return
        try: self.boca.dice(t, self.op["ritmo"])
        except OSError as e: print("boca:", e, flush=True)

    # --- «Oye Esparki»: espera apagada en la isla, atiende y vuelve a esperar. Se apaga en su app, Voz ---
    def descansan(self): self.oido.descansa(); self.boca.descansa()
    def atento(self):
        if voz.hay():
            if (not voz.justa() or self.oido.lento) and voz.libre() > 3.5: self.oido.calienta()      # con memoria de sobra, el oido queda listo desde que se entra
            else: time.sleep(25); self.oido.a_mano()      # primero que termine de encender lo demas
        while True:
            if not self.op["llamado"] or not voz.hay() or self.fase != "nada":
                if not self.op["llamado"]: self.pon_espera(False)
                self.descansan(); time.sleep(0.2 if self.op["llamado"] else 1); continue
            self.pon_espera(True); mio = False; casi = [False]; van = 0; tr = None; t0 = time.monotonic()
            try:
                lla = self.lla = getattr(self, "lla", None) or voz.Llamador(self.oido); lla.limpia()
                def pronto(): casi[0] = True; self.corta.clear(); self.pon("oye", "Dime"); voz.suena("bell")
                lla.pronto = pronto; tr = self.oido.trozos(lambda: self.corta.is_set() if mio or casi[0] else not self.op["llamado"] or self.fase != "nada", lambda n: mio and self.nivel(n))
                for f in tr:
                    if lla.oye(f): mio = True; break
                    if casi[0]: casi[0] = False; self.pon("nada"); lla.limpia()      # no era con ella
                    van += 1
                    if van % 300 == 0: self.descansan()
                if mio and lla.dicho: self.pon("piensa"); self.cola.put(("texto", {"texto": lla.dicho, "voz": True, "habla": True, "chat": False}) if sin_llamada(lla.dicho) else ("oye", "Dime"))
                elif mio:      # el mismo microfono sigue abierto: la orden puede venir pegada al llamado
                    if not casi[0]: self.corta.clear(); self.pon("oye", "Dime"); voz.suena("bell")
                    hecho = threading.Event(); self.cola.put(("llamada", (tr, lla.resto(), hecho, lla.entero()))); hecho.wait(60)
            except Exception as e:
                print("atento:", repr(e), flush=True); self.pon_espera(False); time.sleep(1.5)
            finally:
                try: tr and tr.close()      # suelta el microfono
                except ValueError: pass
            if not mio and self.fase == "nada" and time.monotonic() - t0 < 2: time.sleep(3)      # sin microfono: no insistir a cada rato

    # --- tiempo ---
    def temporizador(self, min):
        hace.llama("org.onda.Isla", "/org/onda/Isla", "org.onda.Isla", "Tiempo", float(min))
        return f"Temporizador de {min:g} minuto{'s' * (min != 1)}" if min >= 1 else f"Temporizador de {round(min * 60)} segundos"

    def recuerda(self, que, min):
        self.pendientes.append({"que": que, "cuando": time.time() + min * 60}); guarda(f"{GUARDA}/recordatorios.json", self.pendientes)
        return f"Te lo recuerdo en {min:g} minuto{'s' * (min != 1)}" if min < 60 else f"Te lo recuerdo en {min / 60:.2g} hora{'s' * (min != 60)}".replace(".", ",")

    def reloj(self):
        ya = [r for r in self.pendientes if r["cuando"] <= time.time()]
        if ya:
            self.pendientes = [r for r in self.pendientes if r not in ya]; guarda(f"{GUARDA}/recordatorios.json", self.pendientes)
            for r in ya: threading.Thread(target=lambda q=r["que"]: (self.alerta("reloj", "Recordatorio", q), self.fase == "nada" and self.op["habla"] and voz.hay() and self.boca.dice("Recuerda: " + q)), daemon=True).start()
        return True

    # --- lo que se puede pedir ---
    @dbus.service.method(NOMBRE)
    def Escucha(self):
        """El atajo: empieza a oir; si ya oye o habla, se calla."""
        if self.oyendo or self.fase in ("oye", "habla", "pregunta", "dice", "dicta"):
            self.corta.set(); self.boca.calla(); self.espera = None; self.pon("nada")
        elif self.fase == "nada":
            self.pon("oye"); self.cola.put(("oye", ""))

    def manda(self, t, habla=False, chat=False):
        self.boca.calla()
        if self.oyendo: self.corta.set()
        self.cola.put(("texto", {"texto": str(t), "voz": False, "habla": habla, "chat": chat}))

    @dbus.service.method(NOMBRE, in_signature="s")
    def Texto(self, t):
        """Lo que se le escribe desde el buscador o la consola: contesta escrito, en la isla."""
        self.manda(t)

    @dbus.service.method(NOMBRE, in_signature="s")
    def Rutina(self, t): self.manda(t, habla=True)

    @dbus.service.method(NOMBRE, in_signature="s")
    def Escribe(self, t):
        """Lo que se le escribe en su chat: la respuesta se queda en el chat."""
        self.manda(t, chat=True)

    @dbus.service.method(NOMBRE, out_signature="b")
    def Dicta(self):
        """Prende y apaga el dictado. Devuelve si quedo prendido."""
        if self.fase == "dicta": self.corta.set(); return False
        self.boca.calla()
        if self.oyendo: self.corta.set()
        self.fase = "dicta"; self.cola.put(("dicta", None)); return True

    @dbus.service.method(NOMBRE)
    def Para(self):
        """Deja de pensar lo que se le pidio."""
        self.tanda += 1; self.boca.calla(); self.corta.set()
        if self.fase in ("piensa", "dice", "habla"): self.pon("nada")

    @dbus.service.method(NOMBRE, in_signature="s")
    def Lee(self, t):
        """Lee en voz alta un mensaje del chat; con vacio se calla."""
        self.boca.calla()
        if str(t) and voz.hay(): threading.Thread(target=self.boca.dice, args=(str(t)[:4000], self.op["ritmo"]), daemon=True).start()

    @dbus.service.method(NOMBRE, in_signature="b")
    def Confirma(self, si):
        self.corta.set(); self.boca.calla(); self.cola.put(("si", {"si": bool(si), "voz": False}))

    # Las conversaciones de antes quedan guardadas en su carpeta, solo para la persona
    def aparta(self):
        """Guarda la conversacion que esta abierta entre las de antes."""
        dicho = next((m["texto"] for m in self.vista if m["quien"] == "tu"), "")
        if dicho:
            l = lee(f"{GUARDA}/charlas.json", []); l = [x for x in l if x["id"] != self.vista[0]["hora"]]
            guarda(f"{GUARDA}/charlas.json", [{"id": self.vista[0]["hora"], "titulo": dicho[:60], "hora": self.vista[-1]["hora"], "l": self.vista}, *l][:60])

    def abre(self, l):
        self.tanda += 1; self.vista = l; guarda(f"{GUARDA}/charla.json", l)
        self.charla = [{"role": "user" if m["quien"] == "tu" else "assistant", "content": m["texto"]} for m in l][-16:]

    @dbus.service.method(NOMBRE)
    def Nueva(self): self.aparta(); self.abre([])

    @dbus.service.method(NOMBRE, out_signature="s")
    def Charlas(self): return json.dumps([{k: x[k] for k in ("id", "titulo", "hora")} for x in lee(f"{GUARDA}/charlas.json", [])], ensure_ascii=False)

    @dbus.service.method(NOMBRE, in_signature="s")
    def Retoma(self, i):
        x = next((x for x in lee(f"{GUARDA}/charlas.json", []) if x["id"] == int(i)), None)
        if x:
            self.aparta(); guarda(f"{GUARDA}/charlas.json", [y for y in lee(f"{GUARDA}/charlas.json", []) if y["id"] != int(i)]); self.abre(x["l"])

    @dbus.service.method(NOMBRE, in_signature="s")
    def Borra(self, i): guarda(f"{GUARDA}/charlas.json", [x for x in lee(f"{GUARDA}/charlas.json", []) if x["id"] != int(i)])

    @dbus.service.method(NOMBRE)
    def Olvida(self):
        self.abre([]); guarda(f"{GUARDA}/charlas.json", [])

    @dbus.service.method(NOMBRE, out_signature="s")
    def Estado(self):
        return json.dumps({**self.op, "fase": self.fase, "espera": self.atenta, "frecuencia": modelos.con_frecuencia(), "voz": voz.hay(), "charla": self.vista, "recordatorios": self.pendientes, "lugares": [{"id": k, "nombre": v["nombre"], "claves": v["claves"]} for k, v in modelos.LUGARES.items()]}, ensure_ascii=False)

    @dbus.service.method(NOMBRE, in_signature="ss", out_signature="s")
    def Opcion(self, k, v):
        k, v = str(k), json.loads(str(v))
        if k not in DEFECTO or type(v) is not type(DEFECTO[k]) and not (k == "ritmo" and isinstance(v, (int, float))): return "no"
        if k == "lugar" and v not in ("", *modelos.LUGARES): return "no"
        if k == "lugar" and v != self.op["lugar"]: self.op["modelo"] = ""; self.charla = []
        self.op[k] = max(0.7, min(1.5, v)) if k == "ritmo" else v; guarda(CONF, self.op); return "ok"

    def aparte(self, f, bien, mal):
        def h():
            try: r = json.dumps(f(), ensure_ascii=False)
            except NoPude as e: r = json.dumps({"error": str(e)}, ensure_ascii=False)
            except Exception as e: print("aparte:", repr(e), flush=True); r = json.dumps({"error": "Algo falló"})
            GLib.idle_add(bien, r)
        threading.Thread(target=h, daemon=True).start()

    @dbus.service.method(NOMBRE, in_signature="ss", out_signature="s", async_callbacks=("bien", "mal"))
    def Conecta(self, lugar, clave, bien, mal):
        """Prueba la clave pidiendo la lista de modelos y solo entonces la guarda. Con clave vacia usa la guardada."""
        lugar, clave = str(lugar), str(clave).strip()
        def f():
            if lugar not in modelos.LUGARES or not clave.isascii() or len(clave) > 400: raise NoPude("Esa clave no se ve bien")
            l = modelos.lista(lugar, clave or None)
            if clave: modelos.clave(lugar, clave)
            return {"modelos": l}
        self.aparte(f, bien, mal)

    @dbus.service.method(NOMBRE, in_signature="s", out_signature="s", async_callbacks=("bien", "mal"))
    def Desconecta(self, lugar, bien, mal):
        if self.op["lugar"] == str(lugar): self.op.update(lugar="", modelo=""); guarda(CONF, self.op)
        self.aparte(lambda: {"ok": modelos.clave(str(lugar), "") == ""}, bien, mal)


def main():
    threads_init()   # se usa D-Bus desde varios hilos: sin esto se puede quedar trabado
    DBusGMainLoop(set_as_default=True)
    try: Esparki(dbus.SessionBus())
    except dbus.exceptions.NameExistsException: return 0
    GLib.MainLoop().run()


if __name__ == "__main__":
    sys.exit(main())
