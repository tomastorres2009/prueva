#!/usr/bin/env python3
"""Genera el tema de Plasma «Onda»: marcos de vidrio para barras, globos y tarjetas.

Cada marco lleva un tinte translucido; el desenfoque, la curva y el filo de luz los pone
el efecto de KWin por debajo. Uso: tema.py CARPETA_DEL_TEMA
"""
import gzip, os, sys

TINTE = "#3a1545"

def marco(r, opac, margen, filo=.16, tinte=TINTE):
    k = r * .5523
    p = []
    def pieza(nombre, x, y, w, h, forma, borde):
        p.append(f'<g id="{nombre}" transform="translate({x} {y})">'
                 f'<rect width="{w}" height="{h}" fill="#000" fill-opacity="0"/>'
                 f'<path d="{forma}" fill="{tinte}" fill-opacity="{opac}"/>'
                 + (f'<path d="{borde}" fill="#fff" fill-opacity="{filo}"/>' if borde else '') + '</g>')
        p.append(f'<path id="mask-{nombre}" transform="translate({x} {y + 300})" d="{forma}" fill="#000"/>')
    # Una esquina dibujada para arriba-izquierda y girada para las demas.
    def esquina(sx, sy):
        X = lambda v: f"{v if sx > 0 else r - v:.3f}"
        Y = lambda v: f"{v if sy > 0 else r - v:.3f}"
        f = f"M{X(0)} {Y(r)}C{X(0)} {Y(r-k)} {X(r-k)} {Y(0)} {X(r)} {Y(0)}L{X(r)} {Y(r)}Z"
        q = (r - 1) * .5523
        b = (f"M{X(0)} {Y(r)}C{X(0)} {Y(r-k)} {X(r-k)} {Y(0)} {X(r)} {Y(0)}L{X(r)} {Y(1)}"
             f"C{X(r-q)} {Y(1)} {X(1)} {Y(r-q)} {X(1)} {Y(r)}Z")
        return f, b
    L = 32
    for n, sx, sy, x, y in (("topleft", 1, 1, 0, 0), ("topright", -1, 1, r + L + 20, 0),
                            ("bottomleft", 1, -1, 0, r + L + 20), ("bottomright", -1, -1, r + L + 20, r + L + 20)):
        pieza(n, x, y, r, r, *esquina(sx, sy))
    R = lambda x, y, w, h: f"M{x} {y}h{w}v{h}h{-w}z"
    pieza("top", r + 10, 0, L, r, R(0, 0, L, r), R(0, 0, L, 1))
    pieza("bottom", r + 10, r + L + 20, L, r, R(0, 0, L, r), R(0, r - 1, L, 1))
    pieza("left", 0, r + 10, r, L, R(0, 0, r, L), R(0, 0, 1, L))
    pieza("right", r + L + 20, r + 10, r, L, R(0, 0, r, L), R(r - 1, 0, 1, L))
    pieza("center", r + 10, r + 10, L, L, R(0, 0, L, L), "")
    for i, l in enumerate(("top", "bottom", "left", "right")):
        w, h = (10, margen) if l in ("top", "bottom") else (margen, 10)
        p.append(f'<rect id="hint-{l}-margin" x="{200 + i * 30}" y="0" width="{w}" height="{h}" fill="#f0f"/>')
        w, h = (10, margen) if l in ("top", "bottom") else (margen, 10)
        p.append(f'<rect id="thick-hint-{l}-margin" x="{200 + i * 30}" y="40" width="{w}" height="{h}" fill="#f0f"/>')
    p.append('<rect id="hint-stretch-borders" x="200" y="80" width="10" height="10" fill="#0ff"/>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="420" height="600" viewBox="0 0 420 600">' + "".join(p) + "</svg>").encode()

def tareas(solido):
    """Resalte de las apps en la barra: blanco suave, y coral cuando una llama la atencion."""
    cuerpo = []
    for i, (n, o, fi, t) in enumerate((("normal", .10, .10, "#ffffff"), ("focus", .26, .30, "#ffffff"), ("hover", .18, .20, "#ffffff"), ("minimized", .0, .0, "#ffffff"), ("attention", .55, .35, "#e2503a"), ("progress", .30, .15, "#e2503a"))):
        s = marco(12, o, 4, fi, t).decode(); s = s[s.index(">") + 1:-6].replace('id="', f'id="{n}-')
        cuerpo.append(f'<g transform="translate(0 {i * 620})">{s}</g>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="420" height="3720" viewBox="0 0 420 3720">' + "".join(cuerpo) + "</svg>").encode()

def iconos():
    """Resalte de los iconos del escritorio: vidrio claro en vez del rojo plano de KDE."""
    c = []
    for i, (n, o, fi) in enumerate((("normal", 0, 0), ("hover", .14, .2), ("selected", .26, .34), ("selected+hover", .34, .42))):
        x = marco(12, o, 5, fi, "#ffffff").decode(); c.append(f'<g transform="translate(0 {i * 620})">' + x[x.index(">") + 1:-6].replace('id="', f'id="{n}-') + "</g>")
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="420" height="2480" viewBox="0 0 420 2480">' + "".join(c) + "</svg>").encode()

def main(d, solido=False):
    nombre = "onda-solido" if solido else "onda"
    piezas = {
        "widgets/panel-background": (28, .28, 5, .05), "dialogs/background": (28, .30, 10),
        "widgets/background": (18, .34, 10), "widgets/translucentbackground": (18, .28, 10),
        "widgets/tooltip": (12, .55, 7),
    }
    for sub, extra in (("", 0), ("translucent/", 0), ("solid/", .4), ("opaque/", .5)):
        for n, (r, o, m, *fi) in piezas.items():
            if sub == "solid/" and n != "widgets/panel-background" and n != "dialogs/background":
                continue
            f = os.path.join(d, sub + n + ".svgz"); os.makedirs(os.path.dirname(f), exist_ok=True)
            with gzip.GzipFile(f, "wb", mtime=0) as z:
                z.write(marco(r, 1 if solido else round(min(.94, o + extra), 2), m, *(fi or [.08])))
    with gzip.GzipFile(os.path.join(d, "widgets/tasks.svgz"), "wb", mtime=0) as z:
        z.write(tareas(solido))
    with gzip.GzipFile(os.path.join(d, "widgets/viewitem.svgz"), "wb", mtime=0) as z:
        z.write(iconos())
    open(os.path.join(d, "metadata.json"), "w").write('{"KPlugin":{"Id":"' + nombre + '","Name":"' + ("Onda sin vidrio" if solido else "Onda") + '","Description":"Marcos de Onda","License":"LGPL-2.1+","Version":"0.2","Authors":[{"Name":"Tomás Torres"}]},"X-Plasma-API":"5.0"}\n')
    open(os.path.join(d, "plasmarc"), "w").write("[ContrastEffect]\nenabled=false\n[BlurBehindEffect]\nenabled=true\n[AdaptiveTransparency]\nenabled=false\n")

main(sys.argv[1])
main(sys.argv[1].rstrip("/") + "-solido", True)  # para quien apaga el vidrio
