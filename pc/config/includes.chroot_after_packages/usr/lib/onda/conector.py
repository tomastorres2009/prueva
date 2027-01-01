"""El unico lugar de Onda que habla con el servidor de Frecuencia. Si /etc/onda/cuenta.json dice "conectada": false, nada sale de la PC.

Se apoya en lo que Frecuencia ya tenia, para no repetir nada:
  entra      funcion comunidad-entrar     usuario, numero o correo; con su tope de intentos y sin decir que cuentas existen
  equipos    tabla known_devices          la misma lista de Ajustes, Dispositivos vinculados; al anotarse, Frecuencia avisa al celular
  quita      desvincular_dispositivo      cierra la sesion de ese aparato
Y dos cosas propias (pc/conectar/frecuencia.sql):
  perfil     funcion onda_perfil          {nombre, usuario, foto, activa}
  sube/baja  tabla onda_ajustes           un paquete por persona (RLS)
  esparki    funcion asistente            el mismo Esparki de la app, con la sesion de la persona y su tope de mensajes
"""
import base64, json, time, urllib.error, urllib.parse, urllib.request
DONDE = "/etc/onda/cuenta.json"


class NoConectada(Exception): pass
class Falla(Exception): pass
class Rechazo(Falla): pass     # el servidor dijo que no
class Cerrada(Falla): pass     # la sesion ya no existe: hay que entrar de nuevo


def datos(donde=DONDE):
    try:
        with open(donde) as f: d = json.load(f)
    except (OSError, ValueError): d = {}
    s = str(d.get("servidor") or "").rstrip("/")
    # Una clave viajando sin cifrar no se acepta. Solo el servidor de prueba de esta misma PC puede ir por http.
    segura = s.startswith("https://") or s.startswith("http://127.0.0.1:")
    return {"conectada": bool(d.get("conectada")) and segura and bool(d.get("clave_publica")), "servidor": s, "clave": str(d.get("clave_publica") or ""), "crear": str(d.get("crear") or "")}


