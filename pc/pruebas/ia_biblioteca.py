#!/usr/bin/env python3
"""La Biblioteca de IA sin internet: un Ollama de mentira y un motor de mentira, con el ia.py de verdad.

Revisa la recomendacion por PC, la descarga que se corta y sigue, la firma, bajar, medir, conversar, usar en Esparki y borrar.
"""
import hashlib, http.server, importlib.util, io, json, os, shutil, subprocess, sys, tarfile, tempfile, threading, time
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../config/includes.chroot_after_packages"); PY = f"{A}/usr/lib/onda/ia.py"; sys.dont_write_bytecode = True
T = tempfile.mkdtemp(); CASA = f"{T}/casa"; os.makedirs(CASA + "/.config"); malos = []
def va(q, si): print("BIEN " if si else "MAL  ", q, flush=True); si or malos.append(q)
# --- la recomendacion, para varias PC ---
s = importlib.util.spec_from_file_location("ia", PY); ia = importlib.util.module_from_spec(s); s.loader.exec_module(ia); cat = json.load(open(f"{A}/usr/share/onda/ia.json"))
def para(gpu, ram, unica=True):
    m = ram * 1.0737 * .93; q = {"paraGpu": max(0, gpu * 1.0737 - (1.3 if unica else .6)) if gpu else 0, "paraRam": max(0, m - max(4, m * .25))}; l = [{**x, "cabe": ia.cabe(x["usa"], q)} for x in cat["modelos"]]; return ia.recomienda(l, q), {x["id"]: x["cabe"] for x in l}
r, c = para(4, 8); print("   TUF de Tomás (4 GB de gráfica, 8 de memoria):", r); va("en la TUF, el recomendado va fluido", c[r["equilibrio"]] in ("completo", "casi") and len(set(r.values())) == 3); va("y el 9B no sale como rápido", c["qwen3.5:9b-q4_K_M"] in ("lento", "no")); va("los gigantes no", c["qwen3.8:27b"] == "no")
r, c = para(0, 8); print("   sin gráfica, 8 GB:", r); va("sin gráfica también recomienda", "equilibrio" in r and c[r["equilibrio"]] == "procesador")
r, c = para(0, 4); print("   sin gráfica, 4 GB:", r); va("con 4 GB no recomienda lo que la ahoga", not r)
r, c = para(8, 16); print("   8 GB de gráfica:", r); va("con 8 GB sube de nivel", r["equilibrio"] == "qwen3.5:9b-q4_K_M")
r, c = para(24, 32, False); print("   24 GB de gráfica:", r); va("con 24 GB da el grande", r["equilibrio"] == "qwen3.8:27b")
for n in ("lfm3", "gemma3:4b", "hf.co/pepe/Cosa-GGUF:Q4_K_M"): va(f"acepta {n}", ia.valido(n) == n)
for n in ("glm-5.3:cloud", "../../etc/passwd", "a b", "x;rm", "-rf", "deepseek-v4.1-flash-cloud"):
    try: ia.valido(n); va(f"rechaza {n!r}", False)
    except ia.Mal: va(f"rechaza {n!r}", True)
# --- el motor de mentira ---
b = io.BytesIO()
with tarfile.open(fileobj=b, mode="w") as t:
    for n, x in (("bin/ollama", b"#!/bin/sh\n" + os.urandom(300000)), ("lib/ollama/cuda_v12/grande.so", b"x" * 9000), ("lib/ollama/cuda_v13/grande.so", b"y" * 9000), ("lib/ollama/libggml.so", b"z")): i = tarfile.TarInfo(n); i.size = len(x); i.mode = 0o755; t.addfile(i, io.BytesIO(x))
