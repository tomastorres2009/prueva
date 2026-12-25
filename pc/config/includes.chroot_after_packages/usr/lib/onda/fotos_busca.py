#!/usr/bin/python3 -I
"""Buscar fotos por lo que se ve en ellas, y juntarlas por personas y lugares. Todo se mira dentro de la PC.

fotos_busca.py estado | prepara | indexa          prepara baja los modelos una vez (190 MB); indexa mira las fotos nuevas
fotos_busca.py busca TEXTO                        JSON con las rutas, la que mas se parece primero
fotos_busca.py grupos | nombra ID NOMBRE          personas y lugares
"""
import gzip, hashlib, json, math, os, re, sys, tempfile, time, unicodedata, urllib.request
sys.dont_write_bytecode = True; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]; sys.path.append("/usr/lib/onda/fotos")
D = os.path.expanduser("~/.local/share/onda/fotos-busca"); B = os.path.expanduser("~/.cache/onda/galeria/busca"); H = "https://huggingface.co/"; X = H + "Xenova/clip-vit-base-patch32/resolve/6b7c523703ae26e39be4b03774966f8571c7f523/"
PIEZAS = {"vision.onnx": (X + "onnx/vision_model_quantized.onnx", "583fd1110a514667812fee7d684952aaf82a99b959760c8d7dca7e0ab9839299", 89), "texto.onnx": (X + "onnx/text_model_quantized.onnx", "73baab855d406190da9faa498cfedf65f15cf309f4cc7385b7b032e6d08e5c3a", 65),
          "vocab.json": (X + "vocab.json", "5047b556ce86ccaf6aa22b3ffccfc52d391ea4accdab9c2f2407da5b742d4363", 1), "merges.txt": (X + "merges.txt", "9fd691f7c8039210e0fced15865466c65820d09b63988b0174bfe25de299051a", 1),
          "cara.onnx": (H + "opencv/face_detection_yunet/resolve/3cc26e7f1014a5ee5d74a42acee58bafc9d0a310/face_detection_yunet_2023mar.onnx", "8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4", 1),
          "quien.onnx": (H + "opencv/face_recognition_sface/resolve/3d7082438a6e4551e840c9b2bb60b71e8da4b524/face_recognition_sface_2021dec.onnx", "0ba9fbfa01b5270c96627c4ef784da859931e02f04419c829e83484087c34e79", 39)}
class Mal(Exception): pass
def dice(**d): print(json.dumps(d, ensure_ascii=False), flush=True)
def hay(): return all(os.path.exists(f"{D}/{k}") for k in PIEZAS)
def fotos():
    import galeria
    return [x for x in galeria.lista()["fotos"] if x["que"] == "foto"] if hasattr(galeria, "lista") else []
def indice():
    import numpy as np
    try:
        with open(B + ".json", encoding="utf-8") as f: m = json.load(f)
        with np.load(B + ".npz") as z: v, c = z["v"], z["c"]
        if len(v) == len(m["f"]) and len(c) == len(m["c"]): return m, v, c
    except (OSError, ValueError, KeyError): pass
    return {"f": [], "c": []}, np.zeros((0, 512), np.float16), np.zeros((0, 128), np.float32)
def guarda(m, v, c):
    import numpy as np
    os.makedirs(os.path.dirname(B), exist_ok=True); np.savez(B + ".n.npz", v=v, c=c); os.replace(B + ".n.npz", B + ".npz")
    with open(B + ".n", "w", encoding="utf-8") as f: json.dump(m, f, ensure_ascii=False)
    os.replace(B + ".n", B + ".json")
def huella(r):
    s = os.stat(r); return f"{s.st_mtime_ns}:{s.st_size}"
def sesion(n):
    import onnxruntime as ort
    o = ort.SessionOptions(); o.intra_op_num_threads = max(1, min(6, (os.cpu_count() or 2) - 1)); o.log_severity_level = 3; return ort.InferenceSession(f"{D}/{n}", o, providers=["CPUExecutionProvider"])
