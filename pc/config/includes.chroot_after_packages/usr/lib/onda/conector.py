"""El unico lugar de Onda que habla con el servidor de Frecuencia.

Mientras /etc/onda/cuenta.json diga "conectada": false, todo contesta NoConectada y nada sale de la PC.
Para enchufarla: poner el servidor y la clave publica en ese archivo, y del lado del servidor lo que esta en
pc/conectar/frecuencia.sql. Las pantallas y cuenta.py no cambian.

Que necesita cada cosa:
  entra      auth/v1/token (correo) o la funcion onda_entra (usuario o numero de 9 cifras)
  perfil     funcion onda_perfil         -> {nombre, usuario, foto}
  equipos    tabla onda_equipos          -> cada quien ve solo los suyos (RLS)
  sube/baja  tabla onda_ajustes          -> un paquete por persona (RLS)
"""
import json, time, urllib.error, urllib.parse, urllib.request
DONDE = "/etc/onda/cuenta.json"


class NoConectada(Exception): pass
class Falla(Exception): pass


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

    def _pide(self, que, ruta, cuerpo=None, con_sesion=True, extra=None):
        if not self.d["conectada"]: raise NoConectada
        if con_sesion: self._fresca()
        c = {"apikey": self.d["clave"], "Authorization": "Bearer " + (self.s["acceso"] if con_sesion else self.d["clave"]), "Content-Type": "application/json", **(extra or {})}
        r = urllib.request.Request(self.d["servidor"] + ruta, None if cuerpo is None else json.dumps(cuerpo).encode(), c, method=que)
        try:
            with urllib.request.urlopen(r, timeout=20) as x: t = x.read(4_000_000)
        except urllib.error.HTTPError as e:
            if e.code in (400, 401, 403): raise Falla("El usuario o la contraseña no coinciden" if not con_sesion else "Tu sesión venció. Entra otra vez") from None
            if e.code == 429: raise Falla("Demasiados intentos. Espera un momento") from None
            raise Falla("Frecuencia no pudo hacerlo ahora") from None
        except (urllib.error.URLError, TimeoutError, OSError): raise Falla("No hay conexión con Frecuencia") from None
        try: return json.loads(t) if t.strip() else None
        except ValueError: raise Falla("Frecuencia contestó algo que no entendí") from None

    def _toma(self, r):
        if not isinstance(r, dict) or not r.get("access_token"): raise Falla("El usuario o la contraseña no coinciden")
        self.s = {"acceso": r["access_token"], "repuesto": r.get("refresh_token", ""), "vence": time.time() + int(r.get("expires_in") or 3600), "id": (r.get("user") or {}).get("id") or self.s.get("id", "")}; self.cambio = True

    def _fresca(self):
        if not self.s.get("acceso"): raise Falla("No has entrado con tu cuenta")
        if self.s.get("vence", 0) < time.time() + 60: self._toma(self._pide("POST", "/auth/v1/token?grant_type=refresh_token", {"refresh_token": self.s.get("repuesto")}, False))

    def entra(self, quien, clave):
        quien = quien.strip()
        if "@" in quien: r = self._pide("POST", "/auth/v1/token?grant_type=password", {"email": quien, "password": clave}, False)
        else: r = self._pide("POST", "/functions/v1/onda_entra", {"quien": quien, "clave": clave}, False)
        self._toma(r)

    def sal(self):
        try: self._pide("POST", "/auth/v1/logout?scope=local", {})
        except (Falla, NoConectada): pass   # sin internet igual se sale de esta PC
        self.s = {}; self.cambio = True

    def perfil(self): return self._pide("POST", "/rest/v1/rpc/onda_perfil", {}) or {}
    def equipos(self): return self._pide("GET", "/rest/v1/onda_equipos?select=id,nombre,modelo,tipo,visto&order=visto.desc") or []
    def anota(self, equipo): self._pide("POST", "/rest/v1/onda_equipos?on_conflict=id", equipo, extra={"Prefer": "resolution=merge-duplicates,return=minimal"})
    def quita(self, i): self._pide("DELETE", "/rest/v1/onda_equipos?id=eq." + urllib.parse.quote(str(i), safe=""))
    def sube(self, paquete): self._pide("POST", "/rest/v1/onda_ajustes?on_conflict=dueno", {"paquete": paquete}, extra={"Prefer": "resolution=merge-duplicates,return=minimal"})
    def baja(self):
        r = self._pide("GET", "/rest/v1/onda_ajustes?select=paquete,cambio&limit=1"); return r[0] if r else None