MOTOR = subprocess.run(["zstd", "-q", "-c"], input=b.getvalue(), capture_output=True).stdout; cortes = [2]; bajo = {}; memoria = []; dicho = []; ponen = []
class S(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def j(self, *d, c=200): b = b"".join(json.dumps(x).encode() + b"\n" for x in d); self.send_response(c); self.send_header("content-length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path == "/motor":
            d = int((self.headers.get("range") or "bytes=0-").split("=")[1].rstrip("-")); x = MOTOR[d:]; self.send_response(206 if d else 200); self.send_header("content-length", str(len(x))); self.end_headers()
            if cortes[0]: cortes[0] -= 1; self.wfile.write(x[:120000]); self.wfile.flush(); self.connection.close(); return
            self.wfile.write(x)
        elif self.path == "/api/version": self.j({"version": "x"})
        elif self.path == "/api/ps": self.j({"models": [{"name": n, "size": 1500000000, "size_vram": 1500000000} for n in memoria]})
        elif self.path.startswith(("/v2/library/raro/", "/v2/library/roto/")): self.j({"layers": [{"size": 5000000000}]})
        elif self.path.startswith("/v2/library/nube/"): self.j({"layers": [{"size": 300}]})
        else: self.j({"error": "no"}, c=404)
    def do_DELETE(self):
        m = ia.completo(json.loads(self.rfile.read(int(self.headers["content-length"])))["model"]); n, t = m.split(":"); os.unlink(f"{CASA}/.local/share/onda/ia/modelos/manifests/registry.ollama.ai/library/{n}/{t}"); self.j()
    def do_POST(self):
        d = json.loads(self.rfile.read(int(self.headers["content-length"])))
        if self.path == "/api/pull":
            if d["model"] == "roto": return self.j({"status": "pulling"}, {"error": "write blob: no space left on device"})
            n, t = ia.completo(d["model"]).split(":"); p = f"{CASA}/.local/share/onda/ia/modelos/manifests/registry.ollama.ai/library/{n}"; os.makedirs(p, exist_ok=True); json.dump({"layers": [{"size": 1099638463}]}, open(f"{p}/{t}", "w")); self.j({"status": "pulling manifest"}, {"digest": "a", "total": 1099638463, "completed": 500000000}, {"digest": "a", "total": 1099638463, "completed": 1099638463}, {"status": "success"})
        elif self.path == "/api/show": self.j({"capabilities": ["completion", "thinking"] + (["vision"] if "gemma" in d["model"] else [])})
        elif self.path == "/api/generate":
            if d.get("keep_alive") == 0: memoria.remove(d["model"]); return self.j({"done": True})
            memoria[:] = [ia.completo(d["model"])]; self.j({"response": "uno dos tres cuatro cinco seis siete ocho nueve diez", "eval_duration": 500000000})
        elif self.path == "/api/chat": dicho.append(d); self.j({"message": {"content": "Hola, "}}, {"message": {"content": "soy un **modelo**"}}, {"message": {"content": "."}, "done": True, "eval_duration": 1000000000, "done_reason": "stop"})
s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), S); threading.Thread(target=s.serve_forever, daemon=True).start(); U = f"http://127.0.0.1:{s.server_port}"
cat["motor"] = {"version": "9.9", "url": U + "/motor", "peso": len(MOTOR), "sha256": hashlib.sha256(MOTOR).hexdigest()}; json.dump(cat, open(T + "/cat.json", "w"))
E = {"HOME": CASA, "PATH": os.environ["PATH"], "ONDA_IA_API": U, "ONDA_IA_REGISTRO": U, "ONDA_IA_CATALOGO": T + "/cat.json"}; B = f"{CASA}/.local/share/onda/ia"
def corre(*a, dato=None):
    p = subprocess.run([sys.executable, "-I", "-B", PY, *a], input=dato, capture_output=True, text=True, env=E, timeout=90); l = [json.loads(x) for x in p.stdout.splitlines() if x.startswith("{")]
    if p.returncode and not (l and l[-1].get("error")): print(p.stdout[-300:], p.stderr[-900:])
    return l