def prepara():
    os.makedirs(D, exist_ok=True); total = sum(p[2] for p in PIEZAS.values()); ya = 0; u = 0
    for k, (url, sha, mb) in PIEZAS.items():
        if os.path.exists(f"{D}/{k}"): ya += mb; continue
        h = hashlib.sha256(); va = 0
        with tempfile.NamedTemporaryFile(dir=D, delete=False) as f:
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"user-agent": "Onda"}), timeout=30) as r:
                    while b := r.read(1 << 18):
                        f.write(b); h.update(b); va += len(b)
                        if time.time() - u > .4: u = time.time(); dice(va=round((ya + min(mb, va / 1e6)) / total, 3))
            except OSError: os.unlink(f.name); raise Mal("Se cortó el internet") from None
        if h.hexdigest() != sha: os.unlink(f.name); raise Mal("Lo que bajó no es lo que esperaba. No lo guardé")
        os.replace(f.name, f"{D}/{k}"); ya += mb
    return {"hay": True}
def gps(i):
    try:
        g = i.getexif().get_ifd(0x8825); n = lambda v: float(v[0]) + float(v[1]) / 60 + float(v[2]) / 3600
        a, o = n(g[2]) * (-1 if g.get(1) == "S" else 1), n(g[4]) * (-1 if g.get(3) == "W" else 1); return [round(a, 4), round(o, 4)] if (a or o) and abs(a) <= 90 and abs(o) <= 180 else None
    except (KeyError, TypeError, ValueError, ZeroDivisionError, IndexError): return None
def indexa():
    if not hay(): raise Mal("Primero hay que bajar los modelos")
    import numpy as np, cv2, galeria
    from PIL import Image
    m, v, c = indice(); l = fotos(); viejas = {x["r"]: i for i, x in enumerate(m["f"])}; quedan = [viejas[x["ruta"]] for x in l if x["ruta"] in viejas and m["f"][viejas[x["ruta"]]]["h"] == huella(x["ruta"])]
    pasa = {a: b for b, a in enumerate(quedan)}; cs = [i for i, x in enumerate(m["c"]) if x["f"] in pasa]
    m = {"f": [m["f"][i] for i in quedan], "c": [{**m["c"][i], "f": pasa[m["c"][i]["f"]]} for i in cs]}; v = list(v[quedan]); c = list(c[cs]); tengo = {x["r"] for x in m["f"]}; faltan = [x["ruta"] for x in l if x["ruta"] not in tengo]
    if faltan:
        vi = sesion("vision.onnx"); det = cv2.FaceDetectorYN.create(f"{D}/cara.onnx", "", (320, 320), 0.8, 0.3, 50); rec = cv2.FaceRecognizerSF.create(f"{D}/quien.onnx", ""); os.nice(10); u = t0 = time.time()
        for n, r in enumerate(faltan):
            try:
                h = huella(r); i = galeria.abre(r); lugar = gps(i); i.draft("RGB", (1280, 1280)) if hasattr(i, "draft") else None; i = i.convert("RGB")
            except Exception: continue
            a, b = i.size; k = 224 / min(a, b); q = i.resize((max(224, round(a * k)), max(224, round(b * k))), Image.BICUBIC); x0, y0 = (q.width - 224) // 2, (q.height - 224) // 2; q = q.crop((x0, y0, x0 + 224, y0 + 224))
            e = (np.asarray(q, np.float32) / 255 - (.48145466, .4578275, .40821073)) / (.26862954, .26130258, .27577711); e = vi.run(None, {vi.get_inputs()[0].name: e.astype(np.float32).transpose(2, 0, 1)[None]})[0][0]; v.append((e / np.linalg.norm(e)).astype(np.float16)); m["f"].append({"r": r, "h": h, "l": lugar})
            i.thumbnail((1000, 1000)); g = np.asarray(i)[:, :, ::-1].copy(); det.setInputSize((g.shape[1], g.shape[0])); caras = det.detect(g)[1]
            for z in caras if caras is not None else []:
                if min(z[2], z[3]) < 40: continue
                w = rec.feature(rec.alignCrop(g, z))[0]; c.append((w / np.linalg.norm(w)).astype(np.float32)); m["c"].append({"f": len(m["f"]) - 1, "z": [round(float(z[0]) / g.shape[1], 4), round(float(z[1]) / g.shape[0], 4), round(float(z[2]) / g.shape[1], 4), round(float(z[3]) / g.shape[0], 4)]})
            if time.time() - u > .5: u = time.time(); dice(va=round((n + 1) / len(faltan), 3), faltan=len(faltan) - n - 1)
            if time.time() - t0 > 60: t0 = time.time(); guarda(m, np.array(v, np.float16).reshape(-1, 512), np.array(c, np.float32).reshape(-1, 128))
    guarda(m, np.array(v, np.float16).reshape(-1, 512), np.array(c, np.float32).reshape(-1, 128)); return {"fin": True, "listas": len(m["f"])}
