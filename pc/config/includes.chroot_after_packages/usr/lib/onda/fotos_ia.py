#!/usr/bin/python3 -I
"""Arreglos de fotos que se hacen dentro de la PC; nada sale a internet.

fotos_ia.py sinfondo FOTO                     deja a la persona u objeto solo, en un PNG transparente
fotos_ia.py borra FOTO TRAZOS                 quita lo pintado. TRAZOS: [{"g": grueso, "p": [[x, y], ...]}] de 0 a 1
fotos_ia.py escanea SALIDA.pdf|jpg FOTO...    endereza hojas fotografiadas y las limpia
"""
import json, os, re, sys
sys.dont_write_bytecode = True; sys.path.append("/usr/lib/onda/fotos"); M = "/usr/share/onda/fotos"
class Mal(Exception): pass


def abre(r):
    from PIL import Image, ImageOps
    if not os.path.isfile(r): raise Mal("No encontré esa foto")
    try: i = Image.open(r); i.load()
    except OSError:
        import subprocess, tempfile
        with tempfile.NamedTemporaryFile(suffix=".png") as f:
            if subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", r, "-frames:v", "1", f.name]).returncode: raise Mal("No pude abrir esa foto") from None
            i = Image.open(f.name); i.load()
    return ImageOps.exif_transpose(i).convert("RGB")


def junto(r, sufijo, x):
    b = re.sub(rf" {sufijo}( \d+)?$", "", os.path.splitext(r)[0]); k = 1
    while os.path.exists(f := f"{b} {sufijo}{'' if k == 1 else f' {k}'}{x}"): k += 1
    return f


def sinfondo(r):
    try: import numpy as np, onnxruntime as ort
    except ImportError: raise Mal("Esta parte no está instalada en esta PC") from None
    from PIL import Image
    i = abre(r); o = ort.SessionOptions(); o.intra_op_num_threads = max(1, min(6, (os.cpu_count() or 2) - 1)); o.log_severity_level = 3
    s = ort.InferenceSession(M + "/silueta.onnx", o, providers=["CPUExecutionProvider"])
    x = np.asarray(i.resize((320, 320), Image.LANCZOS), np.float32); x = x / max(1e-6, x.max()); x = ((x - (.485, .456, .406)) / (.229, .224, .225)).astype(np.float32).transpose(2, 0, 1)[None]
    m = s.run(None, {s.get_inputs()[0].name: x})[0][0, 0]; m = (m - m.min()) / max(1e-6, m.max() - m.min())
    if (m > .5).mean() < .004: raise Mal("No distinguí a nadie ni nada en el centro de la foto")
    a = Image.fromarray((np.clip((m - .08) / .84, 0, 1) * 255).astype("uint8")).resize(i.size, Image.BICUBIC)
    # Los bordes se ajustan a los de la foto real, que es mucho mas grande que lo que ve el modelo
    try:
        import cv2
        g = cv2.cvtColor(np.asarray(i), cv2.COLOR_RGB2GRAY).astype(np.float32) / 255; p = np.asarray(a, np.float32) / 255; k = max(4, round(max(i.size) / 220)); c = lambda z: cv2.boxFilter(z, -1, (2 * k + 1, 2 * k + 1))
        mg, mp = c(g), c(p); A = (c(g * p) - mg * mp) / (c(g * g) - mg * mg + 1e-3); q = c(A) * g + c(mp - A * mg); a = Image.fromarray((np.clip((q - .06) / .88, 0, 1) * 255).astype("uint8"))
    except ImportError: pass
    i.putalpha(a); caja = a.point(lambda v: 255 if v > 20 else 0).getbbox()
    f = junto(r, "sin fondo", ".png"); (i.crop(caja) if caja else i).save(f); return {"ruta": f}