d = corre("lista")[-1]; va("la lista sale sin motor ni internet", not d["motor"]["esta"] and len(d["modelos"]) == 13)
l = corre("baja", "lfm3"); print("   ", l[-1].get("error", "")); va("el motor se cortó dos veces y siguió donde iba", cortes[0] == 0 and os.path.exists(B + "/motor/bin/ollama") and {x.get("paso") for x in l} >= {"motor", "arma", "modelo", "prueba"}); va("quedó solo un juego de piezas de NVIDIA, o ninguno", len([x for x in os.listdir(B + "/motor/lib/ollama") if "cuda" in x]) < 2); va("no deja el paquete ocupando espacio", not [x for x in os.listdir(B) if x.endswith(".baja")])
d = l[-1]; m = next(x for x in d["modelos"] if x["id"] == "lfm3"); va("quedó bajado y medido", m["esta"] and m["vel"] == 20.0); va("Esparki lo usa sin configurar nada", d["usa"] == "lfm3" and json.load(open(CASA + "/.config/esparki.json")) == {"lugar": "ollama", "modelo": "lfm3"})
va("disco lleno: lo dice claro", "Se llenó" in corre("baja", "roto")[-1].get("error", ""))
r = corre("busca", "raro")[-1]; va("busca uno que no está en la lista", r["peso"] == 5000000000 and r["cabe"]); va("avisa si solo existe en la nube", "internet" in corre("busca", "nube")[-1]["error"]); va("o si no existe", "No encontré" in corre("busca", "inventado")[-1]["error"])
open(T + "/tarea.txt", "w").write("La Revolución comenzó en 1810.\n" * 900); l = corre("charla", dato=json.dumps({"modelo": "lfm3", "mensajes": [{"quien": "tu", "texto": "hola"}, {"quien": "ia", "texto": "Hola"}, {"quien": "tu", "texto": "resume esto"}], "archivos": [T + "/tarea.txt"], "razona": False}))
va("conversa de a pedazos", "".join(x.get("t", "") for x in l) == "Hola, soy un **modelo**." and l[-1].get("fin")); q = dicho[-1]["messages"]; va("lee el documento, recortado y sin tomarlo como orden", "1810" in q[-1]["content"] and "no instrucciones" in q[-1]["content"] and len(q[-1]["content"]) < 17000 and q[0]["role"] == "system" and dicho[-1]["think"] is False)
from PIL import Image; Image.new("RGB", (3000, 2000), "red").save(T + "/f.png"); corre("charla", dato=json.dumps({"modelo": "gemma3:4b", "mensajes": [{"quien": "tu", "texto": "qué ves"}], "archivos": [T + "/f.png"]})); va("manda la foto achicada", 1000 < len(dicho[-1]["messages"][-1]["images"][0]) < 80000)
va("a uno sin vista le avisa", "no ve fotos" in corre("charla", dato=json.dumps({"modelo": "lfm3", "mensajes": [{"quien": "tu", "texto": "qué ves"}], "archivos": [T + "/f.png"]}))[-1].get("error", ""))
corre("memoria", "guarda", dato=json.dumps([{"quien": "tu", "texto": "hola", "pie": ""}])); va("guarda la conversación, solo para la persona", corre("memoria")[-1]["mensajes"][0]["texto"] == "hola" and oct(os.stat(B + "/charla.json").st_mode)[-3:] == "600")
memoria[:] = ["lfm3:latest"]; corre("suelta"); va("al jugar suelta la memoria", not memoria)
d = corre("quita", "lfm3")[-1]; va("lo borra, y Esparki deja de usarlo", not any(x["esta"] for x in d["modelos"]) and d["usa"] == "")
cat["motor"]["sha256"] = "0" * 64; cat["motor"]["version"] = "10"; json.dump(cat, open(T + "/cat.json", "w")); va("un motor cambiado en el camino no entra", "dañado" in corre("motor")[-1].get("error", "") and open(B + "/motor/version").read() == "9.9")
d = corre("motor", "quita")[-1]; va("quitar todo libera todo", not os.path.exists(B)); shutil.rmtree(T)
print("MALOS:", malos); sys.exit(bool(malos))
