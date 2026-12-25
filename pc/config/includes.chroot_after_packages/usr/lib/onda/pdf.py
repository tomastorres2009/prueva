#!/usr/bin/python3 -I
"""Firmar y llenar un PDF. El original no se toca: sale una copia con «firmado» en el nombre.

pdf.py mira RUTA                JSON: paginas con su tamano, y los campos si es un formulario
pdf.py pagina RUTA N ANCHO      hace la foto de esa pagina y dice donde quedo
pdf.py guarda RUTA              por la entrada, JSON {cosas: [{pag, x, y, an, al, que: firma|texto|fecha|visto, t, firma}], campos: {nombre: valor}}  (medidas de 0 a 1)
pdf.py firma                    por la entrada, JSON {trazos: [[[x, y], ...], ...], an, al, tinta}: guarda tu firma    | sinfirma
"""
import hashlib, json, os, subprocess, sys, tempfile, time
class Mal(Exception): pass
MIO = os.path.expanduser("~/.local/share/onda/firma.json"); PASO = (os.environ.get("XDG_RUNTIME_DIR") or tempfile.gettempdir()) + "/onda-pdf"
def lector(r):
    from pypdf import PdfReader
    try:
        p = PdfReader(r)
        if p.is_encrypted and not p.decrypt(""): raise Mal("Ese PDF tiene clave. Ábrelo y guárdalo sin clave primero")
        len(p.pages); return p
    except Mal: raise
    except Exception: raise Mal("No pude abrir ese PDF") from None
def medida(p):
    """Como se ve la pagina: con su giro ya aplicado."""
    c = p.cropbox; an, al = float(c.width), float(c.height); g = (p.rotation or 0) % 360; return (al, an, g) if g in (90, 270) else (an, al, g)
def mira(r):
    p = lector(r); f = []
    for n, c in (p.get_fields() or {}).items():
        t = c.get("/FT")
        if t == "/Tx": f.append({"id": n, "dice": str(c.get("/TU") or n), "que": "texto", "v": str(c.get("/V") or "")})
        elif t == "/Btn" and not int(c.get("/Ff") or 0) & (1 << 16 | 1 << 15): f.append({"id": n, "dice": str(c.get("/TU") or n), "que": "marca", "v": str(c.get("/V") or "/Off") != "/Off"})
    return {"nombre": os.path.basename(r), "paginas": [dict(zip(("an", "al"), medida(x)[:2])) for x in p.pages], "campos": f[:200], "firma": firma()}
def pagina(r, n, an):
    os.makedirs(PASO, mode=0o700, exist_ok=True); k = hashlib.sha256(f"{r}{os.path.getmtime(r)}{n}{an}".encode()).hexdigest()[:20]; s = f"{PASO}/{k}"
    if not os.path.exists(s + ".png") and subprocess.run(["pdftoppm", "-png", "-singlefile", "-f", str(n + 1), "-l", str(n + 1), "-scale-to-x", str(max(200, min(2400, an))), "-scale-to-y", "-1", "-cropbox", r, s], capture_output=True, timeout=60).returncode: raise Mal("No pude dibujar esa página")
    return {"n": n, "foto": s + ".png"}
def firma():
    try:
        with open(MIO) as f: return json.load(f)
    except (OSError, ValueError): return None