def borra(r, trazos):
    try: import cv2, numpy as np
    except ImportError: raise Mal("Esta parte no está instalada en esta PC") from None
    from PIL import Image
    i = np.asarray(abre(r))[:, :, ::-1].copy(); h, w = i.shape[:2]; m = np.zeros((h, w), np.uint8)
    for t in trazos[:400]:
        g = max(3, round(float(t["g"]) * w)); p = np.array([[round(float(x) * w), round(float(y) * h)] for x, y in t["p"]], np.int32)
        if len(p) == 1: cv2.circle(m, tuple(int(v) for v in p[0]), g // 2, 255, -1)
        elif len(p): cv2.polylines(m, [p], False, 255, g, cv2.LINE_AA)
    m = (m > 40).astype(np.uint8) * 255
    if not m.any(): raise Mal("Pinta primero lo que quieres quitar")
    if m.mean() > 90: raise Mal("Es demasiado. Pinta solo lo que sobra")
    i = rellena(cv2, np, i, m); f = junto(r, "arreglada", os.path.splitext(r)[1].lower() if r.lower().endswith((".png", ".webp")) else ".jpg"); Image.fromarray(i[:, :, ::-1]).save(f, quality=94); return {"ruta": f}


def rellena(cv2, np, i, m):
    """Copia pedazos parecidos de alrededor, de afuera hacia adentro (asi no queda el borron de siempre)."""
    ys, xs = np.where(m); H, W = m.shape; lado = max(np.ptp(ys), np.ptp(xs)) + 1; b = int(lado * 1.1) + 40
    y0, y1, x0, x1 = max(0, ys.min() - b), min(H, ys.max() + b), max(0, xs.min() - b), min(W, xs.max() + b); z = i[y0:y1, x0:x1]; mz = m[y0:y1, x0:x1]
    e = min(1.0, 420 / max(z.shape[:2])); c = cv2.resize(z, None, fx=e, fy=e, interpolation=cv2.INTER_AREA)
    k = cv2.dilate((cv2.resize(mz, (c.shape[1], c.shape[0]), interpolation=cv2.INTER_AREA) > 0).astype(np.uint8), np.ones((5, 5), np.uint8))
    T = 9; R = T // 2; h, w = k.shape; ori = np.zeros((h, w, 2), np.int32); ori[..., 0], ori[..., 1] = np.mgrid[0:h, 0:w]
    hueco = k.astype(bool).copy(); a = cv2.cvtColor(c, cv2.COLOR_BGR2LAB).astype(np.float32); a[hueco] = 0; uno3 = np.ones((3, 3), np.uint8); unoT = np.ones((T, T), np.uint8)
    vale = cv2.erode((~hueco).astype(np.uint8), unoT, borderType=cv2.BORDER_CONSTANT, borderValue=0); vale = vale[R:h - R, R:w - R] > 0
    if vale.sum() < 200: return cv2.inpaint(i, m, 7, cv2.INPAINT_TELEA)
    conf = (~hueco).astype(np.float32); tope = 6000
    while hueco.any() and tope:
        tope -= 1; u8 = hueco.astype(np.uint8); by, bx = np.where(hueco & (cv2.erode(u8, uno3, borderType=cv2.BORDER_CONSTANT, borderValue=1) == 0))
        if not len(by): break
        C = cv2.boxFilter(conf, -1, (T, T), borderType=cv2.BORDER_CONSTANT); L = a[..., 0]
        fu = cv2.dilate(np.where(cv2.dilate(u8, uno3) > 0, 0, np.hypot(cv2.Sobel(L, cv2.CV_32F, 1, 0), cv2.Sobel(L, cv2.CV_32F, 0, 1))).astype(np.float32), unoT)
        j = int(np.argmax(C[by, bx] * (1 + fu[by, bx] / 60))); y, x = min(max(by[j], R), h - R - 1), min(max(bx[j], R), w - R - 1); s = np.s_[y - R:y + R + 1, x - R:x + R + 1]
        tr = np.dstack([(~hueco[s]).astype(np.float32)] * 3)
        q = np.where(vale, cv2.matchTemplate(a, a[s].copy(), cv2.TM_SQDIFF, mask=tr), np.inf); yy, xx = np.ogrid[R - y:h - R - y, R - x:w - R - x]
        v, u = divmod(int(np.argmin(q * (1 + .0006 * np.hypot(yy, xx)))), q.shape[1]); o = np.s_[v:v + T, u:u + T]; f = hueco[s].copy()
        a[s] = np.where(f[..., None], a[o], a[s]); ori[s] = np.where(f[..., None], ori[o], ori[s]); conf[s] = np.where(f, C[y, x], conf[s]); hueco[s] = False
    # Lo encontrado en chico se trae de la foto grande, y las uniones se funden
    mapa = cv2.resize((ori - np.dstack(np.mgrid[0:h, 0:w])).astype(np.float32), (z.shape[1], z.shape[0]), interpolation=cv2.INTER_NEAREST) / e; gy, gx = np.mgrid[0:z.shape[0], 0:z.shape[1]].astype(np.float32)
    n = cv2.remap(z, gx + mapa[..., 1], gy + mapa[..., 0], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); ma = cv2.GaussianBlur(cv2.dilate(mz, np.ones((5, 5), np.uint8)), (0, 0), max(1.2, 1.2 / e))[..., None] / 255.0
    r = i.copy(); r[y0:y1, x0:x1] = np.clip(z * (1 - ma) + n * ma, 0, 255).astype(np.uint8); return r


def endereza(r):
    import cv2, numpy as np
    from PIL import Image
    i = np.asarray(abre(r))[:, :, ::-1].copy(); e = 700 / max(i.shape[:2]); c = cv2.resize(i, None, fx=e, fy=e, interpolation=cv2.INTER_AREA); g = cv2.GaussianBlur(cv2.cvtColor(c, cv2.COLOR_BGR2GRAY), (5, 5), 0)
    mejor = None; total = c.shape[0] * c.shape[1]
    for b in (cv2.Canny(g, 40, 130), cv2.Canny(g, 15, 60), cv2.threshold(g, 0, 255, cv2.THRESH_OTSU)[1]):
        for t in cv2.findContours(cv2.dilate(b, np.ones((5, 5), np.uint8)), cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)[0]:
            p = cv2.approxPolyDP(cv2.convexHull(t), .02 * cv2.arcLength(t, True), True); ar = cv2.contourArea(p)
            if len(p) == 4 and .18 * total < ar < .985 * total and (mejor is None or ar > mejor[0]): mejor = ar, p.reshape(4, 2) / e
    if mejor:
        p = mejor[1]; s, d = p.sum(1), p[:, 0] - p[:, 1]; q = np.array([p[s.argmin()], p[d.argmax()], p[s.argmax()], p[d.argmin()]], np.float32); n = np.linalg.norm
        w, h = max(n(q[0] - q[1]), n(q[3] - q[2])), max(n(q[0] - q[3]), n(q[1] - q[2]))
        if .75 < h / w < 1.75: k = (w * h / 1.294) ** .5; w, h = k, k * 1.294      # una hoja vista de lado se achata: vuelve a su forma
        w, h = round(w), round(h); i = cv2.warpPerspective(i, cv2.getPerspectiveTransform(q, np.array([[0, 0], [w, 0], [w, h], [0, h]], np.float32)), (w, h))
    # Quita sombras: divide por la luz de fondo
    f = cv2.medianBlur(cv2.dilate(cv2.resize(i, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), np.ones((9, 9), np.uint8)), 25); f = cv2.resize(f, (i.shape[1], i.shape[0]))
    i = np.clip(255 * (i.astype(np.float32) / np.maximum(f, 1)), 0, 255); i = np.clip((i - 35) * 255 / 205, 0, 255).astype(np.uint8)
    return Image.fromarray(i[:, :, ::-1]), bool(mejor)


def escanea(a, fotos):
    try: import cv2  # noqa: F401
    except ImportError: raise Mal("Esta parte no está instalada en esta PC") from None
    v = [endereza(f) for f in fotos]; l = [x[0] for x in v]
    for x in l: x.thumbnail((2600, 2600))
    os.makedirs(os.path.dirname(a) or ".", exist_ok=True)
    if a.endswith(".pdf"): l[0].save(a, "PDF", resolution=220, save_all=True, append_images=l[1:], quality=88)
    else: l[0].save(a, quality=92)
    return {"ruta": a, "hojas": len(l), "vio": all(x[1] for x in v)}


def main(a):
    if len(a) == 2 and a[0] == "sinfondo": return sinfondo(os.path.abspath(a[1]))
    if len(a) == 3 and a[0] == "borra":
        try: t = json.loads(a[2])
        except ValueError: t = None
        if not isinstance(t, list): raise Mal("No entendí lo pintado")
        return borra(os.path.abspath(a[1]), t)
    if len(a) >= 3 and a[0] == "escanea" and a[1].endswith((".pdf", ".jpg")): return escanea(os.path.abspath(a[1]), a[2:])
    print(__doc__); sys.exit(2)


if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