def fichas(t):
    """El partidor de palabras de CLIP."""
    with open(D + "/vocab.json", encoding="utf-8") as f: voc = json.load(f)
    with open(D + "/merges.txt", encoding="utf-8") as f: r = {tuple(x.split()): i for i, x in enumerate(f.read().split("\n")[1:48895])}
    bs = [*range(33, 127), *range(161, 173), *range(174, 256)]; n = 0; by = {b: chr(b) for b in bs}
    for b in range(256):
        if b not in by: by[b] = chr(256 + n); n += 1
    s = [49406]
    for p in re.findall(r"'s|'t|'re|'ve|'m|'ll|'d|[^\W\d_]+|\d|[^\s\w]+", t.lower()):
        w = [by[b] for b in p.encode()]; w[-1] += "</w>"
        while len(w) > 1:
            k = min(zip(w, w[1:]), key=lambda x: r.get(x, 1e9))
            if k not in r: break
            o = []; i = 0
            while i < len(w):
                if i < len(w) - 1 and (w[i], w[i + 1]) == k: o.append(w[i] + w[i + 1]); i += 2
                else: o.append(w[i]); i += 1
            w = o
        s += [voc[x] for x in w if x in voc]
    s = s[:76] + [49407]; return s + [49407] * (77 - len(s))
def plano(t): return unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode()
def busca(t):
    if not hay(): raise Mal("Primero hay que bajar los modelos")
    import numpy as np
    m, v, c = indice(); t = t.strip()
    if not len(v) or not t: return {"l": []}
    g = grupos(); p = plano(t); directo = []
    for x in g["personas"] + g["lugares"]:      # si nombra a una persona o un lugar que ya conoce, esas van primero
        if x["nombre"] and re.search(rf"\b{re.escape(plano(x['nombre'].split(',')[0]))}\b", p): directo += [r for r in x["fotos"] if r not in directo]; p = re.sub(re.escape(plano(x["nombre"].split(",")[0])), " ", p)
    if directo and len(re.sub(r"\b(?:fotos?|de|en|con|la|el|mi|mis|a|del|donde|sale|salgo)\b|\W", "", p)) < 3: return {"l": directo[:300]}
    import traductor
    en = traductor.traduce("es", "en", re.sub(r"^\s*(?:las? )?(?:fotos?|im[aá]gen(?:es)?) (?:de|con|donde (?:sale|hay)) ", "", t, flags=re.I))["t"].strip().rstrip(".")
    s = sesion("texto.onnx"); q = np.array([fichas(f"a photo of {en}"), fichas(en), fichas("a photo")], np.int64); e = s.run(None, {s.get_inputs()[0].name: q})[0]; e /= np.linalg.norm(e, axis=1, keepdims=True)
    w = v.astype(np.float32); z = w @ ((e[0] + e[1]) / np.linalg.norm(e[0] + e[1])); base = w @ e[2]
    # Vale lo que se parece a lo pedido mas que a «una foto» cualquiera, y no queda lejos de la mejor
    o = [int(i) for i in np.argsort(-z) if z[i] > .215 and z[i] > z.max() - .035 and z[i] > base[i] - .01][:200]
    if directo: d = set(directo); return {"l": [m["f"][i]["r"] for i in np.argsort(-z) if m["f"][i]["r"] in d][:200]}
    return {"l": [m["f"][i]["r"] for i in o], "en": en}
