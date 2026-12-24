"""Recorre el conector contra un servidor de mentira en esta misma PC. No sale a internet."""
import http.server, json, os, sys, tempfile, threading
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../config/includes.chroot_after_packages/usr/lib/onda"))
from conector import Conector, Falla, NoConectada
B = {"equipos": {}, "ajustes": None, "vence": 3600, "tokens": 0}


class S(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def di(self, c, o=None):
        self.send_response(c); self.end_headers(); self.wfile.write(json.dumps(o).encode() if o is not None else b"")
    def hace(self):
        n = int(self.headers.get("Content-Length") or 0); x = json.loads(self.rfile.read(n) or "null"); p = self.path
        if self.headers["apikey"] != "publica": return self.di(401)
        if "grant_type=refresh_token" in p: return self.token() if x["refresh_token"] == "r" else self.di(400)
        if "grant_type=password" in p or p.endswith("onda_entra"): return self.token() if (x.get("password") or x.get("clave")) == "buena" else self.di(400)
        if not self.headers["Authorization"].startswith("Bearer t"): return self.di(401)
        if p.endswith("onda_perfil"): return self.di(200, {"nombre": "Ana", "usuario": "ana", "foto": ""})
        if "onda_equipos" in p:
            if self.command == "POST": B["equipos"][x["id"]] = x; return self.di(201)
            if self.command == "DELETE": B["equipos"].pop(p.split("eq.")[1], None); return self.di(204)
            return self.di(200, list(B["equipos"].values()))
        if "onda_ajustes" in p:
            if self.command == "POST": B["ajustes"] = x["paquete"]; return self.di(201)
            return self.di(200, [{"paquete": B["ajustes"]}] if B["ajustes"] else [])
        self.di(204)
    do_GET = do_POST = do_DELETE = hace
    def token(self): B["tokens"] += 1; self.di(200, {"access_token": f"t{B['tokens']}", "refresh_token": "r", "expires_in": B["vence"], "user": {"id": "u"}})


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
assert c.perfil()["nombre"] == "Ana"; c.anota({"id": "pc1", "nombre": "TUF"}); assert len(c.equipos()) == 1; c.quita("pc1"); assert c.equipos() == []
assert c.baja() is None; c.sube({"onda": 1}); assert c.baja()["paquete"] == {"onda": 1}
c.s["vence"] = 0; t = c.s["acceso"]; c.perfil(); assert c.s["acceso"] != t   # se renueva sola
c.sal(); assert not c.s; s.shutdown(); print("sin internet:", cae(lambda: Conector(donde=conf(servidor="http://127.0.0.1:9")).entra("ana", "x"), Falla)); print("todo bien")
