"""Recorre el conector contra un servidor de mentira en esta misma PC. No sale a internet."""
import base64, http.server, json, os, sys, tempfile, threading
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../config/includes.chroot_after_packages/usr/lib/onda"))
from conector import Cerrada, Conector, Falla, NoConectada
B = {"equipos": {}, "ajustes": None, "vence": 3600, "tokens": 0, "rechaza": False}


class S(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def di(self, c, o=None):
        self.send_response(c); self.end_headers(); self.wfile.write(json.dumps(o).encode() if o is not None else b"")
    def hace(self):
        n = int(self.headers.get("Content-Length") or 0); x = json.loads(self.rfile.read(n) or "null"); p = self.path
        if self.headers["apikey"] != "publica": return self.di(401)
        if "grant_type=refresh_token" in p: return self.token() if x["refresh_token"] == "r" and not B["rechaza"] else self.di(400)
        if p.endswith("comunidad-entrar"): return self.token() if x.get("usuario") and x.get("clave") == "buena" else self.di(401)
        if not self.headers["Authorization"].startswith("Bearer e."): return self.di(401)
        if p.endswith("onda_perfil"): return self.di(200, {"nombre": "Ana", "usuario": "ana", "foto": "", "activa": True})
        if p.endswith("desvincular_dispositivo"): B["equipos"] = {k: v for k, v in B["equipos"].items() if v["id"] != x["p_id"]}; return self.di(200, True)
        if "known_devices" in p:
            if self.command == "POST":
                if x["user_id"] != "u": return self.di(403)
                B["equipos"][x["fingerprint"]] = {**x, "id": "fila-" + x["fingerprint"]}; return self.di(201)
            if self.command == "DELETE": B["equipos"].pop(p.split("eq.")[1], None); return self.di(204)
            return self.di(200, list(B["equipos"].values()))
        if "onda_ajustes" in p:
            if self.command == "POST": B["ajustes"] = x["paquete"]; return self.di(201)
            return self.di(200, [{"paquete": B["ajustes"]}] if B["ajustes"] else [])
        self.di(204)
    do_GET = do_POST = do_DELETE = hace
    def token(self): B["tokens"] += 1; self.di(200, {"access_token": "e." + base64.urlsafe_b64encode(json.dumps({"sub": "u", "n": B["tokens"]}).encode()).decode().rstrip("=") + ".f", "refresh_token": "r", "expires_in": B["vence"], "user": {"id": "u"}})


s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), S); threading.Thread(target=s.serve_forever, daemon=True).start()
d = tempfile.mkdtemp()
def conf(**k):
    f = f"{d}/{len(os.listdir(d))}.json"; json.dump({"conectada": True, "servidor": f"http://127.0.0.1:{s.server_port}", "clave_publica": "publica", **k}, open(f, "w")); return f
def cae(f, tipo):
    try: f()
    except tipo as e: return str(e)
    raise SystemExit("tenia que fallar")


cae(lambda: Conector(donde=conf(conectada=False)).entra("a@b.c", "x"), NoConectada); cae(lambda: Conector(donde=conf(servidor="http://ejemplo.com")).entra("a@b.c", "x"), NoConectada)
ok = conf(); c = Conector(donde=ok); print("clave mala:", cae(lambda: c.entra("ana", "mala"), Falla)); print("sin entrar:", cae(c.perfil, Falla))
for q in ("ana@x.co", "ana", "123456789"): c.entra(q, "buena")
assert c.perfil()["nombre"] == "Ana"; c.anota("pc1", "TUF", "ASUS TUF"); e = c.equipos(); assert len(e) == 1 and e[0]["descripcion"] == "Onda en ASUS TUF (Linux)"; c.quita(e[0]["id"]); assert c.equipos() == []; c.anota("pc1", "TUF", "")
assert c.baja() is None; c.sube({"onda": 1}); assert c.baja()["paquete"] == {"onda": 1}
c.s["vence"] = 0; t = c.s["acceso"]; c.perfil(); assert c.s["acceso"] != t   # se renueva sola
c.s["vence"] = 0; B["rechaza"] = True; print("sesion cerrada desde el celular:", cae(c.perfil, Cerrada)); assert not c.s; B["rechaza"] = False
c.entra("ana", "buena"); c.sal("pc1"); assert not c.s and not B["equipos"]; s.shutdown(); print("sin internet:", cae(lambda: Conector(donde=conf(servidor="http://127.0.0.1:9")).entra("ana", "x"), Falla)); print("todo bien")