def ponfirma(d):
    t = [[(float(x), float(y)) for x, y in l] for l in d["trazos"] if len(l) > 1]
    if not t: raise Mal("Dibuja tu firma primero")
    xs = [x for l in t for x, _ in l]; ys = [y for l in t for _, y in l]; a, b, an, al = min(xs) - 4, min(ys) - 4, max(xs) - min(xs) + 8, max(ys) - min(ys) + 8
    f = {"trazos": [[[round(x - a, 1), round(y - b, 1)] for x, y in l] for l in t], "an": round(an, 1), "al": round(al, 1), "tinta": d["tinta"] if d.get("tinta") in ("negro", "azul") else "azul"}
    os.makedirs(os.path.dirname(MIO), exist_ok=True); g = os.open(MIO, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(g, "w") as h: json.dump(f, h)
    return {"firma": f}
def traza(c, l):
    c.move_to(*l[0])
    for i in range(1, len(l) - 1):      # curvas por los puntos medios, igual que en pantalla
        (x0, y0), (x1, y1), (x2, y2) = c.get_current_point(), l[i], ((l[i][0] + l[i + 1][0]) / 2, (l[i][1] + l[i + 1][1]) / 2)
        c.curve_to(x0 + 2 / 3 * (x1 - x0), y0 + 2 / 3 * (y1 - y0), x2 + 2 / 3 * (x1 - x2), y2 + 2 / 3 * (y1 - y2), x2, y2)
    c.line_to(*l[-1]); c.stroke()
def encima(an, al, l, tmp):
    import cairo
    s = cairo.PDFSurface(tmp, an, al); c = cairo.Context(s); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for o in l:
        x, y, w, h = (max(-1, min(2, float(o[k]))) for k in ("x", "y", "an", "al")); c.save(); c.translate(x * an, y * al); w *= an; h *= al
        if o["que"] == "firma" and (f := firma()):
            c.set_source_rgb(*((0.05, 0.05, 0.1) if f["tinta"] == "negro" else (0.07, 0.16, 0.5))); k = min(w / f["an"], h / f["al"]); c.scale(k, k); c.set_line_width(2.6)
            for t in f["trazos"]: traza(c, t)
        elif o["que"] == "visto": c.set_source_rgb(0.05, 0.05, 0.1); c.set_line_width(h * .14); c.move_to(w * .1, h * .55); c.line_to(w * .4, h * .85); c.line_to(w * .9, h * .15); c.stroke()
        else:
            c.set_source_rgb(0.05, 0.05, 0.1); c.select_font_face("Onest"); r = str(o.get("t") or "").split("\n")[:40]; t = h / max(1, len(r)); c.set_font_size(t * .74)
            for i, q in enumerate(r): c.move_to(0, t * (i + .76)); c.show_text(q[:300])
        c.restore()
    s.finish()
def guarda(r, d):
    from pypdf import PdfReader, PdfWriter, Transformation
    from pypdf.generic import NameObject
    p = lector(r); w = PdfWriter(clone_from=p); campos = {str(k): v for k, v in (d.get("campos") or {}).items()}
    if campos:
        w.set_need_appearances_writer(True); hay = p.get_fields() or {}
        for q in w.pages:
            t = {k: str(v) for k, v in campos.items() if hay.get(k, {}).get("/FT") == "/Tx"}
            if t and "/Annots" in q: w.update_page_form_field_values(q, t, auto_regenerate=False)
            for a in q.get("/Annots") or []:
                a = a.get_object(); n = a.get("/T") or (a.get("/Parent") or {}).get("/T")
                if a.get("/FT") == "/Btn" and str(n) in campos:
                    si = next((k for k in (a.get("/AP") or {}).get("/N") or {} if k != "/Off"), "/Yes") if campos[str(n)] else "/Off"; a[NameObject("/V")] = a[NameObject("/AS")] = NameObject(si)
    with tempfile.TemporaryDirectory() as tmp:
        for n in sorted({int(o["pag"]) for o in d.get("cosas") or []}):
            if not 0 <= n < len(w.pages): continue
            q = w.pages[n]; an, al, g = medida(q); f = f"{tmp}/{n}.pdf"; encima(an, al, [o for o in d["cosas"] if int(o["pag"]) == n], f); s = PdfReader(f).pages[0]; c = q.cropbox
            # Lo nuevo se dibujo como se ve; se gira igual que la pagina para que caiga donde la persona lo puso
            t = {0: Transformation(), 90: Transformation().rotate(90).translate(float(c.width), 0), 180: Transformation().rotate(180).translate(float(c.width), float(c.height)), 270: Transformation().rotate(270).translate(0, float(c.height))}[g]
            q.merge_transformed_page(s, t.translate(float(c.left), float(c.bottom)))
        b, e = os.path.splitext(r); s = f"{b} firmado{e}"; k = 2
        while os.path.exists(s): s = f"{b} firmado {k}{e}"; k += 1
        try:
            with open(s + ".parte", "wb") as f: w.write(f)
            os.replace(s + ".parte", s)
        except OSError: raise Mal("No pude guardar en esa carpeta") from None
    return {"ruta": s}
def main(a):
    if a == ["firma"]: return ponfirma(json.loads(sys.stdin.read()))
    if a == ["sinfirma"]: os.path.exists(MIO) and os.unlink(MIO); return {"firma": None}
    if len(a) > 1 and not os.path.isfile(a[1]): raise Mal("Ese archivo ya no está")
    if len(a) == 2 and a[0] == "mira": return mira(a[1])
    if len(a) == 4 and a[0] == "pagina": return pagina(a[1], int(a[2]), int(a[3]))
    if len(a) == 2 and a[0] == "guarda": return guarda(a[1], json.loads(sys.stdin.read()))
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
    except Mal as e: print(json.dumps({"error": str(e)}, ensure_ascii=False)); sys.exit(1)