def personas(m, c):
    import numpy as np
    f = D + "/personas.json"
    try:
        with open(f, encoding="utf-8") as g: con = json.load(g)
    except (OSError, ValueError): con = []
    gr = [{"id": x["id"], "nombre": x["nombre"], "m": np.array(x["m"], np.float32), "l": []} for x in con]
    for i in range(len(c)):       # cada cara va con quien mas se le parece, si se parece de verdad
        p = [float(c[i] @ x["m"]) / max(1e-6, float(np.linalg.norm(x["m"]))) for x in gr]; k = int(np.argmax(p)) if p else -1
        if k >= 0 and p[k] > .42: gr[k]["l"].append(i); gr[k]["m"] = gr[k]["m"] + c[i] if not gr[k]["nombre"] else gr[k]["m"]
        else: gr.append({"id": "", "nombre": "", "m": c[i].copy(), "l": [i]})
    r = []
    for x in gr:
        fs = list(dict.fromkeys(m["c"][i]["f"] for i in x["l"]))
        if not fs or not x["nombre"] and len(fs) < 2: continue
        g = max(x["l"], key=lambda i: m["c"][i]["z"][2] * m["c"][i]["z"][3]); r.append({"id": x["id"] or "n" + hashlib.sha256(x["m"].tobytes()).hexdigest()[:10], "nombre": x["nombre"], "fotos": [m["f"][i]["r"] for i in fs], "cara": {"ruta": m["f"][m["c"][g]["f"]]["r"], "z": m["c"][g]["z"]}, "_m": x["m"]})
    return sorted(r, key=lambda x: (not x["nombre"], -len(x["fotos"])))
def lugares(m):
    l = [(i, x["l"]) for i, x in enumerate(m["f"]) if x.get("l")]
    if not l: return []
    with gzip.open("/usr/share/onda/ciudades.tsv.gz", "rt", encoding="utf-8") as f: ci = [(p[0], p[1], float(p[2]), float(p[3])) for p in (x.rstrip("\n").split("\t") for x in f)]
    r = {}; ya = {}
    for i, (a, o) in l:
        k = (round(a, 2), round(o, 2))
        if k not in ya:
            co = math.cos(math.radians(a)); d, n = min(((a - y) ** 2 + ((o - x) * co) ** 2, j) for j, (_, _, y, x) in enumerate(ci) if abs(y - a) < 2) if any(abs(c[2] - a) < 2 for c in ci) else (9, 0); ya[k] = ci[n][0] if d < .6 else "Lejos de todo"
        r.setdefault(ya[k], []).append(m["f"][i]["r"])
    return [{"id": k, "nombre": k, "fotos": v} for k, v in sorted(r.items(), key=lambda x: -len(x[1]))]
def grupos():
    m, v, c = indice(); m["f"] and None; p = personas(m, c)
    return {"personas": [{k: w for k, w in x.items() if k != "_m"} for x in p], "lugares": lugares(m)}
def nombra(i, n):
    m, v, c = indice(); x = next((x for x in personas(m, c) if x["id"] == i), None)
    if not x: raise Mal("Esa persona ya no está")
    f = D + "/personas.json"
    try:
        with open(f, encoding="utf-8") as g: con = [y for y in json.load(g) if y["id"] != i]
    except (OSError, ValueError): con = []
    n = " ".join(n.split())[:40]
    if n: con.append({"id": i, "nombre": n, "m": [round(float(q), 5) for q in x["_m"]]})
    with open(f + ".n", "w", encoding="utf-8") as g: json.dump(con, g, ensure_ascii=False)
    os.replace(f + ".n", f); return grupos()
def estado():
    if not hay(): return {"hay": False}
    m, _, _ = indice(); t = {x["r"]: x["h"] for x in m["f"]}; f = 0
    for x in fotos():
        try: f += t.get(x["ruta"]) != huella(x["ruta"])
        except OSError: pass
    return {"hay": True, "listas": len(t), "faltan": f}
def main(a):
    if len(a) == 1 and a[0] in ("estado", "prepara", "indexa", "grupos"): return {"estado": estado, "prepara": prepara, "indexa": indexa, "grupos": grupos}[a[0]]()
    if len(a) == 2 and a[0] == "busca": return busca(a[1])
    if len(a) == 3 and a[0] == "nombra": return nombra(a[1], a[2])
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: dice(**main(sys.argv[1:]))
    except Mal as e: dice(error=str(e)); sys.exit(1)
    except ImportError as e: dice(error=f"Esta parte no está instalada en esta PC ({e.name})"); sys.exit(1)