class Conector:
    def __init__(self, sesion=None, donde=DONDE):
        self.d = datos(donde); self.s = sesion or {}; self.cambio = False

    def _pide(self, que, ruta, cuerpo=None, con_sesion=True, extra=None, espera=20):
        if not self.d["conectada"]: raise NoConectada
        if con_sesion: self._fresca()
        c = {"apikey": self.d["clave"], "Authorization": "Bearer " + (self.s["acceso"] if con_sesion else self.d["clave"]), "Content-Type": "application/json", **(extra or {})}
        r = urllib.request.Request(self.d["servidor"] + ruta, None if cuerpo is None else json.dumps(cuerpo).encode(), c, method=que)
        try:
            with urllib.request.urlopen(r, timeout=espera) as x: t = x.read(4_000_000)
        except urllib.error.HTTPError as e:
            if e.code in (400, 401, 403): raise Rechazo("El usuario o la contraseña no coinciden. Si entras a Frecuencia con Google, ponle antes una contraseña a tu cuenta" if not con_sesion else "Frecuencia no lo permitió. Cierra sesión y entra otra vez") from None
            if e.code == 429:
                try: d = str(json.loads(e.read(20000)).get("error") or "")
                except (ValueError, AttributeError, OSError): d = ""
                raise Falla(d[:200] or "Demasiados intentos. Espera un momento") from None
            raise Falla("Frecuencia no pudo hacerlo ahora") from None
        except (urllib.error.URLError, TimeoutError, OSError): raise Falla("No hay conexión con Frecuencia") from None
        try: return json.loads(t) if t.strip() else None
        except ValueError: raise Falla("Frecuencia contestó algo que no entendí") from None

    def _toma(self, r):
        if not isinstance(r, dict) or not r.get("access_token"): raise Falla("El usuario o la contraseña no coinciden")
        self.s = {"acceso": r["access_token"], "repuesto": r.get("refresh_token", ""), "vence": time.time() + int(r.get("expires_in") or 3600), "id": (r.get("user") or {}).get("id") or self.s.get("id", "")}; self.cambio = True

    def _fresca(self):
        if not self.s.get("acceso"): raise Falla("No has entrado con tu cuenta")
        if self.s.get("vence", 0) >= time.time() + 60: return
        try: r = self._pide("POST", "/auth/v1/token?grant_type=refresh_token", {"refresh_token": self.s.get("repuesto")}, False)
        except Rechazo: self.olvida(); raise Cerrada("Tu sesión se cerró. Entra otra vez") from None
        self._toma(r)

    def entra(self, quien, clave):
        self._toma(self._pide("POST", "/functions/v1/comunidad-entrar", {"usuario": quien.strip(), "clave": clave}, False))

    def olvida(self): self.s = {}; self.cambio = True
    def sal(self, equipo=""):
        try:
            if equipo: self._pide("DELETE", "/rest/v1/known_devices?fingerprint=eq." + urllib.parse.quote(equipo, safe=""))
            self._pide("POST", "/auth/v1/logout?scope=local", {})
        except (Falla, NoConectada): pass   # sin internet igual se sale de esta PC
        self.olvida()

    def yo(self):
        """El dueño de la sesion, leido de su propio pase. No decide permisos: eso lo hace el servidor."""
        try: p = self.s["acceso"].split(".")[1]; return str(json.loads(base64.urlsafe_b64decode(p + "=" * (-len(p) % 4)))["sub"])
        except (KeyError, IndexError, ValueError, TypeError): raise Falla("Frecuencia contestó algo que no entendí") from None
    def perfil(self): return self._pide("POST", "/rest/v1/rpc/onda_perfil", {}) or {}
    def equipos(self): return self._pide("GET", "/rest/v1/known_devices?select=id,fingerprint,nombre,descripcion,ultima_vez&order=ultima_vez.desc&limit=50") or []
    def anota(self, equipo, nombre, modelo):
        self._pide("POST", "/rest/v1/known_devices?on_conflict=user_id,fingerprint", {"user_id": self.yo(), "fingerprint": equipo, "nombre": nombre, "descripcion": f"Onda en {modelo or 'computadora'} (Linux)"[:80],
            "ultima_vez": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, extra={"Prefer": "resolution=merge-duplicates,return=minimal"})
    def esparki(self, cuerpo):
        """Lo que se conversa va en un sobre cerrado para la IA (ECDH P-256, HKDF, AES-GCM), igual que lo manda la app: ni lo que queda en el camino lo puede leer."""
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric import ec
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        from cryptography.hazmat.primitives.kdf.hkdf import HKDF
        import os
        num = lambda t: int.from_bytes(base64.urlsafe_b64decode(str(t) + "=" * (-len(str(t)) % 4)), "big"); b64u = lambda n: base64.urlsafe_b64encode(n.to_bytes(32, "big")).rstrip(b"=").decode()
        l = self._pide("GET", "/functions/v1/ia-llave") or {}
        try: suya = ec.EllipticCurvePublicNumbers(num(l["x"]), num(l["y"]), ec.SECP256R1()).public_key()
        except (KeyError, ValueError, TypeError): raise Falla("Esparki no está disponible ahora") from None
        mia = ec.generate_private_key(ec.SECP256R1()); n = mia.public_key().public_numbers(); t = int(time.time() * 1000)
        k = AESGCM(HKDF(hashes.SHA256(), 32, b"\0" * 32, b"frecuencia-sobre-ia-v1").derive(mia.exchange(ec.ECDH(), suya))); iv = os.urandom(12)
        ct = k.encrypt(iv, json.dumps(cuerpo, ensure_ascii=False).encode(), f"pedido|asistente|{t}".encode())
        r = self._pide("POST", "/functions/v1/asistente", {"sobre": {"v": 1, "k": l.get("kid"), "t": t, "epk": {"x": b64u(n.x), "y": b64u(n.y)}, "iv": base64.b64encode(iv).decode(), "ct": base64.b64encode(ct).decode()}}, espera=70) or {}
        if "sobre" in r:
            try: r = json.loads(k.decrypt(base64.b64decode(r["sobre"]["iv"]), base64.b64decode(r["sobre"]["ct"]), f"respuesta|asistente|{t}".encode()))
            except Exception: raise Falla("Frecuencia contestó algo que no entendí") from None
        if r.get("error"): raise Falla(str(r["error"])[:200])
        return r
    def quita(self, i): self._pide("POST", "/rest/v1/rpc/desvincular_dispositivo", {"p_id": str(i)})
    def sube(self, paquete): self._pide("POST", "/rest/v1/onda_ajustes?on_conflict=dueno", {"paquete": paquete}, extra={"Prefer": "resolution=merge-duplicates,return=minimal"})
    def baja(self):
        r = self._pide("GET", "/rest/v1/onda_ajustes?select=paquete,cambio&limit=1"); return r[0] if r else None
